"""Stage 4: calibrate on validation, choose routing thresholds on validation, score everything on test."""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from support_ticket_triage_model.calibrate import aggregate, apply_temperature, fit_isotonic, fit_temperature
from support_ticket_triage_model.io import DATASETS, PREDS, PROCESSED, write_json
from support_ticket_triage_model.metrics import (
    choose_threshold,
    classification_scores,
    ece,
    routing_stats,
    urgent_scores,
)

TARGETS = (0.01, 0.02, 0.05)


def level_members(classes: np.ndarray, mapping: dict[str, str]) -> tuple[list[str], list[np.ndarray]]:
    labels = sorted({mapping[c] for c in classes})
    return labels, [np.flatnonzero([mapping[c] == lab for c in classes]) for lab in labels]


def run(name: str, kind: str, smoke: bool) -> None:
    tag = f"{name}_{kind}" + ("_smoke" if smoke else "")
    df = pd.read_parquet(PROCESSED / f"{name}.parquet")
    z = np.load(PREDS / f"{tag}.npz", allow_pickle=True)
    classes = z["classes"]
    rows = {"val": df.loc[z["val_index"]], "test": df.loc[z["test_index"]]}
    intent_of = dict(zip(df["intent"], df["team"] + "|" + df["priority"]))
    maps = {
        "team": dict(zip(df["intent"], df["team"])),
        "priority": dict(zip(df["intent"], df["priority"])),
        "team_and_priority": intent_of,
    }
    truth = {s: {"team": r["team"].to_numpy(), "priority": r["priority"].to_numpy(),
                 "team_and_priority": (r["team"] + "|" + r["priority"]).to_numpy()} for s, r in rows.items()}

    class_index = {c: i for i, c in enumerate(classes)}
    seen = rows["val"]["intent"].isin(class_index).to_numpy()  # always all rows, except in smoke runs
    y_val = np.array([class_index[i] for i in rows["val"]["intent"][seen]])
    temperature = fit_temperature(z["val_proba"][seen], y_val)
    proba = {
        "raw": {"val": z["val_proba"], "test": z["test_proba"]},
        "temperature": {s: apply_temperature(z[f"{s}_proba"], temperature) for s in ("val", "test")},
    }

    out: dict = {"dataset": name, "model": kind, "temperature": temperature,
                 "intent_test_accuracy": float((classes[z["test_proba"].argmax(1)] == rows["test"]["intent"]).mean()),
                 "levels": {}}
    for level, mapping in maps.items():
        labels, members = level_members(classes, mapping)
        labels = np.array(labels, dtype=object)
        res: dict = {}
        conf: dict = {}
        for method, p in proba.items():
            agg = {s: aggregate(p[s], members) for s in ("val", "test")}
            pred = {s: labels[agg[s].argmax(1)] for s in agg}
            conf[method] = {s: agg[s].max(1) for s in agg}
            correct = {s: pred[s] == truth[s][level] for s in agg}
            if method == "raw":
                res["scores"] = classification_scores(truth["test"][level], pred["test"])
                if level == "priority":
                    res["urgent"] = urgent_scores(truth["test"]["priority"], pred["test"])
                res["predictions"] = pred
                res["correct"] = correct
            res[f"ece_test_{method}"] = ece(conf[method]["test"], correct["test"])
            res[f"ece_val_{method}"] = ece(conf[method]["val"], correct["val"])
        iso = fit_isotonic(conf["raw"]["val"], res["correct"]["val"])
        res["ece_test_isotonic"] = ece(iso.predict(conf["raw"]["test"]), res["correct"]["test"])

        if level == "team_and_priority":
            # Route on the temperature-scaled confidence of the whole decision (team and priority together).
            routing = []
            urgent_true = truth["test"]["priority"] == "urgent"
            pred_prio = np.array([p.split("|")[1] for p in res["predictions"]["test"]])
            for target in TARGETS:
                t = choose_threshold(conf["temperature"]["val"], res["correct"]["val"], target)
                row = {"target_error": target,
                       "val": routing_stats(conf["temperature"]["val"], res["correct"]["val"], t),
                       "test": routing_stats(conf["temperature"]["test"], res["correct"]["test"], t)}
                routed = conf["temperature"]["test"] >= t
                row["test"]["urgent_routed_as_not_urgent"] = int((routed & urgent_true & (pred_prio != "urgent")).sum())
                routing.append(row)
            out["routing"] = routing
        res.pop("predictions")
        res.pop("correct")
        out["levels"][level] = res
    pred_intent = classes[z["test_proba"].argmax(1)]
    test = rows["test"]
    missed = (test["priority"] == "urgent").to_numpy() & (pd.Series(pred_intent).map(maps["priority"]) != "urgent").to_numpy()
    pairs = pd.Series(list(zip(test["intent"].to_numpy()[missed], pred_intent[missed]))).value_counts().head(5)
    out["urgent_missed_top_confusions"] = [{"true_intent": a, "predicted_intent": b, "count": int(n)}
                                           for (a, b), n in pairs.items()]
    write_json(f"{tag}.json", out)
    r2 = next(r for r in out["routing"] if r["target_error"] == 0.02)["test"]
    print(tag, "team acc", round(out["levels"]["team"]["scores"]["accuracy"], 4),
          "routed at 2%", round(r2["share_routed"], 3), "err", round(r2["error_among_routed"], 4))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("tfidf", "embed"), required=True)
    ap.add_argument("--dataset", choices=DATASETS, nargs="*", default=list(DATASETS))
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    for name in args.dataset:
        run(name, args.model, args.smoke)


if __name__ == "__main__":
    main()
