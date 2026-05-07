from __future__ import annotations


POSITIVE_LABEL = "stale"


def confusion_counts(rows: list[dict[str, str]], prediction_field: str) -> dict[str, int]:
    counts = {"tp": 0, "tn": 0, "fp": 0, "fn": 0}
    for row in rows:
        actual = row["label"]
        predicted = row[prediction_field]
        if predicted == POSITIVE_LABEL and actual == POSITIVE_LABEL:
            counts["tp"] += 1
        elif predicted != POSITIVE_LABEL and actual != POSITIVE_LABEL:
            counts["tn"] += 1
        elif predicted == POSITIVE_LABEL and actual != POSITIVE_LABEL:
            counts["fp"] += 1
        else:
            counts["fn"] += 1
    return counts


def safe_divide(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def metric_row(system_name: str, rows: list[dict[str, str]], prediction_field: str) -> dict[str, str]:
    counts = confusion_counts(rows, prediction_field)
    total = sum(counts.values())
    precision = safe_divide(counts["tp"], counts["tp"] + counts["fp"])
    recall = safe_divide(counts["tp"], counts["tp"] + counts["fn"])
    f1 = safe_divide(2 * precision * recall, precision + recall)
    accuracy = safe_divide(counts["tp"] + counts["tn"], total)
    return {
        "system": system_name,
        "accuracy": f"{accuracy:.4f}",
        "precision_stale": f"{precision:.4f}",
        "recall_stale": f"{recall:.4f}",
        "f1_stale": f"{f1:.4f}",
        "tp": str(counts["tp"]),
        "tn": str(counts["tn"]),
        "fp": str(counts["fp"]),
        "fn": str(counts["fn"]),
    }
