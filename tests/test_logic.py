import numpy as np
import pandas as pd
import pytest

from support_ticket_triage_model import guide
from support_ticket_triage_model.calibrate import aggregate, apply_temperature, fit_temperature
from support_ticket_triage_model.data import grouped_split, normalise
from support_ticket_triage_model.metrics import choose_threshold, ece, routing_stats, wilson
from support_ticket_triage_model.models import keyword_rule, priority_rule


def test_guide_covers_each_intent_once():
    assert len(guide.team_map("banking77")) == 77
    assert len(guide.team_map("bitext")) == 27
    for ds in ("banking77", "bitext"):
        prios = guide.priority_map(ds, sorted(guide.team_map(ds)))
        assert set(prios.values()) <= set(guide.PRIORITIES)
        assert set(guide.team_keywords(ds)) == set(guide.team_map(ds).values())


def test_wilson_contains_point_estimate():
    lo, hi = wilson(90, 100)
    assert lo < 0.9 < hi
    assert wilson(0, 0) == (0.0, 1.0)


def test_ece_zero_when_confidence_matches_accuracy():
    conf = np.array([0.8] * 10)
    correct = np.array([1] * 8 + [0] * 2)
    assert ece(conf, correct) == pytest.approx(0.0)
    assert ece(np.ones(4), np.array([1, 0, 1, 0])) == pytest.approx(0.5)


def test_threshold_meets_target_on_selection_data():
    conf = np.array([0.99, 0.95, 0.9, 0.8, 0.7, 0.6])
    correct = np.array([1, 1, 1, 0, 1, 0])
    t = choose_threshold(conf, correct, target_error=0.25)
    assert t == pytest.approx(0.7)
    stats = routing_stats(conf, correct, t)
    assert stats["routed"] == 5 and stats["error_among_routed"] == pytest.approx(0.2)
    assert choose_threshold(conf, np.zeros(6), 0.01) > 1.0


def test_threshold_never_splits_ties():
    conf = np.array([0.9, 0.9, 0.5])
    correct = np.array([1, 0, 0])
    assert choose_threshold(conf, correct, 0.0) > 1.0


def test_temperature_recovers_overconfidence():
    rng = np.random.default_rng(0)
    logits = rng.normal(size=(4000, 5)) * 2
    true_p = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    y = np.array([rng.choice(5, p=p) for p in true_p])
    sharpened = apply_temperature(true_p, 0.5)  # an overconfident model
    assert fit_temperature(sharpened, y) == pytest.approx(2.0, rel=0.15)


def test_aggregate_sums_members():
    p = np.array([[0.1, 0.2, 0.7]])
    out = aggregate(p, [np.array([0, 1]), np.array([2])])
    assert out[0].tolist() == pytest.approx([0.3, 0.7])


def test_grouped_split_keeps_duplicates_together():
    texts = [f"text {i % 50}" for i in range(500)] + ["Text 1 "] * 5
    df = pd.DataFrame({"text": texts, "intent": [f"i{i % 5}" for i in range(505)]})
    split = grouped_split(df, (0.7, 0.1, 0.2), seed=1)
    by_text = pd.DataFrame({"n": df["text"].map(normalise), "s": split}).groupby("n")["s"].nunique()
    assert by_text.max() == 1
    assert set(split) == {"train", "val", "test"}


def test_keyword_rules():
    kw = {"A": ["card"], "B": ["refund"]}
    out = keyword_rule(["my card", "refund please", "card refund", "hello"], kw, fallback="A")
    assert out.tolist() == ["A", "B", "A", "A"]
    assert priority_rule(["card stolen", "what is the age limit", "hi"], ["stolen"], ["age"]).tolist() == [
        "urgent", "low", "normal"]
