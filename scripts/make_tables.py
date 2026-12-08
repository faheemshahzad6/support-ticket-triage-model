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
    if d == 1 and 0.999 < x < 1:  # keep 99.98% from printing as 100.0%
        d = 2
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


def confusion_table() -> str:
    rows = []
    for key, label in MODELS:
        res = load(f"banking77_{key}.json")
        for c in (res or {}).get("urgent_missed_top_confusions", []):
            rows.append([label, f"`{c['true_intent']}`", f"`{c['predicted_intent']}`", str(c["count"])])
    return table(["Model", "True intent (urgent)", "Predicted intent (not urgent)", "Test tickets"], rows)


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
                         f"{s['test']:,}", f"{d['duplicate_rows']:,}", str(d["texts_in_more_than_one_split"])])
    return table(["Dataset", "Intents", "Teams", "Train tickets", "Validation tickets", "Test tickets",
                  "Exact duplicate rows", "Texts found in more than one split"], rows)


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
                         f"{tr['peak_memory_gb_process']:.1f} GB", "yes" if tr["machine_shared"] else "no"])
    return table(["Dataset", "Model", "Chosen on validation", "Embedding all splits, CPU",
                  "Training 4 values of C, CPU",
                  "Prediction per ticket, including embedding and model load",
                  "Peak memory, training process", "Machine shared during run"], rows)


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


def routing_at(ds: str, key: str, target: float) -> dict:
    return next(r for r in load(f"{ds}_{key}.json")["routing"] if r["target_error"] == target)["test"]


def headline() -> str:
    base, tf = load("banking77_baselines.json"), load("banking77_tfidf.json")
    if not (base and tf):
        return "Results pending."
    r = routing_at("banking77", "tfidf", 0.02)
    n = r["routed"] + r["to_person"]
    return (f"On the Banking77 test set of {n:,} customer messages, hand-written keyword rules put "
            f"{pct(base['keyword_rules']['team']['accuracy'])} of tickets in the right team and TF-IDF with logistic "
            f"regression put {pct(tf['levels']['team']['scores']['accuracy'])} there. With the threshold chosen on "
            f"validation for at most 2% wrong decisions (team or priority), the model routed "
            f"{pct(r['share_routed'])} of the test tickets automatically, made a wrong decision on "
            f"{pct(r['error_among_routed'], 2)} of those, and passed the other {pct(1 - r['share_routed'])} to a person.")


def findings() -> str:
    base, tf, em = (load(f"banking77_{k}.json") for k in ("baselines", "tfidf", "embed"))
    bx_tf, bx_em = load("bitext_tfidf.json"), load("bitext_embed.json")
    if not all((base, tf, em, bx_tf, bx_em)):
        return "Findings pending."
    def acc(r: dict) -> float:
        return r["levels"]["team"]["scores"]["accuracy"]

    def urg(r: dict) -> dict:
        return r["levels"]["priority"]["urgent"]

    kw = base["keyword_rules"]
    gap = 100 * (min(acc(tf), acc(em)) - kw["team"]["accuracy"])
    r2t, r2e, r1e = routing_at("banking77", "tfidf", 0.02), routing_at("banking77", "embed", 0.02), routing_at(
        "banking77", "embed", 0.01)
    n_urg = kw["urgent"]["urgent_tickets"]
    lines = [
        (f"- On Banking77, a learned model beats the keyword rules by at least {gap:.0f} percentage points of team "
         f"accuracy, and the learned models mark far fewer urgent tickets as not urgent "
         f"({urg(tf)['urgent_marked_not_urgent']} and {urg(em)['urgent_marked_not_urgent']} of {n_urg}, against "
         f"{kw['urgent']['urgent_marked_not_urgent']} of {n_urg} for the keywords)."),
        (f"- The sentence-embedding model is slightly more accurate than TF-IDF and, more usefully, routes more tickets "
         f"at the same target: {pct(r2e['share_routed'])} against {pct(r2t['share_routed'])} at a 2% target. At the 1% "
         f"target its test error was {pct(r1e['error_among_routed'], 2)}; the 95% interval "
         f"({pct(r1e['error_among_routed_ci95'][0], 2)} to {pct(r1e['error_among_routed_ci95'][1], 2)}) shows how much "
         f"such a number moves on {r1e['routed'] + r1e['to_person']:,} tickets."),
        (f"- Calibration changes how readable the confidence is, much more than which tickets get routed. The raw "
         f"logistic regression was underconfident (fitted temperatures {tf['temperature']:.2f} and "
         f"{em['temperature']:.2f}, below 1), so a raw score of 0.8 meant right more often than eight times in ten. "
         f"Temperature scaling cut the calibration error of the routing decision from "
         f"{pct(tf['levels']['team_and_priority']['ece_test_raw'], 2)} to "
         f"{pct(tf['levels']['team_and_priority']['ece_test_temperature'], 2)} for TF-IDF. The threshold is chosen "
         f"directly from the validation error rate, so it would pick a similar set of tickets without calibration; what "
         f"calibration adds is that the number shown to an agent means what it says."),
        (f"- Bitext is too easy to test routing. It is a synthetic, template-generated set, and the models put "
         f"{pct(acc(bx_tf))} and {pct(acc(bx_em))} of its test tickets in the right team, so every target is met while "
         f"routing almost everything. It is kept as a second check that the pipeline is not tuned to one dataset, not as "
         f"evidence of how the model does on real tickets."),
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    targets = {
        ROOT / "README.md": {"headline": headline(), "findings": findings(), "results": main_tables(), "routing": routing_table(), "calibration": calibration_table(),
                             "confusions": confusion_table(),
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
