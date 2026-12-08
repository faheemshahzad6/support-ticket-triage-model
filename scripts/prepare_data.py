"""Stage 1: load both datasets, attach team and priority from the guide, split, and record the sizes."""

from __future__ import annotations

from support_ticket_triage_model.data import LOADERS, SEED, normalise
from support_ticket_triage_model.io import DATASETS, PROCESSED, RAW, write_json


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name in DATASETS:
        df = LOADERS[name](RAW)
        df.to_parquet(PROCESSED / f"{name}.parquet")
        norm = df["text"].map(normalise)
        crossing = int(df.assign(n=norm).groupby("n")["split"].nunique().gt(1).sum())
        write_json(f"data_{name}.json", {
            "dataset": name,
            "seed": SEED,
            "rows": len(df),
            "split_sizes": df["split"].value_counts().to_dict(),
            "intents": int(df["intent"].nunique()),
            "teams": int(df["team"].nunique()),
            "test_team_counts": df[df.split == "test"]["team"].value_counts().to_dict(),
            "test_priority_counts": df[df.split == "test"]["priority"].value_counts().to_dict(),
            "texts_in_more_than_one_split": crossing,
            "duplicate_rows": int(norm.duplicated().sum()),
        })
        print(name, df["split"].value_counts().to_dict(), "crossing texts:", crossing)


if __name__ == "__main__":
    main()
