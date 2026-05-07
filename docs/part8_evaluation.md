# Part 8: Evaluation

## Metrics

The system is evaluated as a binary stale-claim detector. The positive class is `stale`.

Metrics:

- Accuracy: proportion of correct predictions.
- Precision: proportion of predicted stale claims that are truly stale.
- Recall: proportion of true stale claims detected.
- F1-score: harmonic mean of precision and recall.

## Comparison

The evaluation compares:

1. Baseline RAG only: no temporal drift detector. This baseline is treated as predicting `not_stale` for every answer because it has no mechanism to flag stale knowledge.
2. RAG plus staleness detector: uses claim verification, temporal features, staleness scoring, and a classifier-style decision rule.

Expected pilot result:

- Baseline RAG retrieves plausible 2022 answers, but it does not know whether they remain true.
- The staleness detector improves stale recall by comparing extracted claims with current truth.

## Error Analysis

Two likely unexpected findings are built into the pilot design:

1. Some questions contain no explicit recency word, but the answer is still temporally unstable. For example, `Who is the Prime Minister of the United Kingdom?` does not say `current`, yet it asks for a current office holder. This shows that relation type is as important as date keywords.
2. Some entities do not map cleanly to one current Wikidata property. The Twitter/X leadership row is difficult because company governance changed and public reporting after Linda Yaccarino's resignation is less straightforward than a single office-holder property. This improves the research plan by motivating manual verification notes and relation-specific SPARQL strategies.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts5_8_pipeline.py
```

Primary output:

- `outputs/evaluation_metrics.csv`

The file reports accuracy, precision, recall, and F1-score for the baseline and detector.
