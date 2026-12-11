"""
Store-Specific Classic ML Category Classifiers (Lecture 2: Naïve Bayes, Logistic Regression, SVM)
plus balanced prototype similarity for handling multi-category and single-item categories cleanly.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import normalize
from sklearn.svm import LinearSVC

from .schema import CatalogProduct, CategoryMetadata


class StoreCategoryClassifier:
    """
    Combines balanced LogisticRegression trained on store products + Category Metadata
    with Rocchio Category Centroid Cosine Similarity so even 1-item categories work cleanly.
    """

    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w+\b",
            max_features=30000,
        )
        self.char_vec = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            sublinear_tf=True,
            max_features=30000,
        )
        self.clf: LogisticRegression | None = None
        self.classes_: list[str] = []
        self.class_centroids: np.ndarray | None = None
        self.cat_meta_matrix = None
        self.cat_meta_ids: list[str] = []
        self.cat_labels: dict[str, dict[str, str]] = {}

    def fit(
        self,
        products: Sequence[CatalogProduct],
        product_texts: Sequence[str],
        categories: Sequence[CategoryMetadata],
    ) -> "StoreCategoryClassifier":
        self.cat_labels = {
            c.id: {"ar": c.name_ar, "en": c.name_en} for c in categories
        }
        train_texts: list[str] = []
        train_labels: list[str] = []

        for p, txt in zip(products, product_texts):
            cid = p.category_id or "general"
            train_texts.append(txt)
            train_labels.append(cid)
            if cid not in self.cat_labels:
                self.cat_labels[cid] = {"ar": p.category_ar or cid, "en": p.category_en or cid}

        # Explicitly inject category descriptions as balanced anchor training rows (Data Augmentation, Lec 2)
        for c in categories:
            meta_txt = f"{c.id} {c.name_ar} {c.name_en} {c.description}".strip()
            if meta_txt:
                # Add category anchors twice so sparse 1-product categories stay well-represented
                for _ in range(2):
                    train_texts.append(meta_txt)
                    train_labels.append(c.id)

        unique_classes = sorted(set(train_labels))
        self.classes_ = unique_classes
        if len(unique_classes) < 2 or not train_texts:
            self.clf = None
            return self

        Xw = self.vectorizer.fit_transform(train_texts)
        Xc = self.char_vec.fit_transform(train_texts)
        from scipy import sparse
        X = sparse.hstack([Xw * 0.75, Xc * 0.25]).tocsr()

        self.clf = LogisticRegression(
            C=2.5,
            class_weight="balanced",
            max_iter=600,
            random_state=42,
        )
        self.clf.fit(X, train_labels)

        # Build L2-normalized category centroids (Rocchio) for similarity comparison
        y_arr = np.array(train_labels)
        centroids = []
        for cls_name in self.classes_:
            mask = y_arr == cls_name
            mean_vec = np.asarray(X[mask].mean(axis=0)).ravel()
            centroids.append(mean_vec)
        self.class_centroids = normalize(np.vstack(centroids), norm="l2", axis=1)
        return self

    def predict_query_categories(
        self,
        query_text: str,
        top_k: int = 3,
    ) -> list[dict[str, Any]]:
        """Predict most likely store categories for a query with blended probability + centroid score."""
        if self.clf is None or not query_text.strip() or len(self.classes_) < 2:
            return []

        from scipy import sparse
        q_w = self.vectorizer.transform([query_text])
        q_c = self.char_vec.transform([query_text])
        q_x = sparse.hstack([q_w * 0.75, q_c * 0.25]).tocsr()

        # If query has zero overlapping word features at all, don't force noisy char prediction
        if q_w.nnz == 0 and q_c.nnz == 0:
            return []

        probs = self.clf.predict_proba(q_x)[0]
        q_dense = normalize(q_x, norm="l2", axis=1).toarray()
        centroid_sims = np.clip((self.class_centroids @ q_dense.T).ravel(), 0.0, 1.0) if self.class_centroids is not None else np.zeros_like(probs)

        blended = 0.65 * probs + 0.35 * centroid_sims
        uniform = 1.0 / len(self.classes_)
        order = np.argsort(-blended)[:top_k]
        out: list[dict[str, Any]] = []
        for idx in order:
            score = float(blended[idx])
            # Only emit categories notably above random baseline + non-trivial centroid similarity
            if score > max(uniform * 1.35, 0.20) or float(centroid_sims[idx]) >= 0.28:
                cid = self.classes_[idx]
                meta = self.cat_labels.get(cid, {})
                out.append({
                    "category_id": cid,
                    "name_ar": meta.get("ar", cid),
                    "name_en": meta.get("en", cid),
                    "confidence": round(score, 3),
                    "ml_prob": round(float(probs[idx]), 3),
                    "centroid_sim": round(float(centroid_sims[idx]), 3),
                })
        return out


def benchmark_classic_ml_models(
    texts: Sequence[str],
    labels: Sequence[str],
) -> dict[str, Any]:
    """
    Compare Lecture 2 Classic ML algorithms (Multinomial Naïve Bayes, Logistic Regression,
    Linear SVM) on the store's categories via Stratified K-Fold CV when eligible.
    """
    from collections import Counter
    counts = Counter(labels)
    valid_classes = {c for c, cnt in counts.items() if cnt >= 2}
    filtered = [(t, l) for t, l in zip(texts, labels) if l in valid_classes]
    if len(valid_classes) < 2 or len(filtered) < 6:
        return {"skipped": True, "reason": "Fewer than 2 categories with >=2 samples"}

    X_txt = [x[0] for x in filtered]
    y = np.array([x[1] for x in filtered])
    min_cnt = min(Counter(y).values())
    n_splits = min(5, max(2, min_cnt))

    models = {
        "MultinomialNB": MultinomialNB(alpha=0.5),
        "LogisticRegression": LogisticRegression(C=2.0, class_weight="balanced", max_iter=500, random_state=42),
        "LinearSVC": LinearSVC(C=1.0, class_weight="balanced", random_state=42),
    }

    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    results: dict[str, dict[str, float]] = {}

    for name, model in models.items():
        y_true_all, y_pred_all = [], []
        for train_idx, test_idx in skf.split(X_txt, y):
            vec = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"(?u)\b\w+\b")
            X_tr = vec.fit_transform([X_txt[i] for i in train_idx])
            X_te = vec.transform([X_txt[i] for i in test_idx])
            clf = model
            clf.fit(X_tr, y[train_idx])
            preds = clf.predict(X_te)
            y_true_all.extend(y[test_idx])
            y_pred_all.extend(preds)
        results[name] = {
            "accuracy": round(float(accuracy_score(y_true_all, y_pred_all)), 4),
            "macro_f1": round(float(f1_score(y_true_all, y_pred_all, average="macro", zero_division=0)), 4),
            "weighted_f1": round(float(f1_score(y_true_all, y_pred_all, average="weighted", zero_division=0)), 4),
        }

    return {"skipped": False, "cv_folds": n_splits, "samples": len(filtered), "classes": len(valid_classes), "models": results}
