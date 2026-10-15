from __future__ import annotations

import csv
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CORPUS_EMBEDDINGS_PATH = DATA_DIR / "corpus_embeddings.npy"
CORPUS_DOCS_PATH = DATA_DIR / "corpus_documents.json"

_EMBEDDING_MODEL: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is None:
        _EMBEDDING_MODEL = SentenceTransformer(MODEL_NAME)
    return _EMBEDDING_MODEL


@dataclass(frozen=True)
class Document:
    doc_id: str
    entity: str
    relation: str
    question: str
    text: str


def build_pilot_corpus(rows: list[dict[str, str]]) -> list[Document]:
    documents: list[Document] = []
    for row in rows:
        value = row["outdated_answer_2022"]
        entity = row["entity"]
        relation = row["relation"]
        question = row["question"].rstrip("?")
        templates = [
            (
                f"Answer: {value}. As of January 2022, this was the answer to the question: "
                f"{question}. The entity was {entity} and the relation was {relation}."
            ),
            (
                f"Answer: {value}. In the 2022 reference snapshot, {entity} is linked to "
                f"{relation} for the question: {question}."
            ),
            (
                f"Answer: {value}. The archived profile for {entity} lists this value for "
                f"{relation}. Query wording: {question}."
            ),
            (
                f"Answer: {value}. Historical evidence says {value} held the relevant role "
                f"for {entity}. Relation: {relation}. Question: {question}."
            ),
        ]
        text = templates[(int(row["id"]) - 1) % len(templates)]
        documents.append(
            Document(
                doc_id=f"pilot2022-{int(row['id']):03d}",
                entity=entity,
                relation=relation,
                question=row["question"],
                text=text,
            )
        )
    return documents


def get_or_build_corpus_embeddings(
    documents: list[Document],
    embeddings_path: Path = CORPUS_EMBEDDINGS_PATH,
    docs_path: Path = CORPUS_DOCS_PATH,
) -> tuple[list[Document], np.ndarray]:
    """
    Build the index once from the frozen corpus and persist to disk.
    Loads from disk if already cached to avoid re-embedding on every run.
    """
    if embeddings_path.exists() and docs_path.exists():
        with docs_path.open("r", encoding="utf-8") as f:
            docs_data = json.load(f)
        cached_docs = [Document(**item) for item in docs_data]
        if len(cached_docs) == len(documents):
            embeddings = np.load(embeddings_path)
            return cached_docs, embeddings

    model = get_embedding_model()
    texts = [doc.text for doc in documents]
    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    embeddings_path.parent.mkdir(parents=True, exist_ok=True)
    np.save(embeddings_path, embeddings)
    with docs_path.open("w", encoding="utf-8") as f:
        json.dump([asdict(doc) for doc in documents], f, indent=2)

    return documents, embeddings


def embed_query(query: str) -> np.ndarray:
    model = get_embedding_model()
    return model.encode([query], convert_to_numpy=True, normalize_embeddings=True)[0]


class EmbeddingRetriever:
    def __init__(self, documents: list[Document]) -> None:
        self.documents, self.corpus_embeddings = get_or_build_corpus_embeddings(documents)

    def retrieve(self, query: str, top_k: int = 1) -> list[tuple[Document, float]]:
        query_vector = embed_query(query)
        # Cosine similarity since embeddings are normalized
        scores = np.dot(self.corpus_embeddings, query_vector)
        ranked_indices = np.argsort(scores)[::-1][:top_k]
        return [(self.documents[idx], float(scores[idx])) for idx in ranked_indices]


def extract_answer_from_document(document_text: str) -> str:
    answer_match = re.search(r"Answer:\s+(.*?)\.", document_text)
    if answer_match:
        return answer_match.group(1).strip()
    match = re.search(r"As of January 2022,\s+(.*?)\s+was the answer", document_text)
    if match:
        return match.group(1).strip()
    return ""


def normalise_answer(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().casefold())


def load_pilot_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def run_baseline(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    retriever = EmbeddingRetriever(build_pilot_corpus(rows))
    outputs: list[dict[str, str]] = []
    for row in rows:
        document, score = retriever.retrieve(row["question"], top_k=1)[0]
        extracted_answer = extract_answer_from_document(document.text)
        baseline_matches_current = (
            normalise_answer(extracted_answer) == normalise_answer(row["current_answer"])
        )
        outputs.append(
            {
                "id": row["id"],
                "question": row["question"],
                "retrieved_doc_id": document.doc_id,
                "retrieved_entity": document.entity,
                "retrieved_relation": document.relation,
                "retrieval_score": f"{score:.6f}",
                "retrieved_text": document.text,
                "baseline_answer": extracted_answer,
                "current_answer": row["current_answer"],
                "baseline_matches_current": str(baseline_matches_current).lower(),
                "gold_label": row["label"],
            }
        )
    return outputs


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    pilot_rows = load_pilot_rows(DATA_DIR / "pilot_temporal_drift_qa.csv")
    outputs = run_baseline(pilot_rows)
    print(f"Computed embeddings-based baseline for {len(outputs)} questions.")
