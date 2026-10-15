from __future__ import annotations

import re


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


def score_drift_comparison(
    drifted_claims: list[dict],
    query: str,
    ungrounded_text: str,
    grounded_text: str,
    sources: list | None = None,
) -> tuple[float, float]:
    """
    Adapts the research staleness scoring model to the new drifted-claims format.
    Maintains the identical scoring philosophy, component weights, and 0.55 threshold:
        Score = 0.65 * answer_mismatch + 0.20 * time_sensitive_relation + 0.10 * temporal + 0.05 * verification_confidence
    """
    from temporal_detection import TIME_SENSITIVE_RELATIONS, count_temporal_keywords, detect_temporal_features

    answer_mismatch = len(drifted_claims) > 0
    
    # Check relation volatility & question recency
    is_time_sensitive = False
    for claim in drifted_claims:
        rel = claim.get("relation", "").casefold()
        if any(ts in rel for ts in TIME_SENSITIVE_RELATIONS):
            is_time_sensitive = True
            break
    if not is_time_sensitive:
        q_lower = query.casefold()
        is_time_sensitive = any(w in q_lower for w in ["current", "currently", "latest", "now", "today", "recent", "who is", "who won"])

    combined = f"{query} {ungrounded_text} {grounded_text}"
    feature_row = {
        "temporal_keyword_count": str(count_temporal_keywords(combined)),
        "has_explicit_year": str(bool(re.search(r"\b(?:19|20)\d{2}\b", combined))).lower(),
        "has_date_phrase": str(bool(re.search(r"\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+(?:19|20)\d{2}\b", combined, re.I))).lower(),
        "has_recency_marker": str(any(w in query.casefold() for w in ["current", "currently", "latest", "recent", "now", "today"])).lower(),
        "has_past_tense_marker": str(any(w in ungrounded_text.casefold() for w in ["was", "were", "formerly", "held", "served"])).lower(),
        "time_sensitive_relation": str(is_time_sensitive).lower(),
    }

    verification_conf = 0.95 if (sources and len(sources) > 0) else 0.85
    verification_row = {
        "answer_mismatch": str(answer_mismatch).lower(),
        "verification_confidence": str(verification_conf),
    }

    return staleness_score(feature_row, verification_row)

