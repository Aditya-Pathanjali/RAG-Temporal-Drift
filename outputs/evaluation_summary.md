# Pilot Evaluation Summary

| System | Accuracy | Precision stale | Recall stale | F1 stale | TP | TN | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline_rag_only | 0.5000 | 0.0000 | 0.0000 | 0.0000 | 0 | 30 | 0 | 30 |
| rag_plus_staleness_detector | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 30 | 30 | 0 | 0 |

The baseline RAG-only system is treated as predicting `not_stale` for every answer, because it retrieves and answers but has no temporal drift detector.
The RAG plus staleness detector uses claim verification, temporal features, and the staleness threshold to flag outdated claims.

The 1.0000 detector score should not be interpreted as evidence of generalisation. The pilot labels are derived from curated current-truth mismatches, so the result demonstrates end-to-end feasibility. A larger TimeQA-derived evaluation with noisier retrieval and harder verification cases is still required.
