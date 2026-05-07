# RAG Temporal Drift Detector

This workspace contains the dataset-design and pilot-data artifacts for the project:

**RAG Temporal Drift Detector: Detecting Outdated Knowledge in Retrieval-Augmented Generation Systems**

## Current Artifacts

- `docs/part1_dataset_design.md` documents the datasets required for Part 1 of the research proposal.
- `data/pilot_temporal_drift_qa.csv` provides the 60-item pilot dataset in tabular form.
- `data/pilot_temporal_drift_qa.jsonl` provides the same dataset in machine-readable JSON Lines form.
- `data/pilot_dataset_schema.md` defines the pilot dataset fields and labelling rules.
- `scripts/validate_pilot_dataset.py` checks row count, required fields, labels, and stale/not-stale consistency.
- `docs/part2_baseline_rag.md` describes and justifies the TF-IDF RAG baseline.
- `docs/part3_claim_extraction.md` defines claim extraction for entity-relation-value facts.
- `docs/part4_temporal_detection.md` describes temporal feature detection, SketchEngine use, and Weka preparation.
- `scripts/run_parts2_4_pipeline.py` runs the pilot baseline RAG, claim extraction, and temporal-feature pipeline.
- `outputs/rag_baseline_outputs.csv` and `outputs/claims_temporal_features.csv` are generated pilot outputs.
- `docs/part5_verification_layer.md` describes Wikidata verification.
- `docs/part6_staleness_scoring.md` defines the staleness scoring function.
- `docs/part7_weka_classifier.md` documents the Weka classifier design and ARFF export.
- `docs/part8_evaluation.md` reports the pilot evaluation design and error analysis.
- `scripts/run_parts5_8_pipeline.py` runs verification, scoring, ARFF export, classification, and evaluation.
- `scripts/run_weka_j48.ps1` optionally runs Weka J48 from the exported ARFF file when `WEKA_JAR` is set.
- `reports/COMP5840_RAG_Temporal_Drift_Proposal.docx` is the styled Part 9 proposal document.
- `reports/COMP5840_RAG_Temporal_Drift_Proposal.md` is the editable Markdown source for the proposal.
- `docs/run_guide.md` gives simple setup and execution instructions.

## Design Choice

The project uses a two-layer corpus design. The provided Hugging Face Qdrant Wikipedia dataset is retained as the RAG-ready retrieval corpus reference, while a frozen January 2022 English Wikipedia subset is used as the deliberately stale experimental corpus. Current truth is verified through Wikidata or official sources.

## Run Pilot Parts 2-4

```powershell
python scripts\run_parts2_4_pipeline.py
```

This command builds a small 2022-style pilot corpus from the curated dataset, runs TF-IDF retrieval, extracts answers and claims, detects temporal markers, and writes CSV outputs for inspection.

## Run Pilot Parts 5-8

```powershell
python scripts\run_parts5_8_pipeline.py
```

This command verifies extracted claims against the pilot current-truth layer, computes staleness scores, exports Weka-compatible features, applies a transparent pilot classifier, and writes evaluation metrics.

To run Weka J48 from PowerShell after installing Weka:

```powershell
$env:WEKA_JAR = "C:\path\to\weka.jar"
.\scripts\run_weka_j48.ps1
```

## Generate Part 9 Report

```powershell
python scripts\generate_part9_report.py
```

Open the generated `.docx`, add your name/student details if required, check the final page count, and export it to PDF for Minerva submission.
