# Part 6: Staleness Scoring

## Purpose

The staleness score converts verification and temporal features into a numeric estimate of whether a RAG answer is outdated. The score is designed to be transparent and easy to explain in the research proposal.

## Features

The pilot score uses three feature groups:

- `answer_mismatch`: whether the extracted RAG claim differs from current truth.
- `temporal_signal`: whether the answer context contains dates, temporal keywords, recency terms, or past-tense markers.
- `confidence_score`: confidence assigned to the verification source.

## Formula

The pilot rule-based score is:

```text
temporal_signal =
  min(1.0,
      0.30 * has_explicit_year
    + 0.25 * has_date_phrase
    + 0.20 * has_past_tense_marker
    + 0.15 * has_recency_marker
    + 0.10 * min(temporal_keyword_count, 3) / 3)

staleness_score =
  min(1.0,
      0.65 * answer_mismatch
    + 0.20 * time_sensitive_relation
    + 0.10 * temporal_signal
    + 0.05 * verification_confidence)
```

The pilot threshold is:

```text
stale if staleness_score >= 0.55
not_stale otherwise
```

This threshold ensures that a time-sensitive relation alone is not enough to classify an answer as stale. The strongest signal is contradiction between the RAG claim and current truth.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts5_8_pipeline.py
```

Primary output:

- `outputs/staleness_scores.csv`

This file contains feature values, final score, threshold, predicted label, and gold label.
