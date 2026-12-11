"""
Runtime Hybrid NLP Search Engine & Autocomplete Suggestor.

Executes query understanding (Regex intent/constraints, Arabic/English normalization,
MED spell correction, bilingual synonym bridge, Co-occurrence expansion, Multi-field TF-IDF
+ Char N-grams + Dense SVD Cosine Similarity + Classic ML Category Boost), with full X-Ray trace.
"""

from __future__ import annotations

import re
import time
from typing import Any

import numpy as np

from .intent_parser import parse_query_intent
from .layer1_bilingual import BilingualLexicon
from .layer2_trainer import TrainedStoreBundle
from .preprocessing import (
    RE_ARABIC,
    normalize_text,
    tokenize_words,
    unique_preserve_order,
)
from .schema import CatalogProduct, SearchHit, SearchResponse, SpellCorrection


class StoreSearchEngine:
    """High-speed, domain-agnostic runtime search engine over a `TrainedStoreBundle`."""

    def __init__(self, bundle: TrainedStoreBundle, lexicon: BilingualLexicon | None = None) -> None:
        self.bundle = bundle
        self.lexicon = lexicon or BilingualLexicon()
        self.n_docs = len(bundle.products)

        # Precompute vectorized metadata arrays for millisecond filtering & sorting
        self._prices = np.array([float(p.effective_price) for p in bundle.products], dtype=np.float64)
        self._discounts = np.array([float(p.discount_percent or 0.0) for p in bundle.products], dtype=np.float64)
        self._offers = np.array([bool(p.is_on_offer) for p in bundle.products], dtype=bool)
        self._in_stock = np.array([bool(p.in_stock and (p.stock is None or p.stock > 0)) for p in bundle.products], dtype=bool)
        self._ratings = np.array([float(p.rating or 0.0) for p in bundle.products], dtype=np.float64)
        self._featured = np.array([bool(p.is_featured or p.is_best_seller) for p in bundle.products], dtype=bool)
        self._categories = [p.category_id for p in bundle.products]

        tc_vocab: set[str] = set()
        for tnorm in bundle.product_title_texts:
            tc_vocab.update(tnorm.split())
        tc_vocab.update(bundle.title_word_vec.vocabulary_.keys())
        tc_vocab.update(bundle.cat_vec.vocabulary_.keys())
        self._title_cat_vocab = tc_vocab

    def _expand_bilingual_synonyms(self, tokens: list[str], raw_phrase: str) -> list[str]:
        """Expand tokens cleanly through the general bilingual synonym bridge (synsets)."""
        expanded: list[str] = []
        phrase_norm = normalize_text(raw_phrase)
        if phrase_norm in self.lexicon.phrase_to_group:
            expanded.extend(self.lexicon.phrase_to_group[phrase_norm])

        # Also check contiguous 2-grams (e.g., "ذكاء اصطناعي", "ساعة ذكية", "باور بانك", "screen protector")
        for i in range(len(tokens) - 1):
            bg = f"{tokens[i]} {tokens[i + 1]}"
            if bg in self.lexicon.phrase_to_group:
                expanded.extend(self.lexicon.phrase_to_group[bg])

        for tok in tokens:
            if tok in self.lexicon.token_to_group:
                expanded.extend(self.lexicon.token_to_group[tok])
        return unique_preserve_order(expanded)

    def search(
        self,
        query: str,
        top_k: int = 24,
        category_filter: str | None = None,
        include_xray: bool = True,
        sort_override: str | None = None,
        offers_override: bool | None = None,
        max_price_override: float | None = None,
        min_price_override: float | None = None,
    ) -> SearchResponse:
        t0 = time.perf_counter()
        raw_query = (query or "").strip()

        # 1. Regex Intent & Constraint Extraction (Lec 5)
        intent = parse_query_intent(raw_query)
        if offers_override is not None:
            intent.want_offers = offers_override
            if offers_override and intent.sort_by == "relevance":
                intent.sort_by = "discount_desc"
        if sort_override and sort_override != "default":
            intent.sort_by = sort_override
        if max_price_override is not None:
            intent.max_price = max_price_override
        if min_price_override is not None:
            intent.min_price = min_price_override

        # 2. Preprocessing & Tokenization (Lec 3 & 4)
        content_q = intent.content_query
        primary_tokens, extra_stops = tokenize_words(
            content_q,
            remove_stopwords=True,
            include_stems=True,
            include_subwords=True,
        )
        base_surface_tokens, _ = tokenize_words(
            content_q,
            remove_stopwords=True,
            include_stems=False,
            include_subwords=False,
        )
        all_removed_stops = unique_preserve_order(intent.removed_stopwords + extra_stops)

        # 3. Minimum Edit Distance Spell Correction (Lec 4)
        in_store_vocab_hits = sum(
            1
            for tok in base_surface_tokens
            if tok in self.bundle.protected_lexicon_words
            or self.bundle.spell_corrector.vocab_counts.get(tok, 0) > 0
            or any(tok in cset for cset in self.bundle.product_codes)
        )
        title_cat_hits = sum(
            1
            for tok in base_surface_tokens
            if tok in self.bundle.protected_lexicon_words
            or tok in self._title_cat_vocab
            or any(tok in cset for cset in self.bundle.product_codes)
        )

        corrections: list[SpellCorrection] = []
        corrected_surface: list[str] = []
        for tok in base_surface_tokens:
            if tok in self.bundle.protected_lexicon_words:
                corrected_surface.append(tok)
                continue
            corr = self.bundle.spell_corrector.correct_token(
                tok,
                protected_words=self.bundle.protected_lexicon_words,
            )
            # Guard: if zero query tokens appear in store titles/categories/lexicon, block dubious MED guesses
            if corr:
                cand_freq = self.bundle.spell_corrector.vocab_counts.get(corr.corrected, 0)
                if title_cat_hits == 0 and len(base_surface_tokens) >= 2 and not (corr.method == "phonetic+med_dp" and cand_freq >= 15):
                    corrected_surface.append(tok)
                    continue
                corrections.append(corr)
                corrected_surface.append(corr.corrected)
            else:
                corrected_surface.append(tok)

        # Coverage across primary store-relevant tokens
        query_term_coverage = (title_cat_hits + len(corrections)) / max(len(base_surface_tokens), 1)

        corrected_query_str = " ".join(corrected_surface).strip()
        corrected_tokens, _ = tokenize_words(
            corrected_query_str,
            remove_stopwords=True,
            include_stems=True,
            include_subwords=True,
        )

        # 4. Bilingual Synonym & Co-occurrence Expansion (Lec 6 & 8)
        synonym_terms = self._expand_bilingual_synonyms(corrected_surface + corrected_tokens, corrected_query_str)
        synonym_tokens, _ = tokenize_words(
            " ".join(synonym_terms),
            remove_stopwords=True,
            include_stems=True,
            include_subwords=True,
        )

        cooc_neighbors: list[tuple[str, float]] = []
        for tok in corrected_surface:
            cooc_neighbors.extend(self.bundle.cooc_lsa.related_words(tok, top_k=2, min_sim=0.55))
        cooc_tokens = unique_preserve_order(w for w, _ in cooc_neighbors if w not in corrected_tokens)

        # Build primary vs expanded query strings (primary gets strong priority over synonyms!)
        primary_q_str = " ".join(unique_preserve_order(corrected_surface + corrected_tokens)).strip()
        expanded_q_str = " ".join(unique_preserve_order(corrected_tokens + synonym_tokens + cooc_tokens)).strip()

        # 5. Predict Store Categories using Classic ML Classifier (Lec 2)
        pred_cats = (
            self.bundle.category_clf.predict_query_categories(
                f"{primary_q_str} {' '.join(synonym_tokens[:6])}".strip(),
                top_k=3,
            )
            if primary_q_str
            else []
        )
        cat_boost_map = {c["category_id"]: c["confidence"] for c in pred_cats}

        # 6. Compute Vectorized Multi-Signal Scores across all N products
        n = self.n_docs
        has_content = bool(primary_q_str)

        if has_content:
            # Title Word TF-IDF (Primary + Expanded blend)
            q_tw_prim = self.bundle.title_word_vec.transform([primary_q_str])
            sim_tw_prim = (self.bundle.title_word_mat @ q_tw_prim.T).toarray().ravel()
            if expanded_q_str and expanded_q_str != primary_q_str:
                q_tw_exp = self.bundle.title_word_vec.transform([expanded_q_str])
                sim_tw_exp = (self.bundle.title_word_mat @ q_tw_exp.T).toarray().ravel()
                title_word_sim = 0.72 * sim_tw_prim + 0.28 * sim_tw_exp
            else:
                title_word_sim = sim_tw_prim

            # Title Character N-Gram TF-IDF (handles prefixes, morphology, typos)
            q_tc_prim = self.bundle.title_char_vec.transform([corrected_query_str or primary_q_str])
            title_char_sim = (self.bundle.title_char_mat @ q_tc_prim.T).toarray().ravel()

            # Category & Brand TF-IDF
            q_cat_exp = self.bundle.cat_vec.transform([expanded_q_str or primary_q_str])
            cat_tfidf_sim = (self.bundle.cat_mat @ q_cat_exp.T).toarray().ravel()

            # Description / Attributes TF-IDF
            if self.bundle.detail_vec is not None and self.bundle.detail_mat is not None:
                q_det_prim = self.bundle.detail_vec.transform([primary_q_str])
                sim_det_prim = (self.bundle.detail_mat @ q_det_prim.T).toarray().ravel()
                if expanded_q_str and expanded_q_str != primary_q_str:
                    q_det_exp = self.bundle.detail_vec.transform([expanded_q_str])
                    sim_det_exp = (self.bundle.detail_mat @ q_det_exp.T).toarray().ravel()
                    detail_sim = 0.70 * sim_det_prim + 0.30 * sim_det_exp
                else:
                    detail_sim = sim_det_prim
            else:
                detail_sim = np.zeros(n, dtype=np.float64)

            # Dense SVD Semantic Cosine Similarity (Lec 6 & 7)
            dense_sim = self.bundle.cooc_lsa.document_similarities(expanded_q_str or primary_q_str)

            # ML Category Boost vector
            cat_ml_boost = np.array([cat_boost_map.get(cid, 0.0) for cid in self._categories], dtype=np.float64)

            # Exact Phrase, SKU/Code & Numeric/Model Alignment Boost
            exact_bonus = np.zeros(n, dtype=np.float64)
            q_phrase = normalize_text(corrected_query_str)
            q_nums = set(intent.numeric_tokens)
            # Extract non-numeric core tokens directly written by user (length >= 2)
            user_core_tokens = [t for t in corrected_surface if len(t) >= 2 and not t.isdigit()]

            for idx in range(n):
                codes = self.bundle.product_codes[idx]
                if q_phrase in codes or any(t in codes for t in base_surface_tokens if len(t) >= 3):
                    exact_bonus[idx] += 0.90

                title_norm = self.bundle.product_title_texts[idx]
                if q_phrase and len(q_phrase) >= 2 and re.search(rf"(?:^|\s){re.escape(q_phrase)}(?:\s|$)", title_norm):
                    exact_bonus[idx] += 0.35

                tok_set = self.bundle.product_token_sets[idx]
                if user_core_tokens:
                    direct_hits = sum(1 for t in user_core_tokens if t in tok_set)
                    if direct_hits > 0:
                        exact_bonus[idx] += 0.14 * (direct_hits / len(user_core_tokens))

                # Numeric / model number alignment (e.g. "iPhone 15" vs "iPhone 7", "25W", "10000")
                if q_nums:
                    num_hits = sum(1 for num in q_nums if num in tok_set)
                    if num_hits == len(q_nums):
                        exact_bonus[idx] += 0.45
                    elif num_hits > 0:
                        exact_bonus[idx] += 0.15 * (num_hits / len(q_nums))
                    else:
                        exact_bonus[idx] -= 0.28

            raw_relevance = (
                1.40 * title_word_sim
                + 0.70 * title_char_sim
                + 0.90 * cat_tfidf_sim
                + 0.55 * detail_sim
                + 0.45 * dense_sim
                + 0.65 * cat_ml_boost
                + exact_bonus
            )
            # Down-weight when multi-word query mostly consists of out-of-domain unknown tokens
            if len(base_surface_tokens) >= 2 and query_term_coverage < 0.5:
                raw_relevance = raw_relevance * max(0.15, query_term_coverage)
            # Keep raw positive relevance bounded nicely
            relevance = np.maximum(0.0, raw_relevance)
        else:
            # Pure intent query like "عروض" or "أرخص" with no content words
            title_word_sim = np.zeros(n)
            title_char_sim = np.zeros(n)
            cat_tfidf_sim = np.zeros(n)
            detail_sim = np.zeros(n)
            dense_sim = np.zeros(n)
            cat_ml_boost = np.zeros(n)
            exact_bonus = np.zeros(n)
            relevance = np.where(self._offers, 0.75 + np.minimum(0.25, self._discounts / 100.0), 0.30)

        # 7. Apply Hard Filters
        mask = np.ones(n, dtype=bool)
        if category_filter and category_filter != "all":
            mask &= np.array([c == category_filter for c in self._categories], dtype=bool)
        if intent.in_stock_only:
            mask &= self._in_stock
        if intent.min_price is not None:
            mask &= (self._prices >= intent.min_price) & (self._prices > 0)
        if intent.max_price is not None:
            mask &= (self._prices <= intent.max_price) & (self._prices > 0)

        fallback_note: str | None = None
        if intent.want_offers:
            offer_mask = mask & self._offers
            if np.any(offer_mask):
                mask = offer_mask
            else:
                # Graceful degradation if store has 0 discounted items configured
                fallback_note = "no_explicit_discounts_in_catalog_showing_featured_or_matching"
                featured_mask = mask & self._featured
                if np.any(featured_mask) and not has_content:
                    mask = featured_mask

        # 8. Relevance Cutoff Gate (avoid returning garbage for unrelated queries like "تلاجة")
        eligible_indices = np.where(mask)[0]
        if len(eligible_indices) == 0:
            elapsed = (time.perf_counter() - t0) * 1000.0
            return self._build_response(
                raw_query, corrected_query_str, corrections, intent, pred_cats, [], 0,
                fallback_note, include_xray, all_removed_stops, primary_q_str, expanded_q_str,
                synonym_terms, cooc_neighbors, elapsed,
            )

        if has_content:
            top_rel = float(np.max(relevance[eligible_indices]))
            # Cutoff rejects weak char-ngram noise when zero real semantic/lexical overlap occurred
            min_gate = 0.20 if intent.sort_by == "relevance" else 0.22
            # Reject multi-word queries where zero tokens matched titles/categories and coverage < 0.75
            ood_multiword_fail = (
                len(base_surface_tokens) >= 2
                and title_cat_hits == 0
                and query_term_coverage < 0.75
            )
            if top_rel < min_gate or ood_multiword_fail:
                eligible_indices = np.array([], dtype=int)
            else:
                if intent.sort_by in ("price_asc", "price_desc"):
                    # Keep strong category siblings while excluding off-category accessories
                    top_cat_ids = {c["category_id"] for c in pred_cats if c["confidence"] >= 0.35}
                    in_pred_cat = np.array([cid in top_cat_ids for cid in self._categories], dtype=bool)
                    same_cat_floor = max(min_gate, min(top_rel * 0.20, 0.34))
                    other_cat_floor = max(0.45, top_rel * 0.55) if top_cat_ids else same_cat_floor
                    per_item_floor = np.where(in_pred_cat, same_cat_floor, other_cat_floor)

                    signal_ok = (
                        (relevance >= per_item_floor)
                        & (
                            (title_word_sim >= 0.10)
                            | (cat_tfidf_sim >= 0.18)
                            | (cat_ml_boost >= 0.22)
                            | (detail_sim >= 0.22)
                            | (exact_bonus >= 0.20)
                        )
                    )
                    eligible_indices = eligible_indices[signal_ok[eligible_indices]]
                else:
                    rel_floor = max(min_gate, top_rel * 0.22)
                    eligible_indices = eligible_indices[relevance[eligible_indices] >= rel_floor]

        # When user explicitly asks for cheapest / most expensive, filter out unpriced (price <= 0) unless none priced
        if intent.sort_by in ("price_asc", "price_desc") and len(eligible_indices) > 0:
            priced = eligible_indices[self._prices[eligible_indices] > 0]
            if len(priced) > 0:
                eligible_indices = priced

        # 9. Intentional Final Ranking
        def _sort_key(idx: int):
            rel = float(relevance[idx])
            price = float(self._prices[idx])
            disc = float(self._discounts[idx])
            rating = float(self._ratings[idx])
            stock = 1 if self._in_stock[idx] else 0
            feat = 1 if self._featured[idx] else 0

            if intent.sort_by == "price_asc":
                return (stock, -price, rel)  # reversed=True -> stock=1 first, lowest price first, then highest rel
            if intent.sort_by == "price_desc":
                return (stock, price, rel)
            if intent.sort_by == "discount_desc":
                return (1 if self._offers[idx] else 0, disc, rel, -price if price > 0 else -1e9)
            if intent.sort_by == "rating_desc":
                return (stock, rating, rel, feat)
            # Default hybrid relevance with gentle in-stock, priced & featured tie-breaker
            has_price_sig = 1 if price > 0 else 0
            return (rel + 0.09 * stock + 0.06 * has_price_sig + 0.02 * feat, stock, -price if price > 0 else -1e9)

        sorted_indices = sorted(eligible_indices.tolist(), key=_sort_key, reverse=True)
        total_hits = len(sorted_indices)
        top_indices = sorted_indices[:top_k]

        hits: list[SearchHit] = []
        for idx in top_indices:
            p = self.bundle.products[idx]
            signals: list[str] = []
            if exact_bonus[idx] >= 0.85:
                signals.append("تطابق كود/SKU")
            elif exact_bonus[idx] >= 0.30 or title_word_sim[idx] >= 0.25:
                signals.append("تطابق في العنوان")
            if cat_ml_boost[idx] >= 0.25 or cat_tfidf_sim[idx] >= 0.25:
                cat_label = p.category_ar or p.category_en or p.category_id
                signals.append(f"تصنيف: {cat_label}")
            if dense_sim[idx] >= 0.25:
                signals.append("تشابه دلالي (SVD)")
            if detail_sim[idx] >= 0.20:
                signals.append("تطابق في المواصفات/الوصف")
            if corrections:
                signals.append(f"تصحيح: {corrections[0].original} ← {corrections[0].corrected}")
            if intent.want_offers and p.is_on_offer:
                signals.append(f"عرض خاص ({int(round(p.discount_percent))}% خصم)" if p.discount_percent > 0 else "باقة/عرض توفير")
            if intent.sort_by == "price_asc":
                signals.append("مرتب للأرخص")

            hits.append(
                SearchHit(
                    product=p.to_dict(),
                    score=round(float(relevance[idx]), 4),
                    score_breakdown={
                        "title_tfidf": round(float(title_word_sim[idx]), 3),
                        "char_ngram": round(float(title_char_sim[idx]), 3),
                        "category_brand": round(float(cat_tfidf_sim[idx]), 3),
                        "ml_category": round(float(cat_ml_boost[idx]), 3),
                        "details_tfidf": round(float(detail_sim[idx]), 3),
                        "dense_svd": round(float(dense_sim[idx]), 3),
                        "exact_spec_bonus": round(float(exact_bonus[idx]), 3),
                    },
                    matched_signals=unique_preserve_order(signals),
                )
            )

        elapsed = (time.perf_counter() - t0) * 1000.0
        return self._build_response(
            raw_query, corrected_query_str, corrections, intent, pred_cats, hits, total_hits,
            fallback_note, include_xray, all_removed_stops, primary_q_str, expanded_q_str,
            synonym_terms, cooc_neighbors, elapsed,
        )

    def _build_response(
        self,
        raw_query: str,
        corrected_query_str: str,
        corrections: list[SpellCorrection],
        intent: Any,
        pred_cats: list[dict[str, Any]],
        hits: list[SearchHit],
        total_hits: int,
        fallback_note: str | None,
        include_xray: bool,
        removed_stops: list[str],
        primary_q_str: str,
        expanded_q_str: str,
        synonym_terms: list[str],
        cooc_neighbors: list[tuple[str, float]],
        latency_ms: float,
    ) -> SearchResponse:
        xray = None
        if include_xray:
            xray = {
                "step1_raw_query": raw_query,
                "step2_regex_intent_triggers": intent.intent_triggers,
                "step3_content_query": intent.content_query,
                "step4_removed_stopwords": removed_stops,
                "step5_med_spell_corrections": [c.to_dict() for c in corrections],
                "step6_bilingual_synonym_expansion": synonym_terms[:16],
                "step7_cooccurrence_neighbors": [
                    {"word": w, "cosine": round(s, 3)} for w, s in cooc_neighbors[:8]
                ],
                "step8_ml_predicted_categories": pred_cats,
                "final_primary_query": primary_q_str,
                "final_expanded_query": expanded_q_str,
            }
        return SearchResponse(
            store_id=self.bundle.store_id,
            query=raw_query,
            corrected_query=corrected_query_str or intent.content_query,
            did_you_mean=corrections,
            intent=intent.to_dict(),
            predicted_categories=pred_cats,
            total_hits=total_hits,
            results=hits,
            fallback_note=fallback_note,
            xray=xray,
            latency_ms=latency_ms,
        )

    def suggest(self, prefix_query: str, limit: int = 8) -> dict[str, Any]:
        """Fast autocomplete suggestions returning matching products, typo fix, and matching categories."""
        q = (prefix_query or "").strip()
        if not q:
            return {"query": q, "suggestions": [], "did_you_mean": [], "categories": []}
        res = self.search(q, top_k=limit, include_xray=False)
        items = []
        for h in res.results:
            p = h.product
            items.append({
                "id": p["id"],
                "item_type": p["item_type"],
                "name_ar": p["name_ar"],
                "name_en": p["name_en"],
                "category_id": p["category_id"],
                "category_ar": p["category_ar"],
                "price": p["price"],
                "original_price": p["original_price"],
                "is_on_offer": p["is_on_offer"],
                "discount_percent": p["discount_percent"],
                "image_url": p["image_url"],
                "score": h.score,
                "matched_signals": h.matched_signals,
            })
        return {
            "query": q,
            "did_you_mean": [c.to_dict() for c in res.did_you_mean],
            "categories": res.predicted_categories,
            "suggestions": items,
        }
