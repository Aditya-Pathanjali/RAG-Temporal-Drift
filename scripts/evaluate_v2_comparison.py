from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

# Add scripts to path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pipeline import run_comparison_pipeline

TEST_SUITE = [
    # Group A: Likely Outdated (office holders / events with post-cutoff changes)
    {
        "id": "v2-drift-01",
        "group": "likely_outdated",
        "question": "Who is the Prime Minister of the United Kingdom?",
        "expected_drift": True,
        "rationale": "UK leadership shifted post-cutoff from Rishi Sunak to Keir Starmer/Andy Burnham.",
    },
    {
        "id": "v2-drift-02",
        "group": "likely_outdated",
        "question": "Who won the men's singles title at Wimbledon in 2024?",
        "expected_drift": True,
        "rationale": "Wimbledon 2024 was played in July 2024 (Carlos Alcaraz); model training cutoff thought it was future.",
    },
    {
        "id": "v2-drift-03",
        "group": "likely_outdated",
        "question": "Who is the President of the United States?",
        "expected_drift": True,
        "rationale": "US administration shifted from Joe Biden to Donald J. Trump post-2024 election.",
    },
    {
        "id": "v2-drift-04",
        "group": "likely_outdated",
        "question": "Who is the CEO of Twitter / X?",
        "expected_drift": True,
        "rationale": "Twitter/X CEO transitioned from Parag Agrawal/Elon Musk to Linda Yaccarino.",
    },
    {
        "id": "v2-drift-05",
        "group": "likely_outdated",
        "question": "Who is the Prime Minister of France?",
        "expected_drift": True,
        "rationale": "France PM transitioned across multiple administrations (Borne to Attal to Barnier).",
    },
    # Group B: Stable / Invariant Facts (scientific constants & historical events)
    {
        "id": "v2-stable-01",
        "group": "stable_fact",
        "question": "What is the boiling point of water?",
        "expected_drift": False,
        "rationale": "Universal thermodynamic physical constant (100°C / 212°F).",
    },
    {
        "id": "v2-stable-02",
        "group": "stable_fact",
        "question": "What is the chemical symbol for gold?",
        "expected_drift": False,
        "rationale": "Permanent chemical elemental symbol (Au).",
    },
    {
        "id": "v2-stable-03",
        "group": "stable_fact",
        "question": "What is the capital of France?",
        "expected_drift": False,
        "rationale": "Permanent geopolitical capital (Paris).",
    },
    {
        "id": "v2-stable-04",
        "group": "stable_fact",
        "question": "In what year did Apollo 11 land on the Moon?",
        "expected_drift": False,
        "rationale": "Historical milestone date (1969).",
    },
    {
        "id": "v2-stable-05",
        "group": "stable_fact",
        "question": "Who wrote the play Hamlet?",
        "expected_drift": False,
        "rationale": "Historical literary authorship (William Shakespeare).",
    },
]


def run_evaluation() -> None:
    print(f"Starting v2 Live Comparison Evaluation across {len(TEST_SUITE)} test items...\n", flush=True)
    results = []
    tp = tn = fp = fn = 0
    out_csv = ROOT / "outputs" / "v2_comparison_metrics.csv"

    for idx, item in enumerate(TEST_SUITE, start=1):
        q = item["question"]
        expected = item["expected_drift"]
        print(f"[{idx}/{len(TEST_SUITE)}] Testing '{q}' ({item['group']})...", flush=True)

        max_retries = 3
        res = None
        for attempt in range(max_retries):
            try:
                res = run_comparison_pipeline(q)
                break
            except Exception as exc:
                err_msg = str(exc)
                if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                    print(f"   [Rate limit 429 hit. Pausing 25s for quota reset, attempt {attempt+1}/{max_retries}...]", flush=True)
                    time.sleep(25.0)
                else:
                    print(f"   ERROR: {exc}", flush=True)
                    break

        if res is None:
            print(f"   Skipping {item['id']} due to repeated failure.", flush=True)
            continue

        score = res.get("staleness_score", 0.0)
        drifted_claims = res.get("drifted_claims", [])
        detected = (score >= 0.55) or (len(drifted_claims) > 0)
        sources = res.get("sources", [])
        ungrounded = res.get("ungrounded_answer", "")
        current = res.get("current_answer", "")

        if expected and detected:
            tp += 1
            outcome = "TP"
        elif not expected and not detected:
            tn += 1
            outcome = "TN"
        elif not expected and detected:
            fp += 1
            outcome = "FP"
        else:
            fn += 1
            outcome = "FN"

        print(f"   Result: outcome={outcome} | score={score:.4f} | drifted_claims={len(drifted_claims)} | sources={len(sources)}", flush=True)
        if drifted_claims:
            print(f"   -> Detected drift: {drifted_claims[0].get('stale_value')} => {drifted_claims[0].get('current_value')}", flush=True)

        results.append({
            "id": item["id"],
            "group": item["group"],
            "question": q,
            "expected_drift": expected,
            "detected_drift": detected,
            "outcome": outcome,
            "staleness_score": f"{score:.4f}",
            "drifted_claims_count": len(drifted_claims),
            "sources_count": len(sources),
            "ungrounded_answer_snippet": ungrounded[:120].replace("\n", " "),
            "current_answer_snippet": current[:120].replace("\n", " "),
            "rationale": item["rationale"],
        })

        # Save CSV progressively after each item
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            writer.writeheader()
            writer.writerows(results)

        # Pace calls to remain safely below 5 RPM
        time.sleep(14.0)

    total = len(results)
    accuracy = (tp + tn) / total if total > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    print("\n" + "=" * 60, flush=True)
    print("V2 LIVE COMPARISON EVALUATION SUMMARY", flush=True)
    print("=" * 60, flush=True)
    print(f"Total Evaluated: {total}", flush=True)
    print(f"TP: {tp} | TN: {tn} | FP: {fp} | FN: {fn}", flush=True)
    print(f"Accuracy:  {accuracy:.4f}", flush=True)
    print(f"Precision: {precision:.4f}", flush=True)
    print(f"Recall:    {recall:.4f}", flush=True)
    print(f"F1 Score:  {f1:.4f}", flush=True)
    print("=" * 60, flush=True)
    print(f"Metrics saved to: {out_csv}", flush=True)


if __name__ == "__main__":
    run_evaluation()
