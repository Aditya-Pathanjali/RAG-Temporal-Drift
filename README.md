# RAG Temporal Drift Detector

**Detecting Outdated Knowledge in Retrieval-Augmented Generation Systems**

[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue)](https://github.com/Aditya-Pathanjali/RAG-Temporal-Drift)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE) <!-- Add if you have a license -->

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [Installation and Setup](#installation-and-setup)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Research Context](#research-context)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

## Overview

This project implements a **RAG Temporal Drift Detector**, a system designed to identify outdated or "stale" knowledge in Retrieval-Augmented Generation (RAG) systems. RAG systems combine large language models with external document retrieval to generate accurate, grounded answers. However, they can produce answers that are factually correct based on retrieved evidence but outdated relative to the user's current temporal context (e.g., a 2022 Wikipedia snapshot stating Boris Johnson is UK Prime Minister in 2026).

The detector uses a pipeline of claim extraction, temporal feature detection, Wikidata verification, staleness scoring, and Weka classification to flag potentially stale answers. It was developed as part of a COMP5840M MSc research proposal, demonstrating feasibility through a controlled pilot study.

**Key Hypothesis**: A RAG answer is more likely to be stale if it contains a time-sensitive entity-relation-value claim contradicted by current structured knowledge (e.g., Wikidata), with temporal signals in the retrieved evidence.

## Key Features
- **TF-IDF Baseline RAG**: Transparent retrieval and answer extraction from a frozen 2022 Wikipedia corpus.
- **Claim Extraction**: Rule-based and BERT-ready extraction of entity-relation-value triples from generated answers.
- **Temporal Detection**: Feature engineering for time-sensitive language (dates, tenses, recency markers) using SketchEngine.
- **Wikidata Verification**: Offline and online verification against current structured knowledge.
- **Staleness Scoring**: Weighted scoring combining mismatch, temporal signals, and verification confidence.
- **Weka Classification**: Reproducible evaluation with ZeroR, Logistic Regression, and J48 classifiers.
- **Pilot Study**: Controlled 60-question dataset with perfect feasibility results, subject to acknowledged limitations.
- **Comprehensive Evaluation**: Accuracy, precision, recall, F1, confusion matrices, and error analysis.
- **Research Artifacts**: Full dataset, scripts, outputs, visualizations, and proposal documents.

## Installation and Setup

### Prerequisites
- **Python 3.10+**: Ensure Python is installed.
- **Git**: For cloning the repository.
- **Weka (Optional)**: For advanced classification; download from [weka.sourceforge.io](https://www.cs.waikato.ac.nz/ml/weka/).
- **SketchEngine Account (Optional)**: For corpus linguistic analysis.

### Clone the Repository
```bash
git clone https://github.com/Aditya-Pathanjali/RAG-Temporal-Drift.git
cd RAG-Temporal-Drift
```

### Install Dependencies
Install Python packages using pip:
```bash
pip install -r requirements-pilot.txt
```
Or for the full environment:
```bash
pip install pandas scikit-learn requests beautifulsoup4 python-docx reportlab markdown
```

### Setup Environment
- Ensure `WEKA_JAR` environment variable points to your Weka JAR if using Weka scripts.
- For Wikidata access, ensure internet connectivity (or use offline pilot mode).

## Usage

### Quick Start: Run the Pilot Study
The project includes a complete pilot pipeline. Run it in two parts:

1. **Parts 2-4: Baseline RAG, Claim Extraction, Temporal Features**
   ```bash
   python scripts/run_parts2_4_pipeline.py
   ```
   This generates `outputs/rag_baseline_outputs.csv` and `outputs/claims_temporal_features.csv`.

2. **Parts 5-8: Verification, Scoring, Classification, Evaluation**
   ```bash
   python scripts/run_parts5_8_pipeline.py
   ```
   This produces `outputs/verification_results.csv`, `outputs/staleness_scores.csv`, `outputs/weka_staleness_features.arff`, and `outputs/evaluation_metrics.csv`.

### Individual Scripts
- **Validate Dataset**: `python scripts/validate_pilot_dataset.py`
- **Baseline RAG**: `python scripts/baseline_rag.py`
- **Claim Extraction**: `python scripts/claim_extraction.py`
- **Temporal Detection**: `python scripts/temporal_detection.py`
- **Verification**: `python scripts/verification_layer.py`
- **Staleness Scoring**: `python scripts/staleness_scoring.py`
- **Weka Export**: `python scripts/weka_export.py`
- **Evaluation**: `python scripts/evaluation.py`
- **Visualizations**: `python scripts/generate_visualizations.py`

### Weka Classification (Optional)
After exporting ARFF:
```powershell
.\scripts\run_weka_j48.ps1
```

### Viewing Outputs
- Check `outputs/` for CSVs, ARFF, and metrics.
- View figures in `outputs/figures/`.
- Read evaluation summary in `outputs/evaluation_summary.md`.

### Extending the Project
- Use `data/pilot_temporal_drift_qa.csv` as a template for larger datasets.
- Integrate BERT NER for claim extraction.
- Scale to full TimeQA or custom corpora.

## Project Structure
```
RAG Temporal Drift/
├── README.md                          # This file
├── data/                              # Datasets and schemas
│   ├── pilot_dataset_schema.md        # Dataset field definitions
│   ├── pilot_temporal_drift_qa.csv    # Pilot QA dataset (CSV)
│   └── pilot_temporal_drift_qa.jsonl  # Pilot QA dataset (JSONL)
├── docs/                              # Documentation parts
│   ├── part1_dataset_design.md        # Dataset design
│   ├── part2_baseline_rag.md          # Baseline RAG justification
│   ├── part3_claim_extraction.md      # Claim extraction methods
│   ├── part4_temporal_detection.md    # Temporal features
│   ├── part5_verification_layer.md    # Wikidata verification
│   ├── part6_staleness_scoring.md     # Scoring function
│   ├── part7_weka_classifier.md       # Weka setup
│   ├── part8_evaluation.md            # Evaluation metrics
│   └── run_guide.md                   # Quick setup guide
├── outputs/                           # Generated results
│   ├── claims_temporal_features.csv   # Temporal features
│   ├── classification_results.csv     # Classifier outputs
│   ├── evaluation_metrics.csv         # Metrics table
│   ├── evaluation_summary.md          # Summary report
│   ├── figures/                       # Visualizations (PNG/JPG)
│   ├── rag_baseline_outputs.csv       # Baseline answers
│   ├── staleness_scores.csv           # Staleness scores
│   ├── verification_results.csv       # Verification results
│   └── weka_staleness_features.arff   # Weka ARFF file
├── reports/                           # Proposal documents
│   ├── COMP5840_RAG_Temporal_Drift_Proposal.md  # Markdown proposal
│   ├── COMP5840_RAG_Temporal_Drift_Proposal.docx # DOCX version
│   └── COMP5840_RAG_Temporal_Drift_Proposal.pdf  # PDF version
├── scripts/                           # Python scripts
│   ├── baseline_rag.py                # TF-IDF RAG baseline
│   ├── claim_extraction.py            # Claim extraction
│   ├── evaluation.py                  # Metrics calculation
│   ├── generate_visualizations.py     # Plot generation
│   ├── run_parts2_4_pipeline.py       # Pipeline runner (parts 2-4)
│   ├── run_parts5_8_pipeline.py       # Pipeline runner (parts 5-8)
│   ├── run_weka_j48.ps1               # Weka runner (PowerShell)
│   ├── staleness_scoring.py           # Staleness scoring
│   ├── temporal_detection.py          # Temporal features
│   ├── validate_pilot_dataset.py      # Dataset validation
│   ├── verification_layer.py          # Wikidata verification
│   └── weka_export.py                 # ARFF export
└── requirements-pilot.txt             # Python dependencies
```

## Dependencies
- **Core**: pandas, scikit-learn, requests, beautifulsoup4
- **Visualization**: matplotlib, seaborn
- **Documentation**: python-docx, reportlab, markdown
- **Optional**: Weka JAR for classification

See `requirements-pilot.txt` for exact versions.

## Research Context
This project follows CRISP-DM methodology and evaluates temporal drift in RAG systems. The pilot demonstrates feasibility but is not generalizable—results show 1.0000 accuracy due to controlled design. Future work includes larger TimeQA-based datasets, harder cases, train/test splits, ablation studies, and confidence intervals.

For full details, see the proposal in `reports/`.

## Contributing
Contributions are welcome! Please:
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit changes (`git commit -m "Add your feature"`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a Pull Request.

Ensure code follows PEP 8 and includes tests where applicable.

## License
This project is licensed under the MIT License. See LICENSE file for details.

## Contact
- **Author**: Aditya Pathanjali
- **GitHub**: [Aditya-Pathanjali](https://github.com/Aditya-Pathanjali)
- **Email**: [Your Email] (if applicable)
- For questions, open an issue on GitHub.

---

*Developed as part of COMP5840M MSc Research Proposal. Demonstrates end-to-end RAG temporal drift detection pipeline.*

```powershell
$env:WEKA_JAR = "C:\path\to\weka.jar"
.\scripts\run_weka_j48.ps1
```

## Generate Part 9 Report

```powershell
python scripts\generate_part9_report.py
```

Open the generated `.docx`, add your name/student details if required, check the final page count, and export it to PDF for Minerva submission.
