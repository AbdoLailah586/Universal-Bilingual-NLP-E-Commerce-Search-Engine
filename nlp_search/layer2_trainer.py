"""
Layer 2: Store-Specific NLP Search Model Trainer & Multi-Field Hybrid Indexer.

Starts completely empty (`no pre-loaded products`). Given any store's products & categories,
runs Layer 1 bilingual enrichment, trains all Lecture 1-8 NLP components specifically on that
store's vocabulary and catalog structure, and saves/loads a reusable store search bundle.
"""

from __future__ import annotations

import json
import pathlib
from collections import Counter
from datetime import datetime, timezone
from typing import Any

import joblib
import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer

from .classifier import StoreCategoryClassifier, benchmark_classic_ml_models
from .cooccurrence_lsa import CooccurrenceLSA, compute_corpus_heaps_stats
from .edit_distance import VocabularySpellCorrector
from .layer1_bilingual import BilingualLexicon, Layer1BilingualEnricher, TranslatorBackend
from .preprocessing import normalize_text, strip_noise_regex, tokenize_words, unique_preserve_order
from .schema import CatalogProduct, CategoryMetadata


class TrainedStoreBundle:
    """Self-contained trained NLP search artifacts for a single store."""

    def __init__(
        self,
        store_id: str,
        products: list[CatalogProduct],
        categories: list[CategoryMetadata],
        title_word_vec: TfidfVectorizer,
        title_word_mat: sparse.csr_matrix,
        title_char_vec: TfidfVectorizer,
        title_char_mat: sparse.csr_matrix,
        cat_vec: TfidfVectorizer,
        cat_mat: sparse.csr_matrix,
        detail_vec: TfidfVectorizer | None,
        detail_mat: sparse.csr_matrix | None,
        cooc_lsa: CooccurrenceLSA,
        category_clf: StoreCategoryClassifier,
        spell_corrector: VocabularySpellCorrector,
        product_token_sets: list[set[str]],
        product_title_texts: list[str],
        product_codes: list[set[str]],
        protected_lexicon_words: set[str],
        metadata_report: dict[str, Any],
    ) -> None:
        self.store_id = store_id
        self.products = products
        self.categories = categories
        self.title_word_vec = title_word_vec
        self.title_word_mat = title_word_mat
        self.title_char_vec = title_char_vec
        self.title_char_mat = title_char_mat
        self.cat_vec = cat_vec
        self.cat_mat = cat_mat
        self.detail_vec = detail_vec
        self.detail_mat = detail_mat
        self.cooc_lsa = cooc_lsa
        self.category_clf = category_clf
        self.spell_corrector = spell_corrector
        self.product_token_sets = product_token_sets
        self.product_title_texts = product_title_texts
        self.product_codes = product_codes
        self.protected_lexicon_words = protected_lexicon_words
        self.metadata_report = metadata_report

    def save(self, directory: pathlib.Path | str) -> pathlib.Path:
        out_dir = pathlib.Path(directory) / self.store_id
        out_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, out_dir / "model_bundle.joblib", compress=3)
        (out_dir / "training_report.json").write_text(
            json.dumps(self.metadata_report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (out_dir / "enriched_catalog.json").write_text(
            json.dumps([p.to_dict() for p in self.products], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return out_dir

    @classmethod
    def load(cls, directory: pathlib.Path | str, store_id: str) -> "TrainedStoreBundle":
        path = pathlib.Path(directory) / store_id / "model_bundle.joblib"
        if not path.exists():
            raise FileNotFoundError(f"No trained NLP model found for store '{store_id}' at {path}")
        return joblib.load(path)


def _format_tokens_string(text: str, remove_stopwords: bool = True) -> tuple[str, list[str]]:
    tokens, _ = tokenize_words(
        text,
        remove_stopwords=remove_stopwords,
        include_stems=True,
        include_subwords=True,
    )
    return " ".join(tokens), tokens


def _link_bundle_component_categories(products: list[CatalogProduct], categories: list[CategoryMetadata]) -> None:
    """
    Graph enrichment inside the store itself: if a bundle/package mentions other products
    of the SAME store in its components list, automatically inherit their category tags
    so searching a category (like 'AI') also finds AI bundles without hardcoding!
    """
    cat_map = {c.id: c for c in categories}
    service_signatures: list[tuple[str, str, str, str]] = []
    for p in products:
        if p.item_type != "bundle":
            sig_ar = normalize_text(p.name_ar)
            sig_en = normalize_text(p.name_en)
            service_signatures.append((p.id, sig_ar, sig_en, p.category_id))

    for p in products:
        comps = p.attributes.get("components_list") or p.attributes.get("components")
        if not comps:
            continue
        comp_blob = normalize_text(" ".join(comps) if isinstance(comps, list) else str(comps))
        inherited_tags: list[str] = list(p.tags)
        for _sid, _sar, sen, cid in service_signatures:
            # Match distinctive multi-char service names inside bundle components
            core_words = [w for w in sen.split() if len(w) >= 4]
            if core_words and any(w in comp_blob for w in core_words[:2]):
                cm = cat_map.get(cid)
                inherited_tags.append(cid)
                if cm:
                    if cm.name_ar:
                        inherited_tags.append(cm.name_ar)
                    if cm.name_en:
                        inherited_tags.append(cm.name_en)
        p.tags = unique_preserve_order(inherited_tags)


class StoreSearchTrainer:
    """Trains a full Layer 1 + Layer 2 NLP Search Engine for any store catalog."""

    def __init__(
        self,
        lexicon: BilingualLexicon | None = None,
        external_translator: TranslatorBackend | None = None,
    ) -> None:
        self.lexicon = lexicon or BilingualLexicon()
        self.layer1 = Layer1BilingualEnricher(lexicon=self.lexicon, external_translator=external_translator)

    def train_store(
        self,
        store_id: str,
        raw_products: list[CatalogProduct],
        raw_categories: list[CategoryMetadata] | None = None,
        run_classifier_cv: bool = True,
    ) -> TrainedStoreBundle:
        if not raw_products:
            raise ValueError(f"Cannot train store '{store_id}': product list is empty.")

        # LAYER 1: Bilingual data audit, alignment, enrichment & validation
        products, categories, layer1_report = self.layer1.enrich_catalog(raw_products, raw_categories)

        # Link bundle/kit items to component categories discovered in the same store
        _link_bundle_component_categories(products, categories)

        # LAYER 2: Build multi-field token streams per product
        title_strs: list[str] = []
        title_raw_norms: list[str] = []
        cat_strs: list[str] = []
        detail_strs: list[str] = []
        full_weighted_strs: list[str] = []
        doc_tokens_for_cooc: list[list[str]] = []
        product_token_sets: list[set[str]] = []
        product_codes: list[set[str]] = []

        for p in products:
            title_blob = " ".join([
                p.name_ar,
                p.name_en,
                p.name_raw,
                " ".join(p.bilingual_aliases),
            ])
            cat_blob = " ".join([
                p.category_id,
                p.category_ar,
                p.category_en,
                p.brand,
                " ".join(p.tags),
            ])

            attr_parts: list[str] = []
            for k, v in p.attributes.items():
                if isinstance(v, list):
                    attr_parts.extend(str(x) for x in v)
                elif isinstance(v, dict):
                    attr_parts.extend(f"{dk} {dv}" for dk, dv in v.items())
                elif v is not None:
                    attr_parts.append(str(v))
            detail_blob = " ".join([
                p.description_ar,
                p.description_en,
                " ".join(attr_parts),
                p.offer_label,
            ])

            t_str, t_toks = _format_tokens_string(title_blob, remove_stopwords=True)
            c_str, c_toks = _format_tokens_string(cat_blob, remove_stopwords=True)
            d_str, d_toks = _format_tokens_string(detail_blob, remove_stopwords=True)

            # Weight title & category tokens cleanly inside unified representation for SVD/Classifier
            weighted_str = f"{t_str} {t_str} {c_str} {c_str} {d_str}".strip()

            title_strs.append(t_str or p.id.lower())
            title_raw_norms.append(normalize_text(f"{p.name_ar} {p.name_en} {' '.join(p.bilingual_aliases)}"))
            cat_strs.append(c_str or "general")
            detail_strs.append(d_str)
            full_weighted_strs.append(weighted_str)

            merged_toks = t_toks + c_toks + d_toks
            doc_tokens_for_cooc.append(merged_toks)
            product_token_sets.append(set(merged_toks))

            codes: set[str] = {p.id.lower()}
            for code_key in ("sku", "code", "source_item_code", "codes", "variant_codes"):
                val = p.attributes.get(code_key) or p.extra.get(code_key)
                if isinstance(val, list):
                    codes.update(str(x).lower().strip() for x in val if x)
                elif val:
                    codes.add(str(val).lower().strip())
            product_codes.append(codes)

        # 1. Multi-Field TF-IDF Vectorizers (Lecture 7 & 8: sublinear_tf = 1 + log(tf))
        word_tp = r"(?u)\b\w+\b"
        title_word_vec = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=word_tp,
            max_features=40000,
        )
        title_word_mat = title_word_vec.fit_transform(title_strs)

        title_char_vec = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            sublinear_tf=True,
            max_features=50000,
        )
        title_char_mat = title_char_vec.fit_transform(title_raw_norms)

        cat_vec = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=word_tp,
            max_features=15000,
        )
        cat_mat = cat_vec.fit_transform(cat_strs)

        if any(s.strip() for s in detail_strs):
            detail_vec = TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2),
                sublinear_tf=True,
                token_pattern=word_tp,
                max_features=50000,
            )
            detail_mat = detail_vec.fit_transform(detail_strs)
        else:
            detail_vec = None
            detail_mat = None

        # 2. Word-Context Co-occurrence Matrix + Dense SVD Embeddings (Lec 6 & 8)
        cooc_lsa = CooccurrenceLSA(window_size=4, target_dim=128)
        cooc_lsa.fit(doc_tokens_for_cooc, full_weighted_strs)

        # 3. Classic ML Category Classifier (Lec 2)
        category_clf = StoreCategoryClassifier()
        clf_texts = [f"{t} {d}".strip() for t, d in zip(title_strs, detail_strs)]
        category_clf.fit(products, clf_texts, categories)

        # Optional CV benchmark across NB / LogReg / LinearSVC (Lec 2)
        clf_benchmark = (
            benchmark_classic_ml_models(
                clf_texts,
                [p.category_id or "general" for p in products],
            )
            if run_classifier_cv
            else {"skipped": True}
        )

        # 4. MED Vocabulary Spell Corrector trained purely on store vocabulary (Lec 4)
        extra_vocab: Counter[str] = Counter()
        for t_norm in title_raw_norms:
            for w in t_norm.split():
                if len(w) >= 3 and not w.isdigit():
                    extra_vocab[w] += 3  # boost exact surface words from titles
        for cm in categories:
            for w in normalize_text(f"{cm.name_ar} {cm.name_en} {cm.id}").split():
                if len(w) >= 3:
                    extra_vocab[w] += 2

        spell_corrector = VocabularySpellCorrector()
        spell_corrector.fit(doc_tokens_for_cooc, extra_vocab=extra_vocab)

        # Protected lexicon words (don't falsely autocorrect valid general Arabic/English query synonyms)
        protected = set(self.lexicon.token_to_group.keys())

        # Corpus Statistics (Heaps' Law, Lec 3) + Catalog Price/Offer stats
        heaps_stats = compute_corpus_heaps_stats(doc_tokens_for_cooc)
        offer_count = sum(1 for p in products if p.is_on_offer)
        priced_count = sum(1 for p in products if p.price > 0)

        report = {
            "store_id": store_id,
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "layer1_bilingual_report": layer1_report,
            "corpus_heaps_stats": heaps_stats,
            "catalog_metrics": {
                "total_items": len(products),
                "categories_count": len({p.category_id for p in products}),
                "items_on_offer": offer_count,
                "items_with_price_gt_0": priced_count,
                "in_stock_items": sum(1 for p in products if p.in_stock),
                "title_tfidf_features": int(title_word_mat.shape[1]),
                "char_ngram_features": int(title_char_mat.shape[1]),
                "dense_svd_dims": int(cooc_lsa.doc_dense.shape[1]) if cooc_lsa.doc_dense is not None else 0,
                "cooc_vocab_size": len(cooc_lsa.vocab),
                "spell_vocab_size": len(spell_corrector.vocab_counts),
            },
            "classifier_cv_benchmark": clf_benchmark,
        }

        return TrainedStoreBundle(
            store_id=store_id,
            products=products,
            categories=categories,
            title_word_vec=title_word_vec,
            title_word_mat=title_word_mat,
            title_char_vec=title_char_vec,
            title_char_mat=title_char_mat,
            cat_vec=cat_vec,
            cat_mat=cat_mat,
            detail_vec=detail_vec,
            detail_mat=detail_mat,
            cooc_lsa=cooc_lsa,
            category_clf=category_clf,
            spell_corrector=spell_corrector,
            product_token_sets=product_token_sets,
            product_title_texts=title_raw_norms,
            product_codes=product_codes,
            protected_lexicon_words=protected,
            metadata_report=report,
        )
