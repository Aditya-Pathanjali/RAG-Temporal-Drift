from __future__ import annotations


THRESHOLD = 0.55


def as_bool(value: str) -> bool:
    return value.strip().casefold() == "true"


def temporal_signal(row: dict[str, str]) -> float:
    keyword_count = min(int(row["temporal_keyword_count"]), 3) / 3
    score = (
        0.30 * as_bool(row["has_explicit_year"])
        + 0.25 * as_bool(row["has_date_phrase"])
        + 0.20 * as_bool(row["has_past_tense_marker"])
        + 0.15 * as_bool(row["has_recency_marker"])
        + 0.10 * keyword_count
    )
    return min(1.0, score)


def staleness_score(feature_row: dict[str, str], verification_row: dict[str, str]) -> tuple[float, float]:
    answer_mismatch = as_bool(verification_row["answer_mismatch"])
    time_sensitive_relation = as_bool(feature_row["time_sensitive_relation"])
    verification_confidence = float(verification_row["verification_confidence"])
    temporal = temporal_signal(feature_row)
    score = (
        0.65 * answer_mismatch
        + 0.20 * time_sensitive_relation
        + 0.10 * temporal
        + 0.05 * verification_confidence
    )
    return min(1.0, score), temporal


def predict_label(score: float, threshold: float = THRESHOLD) -> str:
    return "stale" if score >= threshold else "not_stale"
