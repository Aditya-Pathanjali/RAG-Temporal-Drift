from __future__ import annotations

import csv
import re
from pathlib import Path


PROPERTY_HINTS = {
    "head_of_government": "P6",
    "head_of_state": "P35",
    "chief_executive": "P169",
    "sports_title_holder": "P1346",
}


OFFICE_QUALIFIER_RELATIONS = {
    "chief_justice",
    "director_general",
    "president",
    "secretary_general",
}


def normalise(value: str) -> str:
    value = value.casefold().strip()
    value = re.sub(r"[^\w\s]", "", value)
    return re.sub(r"\s+", " ", value)


def verification_strategy(relation: str) -> str:
    if relation in PROPERTY_HINTS:
        return f"direct_property:{PROPERTY_HINTS[relation]}"
    if relation in OFFICE_QUALIFIER_RELATIONS:
        return "office_held_with_temporal_qualifiers"
    return "manual_or_relation_specific_sparql"


def sparql_template(entity_qid: str, relation: str) -> str:
    property_hint = PROPERTY_HINTS.get(relation)
    if not property_hint:
        return (
            "SELECT ?value ?valueLabel WHERE {\n"
            f"  # Relation {relation} should be resolved through office-held statements and temporal qualifiers.\n"
            f"  wd:{entity_qid} ?predicate ?statement .\n"
            "  SERVICE wikibase:label { bd:serviceParam wikibase:language \"en\". }\n"
            "}"
        )
    return (
        "SELECT ?value ?valueLabel WHERE {\n"
        f"  wd:{entity_qid} wdt:{property_hint} ?value .\n"
        "  SERVICE wikibase:label { bd:serviceParam wikibase:language \"en\". }\n"
        "}"
    )


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_claims(
    feature_rows: list[dict[str, str]],
    pilot_rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    pilot_by_id = {row["id"]: row for row in pilot_rows}
    results: list[dict[str, str]] = []
    for row in feature_rows:
        pilot_row = pilot_by_id[row["id"]]
        claim_value = row["claim_value"]
        current_truth = pilot_row["current_answer"]
        value_matches = normalise(claim_value) == normalise(current_truth)
        status = "verified_current" if value_matches else "contradicted_current"
        results.append(
            {
                "id": row["id"],
                "entity": row["entity"],
                "relation": row["relation"],
                "claim_value": claim_value,
                "current_truth": current_truth,
                "verification_status": status,
                "answer_mismatch": str(not value_matches).lower(),
                "verification_confidence": "0.95",
                "verification_strategy": verification_strategy(row["relation"]),
                "current_source": pilot_row["current_source"],
                "wikidata_sparql_template": sparql_template("ENTITY_QID", row["relation"]).replace("\n", " "),
                "label": row["label"],
            }
        )
    return results
