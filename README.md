# Support ticket triage model

<!-- results:start -->
**Banking77**, 3,080 test tickets (400 of them urgent under the guide), 6 teams, 3 priority levels.

| Method | Team accuracy (95% interval) | Team macro F1 | Priority accuracy | Urgent recall (urgent tickets marked not urgent) | Team and priority both right |
|---|---|---|---|---|---|
| Majority class | **20.8%** (19.4% to 22.2%) | 0.057 | 64.9% | 0.0% (400 missed) | 16.9% |
| Keyword rules | **67.0%** (65.3% to 68.6%) | 0.621 | 69.5% | 32.5% (270 missed) | 48.8% |

**Bitext customer support**, 5,374 test tickets (999 of them urgent under the guide), 5 teams, 3 priority levels.

| Method | Team accuracy (95% interval) | Team macro F1 | Priority accuracy | Urgent recall (urgent tickets marked not urgent) | Team and priority both right |
|---|---|---|---|---|---|
| Majority class | **29.6%** (28.4% to 30.9%) | 0.091 | 55.7% | 0.0% (999 missed) | 22.2% |
| Keyword rules | **84.3%** (83.3% to 85.3%) | 0.849 | 69.0% | 31.8% (681 missed) | 62.8% |
<!-- results:end -->

<!-- routing:start -->
| Dataset | Model | Target error | Threshold (chosen on validation) | Share routed, validation | Share routed automatically, test | Error among routed, test (95% interval) | Urgent tickets routed as not urgent, test |
|---|---|---|---|---|---|---|---|
<!-- routing:end -->

<!-- calibration:start -->
| Dataset | Model | Decision | Calibration error, raw | After temperature scaling | After isotonic regression | Fitted temperature |
|---|---|---|---|---|---|---|
<!-- calibration:end -->

<!-- data:start -->
| Dataset | Intents | Teams | Train tickets | Validation tickets | Test tickets | Texts found in more than one split |
|---|---|---|---|---|---|---|
| Banking77 | 77 | 6 | 8,502 | 1,501 | 3,080 | 9 |
| Bitext customer support | 27 | 5 | 18,810 | 2,688 | 5,374 | 0 |
<!-- data:end -->

<!-- timing:start -->
| Dataset | Model | Chosen on validation | Embedding all splits, CPU | Training 3 values of C, CPU | Prediction per ticket | Machine shared during run |
|---|---|---|---|---|---|---|
<!-- timing:end -->
