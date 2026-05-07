# Part 3: Claim Extraction

## Claim Definition

In this project, a claim is an entity-relation-value statement extracted from a RAG answer.

Formal representation:

`claim = (entity, relation, value)`

Examples:

| RAG answer | Extracted claim |
|---|---|
| `Boris Johnson was the Prime Minister of the United Kingdom in January 2022.` | `(United Kingdom, head_of_government, Boris Johnson)` |
| `Tim Cook was the CEO of Apple in January 2022.` | `(Apple, chief_executive, Tim Cook)` |
| `Argentina is the most recent winner of the FIFA Men's World Cup.` | `(FIFA Men's World Cup, sports_title_holder, Argentina)` |

## Extraction Method

The pilot implementation uses rule-based extraction supported by the structured pilot metadata. Each question already identifies the target entity and relation, so the extractor focuses on recovering the value from the baseline RAG answer.

Implemented steps:

1. Retrieve the top stale corpus chunk with TF-IDF.
2. Extract the answer value from the retrieved sentence.
3. Combine the extracted value with the known entity and relation.
4. Store the resulting claim in CSV form.

This is appropriate for the pilot because the dataset is deliberately built around high-precision relation templates. It also keeps the pipeline auditable for a university report.

## BERT Extension

For the full project, the rule-based extractor can be extended with BERT Named Entity Recognition (NER). BERT NER would identify person, organisation, geopolitical entity, and date spans in RAG outputs. A relation template or lightweight classifier would then map the question type to a relation.

Suggested extension:

- Use BERT NER to identify candidate `PERSON`, `ORG`, and `GPE` values.
- Use the question wording to infer relation type, such as `Prime Minister -> head_of_government`.
- Select the highest-confidence named entity that matches the expected answer type.
- Convert the output into `(entity, relation, value)`.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts2_4_pipeline.py
```

Primary output:

- `outputs/claims_temporal_features.csv`

This output contains the extracted entity, relation, value, claim text, and temporal features used by later staleness scoring and Weka classification.
