"""Word-Context Co-occurrence Matrix, Cosine Similarity, Dense SVD Embeddings, and Heaps' Law Analytics (Lectures 3, 6, 7, 8)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Sequence

import numpy as np
from scipy import sparse
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


class CooccurrenceLSA:
    """
    Learns:
      1. Word-Context Co-occurrence Matrix (+-window) with cosine word similarity (Lec 6 & 8).
      2. Low-dimensional Dense Semantic Vectors via TruncatedSVD on weighted corpus TF-IDF (Lec 6 & 7).
    """

    def __init__(self, window_size: int = 4, target_dim: int = 128) -> None:
        self.window_size = window_size
        self.target_dim = target_dim
        self.vocab: dict[str, int] = {}
        self.id_to_word: list[str] = []
        self.cooc_norm: sparse.csr_matrix | None = None
        self.tfidf: TfidfVectorizer | None = None
        self.svd: TruncatedSVD | None = None
        self.doc_dense: np.ndarray | None = None

    def fit(self, doc_token_lists: Sequence[Sequence[str]], weighted_texts: Sequence[str]) -> "CooccurrenceLSA":
        # 1. Build Word-Context Co-occurrence Matrix (+-window, Lecture 8)
        counts: Counter[tuple[str, str]] = Counter()
        word_freq: Counter[str] = Counter()
        for tokens in doc_token_lists:
            clean = [t for t in tokens if len(t) >= 2]
            word_freq.update(clean)
            n = len(clean)
            for idx, target in enumerate(clean):
                lo = max(0, idx - self.window_size)
                hi = min(n, idx + self.window_size + 1)
                for j in range(lo, hi):
                    if j != idx:
                        counts[(target, clean[j])] += 1

        # Cap co-occurrence vocabulary to informative words if corpus is large
        top_words = [w for w, _ in word_freq.most_common(6000)]
        self.vocab = {w: i for i, w in enumerate(top_words)}
        self.id_to_word = top_words

        v_size = len(top_words)
        if v_size > 0 and counts:
            rows, cols, vals = [], [], []
            for (w1, w2), cnt in counts.items():
                i, j = self.vocab.get(w1), self.vocab.get(w2)
                if i is not None and j is not None:
                    rows.append(i)
                    cols.append(j)
                    vals.append(math.log1p(cnt))
            mat = sparse.csr_matrix((vals, (rows, cols)), shape=(v_size, v_size), dtype=np.float32)
            self.cooc_norm = normalize(mat, norm="l2", axis=1)
        else:
            self.cooc_norm = None

        # 2. Dense SVD Semantic Document Vectors (Lec 6 & 7)
        self.tfidf = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=25000,
            token_pattern=r"(?u)\b\w+\b",
        )
        tfidf_mat = self.tfidf.fit_transform(weighted_texts)
        n_docs, n_feats = tfidf_mat.shape
        n_comp = min(self.target_dim, max(0, n_docs - 1), max(0, n_feats - 1))
        if n_comp >= 2:
            self.svd = TruncatedSVD(n_components=n_comp, random_state=42)
            raw_dense = self.svd.fit_transform(tfidf_mat)
            self.doc_dense = normalize(raw_dense, norm="l2", axis=1).astype(np.float32)
        else:
            self.svd = None
            self.doc_dense = normalize(tfidf_mat, norm="l2", axis=1).toarray().astype(np.float32)
        return self

    def related_words(self, word: str, top_k: int = 5, min_sim: float = 0.45) -> list[tuple[str, float]]:
        """Find nearest neighbors in Word-Context Co-occurrence space via Cosine Similarity (Lec 6 & 8)."""
        if self.cooc_norm is None or word not in self.vocab:
            return []
        idx = self.vocab[word]
        row_vec = self.cooc_norm[idx]
        sims = (self.cooc_norm @ row_vec.T).toarray().ravel()
        sims[idx] = -1.0  # exclude self
        top_indices = np.argsort(-sims)[:top_k]
        return [
            (self.id_to_word[i], float(sims[i]))
            for i in top_indices
            if sims[i] >= min_sim
        ]

    def document_similarities(self, query_text: str) -> np.ndarray:
        """Compute Cosine Similarity in Dense SVD space between query and all products."""
        if self.tfidf is None or self.doc_dense is None or not query_text.strip():
            n_docs = len(self.doc_dense) if self.doc_dense is not None else 0
            return np.zeros(n_docs, dtype=np.float32)
        q_tfidf = self.tfidf.transform([query_text])
        if self.svd is not None:
            q_dense = self.svd.transform(q_tfidf)
            q_dense = normalize(q_dense, norm="l2", axis=1).astype(np.float32)
        else:
            q_dense = normalize(q_tfidf, norm="l2", axis=1).toarray().astype(np.float32)
        return np.clip((self.doc_dense @ q_dense.T).ravel(), 0.0, 1.0)


def compute_corpus_heaps_stats(doc_token_lists: Sequence[Sequence[str]]) -> dict[str, float | int]:
    """Compute corpus vocabulary |V|, total tokens N, type-token ratio, and Heaps' Law fit (Lec 3)."""
    seen: set[str] = set()
    total_tokens = 0
    checkpoints: list[tuple[int, int]] = []
    step = max(1, len(doc_token_lists) // 10)

    for idx, tokens in enumerate(doc_token_lists, start=1):
        clean = [t for t in tokens if t]
        total_tokens += len(clean)
        seen.update(clean)
        if idx % step == 0 or idx == len(doc_token_lists):
            checkpoints.append((total_tokens, len(seen)))

    vocab_size = len(seen)
    # Estimate beta in |V| = k * N^beta via log-log regression if enough non-zero points
    valid_pts = [(math.log(n), math.log(v)) for n, v in checkpoints if n > 1 and v > 1]
    beta = 0.0
    k_val = 0.0
    if len(valid_pts) >= 2:
        xs = np.array([p[0] for p in valid_pts])
        ys = np.array([p[1] for p in valid_pts])
        slope, intercept = np.polyfit(xs, ys, 1)
        beta = round(float(slope), 4)
        k_val = round(float(math.exp(intercept)), 3)

    return {
        "total_documents": len(doc_token_lists),
        "total_tokens_N": total_tokens,
        "vocabulary_size_V": vocab_size,
        "type_token_ratio": round(vocab_size / max(total_tokens, 1), 4),
        "heaps_k": k_val,
        "heaps_beta": beta,
    }
