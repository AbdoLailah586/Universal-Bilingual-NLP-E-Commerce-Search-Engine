"""
Evaluation & Comparison Benchmark Suite (Lectures 2, 5, 7, 8).

Compares 4 search baselines across realistic e-commerce queries:
  1. Substring Match (what standard React/SQL sites do)
  2. Sparse Bag-of-Words + Cosine Similarity (Lecture 7)
  3. Standard TF-IDF + Cosine Similarity (Lecture 8)
  4. Full Layer 1 Bilingual + Layer 2 Hybrid NLP Engine (Lectures 1-8)

Also evaluates Lecture 5 Regex Intent Extractor (Precision, Recall, FP, FN).
"""

from __future__ import annotations

import json
import math
import pathlib
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from connectors.joestore_connector import load_joestore_catalog
from nlp_search import StoreSearchEngine, StoreSearchTrainer, evaluate_regex_extractor
from nlp_search.schema import CatalogProduct


class BaselineEvaluators:
    """Implements Baseline Substring, BoW Cosine, and Raw TF-IDF Cosine for comparison."""

    def __init__(self, products: list[CatalogProduct]) -> None:
        self.products = products
        self.raw_texts = [
            f"{p.name_ar} {p.name_en} {p.name_raw} {p.category_ar} {p.category_en} {p.brand} {p.description_ar} {p.description_en}"
            for p in products
        ]
        self.short_texts = [
            f"{p.name_ar} {p.name_en} {p.brand}".lower() for p in products
        ]

        # Lec 7: Sparse Bag of Words
        self.bow_vec = CountVectorizer(token_pattern=r"(?u)\b\w+\b")
        bow_raw = self.bow_vec.fit_transform(self.raw_texts).astype(np.float64)
        norms = np.sqrt(bow_raw.multiply(bow_raw).sum(axis=1)).A1
        norms[norms == 0] = 1.0
        self.bow_mat = bow_raw.multiply(1.0 / norms[:, None]).tocsr()

        # Lec 8: Plain TF-IDF
        self.tfidf_vec = TfidfVectorizer(sublinear_tf=True, token_pattern=r"(?u)\b\w+\b")
        self.tfidf_mat = self.tfidf_vec.fit_transform(self.raw_texts)

    def search_substring(self, query: str, top_k: int = 10) -> list[str]:
        q = query.strip().lower()
        if not q:
            return []
        return [p.id for p, txt in zip(self.products, self.short_texts) if q in txt][:top_k]

    def search_bow(self, query: str, top_k: int = 10) -> list[str]:
        qv = self.bow_vec.transform([query]).astype(np.float64)
        qnorm = float(np.sqrt(qv.multiply(qv).sum()))
        if qnorm == 0:
            return []
        sims = (self.bow_mat @ qv.T).toarray().ravel() / qnorm
        order = np.argsort(-sims)
        return [self.products[i].id for i in order[:top_k] if sims[i] > 0.05]

    def search_tfidf(self, query: str, top_k: int = 10) -> list[str]:
        qv = self.tfidf_vec.transform([query])
        if qv.nnz == 0:
            return []
        sims = (self.tfidf_mat @ qv.T).toarray().ravel()
        order = np.argsort(-sims)
        return [self.products[i].id for i in order[:top_k] if sims[i] > 0.05]


