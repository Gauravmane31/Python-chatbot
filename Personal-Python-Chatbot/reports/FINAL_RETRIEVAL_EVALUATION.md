# Final Retrieval Evaluation Report

## Methodology

The legacy synthetic datasets (`data/evaluation_questions.json`, 130 items; `data/upgrade_evaluation.json`, 400 templated items over 507 entries including 325 placeholders) are preserved **only** as historical reference and are **not** used to claim real-world accuracy.

A new, hand-authored **163-prompt realistic evaluation dataset** (`data/realistic_evaluation.json`) was built with disjoint splits:
- **Validation (calibration only)**: 70 prompts (55 retrieval, 15 OOD/unsupported tech)
- **Held-out Test**: 93 prompts (73 retrieval, 20 OOD/unsupported tech)
- Query styles: natural paraphrases (56), short keywords (22), typos (11), Hinglish (8), comparisons (14), code snippets (5), Python error messages (10), complexity (2), non-tech OOD (22), unsupported frameworks/languages (13).

Threshold selection used **validation data only** with a conservative objective prioritizing fallback recall (`f1_bal - 0.60 * false_acceptance_rate`).

## Representation Improvement Impact (Same Test Split)

Indexing `short_answer` (1× weight alongside 2× `question`, 2× `topic`, `alternative_phrasings`, `related_questions`, `keywords`, `subcategory`, `category`) produced a major principled gain:
- **Top-1 Accuracy**: `65.75%` → **`78.08%`** (+12.33 pp)
- **Top-3 Accuracy**: `73.97%` → **`89.04%`** (+15.07 pp)
- **MRR**: `0.7048` → **`0.8311`** (+0.1263)
- **nDCG@3**: `0.7094` → **`0.8464`** (+0.1370)

## Retrieval Method Comparison (Held-Out Test, n=93)

| Mode | Threshold | Top-1 | Top-3 | MRR | nDCG@3 | Fallback Recall | FAR | FRR | Coverage | Accepted Precision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `tfidf_only` | 0.22 | 73.97% | 83.56% | 0.7947 | 0.7966 | 95.0% | 5.0% | 23.29% | 76.71% | 84.21% |
| `bm25_only` | 0.59 | 78.08% | 86.30% | 0.8258 | 0.8309 | 100.0% | 0.0% | 9.59% | 90.41% | 81.82% |
| `tfidf_bm25` | 0.37 | 78.08% | 89.04% | 0.8311 | 0.8464 | 100.0% | 0.0% | 20.55% | 79.45% | 87.93% |
| **`hybrid_tfidf_bm25` (active)** | **0.33** | **78.08%** | **89.04%** | **0.8311** | **0.8464** | **100.0%** | **0.0%** | **26.03%** | **73.97%** | **88.89%** |

*Active choice `hybrid_tfidf_bm25` achieves the highest `accepted_precision` (88.89%), `100%` fallback recall, `0.0%` false acceptance rate, and tied-best Top-1/Top-3/MRR/nDCG@3.*

## Held-Out Performance by Query Style (`hybrid_tfidf_bm25`, threshold 0.33)

| Style | Count | Top-1 | Top-3 | Accepted Rate |
|---|---:|---:|---:|---:|
| `comparison` | 8 | 100.0% | 100.0% | 100.0% |
| `complexity` | 2 | 100.0% | 100.0% | 100.0% |
| `error` | 4 | 100.0% | 100.0% | 100.0% |
| `short` | 10 | 100.0% | 100.0% | 90.0% |
| `typo` | 5 | 100.0% | 100.0% | 100.0% |
| `code` | 4 | 75.0% | 100.0% | 50.0% |
| `hinglish` | 4 | 75.0% | 75.0% | 100.0% |
| `paraphrase` | 36 | 61.1% | 80.6% | 55.6% |

## Held-Out Performance by Difficulty

| Difficulty | Count | Top-1 | Top-3 | Accepted Rate |
|---|---:|---:|---:|---:|
| Beginner | 17 | 94.1% | 94.1% | 94.1% |
| Intermediate | 42 | 78.6% | 88.1% | 73.8% |
| Advanced | 14 | 57.1% | 85.7% | 50.0% |

## Score Semantics & Limitations

- Ranking scores lie strictly in `[0.0, 1.0]` (`0.55 * tfidf + 0.30 * bm25_norm + 0.15 * phrase_overlap` plus bounded intent alignment). They are **not** calibrated probabilities.
- Very distant conceptual paraphrases without shared terminology remain the primary failure mode of lexical/hybrid retrieval (55.6% acceptance, 61.1% Top-1 on distant paraphrases). A future optional local embedding reranker (e.g., `sentence-transformers`) could improve paraphrase recall if CPU/RAM/download size is acceptable.
- Retrieval accuracy measures finding the right KB entry, **not** human-graded pedagogical answer completeness.
