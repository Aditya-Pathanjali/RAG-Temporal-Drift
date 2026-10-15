from __future__ import annotations

import re
from typing import Any

from claim_extraction import Claim, extract_claim
from temporal_detection import TEMPORAL_KEYWORDS, TIME_SENSITIVE_RELATIONS, detect_temporal_features


def normalise_text(value: str) -> str:
    """Normalises string for case/punctuation-insensitive comparison."""
    value = value.casefold().strip()
    value = re.sub(r"[^\w\s]", "", value)
    return re.sub(r"\s+", " ", value)


def parse_query_entity_relation(query: str) -> tuple[str, str]:
    """
    Infers the subject entity and relationship from a natural language question.
    Falls back gracefully to the query itself if no standard pattern matches.
    """
    q = query.strip().rstrip("?").strip()

    # "Who is the Prime Minister of the United Kingdom"
    m = re.search(r"^(?:who|what|which)\s+(?:is|are|was|were)\s+(?:the\s+)?(.+?)\s+(?:of|for|in|at)\s+(.+)$", q, re.I)
    if m:
        entity = m.group(2).strip()
        entity = re.sub(r"^(the|a|an)\s+", "", entity, flags=re.I)
        relation = m.group(1).strip()
        return entity, relation

    # "Who won the 2024 Wimbledon men's singles"
    m = re.search(r"^(?:who|what)\s+(won|founded|created|leads|directed|coached)\s+(.+)$", q, re.I)
    if m:
        entity = m.group(2).strip()
        entity = re.sub(r"^(the|a|an)\s+", "", entity, flags=re.I)
        relation = m.group(1).strip()
        return entity, relation

    # "Apple's CEO"
    m = re.search(r"^(.+?)'?s\s+(.+)$", q, re.I)
    if m:
        return m.group(1).strip(), m.group(2).strip()

    return q, "target_fact"


def extract_primary_value(text: str) -> str:
    """
    Extracts the core entity / fact value from an answer string.
    Checks for bolded markdown terms, predicate complements ('is X'), or leading sentence.
    """
    clean = text.strip()
    if not clean:
        return ""

    # 1. Bolded names or values (e.g. **Rishi Sunak**)
    bolds = [
        b.strip() for b in re.findall(r"\*\*([^*]+)\*\*", clean)
        if len(b.strip()) > 1 and not b.strip().endswith(":") and len(b.split()) <= 8
    ]
    if bolds:
        return bolds[0]

    # 2. 'is/are/was named/became X'
    m = re.search(r"(?:is|are|was|were|named|became)\s+(?:\*\*|[\"'\s]*)([A-Z][a-zA-Z\s\.\-'\d]{2,40}?)(?:\*\*|[\"'.,;\n]|$)", clean)
    if m:
        candidate = m.group(1).strip()
        candidate = re.sub(r"^(the|a|an)\s+", "", candidate, flags=re.I)
        if 1 <= len(candidate.split()) <= 6:
            return candidate

    # 3. Fallback: first sentence truncated to concise length
    first_sent = re.split(r"[.\n]", clean)[0].strip()
    first_sent = re.sub(r"^(the|a|an)\s+", "", first_sent, flags=re.I)
    return first_sent[:80]


def is_no_reliable_info(grounded_answer: str, sources: list[Any] | None = None) -> bool:
    """
    Detects whether the grounded answer indicates no reliable information was found.
    """
    if not grounded_answer or not grounded_answer.strip():
        return True

    lowered = grounded_answer.casefold()
    unreliable_markers = [
        "no reliable information",
        "could not find any reliable",
        "unable to find reliable",
        "could not find reliable",
        "no verified information",
        "cannot find any information",
        "insufficient information available",
        "no results found",
        "does not appear to exist",
        "no reliable current information",
        "i was unable to find",
        "i couldn't find any information",
    ]
    for marker in unreliable_markers:
        if marker in lowered:
            return True

    if (not sources or len(sources) == 0) and any(m in lowered for m in ["could not find", "unable to verify", "not found"]):
        return True

    return False


