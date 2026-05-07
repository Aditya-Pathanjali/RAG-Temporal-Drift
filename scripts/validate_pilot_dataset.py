from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "pilot_temporal_drift_qa.csv"
JSONL_PATH = ROOT / "data" / "pilot_temporal_drift_qa.jsonl"

REQUIRED_FIELDS = {
    "id",
    "question",
    "entity",
    "relation",
    "outdated_answer_2022",
    "current_answer",
    "label",
    "verification_date",
    "stale_source",
    "current_source",
    "notes",
}

VALID_LABELS = {"stale", "not_stale"}


def load_csv() -> list[dict[str, str]]:
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_jsonl() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with JSONL_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def normalise(value: object) -> str:
    return str(value).strip().casefold()


def validate_rows(rows: list[dict[str, object]], source_name: str) -> None:
    if len(rows) < 30:
        raise AssertionError(f"{source_name}: expected at least 30 rows, found {len(rows)}")

    ids = [int(row["id"]) for row in rows]
    if ids != list(range(1, len(rows) + 1)):
        raise AssertionError(f"{source_name}: ids must be contiguous from 1 to {len(rows)}")

    labels = [str(row["label"]) for row in rows]
    invalid_labels = sorted(set(labels) - VALID_LABELS)
    if invalid_labels:
        raise AssertionError(f"{source_name}: invalid labels {invalid_labels}")

    missing_fields = [REQUIRED_FIELDS - set(row) for row in rows]
    if any(missing_fields):
        raise AssertionError(f"{source_name}: one or more rows are missing required fields")

    empty_cells = [
        (row["id"], field)
        for row in rows
        for field in REQUIRED_FIELDS
        if normalise(row.get(field, "")) == ""
    ]
    if empty_cells:
        raise AssertionError(f"{source_name}: empty required cells {empty_cells[:5]}")

    for row in rows:
        answers_match = normalise(row["outdated_answer_2022"]) == normalise(row["current_answer"])
        expected_label = "not_stale" if answers_match else "stale"
        if row["label"] != expected_label:
            raise AssertionError(
                f"{source_name}: row {row['id']} has label {row['label']!r}, "
                f"expected {expected_label!r}"
            )


def main() -> None:
    csv_rows = load_csv()
    jsonl_rows = load_jsonl()

    validate_rows(csv_rows, "CSV")
    validate_rows(jsonl_rows, "JSONL")

    csv_as_json = [{key: str(value) for key, value in row.items()} for row in csv_rows]
    jsonl_as_json = [{key: str(value) for key, value in row.items()} for row in jsonl_rows]
    if csv_as_json != jsonl_as_json:
        raise AssertionError("CSV and JSONL contents differ")

    stale_count = sum(1 for row in csv_rows if row["label"] == "stale")
    not_stale_count = sum(1 for row in csv_rows if row["label"] == "not_stale")
    print(f"Validated {len(csv_rows)} rows: {stale_count} stale, {not_stale_count} not_stale")


if __name__ == "__main__":
    main()
