# Part 7: Weka Staleness Classifier

## Purpose

The Weka stage turns the rule-based features into a supervised classification task. The target class is:

`{stale, not_stale}`

The assignment can report both a transparent rule-based detector and a Weka model trained on the same feature representation.

## Features

The ARFF export contains:

- `retrieval_score`
- `answer_mismatch`
- `temporal_keyword_count`
- `has_explicit_year`
- `has_date_phrase`
- `has_recency_marker`
- `has_past_tense_marker`
- `time_sensitive_relation`
- `verification_confidence`
- `staleness_score`
- `label`

Text fields such as question and claim text are excluded from the first Weka experiment to keep the model interpretable and avoid overfitting on a 60-row pilot.

## Model Choice

Recommended Weka models:

- `ZeroR` as a trivial majority-class baseline.
- `Logistic` for interpretable feature weights.
- `J48` decision tree for readable if-then rules.

For the pilot, J48 is especially suitable because the dataset is small and the expected rule is interpretable: mismatch with current truth is the strongest predictor of staleness.

## Training and Testing

Recommended Weka process:

1. Open `outputs/weka_staleness_features.arff` in Weka Explorer.
2. Set `label` as the class attribute.
3. Run `ZeroR`, `Logistic`, and `J48`.
4. Use 10-fold cross-validation for the pilot.
5. Report accuracy, precision, recall, and F1-score for the `stale` class.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts5_8_pipeline.py
```

Primary outputs:

- `outputs/weka_staleness_features.arff`
- `outputs/classification_results.csv`

The CSV contains a transparent pilot classifier result. The ARFF file is the required Weka input.