def _evaluate_rankings(
    predictions: list[list[str]],
    cases: list[dict[str, Any]],
    k: int = 5,
) -> dict[str, Any]:
    """Compute HitRate@1, HitRate@k, Precision@k, Recall@k, MRR, and Negative Rejection Rate."""
    pos_cases = [c for c in cases if c.get("expected_any") or c.get("expected_all") or c.get("expected_top1")]
    neg_cases = [c for c in cases if c.get("expect_empty")]

    hit1 = 0
    hitk = 0
    mrr_sum = 0.0
    p_at_k_sum = 0.0
    r_at_k_sum = 0.0
    order_ok = 0
    order_total = 0
    missed: list[dict[str, Any]] = []

    for pred, case in zip(predictions, cases):
        if case.get("expect_empty"):
            continue
        top_ids = pred[:k]
        expected_set = set(case.get("expected_all") or case.get("expected_any") or [])
        if case.get("expected_top1"):
            expected_set.update(case["expected_top1"])

        if top_ids and top_ids[0] in expected_set:
            hit1 += 1
        if any(pid in expected_set for pid in top_ids):
            hitk += 1
        else:
            missed.append({"query": case["query"], "got": top_ids, "expected": list(expected_set)[:5]})

        # MRR
        rr = 0.0
        for rank, pid in enumerate(pred[:10], start=1):
            if pid in expected_set:
                rr = 1.0 / rank
                break
        mrr_sum += rr

        # Precision@k & Recall@k
        hits_in_k = sum(1 for pid in top_ids if pid in expected_set)
        denom_p = max(1, min(k, len(top_ids))) if top_ids else k
        p_at_k_sum += hits_in_k / denom_p
        r_at_k_sum += hits_in_k / max(1, min(k, len(expected_set)))

        # Optional strict top-1 order check (e.g. "أرخص AI" -> Gemini Pro first!)
        if case.get("expected_top1"):
            order_total += 1
            if top_ids and top_ids[0] in case["expected_top1"]:
                order_ok += 1

    neg_rejected = 0
    for pred, case in zip(predictions, cases):
        if case.get("expect_empty"):
            if len(pred) == 0:
                neg_rejected += 1
            else:
                missed.append({"query": case["query"], "got": pred[:3], "expected": "EMPTY"})

    n_pos = max(len(pos_cases), 1)
    return {
        "positive_queries": len(pos_cases),
        "negative_queries": len(neg_cases),
        "hit_rate_at_1": round(hit1 / n_pos, 4),
        f"hit_rate_at_{k}": round(hitk / n_pos, 4),
        f"precision_at_{k}": round(p_at_k_sum / n_pos, 4),
        f"recall_at_{k}": round(r_at_k_sum / n_pos, 4),
        "mrr": round(mrr_sum / n_pos, 4),
        "strict_top1_intent_accuracy": round(order_ok / order_total, 4) if order_total else None,
        "negative_rejection_rate": round(neg_rejected / len(neg_cases), 4) if neg_cases else None,
        "missed_or_error_cases": missed[:15],
    }


def run_benchmark_on_store(
    store_id: str,
    products: list[CatalogProduct],
    categories: list[Any],
    cases_path: pathlib.Path,
) -> dict[str, Any]:
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    raw_baselines = BaselineEvaluators(products)

    trainer = StoreSearchTrainer()
    bundle = trainer.train_store(store_id=store_id, raw_products=products, raw_categories=categories, run_classifier_cv=True)
    engine = StoreSearchEngine(bundle)

    preds_sub: list[list[str]] = []
    preds_bow: list[list[str]] = []
    preds_tfidf: list[list[str]] = []
    preds_hybrid: list[list[str]] = []
    latencies: list[float] = []
    regex_labeled: list[dict[str, Any]] = []
    detailed_trace: list[dict[str, Any]] = []

    for c in cases:
        q = c["query"]
        preds_sub.append(raw_baselines.search_substring(q, top_k=10))
        preds_bow.append(raw_baselines.search_bow(q, top_k=10))
        preds_tfidf.append(raw_baselines.search_tfidf(q, top_k=10))

        res = engine.search(q, top_k=10, include_xray=True)
        preds_hybrid.append([h.product["id"] for h in res.results])
        latencies.append(res.latency_ms)

        if "expected_intent" in c:
            regex_labeled.append({"query": q, "expected": c["expected_intent"]})

        detailed_trace.append({
            "query": q,
            "scenario": c.get("scenario", ""),
            "did_you_mean": [f"{d.original}->{d.corrected} (MED={d.edit_distance})" for d in res.did_you_mean],
            "intent_triggers": res.intent.get("intent_triggers", []),
            "predicted_categories": [pc["category_id"] for pc in res.predicted_categories],
            "total_hits": res.total_hits,
            "top_3": [
                {
                    "id": h.product["id"],
                    "name": h.product["name_ar"],
                    "price": h.product["price"],
                    "score": h.score,
                    "signals": h.matched_signals,
                }
                for h in res.results[:3]
            ],
            "latency_ms": round(res.latency_ms, 2),
        })

    return {
        "store_id": store_id,
        "training_report": bundle.metadata_report,
        "avg_search_latency_ms": round(sum(latencies) / max(len(latencies), 1), 2),
        "regex_intent_eval": evaluate_regex_extractor(regex_labeled) if regex_labeled else None,
        "model_comparison": {
            "1_exact_substring_baseline": _evaluate_rankings(preds_sub, cases),
            "2_sparse_bow_cosine_lec7": _evaluate_rankings(preds_bow, cases),
            "3_tfidf_only_lec8": _evaluate_rankings(preds_tfidf, cases),
            "4_full_layer1_layer2_hybrid": _evaluate_rankings(preds_hybrid, cases),
        },
        "query_traces": detailed_trace,
    }


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    out_dir = root / "stores"

    print("=== BENCHMARK: JOE-STORE LOCAL CATALOG ===")
    joe_prods, joe_cats = load_joestore_catalog()
    joe_res = run_benchmark_on_store(
        "joe-store",
        joe_prods,
        joe_cats,
        root / "benchmarks" / "test_cases_joestore.json",
    )
    (out_dir / "joestore_benchmark.json").write_text(json.dumps(joe_res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(joe_res["model_comparison"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
