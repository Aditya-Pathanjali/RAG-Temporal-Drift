from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
FIGURES = OUTPUTS / "figures"

LABEL_ORDER = ["stale", "not_stale"]
SYSTEM_NAMES = {
    "baseline_rag_only": "Baseline RAG",
    "rag_plus_staleness_detector": "RAG + Staleness Detector",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_all_formats(fig: plt.Figure, stem: str) -> None:
    png_path = FIGURES / f"{stem}.png"
    jpg_path = FIGURES / f"{stem}.jpg"
    fig.savefig(png_path, dpi=180, bbox_inches="tight")
    fig.savefig(jpg_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_confusion_matrix(system: dict[str, str]) -> None:
    matrix = [
        [int(system["tp"]), int(system["fn"])],
        [int(system["fp"]), int(system["tn"])],
    ]
    title = SYSTEM_NAMES.get(system["system"], system["system"])

    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    image = ax.imshow(matrix, cmap="YlGnBu", vmin=0)
    ax.set_title(f"Confusion Matrix: {title}", fontsize=13, pad=12)
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("Actual label")
    ax.set_xticks(range(2), LABEL_ORDER)
    ax.set_yticks(range(2), LABEL_ORDER)

    for row_idx, row in enumerate(matrix):
        for col_idx, value in enumerate(row):
            ax.text(
                col_idx,
                row_idx,
                str(value),
                ha="center",
                va="center",
                fontsize=16,
                fontweight="bold",
                color="#102a43",
            )

    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04, label="Count")
    fig.tight_layout()
    save_all_formats(fig, f"confusion_matrix_{system['system']}")


def plot_metric_comparison(metrics: list[dict[str, str]]) -> None:
    metric_keys = ["accuracy", "precision_stale", "recall_stale", "f1_stale"]
    labels = ["Accuracy", "Precision", "Recall", "F1"]
    width = 0.36
    x_positions = list(range(len(metric_keys)))

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    colors = ["#4c78a8", "#f58518"]

    for idx, row in enumerate(metrics):
        values = [float(row[key]) for key in metric_keys]
        offset = (idx - 0.5) * width
        bars = ax.bar(
            [x + offset for x in x_positions],
            values,
            width=width,
            label=SYSTEM_NAMES.get(row["system"], row["system"]),
            color=colors[idx % len(colors)],
        )
        ax.bar_label(bars, labels=[f"{value:.2f}" for value in values], padding=3, fontsize=9)

    ax.set_title("Classifier Metric Comparison", fontsize=13, pad=12)
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.12)
    ax.set_xticks(x_positions, labels)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    save_all_formats(fig, "metric_comparison")


def plot_staleness_scores(rows: list[dict[str, str]]) -> None:
    ids = [int(row["id"]) for row in rows]
    scores = [float(row["staleness_score"]) for row in rows]
    labels = [row["label"] for row in rows]
    threshold = float(rows[0]["threshold"]) if rows else 0.55
    colors = ["#d95f02" if label == "stale" else "#1b9e77" for label in labels]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.scatter(ids, scores, c=colors, s=54, edgecolors="#263238", linewidths=0.4)
    ax.axhline(threshold, color="#5f6368", linestyle="--", linewidth=1.3, label=f"Threshold = {threshold:.2f}")
    ax.set_title("Staleness Scores by Pilot Item", fontsize=13, pad=12)
    ax.set_xlabel("Pilot item id")
    ax.set_ylabel("Staleness score")
    ax.set_ylim(0, 1.08)
    ax.set_xticks(ids)
    ax.grid(axis="y", alpha=0.25)

    stale_marker = plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#d95f02", markeredgecolor="#263238", label="Actual stale", markersize=8)
    current_marker = plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#1b9e77", markeredgecolor="#263238", label="Actual not stale", markersize=8)
    ax.legend(handles=[stale_marker, current_marker, ax.lines[0]], frameon=False, loc="center right")
    fig.tight_layout()
    save_all_formats(fig, "staleness_scores_by_item")


def plot_feature_heatmap(rows: list[dict[str, str]]) -> None:
    feature_keys = [
        "answer_mismatch",
        "has_explicit_year",
        "has_date_phrase",
        "has_recency_marker",
        "has_past_tense_marker",
        "time_sensitive_relation",
    ]
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["label"]].append(row)

    labels = ["stale", "not_stale"]
    heatmap = []
    for label in labels:
        label_rows = grouped[label]
        heatmap.append(
            [
                sum(row[key].lower() == "true" for row in label_rows) / len(label_rows)
                if label_rows
                else 0
                for key in feature_keys
            ]
        )

    fig, ax = plt.subplots(figsize=(9.4, 3.8))
    image = ax.imshow(heatmap, cmap="PuBuGn", vmin=0, vmax=1, aspect="auto")
    ax.set_title("Temporal Feature Prevalence by True Label", fontsize=13, pad=12)
    ax.set_xticks(range(len(feature_keys)), [key.replace("_", "\n") for key in feature_keys], fontsize=9)
    ax.set_yticks(range(len(labels)), labels)

    for row_idx, row in enumerate(heatmap):
        for col_idx, value in enumerate(row):
            ax.text(col_idx, row_idx, f"{value:.2f}", ha="center", va="center", fontsize=10, color="#102a43")

    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04, label="Share of items")
    fig.tight_layout()
    save_all_formats(fig, "temporal_feature_prevalence_heatmap")


def plot_relation_distribution(rows: list[dict[str, str]]) -> None:
    counts_by_label: dict[str, Counter[str]] = defaultdict(Counter)
    relations = []
    for row in rows:
        relation = row["relation"]
        counts_by_label[row["label"]][relation] += 1
        if relation not in relations:
            relations.append(relation)

    x_positions = list(range(len(relations)))
    stale_counts = [counts_by_label["stale"][relation] for relation in relations]
    current_counts = [counts_by_label["not_stale"][relation] for relation in relations]

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    ax.bar(x_positions, stale_counts, color="#d95f02", label="Stale")
    ax.bar(x_positions, current_counts, bottom=stale_counts, color="#1b9e77", label="Not stale")
    ax.set_title("Relation Distribution by Label", fontsize=13, pad=12)
    ax.set_ylabel("Item count")
    ax.set_xticks(x_positions, [relation.replace("_", "\n") for relation in relations])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    save_all_formats(fig, "relation_distribution_by_label")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    metrics = read_csv(OUTPUTS / "evaluation_metrics.csv")
    scores = read_csv(OUTPUTS / "staleness_scores.csv")

    for row in metrics:
        plot_confusion_matrix(row)
    plot_metric_comparison(metrics)
    plot_staleness_scores(scores)
    plot_feature_heatmap(scores)
    plot_relation_distribution(scores)


if __name__ == "__main__":
    main()
