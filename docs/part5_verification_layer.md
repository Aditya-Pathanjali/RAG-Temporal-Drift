# Part 5: Verification Layer

## Purpose

The verification layer checks whether each claim extracted from a RAG answer still matches current truth. In the full experiment, current facts should be retrieved from Wikidata using SPARQL. In the pilot implementation, the curated `current_answer` field is used as an offline Wikidata-style truth layer so the pipeline remains runnable without network access.

## Claim Verification

Each extracted claim has the form:

`(entity, relation, value)`

Example:

`(United Kingdom, head_of_government, Boris Johnson)`

The verifier retrieves the current value for the same entity and relation:

`(United Kingdom, head_of_government, Keir Starmer)`

The claim is marked as:

- `verified_current` if the extracted value matches the current value;
- `contradicted_current` if the extracted value differs from the current value.

## Wikidata Use

Wikidata supports temporal verification because current and historical facts can be represented with ranks, qualifiers, and start/end dates. For direct current properties, such as head of government or head of state, a SPARQL query can retrieve the preferred/current value.

Example SPARQL pattern:

```sparql
SELECT ?value ?valueLabel WHERE {
  wd:Q145 wdt:P6 ?value .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
```

For relations that are modelled through offices or roles rather than a single direct property, the implementation should use statement qualifiers such as start time and end time. Current statements are those without an end time or with the preferred rank.

## Relation Strategy

| Pilot relation | Verification strategy |
|---|---|
| `head_of_government` | Direct Wikidata property where available, typically current head of government. |
| `head_of_state` | Direct Wikidata property where available, typically current head of state. |
| `chief_executive` | Direct organisation leadership property where available. |
| `secretary_general`, `director_general`, `president`, `chief_justice` | Office-holder query using position-held statements and temporal qualifiers. |
| `sports_title_holder` | Event or competition winner query using the latest completed event. |

## Implemented Artifact

Run:

```powershell
python scripts\run_parts5_8_pipeline.py
```

Primary output:

- `outputs/verification_results.csv`

The output includes the extracted claim value, current truth value, verification status, verification confidence, and source link.