def extract_claims_from_answers(
    query: str,
    ungrounded_text: str,
    grounded_text: str,
) -> tuple[list[Claim], list[Claim]]:
    """
    Reuses existing claim_extraction.py logic without modifying it to produce
    Claim triples for both ungrounded and grounded answers.
    """
    entity, relation = parse_query_entity_relation(query)
    row = {"entity": entity, "relation": relation}

    ungrounded_val = extract_primary_value(ungrounded_text)
    grounded_val = extract_primary_value(grounded_text)

    # Reusing extract_claim from claim_extraction.py
    ungrounded_claim = extract_claim(row, {"baseline_answer": ungrounded_val})
    grounded_claim = extract_claim(row, {"baseline_answer": grounded_val})

    return [ungrounded_claim], [grounded_claim]


def values_match(val1: str, val2: str, query: str = "") -> bool:
    """
    Determines if two extracted values represent the same fact:
    - Normalised exact match or substring containment
    - Numeric fact equivalence (excluding numbers that appeared in the question itself)
    - Meaningful content word overlap excluding query vocabulary and stopwords
    """
    n1 = normalise_text(val1)
    n2 = normalise_text(val2)
    if not n1 or not n2:
        return False
    if n1 == n2:
        return True
    if n1 in n2 or n2 in n1:
        return True

    # Tokens from question to ignore so shared question phrasing isn't mistaken for fact agreement
    q_tokens = set(re.findall(r"[a-z0-9]+", query.casefold())) if query else set()

    # Numeric equivalence excluding numbers from question
    nums1 = set(re.findall(r"\b\d+(?:\.\d+)?\b", val1)) - q_tokens
    nums2 = set(re.findall(r"\b\d+(?:\.\d+)?\b", val2)) - q_tokens
    if nums1 and nums2 and (nums1 == nums2 or nums1.issubset(nums2) or nums2.issubset(nums1)):
        return True

    # Content word overlap check excluding query tokens and stopwords
    stop = {
        "the", "a", "an", "is", "are", "was", "were", "current", "currently",
        "mr", "ms", "mrs", "dr", "of", "and", "at", "in", "to", "for", "on", "it",
        "has", "have", "had", "been", "he", "she", "they", "its", "by", "not", "yet",
        "title", "answer", "fact", "scheduled", "place", "take"
    }
    w1 = set(n1.split()) - stop - q_tokens
    w2 = set(n2.split()) - stop - q_tokens
    if w1 and w2 and (w1 == w2 or w1.issubset(w2) or w2.issubset(w1)):
        return True

    return False


def compare_claims(
    ungrounded_claims: list[Claim],
    grounded_claims: list[Claim],
    query: str = "",
) -> list[dict[str, Any]]:
    """
    Compares ungrounded claims against grounded claims. For each ungrounded claim,
    finds a grounded claim with matching entity+relation. If the value differs,
    records it as a drifted claim with both stale and current values.
    """
    drifted: list[dict[str, Any]] = []

    for u_claim in ungrounded_claims:
        u_ent_norm = normalise_text(u_claim.entity)
        u_rel_norm = normalise_text(u_claim.relation)

        matching_g_claim: Claim | None = None
        for g_claim in grounded_claims:
            g_ent_norm = normalise_text(g_claim.entity)
            g_rel_norm = normalise_text(g_claim.relation)
            if u_ent_norm == g_ent_norm and u_rel_norm == g_rel_norm:
                matching_g_claim = g_claim
                break

        # If no strict match on entity+relation, pair with first grounded claim
        if matching_g_claim is None and grounded_claims:
            matching_g_claim = grounded_claims[0]

        if matching_g_claim:
            if not values_match(u_claim.value, matching_g_claim.value, query=query):
                drifted.append(
                    {
                        "claim": f"({u_claim.entity}, {u_claim.relation}, {u_claim.value}) -> ({matching_g_claim.entity}, {matching_g_claim.relation}, {matching_g_claim.value})",
                        "entity": u_claim.entity,
                        "relation": u_claim.relation,
                        "stale_value": u_claim.value,
                        "current_value": matching_g_claim.value,
                        "status": "drifted",
                    }
                )

    return drifted
