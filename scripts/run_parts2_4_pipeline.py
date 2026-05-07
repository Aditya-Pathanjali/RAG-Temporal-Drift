from __future__ import annotations

import csv
import sys
from pathlib import Path

from baseline_rag import load_pilot_rows, run_baseline, write_csv
from claim_extraction import extract_claim
from temporal_detection import detect_temporal_features


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "pilot_temporal_drift_qa.csv"
BASELINE_OUTPUT_PATH = ROOT / "outputs" / "rag_baseline_outputs.csv"
FEATURE_OUTPUT_PATH = ROOT / "outputs" / "claims_temporal_features.csv"


def write_feature_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    pilot_rows = load_pilot_rows(DATA_PATH)
    baseline_outputs = run_baseline(pilot_rows)
    write_csv(BASELINE_OUTPUT_PATH, baseline_outputs)

    by_id = {row["id"]: row for row in pilot_rows}
    feature_rows: list[dict[str, str]] = []
    for baseline_row in baseline_outputs:
        source_row = by_id[baseline_row["id"]]
        claim = extract_claim(source_row, baseline_row)
        temporal_features = detect_temporal_features(
            question=source_row["question"],
            retrieved_text=baseline_row["retrieved_text"],
            relation=claim.relation,
            claim_value=claim.value,
            current_answer=source_row["current_answer"],
        )
        answer_match = temporal_features["claim_value_matches_current"] == "true"
        feature_rows.append(
            {
                "id": source_row["id"],
                "entity": claim.entity,
                "relation": claim.relation,
                "claim_value": claim.value,
                "claim_text": claim.text,
                "current_answer": source_row["current_answer"],
                "answer_match": str(answer_match).lower(),
                "retrieval_score": baseline_row["retrieval_score"],
                **temporal_features,
                "label": source_row["label"],
            }
        )

    write_feature_csv(FEATURE_OUTPUT_PATH, feature_rows)

    stale_count = sum(1 for row in feature_rows if row["label"] == "stale")
    not_stale_count = sum(1 for row in feature_rows if row["label"] == "not_stale")
    baseline_current_matches = sum(1 for row in baseline_outputs if row["baseline_matches_current"] == "true")
    print(f"Wrote {BASELINE_OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Wrote {FEATURE_OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Rows: {len(feature_rows)} ({stale_count} stale, {not_stale_count} not_stale)")
    print(f"Baseline answers matching current truth: {baseline_current_matches}/{len(baseline_outputs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
