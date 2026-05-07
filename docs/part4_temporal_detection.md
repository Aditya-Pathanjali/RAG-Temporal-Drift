# Part 4: Temporal Detection

## Goal

Temporal detection identifies claims that may depend on time. A claim is time-sensitive when the relation can change over time or when the surrounding language contains date, recency, or validity markers.

Examples of time-sensitive relations:

- `head_of_government`
- `head_of_state`
- `chief_executive`
- `secretary_general`
- `sports_title_holder`

## Temporal Expressions

The pilot detector uses rule-based temporal features:

- explicit years, such as `2022` or `2026`;
- date phrases, such as `January 2022`;
- recency terms, such as `current`, `recent`, `latest`, `now`, and `today`;
- tense and validity markers, such as `was`, `formerly`, `as of`, and `served`;
- relation types known to change over time.

The detector does not decide staleness by itself. Instead, it outputs features that will later feed the verification layer, staleness score, and Weka classifier.

## SketchEngine Use

SketchEngine can support this stage by analysing temporal language patterns in retrieved Wikipedia chunks and generated answers. The proposed process is:

1. Upload stale corpus chunks and current verification snippets as two corpora.
2. Use Word Sketch and concordance searches for temporal markers such as `as of`, `currently`, `former`, `served`, `since`, and `until`.
3. Compare frequency patterns between stale and current corpora.
4. Use the observed patterns to refine the temporal keyword list and relation templates.
5. Export keyword frequencies as numeric features for Weka.

This gives the project a corpus-linguistic component and supports the module requirement to use SketchEngine.

## Optional Weka Classification

The temporal detector exports Weka-friendly features. Initial features are:

- `retrieval_score`
- `answer_match`
- `relation_type`
- `temporal_keyword_count`
- `has_explicit_date`
- `has_recency_marker`
- `has_past_tense_marker`
- `time_sensitive_relation`
- `claim_value_matches_current`
- `label`

Recommended models:

- Logistic Regression for interpretable feature weights.
- J48 Decision Tree for readable decision rules.
- ZeroR as a sanity-check baseline.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts2_4_pipeline.py
```

Primary output:

- `outputs/claims_temporal_features.csv`

This file can be converted to ARFF in Part 7 for Weka experiments.
