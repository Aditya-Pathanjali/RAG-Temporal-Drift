from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import faiss
import numpy as np

from baseline_rag import (
    DATA_DIR,
    Document,
    build_pilot_corpus,
    embed_query,
    get_or_build_corpus_embeddings,
    load_pilot_rows,
)

INDEX_PATH = DATA_DIR / "corpus.index"
DOCS_PATH = DATA_DIR / "corpus_documents.json"
DIMENSION = 384

_FAISS_INDEX: faiss.IndexFlatL2 | None = None
_CORPUS_DOCS: list[Document] | None = None


def init_vector_store(force_rebuild: bool = False) -> tuple[faiss.IndexFlatL2, list[Document]]:
    """
    Initializes or loads the FAISS IndexFlatL2 index.
    Saves to data/corpus.index and loads at startup rather than rebuilding each time.
    """
    global _FAISS_INDEX, _CORPUS_DOCS

    if not force_rebuild and _FAISS_INDEX is not None and _CORPUS_DOCS is not None:
        return _FAISS_INDEX, _CORPUS_DOCS

    # Check if index and docs exist on disk
    if not force_rebuild and INDEX_PATH.exists() and DOCS_PATH.exists():
        index = faiss.read_index(str(INDEX_PATH))
        with DOCS_PATH.open("r", encoding="utf-8") as f:
            docs_data = json.load(f)
        docs = [Document(**item) for item in docs_data]
        _FAISS_INDEX = index
        _CORPUS_DOCS = docs
        return _FAISS_INDEX, _CORPUS_DOCS

    # Build from corpus
    pilot_csv = DATA_DIR / "pilot_temporal_drift_qa.csv"
    pilot_rows = load_pilot_rows(pilot_csv)
    raw_docs = build_pilot_corpus(pilot_rows)
    docs, embeddings = get_or_build_corpus_embeddings(raw_docs)

    index = faiss.IndexFlatL2(DIMENSION)
    embeddings_f32 = np.ascontiguousarray(embeddings, dtype=np.float32)
    index.add(embeddings_f32)

    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))

    _FAISS_INDEX = index
    _CORPUS_DOCS = docs
    return _FAISS_INDEX, _CORPUS_DOCS


def search(query: str, k: int = 5) -> list[tuple[Document, float]]:
    """
    Nearest-neighbour search over the embedded corpus returning top-k pairs of (Document, similarity_score).
    For L2-normalized vectors, cosine similarity = 1.0 - (L2_distance / 2.0).
    """
    index, docs = init_vector_store()
    query_vector = embed_query(query).reshape(1, -1).astype(np.float32)
    k_val = min(k, len(docs))
    distances, indices = index.search(query_vector, k_val)

    retrieved: list[tuple[Document, float]] = []
    for dist, idx in zip(distances[0], indices[0]):
        if 0 <= idx < len(docs):
            similarity = float(max(0.0, 1.0 - (dist / 2.0)))
            retrieved.append((docs[idx], similarity))
    return retrieved


def search_with_scores(query: str, k: int = 5) -> list[tuple[Document, float]]:
    """
    Alias returning (Document, similarity_score).
    """
    return search(query, k=k)


if __name__ == "__main__":
    init_vector_store(force_rebuild=True)
    print(f"Built and saved FAISS index to {INDEX_PATH}")
    test_query = "Who is the Prime Minister of the United Kingdom?"
    results = search(test_query, k=5)
    print(f"Top result for '{test_query}':\n  Doc ID: {results[0].doc_id}\n  Text: {results[0].text}")
