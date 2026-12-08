# Support ticket triage model

<!-- results:start -->
**Banking77**, 3,080 test tickets (400 of them urgent under the guide), 6 teams, 3 priority levels.

| Method | Team accuracy (95% interval) | Team macro F1 | Priority accuracy | Urgent recall (urgent tickets marked not urgent) | Team and priority both right |
|---|---|---|---|---|---|
| Majority class | **20.8%** (19.4% to 22.2%) | 0.057 | 64.9% | 0.0% (400 missed) | 16.9% |
| Keyword rules | **67.0%** (65.3% to 68.6%) | 0.621 | 69.5% | 32.5% (270 missed) | 48.8% |
| TF-IDF + logistic regression | **97.3%** (96.7% to 97.8%) | 0.972 | 96.6% | 93.0% (28 missed) | 95.0% |
| MiniLM embeddings + logistic regression | **97.9%** (97.3% to 98.3%) | 0.975 | 97.2% | 94.5% (22 missed) | 96.1% |

**Bitext customer support**, 5,374 test tickets (999 of them urgent under the guide), 5 teams, 3 priority levels.

| Method | Team accuracy (95% interval) | Team macro F1 | Priority accuracy | Urgent recall (urgent tickets marked not urgent) | Team and priority both right |
|---|---|---|---|---|---|
| Majority class | **29.6%** (28.4% to 30.9%) | 0.091 | 55.7% | 0.0% (999 missed) | 22.2% |
| Keyword rules | **84.3%** (83.3% to 85.3%) | 0.849 | 69.0% | 31.8% (681 missed) | 62.8% |
| TF-IDF + logistic regression | **100.0%** (99.9% to 100.0%) | 1.000 | 99.9% | 99.8% (2 missed) | 99.9% |
| MiniLM embeddings + logistic regression | **99.9%** (99.8% to 100.0%) | 0.999 | 99.8% | 99.6% (4 missed) | 99.8% |
<!-- results:end -->

<!-- routing:start -->
| Dataset | Model | Target error | Threshold (chosen on validation) | Share routed, validation | Share routed automatically, test | Error among routed, test (95% interval) | Urgent tickets routed as not urgent, test |
|---|---|---|---|---|---|---|---|
| Banking77 | TF-IDF + logistic regression | 1% | 0.956 | 73.5% | **73.9%** (2,275 of 3,080) | **0.88%** (0.57% to 1.35%) | 5 |
| Banking77 | TF-IDF + logistic regression | 2% | 0.841 | 85.6% | **86.6%** (2,666 of 3,080) | **1.46%** (1.07% to 1.99%) | 6 |
| Banking77 | TF-IDF + logistic regression | 5% | 0.380 | 98.5% | **99.2%** (3,054 of 3,080) | **4.45%** (3.78% to 5.24%) | 14 |
| Banking77 | MiniLM embeddings + logistic regression | 1% | 0.847 | 88.8% | **89.1%** (2,743 of 3,080) | **1.02%** (0.71% to 1.47%) | 7 |
| Banking77 | MiniLM embeddings + logistic regression | 2% | 0.715 | 93.7% | **93.6%** (2,884 of 3,080) | **1.73%** (1.32% to 2.28%) | 10 |
| Banking77 | MiniLM embeddings + logistic regression | 5% | 0.265 | 100.0% | **100.0%** (3,079 of 3,080) | **3.86%** (3.24% to 4.61%) | 20 |
| Bitext customer support | TF-IDF + logistic regression | 1% | 0.563 | 100.0% | **100.0%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | TF-IDF + logistic regression | 2% | 0.563 | 100.0% | **100.0%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | TF-IDF + logistic regression | 5% | 0.563 | 100.0% | **100.0%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | MiniLM embeddings + logistic regression | 1% | 0.561 | 100.0% | **100.0%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
| Bitext customer support | MiniLM embeddings + logistic regression | 2% | 0.561 | 100.0% | **100.0%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
| Bitext customer support | MiniLM embeddings + logistic regression | 5% | 0.561 | 100.0% | **100.0%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
<!-- routing:end -->

<!-- calibration:start -->
| Dataset | Model | Decision | Calibration error, raw | After temperature scaling | After isotonic regression | Fitted temperature |
|---|---|---|---|---|---|---|
| Banking77 | TF-IDF + logistic regression | Team | 4.56% | 1.85% | 0.73% | 0.82 |
| Banking77 | TF-IDF + logistic regression | Team and priority | 4.86% | 1.51% | 1.30% | 0.82 |
| Banking77 | MiniLM embeddings + logistic regression | Team | 2.32% | 1.40% | 0.48% | 0.89 |
| Banking77 | MiniLM embeddings + logistic regression | Team and priority | 2.63% | 1.32% | 0.88% | 0.89 |
| Bitext customer support | TF-IDF + logistic regression | Team | 0.48% | 0.03% | 0.02% | 0.54 |
| Bitext customer support | TF-IDF + logistic regression | Team and priority | 0.64% | 0.07% | 0.08% | 0.54 |
| Bitext customer support | MiniLM embeddings + logistic regression | Team | 0.21% | 0.03% | 0.06% | 0.70 |
| Bitext customer support | MiniLM embeddings + logistic regression | Team and priority | 0.34% | 0.10% | 0.17% | 0.70 |
<!-- calibration:end -->

<!-- data:start -->
| Dataset | Intents | Teams | Train tickets | Validation tickets | Test tickets | Texts found in more than one split |
|---|---|---|---|---|---|---|
| Banking77 | 77 | 6 | 8,502 | 1,501 | 3,080 | 9 |
| Bitext customer support | 27 | 5 | 18,810 | 2,688 | 5,374 | 0 |
<!-- data:end -->

<!-- timing:start -->
| Dataset | Model | Chosen on validation | Embedding all splits, CPU | Training 4 values of C, CPU | Prediction per ticket, including embedding and model load | Machine shared during run |
|---|---|---|---|---|---|---|
| Banking77 | TF-IDF + logistic regression | C = 30 | not needed | 26 s | 0.04 ms | yes |
| Banking77 | MiniLM embeddings + logistic regression | C = 30 | 15 s | 1 s | 1.13 ms | yes |
| Bitext customer support | TF-IDF + logistic regression | C = 10 | not needed | 9 s | 0.03 ms | yes |
| Bitext customer support | MiniLM embeddings + logistic regression | C = 30 | 14 s | 1 s | 0.51 ms | yes |
<!-- timing:end -->
