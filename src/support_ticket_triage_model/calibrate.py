"""Temperature scaling on intent probabilities, and isotonic regression on a confidence score."""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.isotonic import IsotonicRegression


def apply_temperature(proba: np.ndarray, temperature: float) -> np.ndarray:
    logits = np.log(np.clip(proba, 1e-12, 1.0)) / temperature
    logits -= logits.max(axis=1, keepdims=True)
    exp = np.exp(logits)
    return exp / exp.sum(axis=1, keepdims=True)


def fit_temperature(proba: np.ndarray, y: np.ndarray) -> float:
    """Temperature that minimises negative log-likelihood of the true class on validation."""

    def nll(log_t: float) -> float:
        p = apply_temperature(proba, float(np.exp(log_t)))
        return float(-np.log(np.clip(p[np.arange(len(y)), y], 1e-12, 1.0)).mean())

    res = minimize_scalar(nll, bounds=(np.log(0.05), np.log(20.0)), method="bounded")
    return float(np.exp(res.x))


def fit_isotonic(confidence: np.ndarray, correct: np.ndarray) -> IsotonicRegression:
    iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
    iso.fit(confidence, correct.astype(float))
    return iso


def aggregate(proba: np.ndarray, members: list[np.ndarray]) -> np.ndarray:
    """Sum intent probabilities into coarser labels (team, priority, or team-and-priority pairs)."""
    return np.stack([proba[:, idx].sum(axis=1) for idx in members], axis=1)
