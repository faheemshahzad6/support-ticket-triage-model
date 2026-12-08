Status: placeholder. Nothing here has been run yet.

# Support ticket triage model

A small text classifier that sets the team and priority of support tickets, distilled from a large model's labels under a written guide, with calibrated confidence and a human triage queue below the threshold.

The public description of this build is at https://www.coreferent.com/work/support-ticket-triage-model. This repository will hold the code, the scripts that produce every figure, and the results files. No figure will be published before a finished run of these scripts produces it.

## Design

- Label guide written first: classes, priority rules, hard examples. Teacher (large model) and human checkers both follow it.
- Teacher labels a large sample; a person checks a random sample; the guide is revised where they disagree.
- Student: ModernBERT-base fine-tuned for two heads (team, priority), or two models.
- Calibration with temperature scaling or isotonic regression on a validation split; per-class thresholds chosen for a target error rate.
- Routing: above threshold routes automatically; below goes to the triage queue. Agent corrections are logged for retraining.

## Planned stages

- [ ] Map the public dataset's categories to teams and invent priority rules
- [ ] Teacher labelling script with the guide
- [ ] Human-checked validation and test splits
- [ ] Student training
- [ ] Calibration and threshold selection
- [ ] Routing simulation and report

## Datasets

| Name | Licence | Link |
|---|---|---|
| Bitext customer support dataset | CDLA-Sharing-1.0 | https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset |

## Models

| Name | Licence | Link |
|---|---|---|
| answerdotai/ModernBERT-base | Apache-2.0 | https://huggingface.co/answerdotai/ModernBERT-base |
| Qwen/Qwen3-8B (teacher, local) | Apache-2.0 | https://huggingface.co/Qwen/Qwen3-8B |

## Libraries

| Name | Licence | Link |
|---|---|---|
| Transformers | Apache-2.0 | https://github.com/huggingface/transformers |
| scikit-learn | BSD-3-Clause | https://github.com/scikit-learn/scikit-learn |
| SetFit (few-label comparison) | Apache-2.0 | https://github.com/huggingface/setfit |

Licences were read on each repository, model card or dataset page on 8 December 2026. Check them again before any release, because they can change.

## Measurement plan

- Metric 1: macro F1 for team on the human-checked test split.
- Metric 2: recall of the urgent class, and the count of urgent tickets predicted as normal.
- Metric 3: automation rate (share routed without a person) at a fixed error rate on routed tickets, with expected calibration error.
- Baselines: TF-IDF with logistic regression; the teacher model itself, zero-shot, on the same test split (accuracy and cost per 1,000 tickets).
- Every run writes its settings, versions and scores to `results/`, and the figures on the public page are copied from those files only.

## Layout

- `src/support_ticket_triage_model/`: the package.
- `scripts/`: one script per stage, runnable from the command line.
- `tests/`: unit tests for checks, graders and metrics.
- `results/`: results files from finished runs.

## Licence

MIT. See `LICENSE`. Datasets and models keep their own licences, listed above.
