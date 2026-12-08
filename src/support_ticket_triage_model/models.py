"""The classifiers: majority class, keyword rules, TF-IDF with logistic regression, embeddings with LR."""

from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union


def majority(train_labels, n: int) -> np.ndarray:
    values, counts = np.unique(np.asarray(train_labels), return_counts=True)
    return np.full(n, values[counts.argmax()], dtype=object)


def keyword_rule(texts, keywords: dict[str, list[str]], fallback: str) -> np.ndarray:
    """Label with the most keyword hits; no hits or a tie gives the fallback label."""
    out = []
    for text in texts:
        t = str(text).lower()
        hits = {label: sum(k in t for k in words) for label, words in keywords.items()}
        best = max(hits.values())
        winners = [label for label, h in hits.items() if h == best]
        out.append(winners[0] if best > 0 and len(winners) == 1 else fallback)
    return np.array(out, dtype=object)


def priority_rule(texts, urgent: list[str], low: list[str]) -> np.ndarray:
    out = []
    for text in texts:
        t = str(text).lower()
        out.append("urgent" if any(k in t for k in urgent) else "low" if any(k in t for k in low) else "normal")
    return np.array(out, dtype=object)


def tfidf_lr(c: float, seed: int):
    features = make_union(
        TfidfVectorizer(analyzer="word", ngram_range=(1, 2), sublinear_tf=True, min_df=1),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2),
    )
    return make_pipeline(features, LogisticRegression(C=c, max_iter=2000, random_state=seed))


def embedding_lr(c: float, seed: int):
    return LogisticRegression(C=c, max_iter=3000, random_state=seed)
