"""Stage 5: write the README tables and the label guide tables from results/*.json and the guide module.

Replaces the text between marker comments. --check fails when a file is out of date instead of rewriting it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

from support_ticket_triage_model import guide
from support_ticket_triage_model.io import DATASETS, RESULTS, ROOT

NAMES = {"banking77": "Banking77", "bitext": "Bitext customer support"}
MODELS = [("tfidf", "TF-IDF + logistic regression"), ("embed", "MiniLM embeddings + logistic regression")]


def load(name: str) -> dict | None:
    path = RESULTS / name
    return json.loads(path.read_text()) if path.exists() else None


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}%"


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def score_row(label: str, s: dict) -> list[str]:
    t, p, u = s["team"], s["priority"], s["urgent"]
    lo, hi = t["accuracy_ci95"]
    return [label, f"**{pct(t['accuracy'])}** ({pct(lo)} to {pct(hi)})", f"{t['macro_f1']:.3f}",
            pct(p["accuracy"]), f"{pct(u['urgent_recall'])} ({u['urgent_marked_not_urgent']} missed)",
            pct(s["team_and_priority"]["accuracy"])]


def model_scores(res: dict) -> dict:
    lv = res["levels"]
    return {"team": lv["team"]["scores"], "priority": lv["priority"]["scores"], "urgent": lv["priority"]["urgent"],
            "team_and_priority": lv["team_and_priority"]["scores"]}


def main_tables() -> str:
    parts = []
    for ds in DATASETS:
        base, data = load(f"{ds}_baselines.json"), load(f"data_{ds}.json")
        if base is None or data is None:
            continue
        n_test = data["split_sizes"]["test"]
        n_urgent = base["keyword_rules"]["urgent"]["urgent_tickets"]
        rows = [score_row("Majority class", base["majority_class"]), score_row("Keyword rules", base["keyword_rules"])]
        for key, label in MODELS:
            res = load(f"{ds}_{key}.json")
            if res:
                rows.append(score_row(label, model_scores(res)))
        parts.append(f"**{NAMES[ds]}**, {n_test:,} test tickets ({n_urgent:,} of them urgent under the guide), "
                     f"{data['teams']} teams, 3 priority levels.\n\n" + table(
                         ["Method", "Team accuracy (95% interval)", "Team macro F1", "Priority accuracy",
                          "Urgent recall (urgent tickets marked not urgent)", "Team and priority both right"], rows))
    return "\n\n".join(parts)


def routing_table() -> str:
    rows = []
    for ds in DATASETS:
        for key, label in MODELS:
            res = load(f"{ds}_{key}.json")
            if not res:
                continue
            for r in res["routing"]:
                t, v = r["test"], r["val"]
                lo, hi = t["error_among_routed_ci95"]
                thr = "none meets it" if t["threshold"] > 1 else f"{t['threshold']:.3f}"
                rows.append([NAMES[ds], label, pct(r["target_error"], 0), thr, pct(v["share_routed"]),
                             f"**{pct(t['share_routed'])}** ({t['routed']:,} of {t['routed'] + t['to_person']:,})",
                             f"**{pct(t['error_among_routed'], 2)}** ({pct(lo, 2)} to {pct(hi, 2)})",
                             str(t["urgent_routed_as_not_urgent"])])
    return table(["Dataset", "Model", "Target error", "Threshold (chosen on validation)",
                  "Share routed, validation", "Share routed automatically, test",
                  "Error among routed, test (95% interval)", "Urgent tickets routed as not urgent, test"], rows)


def calibration_table() -> str:
    rows = []
    for ds in DATASETS:
        for key, label in MODELS:
            res = load(f"{ds}_{key}.json")
            if not res:
                continue
            for level, lname in (("team", "Team"), ("team_and_priority", "Team and priority")):
                lv = res["levels"][level]
                rows.append([NAMES[ds], label, lname, pct(lv["ece_test_raw"], 2),
                             pct(lv["ece_test_temperature"], 2), pct(lv["ece_test_isotonic"], 2),
                             f"{res['temperature']:.2f}"])
    return table(["Dataset", "Model", "Decision", "Calibration error, raw", "After temperature scaling",
                  "After isotonic regression", "Fitted temperature"], rows)


def data_table() -> str:
    rows = []
    for ds in DATASETS:
        d = load(f"data_{ds}.json")
        if d:
            s = d["split_sizes"]
            rows.append([NAMES[ds], f"{d['intents']}", f"{d['teams']}", f"{s['train']:,}", f"{s['val']:,}",
                         f"{s['test']:,}", str(d["texts_in_more_than_one_split"])])
    return table(["Dataset", "Intents", "Teams", "Train tickets", "Validation tickets", "Test tickets",
                  "Texts found in more than one split"], rows)


def timing_table() -> str:
    rows = []
    for ds in DATASETS:
        for key, label in MODELS:
            tr = load(f"{ds}_{key}_train.json")
            if not tr:
                continue
            t = tr["timings_s"]
            embed = f"{t['embed_all_splits_s']:.0f} s" if "embed_all_splits_s" in t else "not needed"
            n_pred = tr["sizes"]["val"] + tr["sizes"]["test"]
            per = 1000 * t["predict_val_and_test_s"] / n_pred
            if "embed_all_splits_s" in t:
                per += 1000 * t["embed_all_splits_s"] / sum(tr["sizes"].values())
            rows.append([NAMES[ds], label, f"C = {tr['c_chosen']:g}", embed, f"{t['fit_grid_s']:.0f} s",
                         f"{per:.2f} ms",
                         "yes" if tr["machine_shared"] else "no"])
    return table(["Dataset", "Model", "Chosen on validation", "Embedding all splits, CPU",
                  "Training 4 values of C, CPU",
                  "Prediction per ticket, including embedding and model load", "Machine shared during run"], rows)


def guide_tables() -> str:
    parts = []
    for ds, teams in (("banking77", guide.BANKING77_TEAMS), ("bitext", guide.BITEXT_TEAMS)):
        prios = guide.priority_map(ds, sorted(guide.team_map(ds)))
        rows = []
        for team, intents in teams.items():
            for level in ("urgent", "normal", "low"):
                names = [i for i in intents if prios[i] == level]
                if names:
                    rows.append([team, level, ", ".join(f"`{n}`" for n in names)])
        parts.append(f"### {NAMES[ds]}\n\n" + table(["Team", "Priority", "Intents"], rows))
        kw = guide.team_keywords(ds)
        kw_rows = [[t, ", ".join(f"`{w}`" for w in words)] for t, words in kw.items()]
        kw_rows.append(["Priority urgent", ", ".join(f"`{w}`" for w in guide.URGENT_KEYWORDS[ds])])
        kw_rows.append(["Priority low", ", ".join(f"`{w}`" for w in guide.LOW_KEYWORDS[ds])])
        parts.append(f"Keyword rules for the {NAMES[ds]} baseline:\n\n" + table(["Label", "Keywords"], kw_rows))
    return "\n\n".join(parts)


def replace(text: str, marker: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {marker}:start -->\n).*?(<!-- {marker}:end -->)", re.DOTALL)
    if not pattern.search(text):
        raise SystemExit(f"marker {marker} missing")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    targets = {
        ROOT / "README.md": {"results": main_tables(), "routing": routing_table(), "calibration": calibration_table(),
                             "data": data_table(), "timing": timing_table()},
        ROOT / "docs" / "LABEL_GUIDE.md": {"guide": guide_tables()},
    }
    stale = []
    for path, blocks in targets.items():
        old = path.read_text()
        new = old
        for marker, body in blocks.items():
            new = replace(new, marker, body)
        if new != old:
            stale.append(path.name)
            if not args.check:
                path.write_text(new)
    if args.check and stale:
        sys.exit(f"out of date: {stale}")
    print("updated" if stale else "up to date", stale)


if __name__ == "__main__":
    main()
