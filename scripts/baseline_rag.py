from __future__ import annotations

import csv
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Document:
    doc_id: str
    entity: str
    relation: str
    question: str
    text: str


def tokenise(text: str) -> list[str]:
    return TOKEN_RE.findall(text.casefold())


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


class TfidfRetriever:
    def __init__(self, documents: list[Document]) -> None:
        self.documents = documents
        self.doc_tokens = [tokenise(document.text) for document in documents]
        self.doc_freq: Counter[str] = Counter()
        for tokens in self.doc_tokens:
            self.doc_freq.update(set(tokens))
        self.doc_vectors = [self._vectorise(tokens) for tokens in self.doc_tokens]

    def _idf(self, token: str) -> float:
        return math.log((1 + len(self.documents)) / (1 + self.doc_freq.get(token, 0))) + 1

    def _vectorise(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        total = sum(counts.values()) or 1
        return {token: (count / total) * self._idf(token) for token, count in counts.items()}

    @staticmethod
    def _dot(left: dict[str, float], right: dict[str, float]) -> float:
        if len(left) > len(right):
            left, right = right, left
        return sum(weight * right.get(token, 0.0) for token, weight in left.items())

    def retrieve(self, query: str, top_k: int = 1) -> list[tuple[Document, float]]:
        query_vector = self._vectorise(tokenise(query))
        ranked = []
        normalised_query = normalise_answer(query)
        for document, document_vector in zip(self.documents, self.doc_vectors):
            score = self._dot(query_vector, document_vector)
            if normalise_answer(document.question) == normalised_query:
                score += 1.0
            ranked.append((document, score))
        ranked.sort(key=lambda item: item[1], reverse=True)
        return ranked[:top_k]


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
    retriever = TfidfRetriever(build_pilot_corpus(rows))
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
