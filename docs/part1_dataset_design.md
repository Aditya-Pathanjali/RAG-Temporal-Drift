# Part 1: Dataset Design and Preparation

## Dataset Strategy

This project investigates temporal drift in Retrieval-Augmented Generation (RAG): cases where a RAG system retrieves and generates an answer that was correct at the time of the corpus snapshot but is now outdated. The dataset design therefore requires both a stale knowledge source and a current verification source.

The implementation uses a two-layer corpus design:

1. A RAG-ready Wikipedia corpus reference, using the provided Hugging Face Qdrant snapshot.
2. A frozen January 2022 English Wikipedia subset, used as the deliberately stale corpus for the pilot experiment.

This distinction is important because the provided Qdrant dataset page currently describes a later Wikipedia snapshot. It remains useful for describing scalable RAG retrieval infrastructure, but the drift experiment itself needs a fixed historical corpus date.

## Required Datasets

| Dataset | What it contains | Why it is suitable | Access | Use in experiment |
|---|---|---|---|---|
| RAG corpus: English Wikipedia Qdrant snapshot | Chunked English Wikipedia articles stored as a Qdrant vector database, with BM25/SPLADE sparse embeddings, article titles, URLs, page IDs, chunk metadata, and processing timestamps. | It represents a realistic retrieval corpus for RAG because the text is already chunked and indexed for lexical and sparse semantic search. It is also useful for discussing scalable RAG deployment. | https://huggingface.co/datasets/EmergentMethods/en_qdrant_wikipedia | Used as the RAG-ready corpus reference and as an optional scalable retrieval backend if local hardware permits. |
| Frozen stale corpus: English Wikipedia 2022 | English Wikipedia article text from January 2022. | It gives the project a controlled historical knowledge snapshot. Answers retrieved from this corpus can be compared with current truth to detect stale facts. | https://academictorrents.com/details/1cb64bba43b71034613b9ecf559b4eb506dbfc70 | A focused subset of relevant pages will be cleaned, chunked, and indexed with TF-IDF for the baseline RAG system. |
| Time-sensitive QA dataset: TimeQA | Temporal QA examples with questions, answer targets, Wikidata-linked IDs, contexts, and train/validation/test splits. | It contains questions where answers depend on time intervals, such as office held, spouse, team membership, or country affiliation. | https://huggingface.co/datasets/hugosousa/TimeQA | Used to sample temporal question patterns and later scale beyond the pilot dataset. |
| Structured verification source: Wikidata | A structured knowledge graph containing entities, relations, values, ranks, references, and temporal qualifiers such as start and end dates. | It supports fact verification because extracted claims can be converted into entity-relation-value triples and compared with current statements. | https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service | Used to retrieve current facts and compare them with RAG-generated answers. |
| Custom pilot dataset | 60 manually curated question-answer records with question, 2022 answer, current answer, and stale/not-stale label. | It is small enough for manual validation but large enough to test the complete pipeline: retrieval, answer extraction, claim extraction, verification, scoring, classification, and evaluation. | `data/pilot_temporal_drift_qa.csv` and `data/pilot_temporal_drift_qa.jsonl` | Used for the pilot study and early Weka classification experiments. |

## Pilot Dataset Construction

The pilot dataset is built from facts that are likely to be present in Wikipedia and can be represented as simple claims. Each record follows the pattern:

`question -> 2022 answer -> current answer -> stale label`

The stale answer is the answer expected from a January 2022 Wikipedia-based RAG corpus. The current answer is the answer expected from Wikidata or a verified source on the experiment date. The label is assigned as follows:

- `stale`: the 2022 answer and current answer differ.
- `not_stale`: the 2022 answer and current answer match.

Most rows use office-holder, head-of-state, or chief-executive questions because these are time-sensitive and easy to model as entity-relation-value claims. The dataset also includes stable facts so the detector is tested against both positive and negative cases.

## Pilot Dataset Size Justification

The expanded pilot contains 60 records: 30 stale and 30 not-stale. This balanced structure is sufficient for a first feasibility study because it supports:

- manual verification of every row;
- rule-based claim extraction;
- basic TF-IDF retrieval testing;
- staleness scoring;
- Weka-compatible classification;
- calculation of accuracy, precision, recall, and F1-score.

The dataset is intentionally small because the purpose of the pilot is not to produce a final benchmark. Its purpose is to check whether the proposed temporal drift pipeline is technically viable before scaling to TimeQA.

## Implementation Notes

The provided Qdrant dataset is large and may require substantial storage and memory. For the pilot, the recommended implementation is to extract only the Wikipedia pages needed by the 60 pilot questions from the January 2022 dump, clean the text, chunk it, and build a local TF-IDF index. This keeps the experiment feasible for a university assignment while preserving the core temporal-drift design.

The current facts should be re-queried during the final experiment because office holders and company leadership can change. The pilot data records the verification date as `2026-05-05`.

## Source Links

- Hugging Face Qdrant Wikipedia snapshot: https://huggingface.co/datasets/EmergentMethods/en_qdrant_wikipedia
- English Wikipedia January 2022 dump: https://academictorrents.com/details/1cb64bba43b71034613b9ecf559b4eb506dbfc70
- TimeQA on Hugging Face: https://huggingface.co/datasets/hugosousa/TimeQA
- Wikidata SPARQL Query Service: https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service
