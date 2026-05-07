# Pilot Dataset Schema

File formats:

- CSV: `pilot_temporal_drift_qa.csv`
- JSON Lines: `pilot_temporal_drift_qa.jsonl`

## Fields

| Field | Type | Description |
|---|---|---|
| `id` | integer | Stable row identifier. |
| `question` | string | Natural-language time-sensitive question. |
| `entity` | string | Main subject entity being queried. |
| `relation` | string | Relation type, such as `head_of_government`, `chief_executive`, or `sports_title_holder`. |
| `outdated_answer_2022` | string | Answer expected from the January 2022 stale corpus. |
| `current_answer` | string | Answer expected from current Wikidata or verified source on the verification date. |
| `label` | string | `stale` if answers differ; `not_stale` if answers match. |
| `verification_date` | date | Date current truth was treated as valid for the pilot. |
| `stale_source` | string | Source used for the 2022 snapshot assumption. |
| `current_source` | string | Source used for current verification. |
| `notes` | string | Short implementation note or caveat. |

## Labelling Rule

`label = stale` when `outdated_answer_2022 != current_answer` after case-normalisation and simple alias handling.

`label = not_stale` when the two answers refer to the same real-world entity.

## Weka Preparation

For Weka, export derived features from this dataset rather than using raw text directly. Recommended initial features:

- `answer_match`: binary, whether 2022 and current answers match.
- `temporal_keyword_count`: count of temporal markers in the question or retrieved answer.
- `relation_type`: nominal relation category.
- `source_confidence`: numeric score assigned to source reliability.
- `retrieval_score`: numeric TF-IDF retrieval score from the baseline RAG system.
- `staleness_score`: numeric rule-based score.
- `label`: nominal target class, `{stale,not_stale}`.
