from __future__ import annotations

import re


TEMPORAL_KEYWORDS = {
    "as of",
    "current",
    "currently",
    "latest",
    "recent",
    "most recent",
    "now",
    "today",
    "formerly",
    "served",
    "since",
    "until",
}

PAST_TENSE_MARKERS = {"was", "were", "served", "formerly", "held"}

TIME_SENSITIVE_RELATIONS = {
    "chief_executive",
    "chief_justice",
    "director_general",
    "head_of_government",
    "head_of_state",
    "president",
    "secretary_general",
    "sports_title_holder",
}

YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
DATE_PHRASE_RE = re.compile(
    r"\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+(?:19|20)\d{2}\b",
    re.IGNORECASE,
)


def count_temporal_keywords(text: str) -> int:
    lowered = text.casefold()
    return sum(1 for keyword in TEMPORAL_KEYWORDS if keyword in lowered)


def has_any_marker(text: str, markers: set[str]) -> bool:
    tokens = set(re.findall(r"[a-z0-9]+", text.casefold()))
    return bool(tokens & markers)


def detect_temporal_features(
    question: str,
    retrieved_text: str,
    relation: str,
    claim_value: str,
    current_answer: str,
) -> dict[str, str]:
    combined = f"{question} {retrieved_text}"
    return {
        "temporal_keyword_count": str(count_temporal_keywords(combined)),
        "has_explicit_year": str(bool(YEAR_RE.search(combined))).lower(),
        "has_date_phrase": str(bool(DATE_PHRASE_RE.search(combined))).lower(),
        "has_recency_marker": str(
            any(marker in question.casefold() for marker in {"current", "currently", "latest", "recent", "most recent", "now", "today"})
        ).lower(),
        "has_past_tense_marker": str(has_any_marker(retrieved_text, PAST_TENSE_MARKERS)).lower(),
        "time_sensitive_relation": str(relation in TIME_SENSITIVE_RELATIONS).lower(),
        "claim_value_matches_current": str(
            claim_value.strip().casefold() == current_answer.strip().casefold()
        ).lower(),
    }
