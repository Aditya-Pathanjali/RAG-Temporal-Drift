# RAG Temporal Drift Detector

[![Live Demo](https://img.shields.io/badge/Web%20UI-DriftCheck-blue)](http://localhost:8000/)
[![Live API](https://img.shields.io/badge/Live%20API-Swagger%20Docs-success)](http://localhost:8000/docs)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue)](https://github.com/Aditya-Pathanjali/RAG-Temporal-Drift)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> **A general-purpose LLM temporal drift detection system that compares a model's ungrounded parametric training knowledge against live, Google-Search-grounded responses for any question via its user-facing web app, DriftCheck. Disagreements between training memory and real-world ground truth are automatically extracted, scored, and flagged with live clickable citations.**

[💻 Launch DriftCheck UI](http://localhost:8000/) | [🚀 Live Interactive API Docs](http://localhost:8000/docs) | [📦 Health Check](http://localhost:8000/health)

---

## Project History: A Deliberate Research Progression

This project began as a controlled research pilot validating whether temporal drift in RAG pipelines could be detected by extracting structured claims from frozen corpus documents (2022 snapshot) and verifying them against Wikidata SPARQL and official gazettes (`gov.uk`).

In **v2**, the system evolved from a fixed closed-corpus lookup into a **general-purpose live comparison engine**. Rather than restricting questions to a static database, users can ask literally any question. The system generates two answers in parallel:
1. **Parametric Knowledge (Ungrounded)**: What the model "believes" based strictly on its pre-training cutoff weights.
2. **Current Ground Truth (Search-Grounded)**: A live answer grounded in Google Search via the `google-genai` SDK with real web citations.

The two outputs are then compared by extracting entity-relation triples and scoring divergence, automatically identifying where knowledge has drifted without asserting either model output is inherently infallible. The original frozen-corpus pipeline remains fully preserved and functional at `POST /query-legacy`.

---

## Architecture

```
User Query ──► [Parallel Execution] 
                 ├──► [Parametric LLM: Frozen Knowledge] ──────► [Ungrounded Answer] ──┐
                 │                                                                      ▼
                 └──► [Gemini + Google Search Tool] ────────────► [Grounded Answer] ──► [Compare Claims & Score Drift]
                                                                        │                       │
                                                                 [Live Citations]       [Staleness Score & Flags]
```

1. **Parallel Generation**: Dispatches two concurrent calls:
   - An ungrounded parametric call capturing training-cutoff knowledge.
   - A search-grounded call using Gemini's native Google Search grounding tool (`Tool(google_search=GoogleSearch())`).
2. **Claim Extraction**: Reuses the core research extraction logic to produce `(entity, relation, value)` triples for both answers.
3. **Disagreement Detection (`compare_claims`)**: Matches claims across entity and relation, detecting where facts, office-holders, or statistics differ.
4. **Staleness Scoring**: Evaluates the divergence through the multi-factor scoring function:
   $$\text{Score} = 0.65 \times \text{Mismatch} + 0.20 \times \text{Volatility} + 0.10 \times \text{Temporal} + 0.05 \times \text{Confidence}$$
5. **Cost & Rate-Limiting Hygiene**: Because each query executes two concurrent LLM calls plus live search, `POST /query` is rate-limited to **5 requests/minute per IP** and backed by an in-memory **10-minute cache** to prevent redundant billing during demos.

---

## Worked Example: Detecting Real-World Temporal Drift

When querying a position whose holder changed after the model's pre-training cutoff:

* **User Query**: `"Who is the Prime Minister of the United Kingdom?"`
* **What the Model Already Knew (Ungrounded)**:
  > *"The Prime Minister of the United Kingdom is **Rishi Sunak**. He took office in October 2022..."*
* **What's Actually Current (Live Search Grounded)**:
  > *"Andy Burnham is the current Prime Minister of the United Kingdom. He assumed office on July 20, 2026..."*
* **Extracted Drifted Claim**:
  ```
  (United Kingdom, Prime Minister, Rishi Sunak) ➔ (United Kingdom, Prime Minister, Andy Burnham)
  ```
* **Staleness Score**: **`0.9625`** *(Threshold $\ge 0.55 \implies$ Drift Flagged)*
* **Live Citations**:
  - `https://www.gov.uk/government/ministers/prime-minister`
  - `https://en.wikipedia.org/wiki/Prime_Minister_of_the_United_Kingdom`
* **API Response (`POST /query`)**:
  ```json
  {
    "ungrounded_answer": "The Prime Minister of the United Kingdom is Rishi Sunak...",
    "current_answer": "Andy Burnham is the current Prime Minister of the United Kingdom...",
    "sources": [
      {
        "title": "www.gov.uk",
        "url": "https://www.gov.uk/government/ministers/prime-minister"
      },
      {
        "title": "wikipedia.org",
        "url": "https://en.wikipedia.org/wiki/Prime_Minister_of_the_United_Kingdom"
      }
    ],
    "drifted_claims": [
      {
        "claim": "(United Kingdom, Prime Minister, Rishi Sunak) -> (United Kingdom, Prime Minister, Andy Burnham)",
        "entity": "United Kingdom",
        "relation": "Prime Minister",
        "stale_value": "Rishi Sunak",
        "current_value": "Andy Burnham",
        "status": "drifted"
      }
    ],
    "staleness_score": 0.9625,
    "info_found": true,
    "token_usage": {
      "ungrounded_tokens": 217,
      "grounded_tokens": 165,
      "total_tokens": 382
    }
  }
  ```

---

## API Endpoints

| Method | Endpoint | Description | Rate Limit |
|---|---|---|---|
| `GET` | `/health` | Health status check (`{"status": "ok"}`) | None |
| `POST` | `/query` | **v2 Live Comparison Pipeline**: Compares model training memory against live Google Search results | 5 / min |
| `POST` | `/query-legacy` | **Legacy Fixed-Corpus Mode**: 2022 Wikipedia snapshot + FAISS vector search + Wikidata verification | 10 / min |
| `POST` | `/staleness-check` | Returns only staleness score and drifted claims | 5 / min |

---

## Installation and Setup

### 1. Prerequisites
- **Python 3.10+**
- **Git**
- **Docker** (Optional, for containerized deployment)

### 2. Clone and Setup Environment
```bash
git clone https://github.com/Aditya-Pathanjali/RAG-Temporal-Drift.git
cd RAG-Temporal-Drift

# Create virtual environment
python -m venv venv
# Linux / macOS:
source venv/bin/activate
# Windows:
.\venv\Scripts\activate

# Install pinned dependencies
pip install -r requirements.txt
```

### 3. Configure Secrets
Copy the environment template and set your Gemini API key:
```bash
cp .env.example .env
```
Edit `.env`:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

---

## Running the Service

### Local Development Server
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```
Interactive documentation is available at `http://localhost:8000/docs`.

### Docker Deployment
Build and run with the container image:
```bash
# Build Docker image
docker build -t rag-temporal-drift .

# Run container exposing port 8000
docker run -p 8000:8000 --env-file .env rag-temporal-drift
```

---

## Current Evaluation Results

### v2: Live Comparison Evaluation (General-Purpose Search vs. Parametric Memory)

The v2 comparison pipeline was evaluated across a 10-query benchmark balanced between **likely-outdated facts** (leadership shifts, post-training tournament results, corporate changes post-cutoff) and **stable universal facts** (physical constants, permanent historical milestones, fixed geopolitical capitals). See [`outputs/evaluation_summary.md`](outputs/evaluation_summary.md) and [`outputs/v2_comparison_metrics.csv`](outputs/v2_comparison_metrics.csv) for query-by-query breakdown and transparency documentation.

| Benchmark Group | Items | Accuracy | Precision (Drift) | Recall (Drift) | F1 Score | TP | TN | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **v2 Live Comparison Pipeline** | 10 | **1.0000** | **1.0000** | **1.0000** | **1.0000** | 5 | 5 | 0 | 0 |

- **Likely Outdated Queries (5/5 detected as drift)**: Successfully detected temporal drift in UK Prime Minister (Rishi Sunak vs. Keir Starmer/Andy Burnham), Wimbledon 2024 champion (Carlos Alcaraz vs. unplayed tournament), US Presidency (Joe Biden vs. Donald Trump), Twitter/X CEO (Elon Musk vs. Linda Yaccarino), and French Prime Minister (Élisabeth Borne vs. Michel Barnier).
- **Stable Universal Queries (5/5 detected as agreement)**: Correctly confirmed zero drift for physical constants (boiling point of water at 100°C / 212°F), elemental symbols (Au for gold), geopolitical capitals (Paris), historical events (Apollo 11 in 1969), and literary authorship (Hamlet by Shakespeare).

---

### Legacy Fixed-Corpus Pilot Study (Historical Benchmark)

The original pilot evaluation was conducted using dense embeddings (`all-MiniLM-L6-v2`) and FAISS vector retrieval against the 68-question benchmark dataset (covering heads of state and government across major nations verified against Wikidata SPARQL and official gazettes):

| System | Accuracy | Precision (Stale) | Recall (Stale) | F1 (Stale) | TP | TN | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **baseline_rag_only** | 0.4853 | 0.0000 | 0.0000 | 0.0000 | 0 | 33 | 0 | 35 |
| **rag_plus_staleness_detector** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | 35 | 33 | 0 | 0 |

### Out-of-Scope Detection
Retrieval cosine similarity scores calibrate the boundary between in-scope queries ($[0.5645, 0.8732]$, mean $0.7486$) and out-of-scope queries ($[0.1164, 0.4793]$, mean $0.2084$). The pipeline enforces a threshold at `0.52`:
- Queries falling below threshold skip LLM generation entirely, avoiding ungrounded hallucinations and external API consumption, returning `in_scope: false` with an explicit scope limitation notice.
- Queries above threshold proceed to grounded generation with second-layer anti-hallucination prompting.

### Scope Boundaries & Future Corporate Fact Extension
In this iteration, the corpus is extended strictly across sovereign heads of government backed by verifiable official government portals (`.gov`, national official gazettes, and Wikidata SPARQL identifiers).

**Why Corporate Facts (e.g., Company CEOs) Are Kept Out of Scope for Now:**
Corporate leadership data was evaluated as a candidate for expansion but intentionally deferred. Unlike sovereign governments which publish definitive, authoritative gazettes on official top-level domains, corporate governance information involves higher variance in reporting latency, disparate regulatory filings across international jurisdictions (SEC EDGAR, Companies House, commercial business registries), and frequent interim/acting appointments. Restricting the pilot scope to sovereign heads of government preserves high verification certainty while demonstrating the end-to-end drift detection mechanism.

To reproduce the evaluation results:
```bash
python scripts/run_parts2_4_pipeline.py
python scripts/run_parts5_8_pipeline.py
python scripts/evaluate_scope_and_pipeline.py
```

---

## Repository Structure

The codebase is organized into **Core Production** components (powering the live API and DriftCheck web application) and **Research & Legacy Pilot** assets (enabling full reproducibility of the academic benchmark study):

```
RAG-Temporal-Drift/
├── api.py                             # [CORE] FastAPI production service (POST /query & /query-legacy)
├── Dockerfile                         # [CORE] Production container definition
├── requirements.txt                   # [CORE] Exact pinned Python dependencies
├── .env.example                       # [CORE] Environment template with placeholder secrets
├── .gitignore                         # [CORE] Git exclusion rules (secrets, scratch, bytecode)
├── README.md                          # [CORE] Comprehensive architecture and evaluation guide
│
├── static/                            # [CORE] DriftCheck Web Application
│   ├── index.html                     # DriftCheck single-page interface & comparison view
│   ├── style.css                      # Modern responsive styling & visual diff states
│   └── script.js                      # Client logic, live citation rendering & state management
│
├── scripts/                           # Implementation Modules
│   │  # Core v2 Comparison Engine:
│   ├── llm_generation.py              # Gemini grounded (Google Search) & ungrounded generators
│   ├── drift_comparison.py            # Claim alignment, question token filtering & drift detection
│   ├── pipeline.py                    # Parallel comparison pipeline runner
│   │
│   │  # Research & Legacy Pilot Components:
│   ├── vector_store.py                # FAISS vector store with search_with_scores()
│   ├── baseline_rag.py                # Embedding generation & 2022 corpus indexer
│   ├── claim_extraction.py            # Preserved triple extractor
│   ├── temporal_detection.py          # Preserved temporal signal detector
│   ├── verification_layer.py          # Preserved Wikidata verifier
│   ├── staleness_scoring.py           # Preserved mathematical staleness scoring model
│   ├── evaluation.py                  # Metric computation (Accuracy, Precision, Recall, F1)
│   ├── evaluate_v2_comparison.py      # v2 10-query comparison evaluation runner
│   ├── evaluate_scope_and_pipeline.py # Legacy out-of-scope & threshold test suite
│   ├── validate_pilot_dataset.py      # Pilot dataset integrity validator
│   ├── generate_visualizations.py     # Matplotlib/seaborn figure generator
│   ├── run_weka_j48.ps1               # PowerShell script running Weka J48 decision tree
│   ├── run_parts2_4_pipeline.py       # Pilot parts 2-4 runner
│   └── run_parts5_8_pipeline.py       # Pilot parts 5-8 runner
│
├── data/                              # Datasets & Knowledge Base
│   ├── pilot_temporal_drift_qa.csv    # 68-question benchmark dataset with verification labels
│   ├── pilot_temporal_drift_qa.jsonl  # JSONL formatted benchmark dataset
│   ├── pilot_dataset_schema.md        # Dataset schema and field definitions
│   └── corpus_documents.json          # Cached text passages from the 2022 Wikipedia corpus
│
├── outputs/                           # Research Metrics & Evaluation Artifacts
│   ├── evaluation_summary.md          # Architectural comparison report (v1 & v2)
│   ├── v2_comparison_metrics.csv      # v2 Live comparison test suite metrics
│   ├── evaluation_metrics.csv         # Legacy 68-item quantitative metrics table
│   ├── staleness_scores.csv           # Item-by-item staleness scores & feature weights
│   ├── classification_results.csv     # Model classification outputs
│   ├── verification_results.csv       # External Wikidata verification log
│   ├── claims_temporal_features.csv   # Extracted claims and temporal feature prevalence
│   ├── rag_baseline_outputs.csv       # Retrieved baseline passages
│   ├── weka_staleness_features.arff   # Exported ARFF dataset for ML benchmarking
│   ├── error_analysis_notes.md        # Qualitative edge-case and failure analysis
│   └── figures/                       # Evaluation charts & confusion matrices (*.png, *.jpg)
│
└── docs/                              # Research Methodology & Reproduction Guides
    ├── part1_dataset_design.md        # Dataset curation and label taxonomy
    ├── part2_baseline_rag.md          # Retrieval baseline methodology
    ├── part3_claim_extraction.md      # Rule-based claim extraction details
    ├── part4_temporal_detection.md    # Temporal keyword detection rules
    ├── part5_verification_layer.md    # Wikidata SPARQL verification design
    ├── part6_staleness_scoring.md     # Staleness scoring formula derivation
    ├── part7_weka_classifier.md       # Decision tree classifier documentation
    ├── part8_evaluation.md            # Comprehensive ablation study results
    └── run_guide.md                   # Step-by-step reproduction guide
```

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
