# Upgrade Evaluation Report

The original 130-question dataset is preserved unchanged as the historical baseline.

## New Evaluation Set

- 400 independently authored evaluation prompts
- Development: 130 questions
- Validation: 135 questions
- Held-out test: 135 questions
- 300 retrieval prompts and 100 out-of-domain prompts
- Validation was used for threshold calibration
- The held-out test set was not used to select the threshold

## Held-Out Results

| Metric | Result |
|---|---:|
| Top-1 accuracy | 100% (100/100) |
| Top-3 accuracy | 100% (100/100) |
| MRR | 1.000 |
| Precision@3 | 33.33% |
| Fallback precision | 100% |
| Fallback recall | 100% |
| False acceptance rate | 0% (0/35) |

These scores are on controlled synthetic evaluation prompts and do not establish broad real-world Python mastery. The 400 prompts include repeated OOD templates and automatically phrased retrieval prompts.
