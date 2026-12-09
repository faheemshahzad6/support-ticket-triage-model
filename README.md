# Support ticket triage model

Built and measured by [Coreferent](https://www.coreferent.com): how many support messages a small classifier routes to the right team, and how many it can route automatically. Write-up: [coreferent.com/work/support-ticket-triage-model](https://www.coreferent.com/work/support-ticket-triage-model). Every result we have measured: [coreferent.com/results](https://www.coreferent.com/results).

A small text classifier that reads a support ticket, decides which team should handle it and how urgent it is, and sends the tickets it is unsure of to a person instead of routing them. It runs on a laptop CPU with scikit-learn, and its confidence is calibrated so that a threshold can be set from the error rate a support team accepts.

<!-- headline:start -->
On the Banking77 test set of 3,080 customer messages, hand-written keyword rules put 67.0% of tickets in the right team and TF-IDF with logistic regression put 97.3% there. With the threshold chosen on validation for at most 2% wrong decisions (team or priority), the model routed 86.6% of the test tickets automatically, made a wrong decision on 1.46% of those, and passed the other 13.4% to a person.
<!-- headline:end -->

The dataset's own human labels replace the large-model teacher of the full design; see "How it works".

## Results

Team accuracy, priority accuracy and urgent recall on each test set. Teams and priorities come from the dataset's intent labels through the written [label guide](docs/LABEL_GUIDE.md). "Urgent recall" is the share of tickets that the guide calls urgent which the method also marks urgent; the count in brackets is the costliest mistake, an urgent ticket marked as normal or low.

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
| TF-IDF + logistic regression | **99.98%** (99.9% to 100.00%) | 1.000 | 99.94% | 99.8% (2 missed) | 99.93% |
| MiniLM embeddings + logistic regression | **99.94%** (99.8% to 99.98%) | 0.999 | 99.8% | 99.6% (4 missed) | 99.8% |
<!-- results:end -->

Routing: a ticket is routed automatically when the calibrated confidence of the whole decision (team and priority together) is at or above the threshold; otherwise it goes to a person. The threshold is the lowest value that keeps the error among routed tickets at or below the target on the validation split; the test split is used once, to measure what that threshold does.

<!-- routing:start -->
| Dataset | Model | Target error | Threshold (chosen on validation) | Share routed, validation | Share routed automatically, test | Error among routed, test (95% interval) | Urgent tickets routed as not urgent, test |
|---|---|---|---|---|---|---|---|
| Banking77 | TF-IDF + logistic regression | 1% | 0.956 | 73.5% | **73.9%** (2,275 of 3,080) | **0.88%** (0.57% to 1.35%) | 5 |
| Banking77 | TF-IDF + logistic regression | 2% | 0.841 | 85.6% | **86.6%** (2,666 of 3,080) | **1.46%** (1.07% to 1.99%) | 6 |
| Banking77 | TF-IDF + logistic regression | 5% | 0.380 | 98.5% | **99.2%** (3,054 of 3,080) | **4.45%** (3.78% to 5.24%) | 14 |
| Banking77 | MiniLM embeddings + logistic regression | 1% | 0.847 | 88.8% | **89.1%** (2,743 of 3,080) | **1.02%** (0.71% to 1.47%) | 7 |
| Banking77 | MiniLM embeddings + logistic regression | 2% | 0.715 | 93.7% | **93.6%** (2,884 of 3,080) | **1.73%** (1.32% to 2.28%) | 10 |
| Banking77 | MiniLM embeddings + logistic regression | 5% | 0.265 | 100.0% | **99.97%** (3,079 of 3,080) | **3.86%** (3.24% to 4.61%) | 20 |
| Bitext customer support | TF-IDF + logistic regression | 1% | 0.563 | 100.0% | **99.98%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | TF-IDF + logistic regression | 2% | 0.563 | 100.0% | **99.98%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | TF-IDF + logistic regression | 5% | 0.563 | 100.0% | **99.98%** (5,373 of 5,374) | **0.07%** (0.03% to 0.19%) | 2 |
| Bitext customer support | MiniLM embeddings + logistic regression | 1% | 0.561 | 100.0% | **99.96%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
| Bitext customer support | MiniLM embeddings + logistic regression | 2% | 0.561 | 100.0% | **99.96%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
| Bitext customer support | MiniLM embeddings + logistic regression | 5% | 0.561 | 100.0% | **99.96%** (5,372 of 5,374) | **0.19%** (0.10% to 0.34%) | 4 |
<!-- routing:end -->

Calibration: expected calibration error on the test split (the average gap between the model's confidence and how often it was right, over 15 confidence bins; lower is better). Temperature scaling and isotonic regression are both fitted on the validation split only.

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

The urgent Banking77 tickets the models marked as not urgent were spread thinly over many intent pairs. The five most frequent pairs per model:

<!-- confusions:start -->
| Model | True intent (urgent) | Predicted intent (not urgent) | Test tickets |
|---|---|---|---|
| TF-IDF + logistic regression | `lost_or_stolen_card` | `topping_up_by_card` | 2 |
| TF-IDF + logistic regression | `wrong_amount_of_cash_received` | `declined_cash_withdrawal` | 2 |
| TF-IDF + logistic regression | `transfer_not_received_by_recipient` | `transfer_timing` | 2 |
| TF-IDF + logistic regression | `transfer_not_received_by_recipient` | `failed_transfer` | 2 |
| TF-IDF + logistic regression | `direct_debit_payment_not_recognised` | `extra_charge_on_statement` | 2 |
| MiniLM embeddings + logistic regression | `transfer_not_received_by_recipient` | `balance_not_updated_after_bank_transfer` | 3 |
| MiniLM embeddings + logistic regression | `wrong_amount_of_cash_received` | `declined_cash_withdrawal` | 2 |
| MiniLM embeddings + logistic regression | `transfer_not_received_by_recipient` | `failed_transfer` | 2 |
| MiniLM embeddings + logistic regression | `direct_debit_payment_not_recognised` | `extra_charge_on_statement` | 2 |
| MiniLM embeddings + logistic regression | `lost_or_stolen_card` | `verify_my_identity` | 1 |
<!-- confusions:end -->

What the numbers say, in plain words:

<!-- findings:start -->
- On Banking77, a learned model beats the keyword rules by at least 30 percentage points of team accuracy, and the learned models mark far fewer urgent tickets as not urgent (28 and 22 of 400, against 270 of 400 for the keywords).
- The sentence-embedding model is slightly more accurate than TF-IDF and, more usefully, routes more tickets at the same target: 93.6% against 86.6% at a 2% target. At the 1% target its test error was 1.02%; the 95% interval (0.71% to 1.47%) shows how much such a number moves on 3,080 tickets.
- Calibration changes how readable the confidence is, much more than which tickets get routed. The raw logistic regression was underconfident (fitted temperatures 0.82 and 0.89, below 1), so a raw score of 0.8 meant right more often than eight times in ten. Temperature scaling cut the calibration error of the routing decision from 4.86% to 1.51% for TF-IDF. The threshold is chosen directly from the validation error rate, so it would pick a similar set of tickets without calibration; what calibration adds is that the number shown to an agent means what it says.
- Bitext is too easy to test routing. It is a synthetic, template-generated set, and the models put 99.98% and 99.94% of its test tickets in the right team, so every target is met while routing almost everything. It is kept as a second check that the pipeline is not tuned to one dataset, not as evidence of how the model does on real tickets.
<!-- findings:end -->

### Data and splits

<!-- data:start -->
| Dataset | Intents | Teams | Train tickets | Validation tickets | Test tickets | Exact duplicate rows | Texts found in more than one split |
|---|---|---|---|---|---|---|---|
| Banking77 | 77 | 6 | 8,502 | 1,501 | 3,080 | 12 | 9 |
| Bitext customer support | 27 | 5 | 18,810 | 2,688 | 5,374 | 2,598 | 0 |
<!-- data:end -->

Banking77 keeps its official test split; 15% of its official train split, stratified by intent with a fixed seed, is the validation split. A few Banking77 texts appear in more than one split as exact duplicates after lower-casing (counted in the table); they are kept, to leave the official test set as published. Bitext has no official split and many exact duplicate requests, so it is split 70/10/20 by intent with every copy of the same text kept in the same split. Neither dataset carries dates, so the splits are random, not by time.

### Time and machine

<!-- timing:start -->
| Dataset | Model | Chosen on validation | Embedding all splits, CPU | Training 4 values of C, CPU | Prediction per ticket, including embedding and model load | Peak memory, training process | Machine shared during run |
|---|---|---|---|---|---|---|---|
| Banking77 | TF-IDF + logistic regression | C = 30 | not needed | 30 s | 0.05 ms | 1.3 GB | yes |
| Banking77 | MiniLM embeddings + logistic regression | C = 30 | 14 s | 1 s | 1.03 ms | 1.1 GB | yes |
| Bitext customer support | TF-IDF + logistic regression | C = 10 | not needed | 10 s | 0.03 ms | 1.6 GB | yes |
| Bitext customer support | MiniLM embeddings + logistic regression | C = 30 | 13 s | 1 s | 0.50 ms | 1.3 GB | yes |
<!-- timing:end -->

All stages ran on an Apple M3 Max laptop CPU with 4 threads and no GPU. Other jobs were running on the machine at the same time, so the times above are indicative only; accuracy numbers are not affected.

## Run it yourself

You need [uv](https://docs.astral.sh/uv/). Each command takes seconds to about a minute on a laptop CPU.

```
uv sync
uv run python scripts/download_data.py      # both datasets at pinned revisions, about 20 MB
uv run python scripts/prepare_data.py       # labels from the guide, splits, results/data_*.json
uv run python scripts/run_baselines.py      # majority class and keyword rules
TRIAGE_THREADS=4 OMP_NUM_THREADS=4 uv run python scripts/train.py --model tfidf
TRIAGE_THREADS=4 OMP_NUM_THREADS=4 uv run python scripts/train.py --model embed   # downloads all-MiniLM-L6-v2 once
uv run python scripts/evaluate.py --model tfidf
uv run python scripts/evaluate.py --model embed
uv run python scripts/make_tables.py        # rewrites the tables here and in docs/LABEL_GUIDE.md
uv run pytest
```

`scripts/train.py --limit 400` runs a smoke test on 400 tickets per split; `scripts/make_tables.py --check` fails if the README no longer matches `results/`. Set `TRIAGE_MACHINE_SHARED=1` when other work is running, so the results files record that the timings are not clean.

## How it works

The full design has five steps: write a label guide, have a large language model label past tickets under that guide with a person checking a sample, train a small model on those labels, calibrate it and set thresholds, then route tickets and collect corrections. This repository builds the last four on public data and replaces the second.

**The dataset's own labels replace the teacher.** No large model is called here. Both datasets already carry an intent label on every message, set by the dataset's authors (Banking77 by people, Bitext by its own generation pipeline), and the label guide maps each intent to a team and a priority. So the step where a large model labels past tickets is replaced by labels that exist already. What this keeps from the full design is the part that matters downstream: the small model learns a written guide, not a history of hurried queue moves. What it loses is any measurement of how good large-model labels would be; see "What this does not show".

**One model for both decisions.** The models predict the fine-grained intent (77 classes for Banking77, 27 for Bitext). The probability of a team is the sum of the probabilities of the intents that belong to it, and the same for priority and for the team-and-priority pair. This keeps the two decisions consistent with each other and with the guide, and it means that changing the guide (moving an intent to another team) needs no retraining.

**Two small models, both on CPU.** The first is TF-IDF over words and character fragments with multinomial logistic regression, chosen because it is fast, transparent and hard to beat on short texts. The second encodes each ticket with the all-MiniLM-L6-v2 sentence-embedding model (22 million parameters) and trains logistic regression on the embeddings. For both, the regularisation strength C is picked from four values by intent accuracy on the validation split.

**Calibration on validation.** Temperature scaling divides the model's log-probabilities by one number fitted on the validation split, which keeps the ranking of intents and only sharpens or softens the scores. Isotonic regression maps the top confidence to the observed accuracy on validation with a step function; it reached lower test calibration error than temperature scaling on Banking77 (not on Bitext, where both are near zero) but cannot be applied to intents before summing, so routing uses the temperature-scaled scores.

**A threshold from an error target.** For each target (1%, 2%, 5% wrong decisions among routed tickets), the threshold is the lowest confidence at which the routed validation tickets still meet the target. The error counts a ticket as wrong if either its team or its priority is wrong. The test split is then scored once at that threshold. A deployment would pick one target with the support leads; three are shown to make the trade-off visible.

**Baselines measured the same way.** The majority-class baseline sends every ticket to the largest team with the most common priority. The keyword baseline counts guide keywords per team and urgency words for priority; its keywords were written from the guide before any model was run and were not adjusted afterwards. Both are scored on the same test tickets with the same metrics.

## What this does not show

- It does not show how well a large model labels tickets. The teacher step is replaced by the datasets' own labels, so there is no measured agreement between a large model and people, and no cost per labelled ticket.
- Priority is not learned from priority labels. Neither dataset has a priority field, so priority follows from the intent through the guide. A real deployment needs priority signals inside the text (a deadline, money at stake, an outage) that these datasets do not carry, and the urgent-recall numbers here are only as meaningful as that mapping.
- These are not real support tickets. Banking77 messages are single short questions to a bank, and Bitext requests are synthetic. Real tickets are longer, mix several requests, and carry signatures, quoted replies and attachments. The demo case on the public page, one message asking about an invoice and a password reset, is exactly the kind of ticket neither dataset contains.
- There is no split by time and no measure of drift. Neither dataset has dates, so the test tickets come from the same period and distribution as the training tickets, which flatters every number here.
- One seed, one split per dataset and one run per model. The 95% intervals cover the size of the test set, not variation between training runs.
- Thresholds are global, not per team. The full design sets a threshold per label; with 3,080 test tickets and some teams of a few hundred, per-team thresholds would rest on too few errors to be checked.
- The correction loop (agents re-routing tickets, retraining when the share sent to people rises) is described, not built.

## Built on

| Item | Use here | Licence | Link |
|---|---|---|---|
| Banking77 (PolyAI) | Main dataset: 13,083 customer messages to a bank with 77 intents | CC BY 4.0 | https://huggingface.co/datasets/PolyAI/banking77 |
| Bitext customer support dataset | Second dataset: 26,872 synthetic customer-service requests with 27 intents | CDLA-Sharing-1.0 | https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset |
| sentence-transformers/all-MiniLM-L6-v2 | Sentence embeddings for the second model | Apache-2.0 | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 |
| scikit-learn | TF-IDF, logistic regression, isotonic regression, splits, F1 | BSD-3-Clause | https://github.com/scikit-learn/scikit-learn |
| sentence-transformers | Running the embedding model | Apache-2.0 | https://github.com/huggingface/sentence-transformers |
| PyTorch | Backend for the embedding model, CPU only | BSD-3-Clause | https://github.com/pytorch/pytorch |
| NumPy, SciPy, pandas | Arrays, temperature fitting, tables | BSD-3-Clause | https://numpy.org, https://scipy.org, https://pandas.pydata.org |
| PyArrow | Reading the Parquet files | Apache-2.0 | https://github.com/apache/arrow |
| pytest, Ruff | Tests and linting | MIT | https://github.com/pytest-dev/pytest, https://github.com/astral-sh/ruff |

Licences were read on each dataset card, model card or repository on 9 December 2026. Full notices are in [NOTICE.md](NOTICE.md).

## Licence

The code is under the MIT licence; see `LICENSE`. The datasets and the embedding model keep their own licences, listed above. No dataset rows are stored in this repository.

Built by Coreferent, https://www.coreferent.com. Questions: hello@coreferent.com
