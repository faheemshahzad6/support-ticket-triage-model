"""Scores, calibration error and the routing threshold. Pure functions, unit tested."""

from __future__ import annotations

import math

import numpy as np
from sklearn.metrics import f1_score


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, mid - half), min(1.0, mid + half))


def ece(confidence: np.ndarray, correct: np.ndarray, n_bins: int = 15) -> float:
    """Expected calibration error with equal-width bins over [0, 1]."""
    confidence = np.asarray(confidence, dtype=float)
    correct = np.asarray(correct, dtype=float)
    bins = np.minimum((confidence * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        mask = bins == b
        if mask.any():
            total += mask.sum() * abs(confidence[mask].mean() - correct[mask].mean())
    return float(total / len(confidence))


def classification_scores(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    n, k = len(y_true), int((y_true == y_pred).sum())
    lo, hi = wilson(k, n)
    return {
        "n": n,
        "accuracy": k / n,
        "accuracy_ci95": [lo, hi],
        "macro_f1": float(f1_score(y_true, y_pred, average="macro")),
    }


def urgent_scores(true_prio, pred_prio) -> dict:
    true_prio, pred_prio = np.asarray(true_prio), np.asarray(pred_prio)
    urgent = true_prio == "urgent"
    missed = urgent & (pred_prio != "urgent")
    return {
        "urgent_tickets": int(urgent.sum()),
        "urgent_recall": float((urgent & (pred_prio == "urgent")).sum() / max(urgent.sum(), 1)),
        "urgent_marked_not_urgent": int(missed.sum()),
    }


def choose_threshold(confidence: np.ndarray, correct: np.ndarray, target_error: float) -> float:
    """Lowest threshold whose auto-routed set (confidence >= t) has error <= target.

    This routes as many tickets as possible while meeting the target on the data it is chosen on.
    Returns 1.01 (route nothing) when no threshold meets the target.
    """
    order = np.argsort(-confidence, kind="stable")
    conf, wrong = confidence[order], 1 - np.asarray(correct, dtype=float)[order]
    errors = np.cumsum(wrong) / np.arange(1, len(conf) + 1)
    # Only cut between distinct confidence values, so ties are routed together.
    last_of_value = np.r_[conf[1:] != conf[:-1], True]
    ok = (errors <= target_error) & last_of_value
    if not ok.any():
        return 1.01
    return float(conf[np.flatnonzero(ok).max()])


def routing_stats(confidence: np.ndarray, correct: np.ndarray, threshold: float) -> dict:
    routed = confidence >= threshold
    n_routed = int(routed.sum())
    n_wrong = int((~np.asarray(correct, dtype=bool) & routed).sum())
    return {
        "threshold": threshold,
        "share_routed": n_routed / len(confidence),
        "routed": n_routed,
        "to_person": int(len(confidence) - n_routed),
        "error_among_routed": n_wrong / n_routed if n_routed else 0.0,
        "error_among_routed_ci95": list(wilson(n_wrong, n_routed)),
        "wrong_among_routed": n_wrong,
    }
