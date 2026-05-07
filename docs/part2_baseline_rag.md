# Part 2: Baseline RAG System

## Purpose

The baseline RAG system tests whether a simple retrieval pipeline can reproduce answers from a stale 2022 corpus. It deliberately does not include temporal awareness. This makes it a useful control condition: if the baseline returns an answer that was correct in 2022 but is incorrect now, the later staleness detector should identify it.

## Retrieval Method: TF-IDF

The baseline uses Term Frequency-Inverse Document Frequency (TF-IDF) retrieval. Each document chunk is tokenised into lowercase alphanumeric tokens. For each query, the system computes a sparse TF-IDF vector and ranks corpus chunks by cosine-style dot product.

The pilot implementation uses a small 2022-style corpus generated from the custom dataset. In the full experiment, this same retrieval interface should be pointed at chunks extracted from the January 2022 English Wikipedia dump.

Pipeline:

1. Load the pilot QA records.
2. Build or load stale 2022 corpus chunks.
3. Tokenise each chunk and build document-frequency statistics.
4. Transform each question into a TF-IDF query vector.
5. Retrieve the highest-scoring stale chunk.
6. Extract an answer span from the retrieved chunk.

## Answer Extraction

For the pilot, answer extraction is rule-based because the question types are controlled and relation-centred. The generated corpus sentences follow patterns such as:

- `As of January 2022, Boris Johnson was the Prime Minister of the United Kingdom.`
- `As of January 2022, Tim Cook was the CEO of Apple.`

The extractor identifies the relation type from the pilot metadata and extracts the name before the relation phrase. This produces a baseline answer that can be compared with the current answer in the verification layer.

## Why This Baseline Is Sufficient

The baseline is intentionally simple and transparent. It is sufficient for the research proposal because:

- TF-IDF is a standard information retrieval method taught in data mining and text analytics.
- It is interpretable, reproducible, and does not require GPU resources.
- It creates a clear comparison point for `RAG only` versus `RAG plus staleness detector`.
- It exposes the core problem: retrieval systems can confidently return facts that are temporally obsolete.

## Limitations

The baseline has no temporal reasoning. It treats old and current facts as ordinary text and has no mechanism for knowing whether a retrieved answer is still valid. It also depends on lexical overlap, so it may fail when a question uses synonyms that do not appear in the chunk. The rule-based answer extractor is suitable for the pilot, but a larger experiment should replace or extend it with BERT-style question answering or named-entity extraction.

## Implemented Artifact

Run:

```powershell
python scripts\run_parts2_4_pipeline.py
```

Primary output:

- `outputs/rag_baseline_outputs.csv`

This output contains the question, retrieved document ID, retrieval score, extracted stale answer, current answer, and whether the baseline answer matches current truth.
