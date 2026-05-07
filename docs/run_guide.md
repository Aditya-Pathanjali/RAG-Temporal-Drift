# Run Guide

This guide runs the local pilot implementation for the RAG Temporal Drift Detector.

## Requirements

- Windows PowerShell
- Python 3.10 or later
- No extra Python packages are required for the pilot scripts.
- Optional: Weka installed locally if you want to run J48 in Weka.

## 1. Open the project folder

```powershell
cd "C:\Data mining and Text analysis\RAG Temporal Drift"
```

## 2. Validate the pilot dataset

```powershell
python scripts\validate_pilot_dataset.py
```

Expected output:

```text
Validated 60 rows: 30 stale, 30 not_stale
```

## 3. Run Parts 2-4

```powershell
python scripts\run_parts2_4_pipeline.py
```

This creates:

- `outputs/rag_baseline_outputs.csv`
- `outputs/claims_temporal_features.csv`

Expected summary:

```text
Rows: 60 (30 stale, 30 not_stale)
Baseline answers matching current truth: 30/60
```

## 4. Run Parts 5-8

```powershell
python scripts\run_parts5_8_pipeline.py
```

This creates:

- `outputs/verification_results.csv`
- `outputs/staleness_scores.csv`
- `outputs/weka_staleness_features.arff`
- `outputs/classification_results.csv`
- `outputs/evaluation_metrics.csv`
- `outputs/evaluation_summary.md`
- `outputs/error_analysis_notes.md`

Expected summary:

```text
Detector correct: 60/60
baseline_rag_only: accuracy=0.5000, precision=0.0000, recall=0.0000, f1=0.0000
rag_plus_staleness_detector: accuracy=1.0000, precision=1.0000, recall=1.0000, f1=1.0000
```

## 5. Optional Weka J48 run

Install Weka, then point `WEKA_JAR` to your local `weka.jar`.

```powershell
$env:WEKA_JAR = "C:\path\to\weka.jar"
.\scripts\run_weka_j48.ps1
```

This writes:

- `outputs/weka_j48_results.txt`

You can also open `outputs/weka_staleness_features.arff` manually in Weka Explorer, set `label` as the class attribute, and run ZeroR, Logistic, and J48 with 10-fold cross-validation.

## 6. Regenerate the Part 9 proposal document

```powershell
python scripts\generate_part9_report.py
```

This creates:

- `reports/COMP5840_RAG_Temporal_Drift_Proposal.md`
- `reports/COMP5840_RAG_Temporal_Drift_Proposal.docx`
- `docs/run_guide.md`

Open the `.docx`, check the page layout, add your name/student details if required, then export it to PDF for Minerva submission.
