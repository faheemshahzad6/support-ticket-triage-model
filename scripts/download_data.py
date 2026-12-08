"""Stage 0: download both datasets from Hugging Face at pinned revisions into data/raw/ (no token needed)."""

from __future__ import annotations

import urllib.request

from support_ticket_triage_model.io import RAW

BANKING77 = ("PolyAI/banking77", "1846984189f2bc0ac51c6fc3a600fa9e1714e0c6")
BITEXT = ("bitext/Bitext-customer-support-llm-chatbot-training-dataset", "430d1a89bd93bd1fa23c16f29dd53e73f0087443")
FILES = {
    "banking77_train.parquet": (BANKING77, "data/train-00000-of-00001.parquet"),
    "banking77_test.parquet": (BANKING77, "data/test-00000-of-00001.parquet"),
    "bitext.csv": (BITEXT, "Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv"),
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for local, ((repo, rev), remote) in FILES.items():
        target = RAW / local
        if target.exists():
            print("have", local)
            continue
        url = f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{remote}"
        urllib.request.urlretrieve(url, target)
        print("downloaded", local, target.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
