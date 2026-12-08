"""Load the two public datasets, attach team and priority from the guide, and split them."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, train_test_split

from .guide import priority_map, team_map

SEED = 20261209


def normalise(text: str) -> str:
    return " ".join(str(text).lower().split())


def attach_labels(df: pd.DataFrame, dataset: str) -> pd.DataFrame:
    teams = team_map(dataset)
    missing = sorted(set(df["intent"]) - set(teams))
    if missing:
        raise ValueError(f"intents missing from the guide: {missing}")
    prios = priority_map(dataset, sorted(teams))
    return df.assign(team=df["intent"].map(teams), priority=df["intent"].map(prios))


def grouped_split(df: pd.DataFrame, fractions: tuple[float, float, float], seed: int = SEED) -> pd.Series:
    """Stratified by intent; identical texts (after lower-casing) always land in the same split."""
    groups = df["text"].map(normalise).factorize()[0]
    n_folds = round(1 / min(fractions))
    folds = np.empty(len(df), dtype=int)
    cv = StratifiedGroupKFold(n_splits=n_folds, shuffle=True, random_state=seed)
    for k, (_, idx) in enumerate(cv.split(df, df["intent"], groups)):
        folds[idx] = k
    n_test = round(fractions[2] * n_folds)
    n_val = round(fractions[1] * n_folds)
    split = np.where(folds < n_test, "test", np.where(folds < n_test + n_val, "val", "train"))
    return pd.Series(split, index=df.index, name="split")


def load_bitext(raw: Path) -> pd.DataFrame:
    df = pd.read_csv(raw / "bitext.csv")[["instruction", "intent"]].rename(columns={"instruction": "text"})
    df = attach_labels(df, "bitext")
    return df.assign(split=grouped_split(df, (0.7, 0.1, 0.2)))


def banking77_label_names(path: Path) -> list[str]:
    """Class names are stored in the parquet file's Hugging Face metadata."""
    import pyarrow.parquet as pq

    meta = json.loads(pq.read_schema(path).metadata[b"huggingface"])
    return meta["info"]["features"]["label"]["names"]


def load_banking77(raw: Path) -> pd.DataFrame:
    """The official test split is kept as it is; 15% of the official train split becomes validation."""
    train = pd.read_parquet(raw / "banking77_train.parquet")
    test = pd.read_parquet(raw / "banking77_test.parquet")
    names = dict(enumerate(banking77_label_names(raw / "banking77_train.parquet")))
    train = train.assign(intent=train["label"].map(names))
    test = test.assign(intent=test["label"].map(names), split="test")
    _, val_idx = train_test_split(
        np.arange(len(train)), test_size=0.15, stratify=train["intent"], random_state=SEED
    )
    split = np.full(len(train), "train", dtype=object)
    split[val_idx] = "val"
    train = train.assign(split=split)
    df = pd.concat([train, test], ignore_index=True)[["text", "intent", "split"]]
    return attach_labels(df, "banking77")


LOADERS = {"bitext": load_bitext, "banking77": load_banking77}
