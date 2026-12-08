"""Stage 3: train an intent classifier on the train split, pick C on validation, save val and test scores.

The models predict the dataset's intent; team and priority come from summing intent probabilities
through the label guide, so one model serves both decisions.
"""

from __future__ import annotations

import argparse
import os
import resource
import sys
import time

import numpy as np
import pandas as pd

from support_ticket_triage_model.data import SEED
from support_ticket_triage_model.io import DATASETS, PREDS, PROCESSED, environment, threads, write_json
from support_ticket_triage_model.models import embedding_lr, tfidf_lr

C_GRID = (1.0, 10.0, 30.0, 100.0)
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def embed(texts: list[str]) -> np.ndarray:
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(threads())
    model = SentenceTransformer(EMBED_MODEL, device="cpu")
    return model.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)


def peak_memory_gb() -> float:
    """Peak resident memory of this process so far (macOS reports bytes, Linux kilobytes)."""
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / 1e9 if sys.platform == "darwin" else rss / 1e6


def run(name: str, kind: str, limit: int | None) -> None:
    df = pd.read_parquet(PROCESSED / f"{name}.parquet")
    if limit:
        df = df.groupby("split", group_keys=False).sample(n=limit, random_state=SEED)
    parts = {s: df[df.split == s] for s in ("train", "val", "test")}
    timings: dict[str, float] = {}

    if kind == "embed":
        t0 = time.perf_counter()
        feats = {s: embed(p["text"].tolist()) for s, p in parts.items()}
        timings["embed_all_splits_s"] = time.perf_counter() - t0
        make = embedding_lr
    else:
        feats = {s: p["text"].to_numpy() for s, p in parts.items()}
        make = tfidf_lr

    y = {s: p["intent"].to_numpy() for s, p in parts.items()}
    grid = {}
    best = None
    t0 = time.perf_counter()
    for c in C_GRID:
        model = make(c, SEED).fit(feats["train"], y["train"])
        acc = float((model.predict(feats["val"]) == y["val"]).mean())
        grid[str(c)] = acc
        if best is None or acc > best[0]:
            best = (acc, c, model)
    timings["fit_grid_s"] = time.perf_counter() - t0
    _, c_best, model = best

    t0 = time.perf_counter()
    proba = {s: model.predict_proba(feats[s]) for s in ("val", "test")}
    timings["predict_val_and_test_s"] = time.perf_counter() - t0

    PREDS.mkdir(parents=True, exist_ok=True)
    tag = f"{name}_{kind}" + ("_smoke" if limit else "")
    np.savez_compressed(
        PREDS / f"{tag}.npz", classes=np.asarray(model.classes_, dtype=object),
        val_proba=proba["val"], test_proba=proba["test"],
        val_index=parts["val"].index.to_numpy(), test_index=parts["test"].index.to_numpy(),
    )
    write_json(f"{tag}_train.json", {
        "dataset": name, "model": kind, "embedding_model": EMBED_MODEL if kind == "embed" else None,
        "seed": SEED, "c_grid_val_intent_accuracy": grid, "c_chosen": c_best,
        "sizes": {s: len(p) for s, p in parts.items()}, "timings_s": timings,
        "peak_memory_gb_process": peak_memory_gb(),
        "machine_shared": os.environ.get("TRIAGE_MACHINE_SHARED", "0") == "1",
        "environment": environment(),
    })
    print(tag, "C", c_best, "val intent acc", round(best[0], 4), timings)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=("tfidf", "embed"), required=True)
    ap.add_argument("--dataset", choices=DATASETS, nargs="*", default=list(DATASETS))
    ap.add_argument("--limit", type=int, default=None, help="rows per split, for a smoke run")
    args = ap.parse_args()
    for name in args.dataset:
        run(name, args.model, args.limit)


if __name__ == "__main__":
    main()
