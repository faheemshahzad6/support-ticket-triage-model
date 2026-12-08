"""Stage 2: majority-class and keyword-rule baselines on the test split, scored like the models."""

from __future__ import annotations

import numpy as np
import pandas as pd

from support_ticket_triage_model import guide
from support_ticket_triage_model.io import DATASETS, PROCESSED, write_json
from support_ticket_triage_model.metrics import classification_scores, urgent_scores
from support_ticket_triage_model.models import keyword_rule, majority, priority_rule


def score(test: pd.DataFrame, team: np.ndarray, prio: np.ndarray) -> dict:
    pair_true = (test["team"] + "|" + test["priority"]).to_numpy()
    pair_pred = np.char.add(np.char.add(team.astype(str), "|"), prio.astype(str))
    return {
        "team": classification_scores(test["team"], team),
        "priority": classification_scores(test["priority"], prio),
        "team_and_priority": classification_scores(pair_true, pair_pred),
        "urgent": urgent_scores(test["priority"], prio),
    }


def main() -> None:
    for name in DATASETS:
        df = pd.read_parquet(PROCESSED / f"{name}.parquet")
        train, test = df[df.split == "train"], df[df.split == "test"]
        maj_team, maj_prio = majority(train["team"], len(test)), majority(train["priority"], len(test))
        kw_team = keyword_rule(test["text"], guide.team_keywords(name), fallback=maj_team[0])
        kw_prio = priority_rule(test["text"], guide.URGENT_KEYWORDS[name], guide.LOW_KEYWORDS[name])
        out = {
            "dataset": name,
            "split": "test",
            "majority_class": {"team_label": str(maj_team[0]), "priority_label": str(maj_prio[0]),
                               **score(test, maj_team, maj_prio)},
            "keyword_rules": score(test, kw_team, kw_prio),
        }
        write_json(f"{name}_baselines.json", out)
        print(name, {k: round(v["team"]["accuracy"], 3) for k, v in out.items() if isinstance(v, dict)})


if __name__ == "__main__":
    main()
