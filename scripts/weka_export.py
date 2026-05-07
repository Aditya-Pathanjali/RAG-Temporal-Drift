from __future__ import annotations

from pathlib import Path


ARFF_ATTRIBUTES = [
    ("retrieval_score", "NUMERIC"),
    ("answer_mismatch", "{true,false}"),
    ("temporal_keyword_count", "NUMERIC"),
    ("has_explicit_year", "{true,false}"),
    ("has_date_phrase", "{true,false}"),
    ("has_recency_marker", "{true,false}"),
    ("has_past_tense_marker", "{true,false}"),
    ("time_sensitive_relation", "{true,false}"),
    ("verification_confidence", "NUMERIC"),
    ("staleness_score", "NUMERIC"),
    ("label", "{stale,not_stale}"),
]


def export_arff(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        handle.write("@RELATION rag_temporal_drift_staleness\n\n")
        for name, data_type in ARFF_ATTRIBUTES:
            handle.write(f"@ATTRIBUTE {name} {data_type}\n")
        handle.write("\n@DATA\n")
        for row in rows:
            values = [
                row["retrieval_score"],
                row["answer_mismatch"],
                row["temporal_keyword_count"],
                row["has_explicit_year"],
                row["has_date_phrase"],
                row["has_recency_marker"],
                row["has_past_tense_marker"],
                row["time_sensitive_relation"],
                row["verification_confidence"],
                row["staleness_score"],
                row["label"],
            ]
            handle.write(",".join(values) + "\n")
