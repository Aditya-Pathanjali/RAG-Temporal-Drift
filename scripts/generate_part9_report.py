from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
DOCX_PATH = REPORTS / "COMP5840_RAG_Temporal_Drift_Proposal.docx"
MD_PATH = REPORTS / "COMP5840_RAG_Temporal_Drift_Proposal.md"
GUIDE_PATH = ROOT / "docs" / "run_guide.md"


SECTIONS = [
    (
        "1. Research Hypothesis & Objectives",
        """Page allocation: 1 page.

This project proposes a RAG Temporal Drift Detector for identifying outdated knowledge in retrieval-augmented generation systems. The central hypothesis is that a RAG answer is more likely to be stale when the answer contains a time-sensitive entity-relation-value claim, the claim is contradicted by a current structured knowledge source, and the retrieved evidence contains temporal signals such as dates, recency markers, or past-tense descriptions. The project will test this hypothesis by comparing a simple baseline RAG system against the same RAG system augmented with claim extraction, temporal detection, Wikidata-style verification, staleness scoring, and Weka classification.

The research challenge is important because RAG systems are often presented as a solution to hallucination: they retrieve external documents and generate answers grounded in retrieved evidence. However, retrieval grounding does not guarantee temporal validity. A Wikipedia snapshot from January 2022 may correctly state that Boris Johnson was Prime Minister of the United Kingdom, but this answer is stale for a user asking the same question in May 2026. The problem is therefore not merely factual hallucination but temporal drift: the retrieved evidence can be internally coherent, well sourced, and still out of date.

The project has five measurable objectives. Objective 1 is to construct a controlled time-sensitive QA dataset using a frozen 2022 Wikipedia corpus, TimeQA-style examples, and current Wikidata or official-source verification. Objective 2 is to implement a transparent TF-IDF RAG baseline that retrieves 2022-style evidence and extracts answer spans. Objective 3 is to extract entity-relation-value claims from RAG outputs using a rule-based pilot method, with BERT named entity recognition planned as the scalable extension. Objective 4 is to detect temporal sensitivity using relation types, date expressions, tense markers, and corpus patterns explored in SketchEngine. Objective 5 is to evaluate whether the staleness detector improves stale-answer detection over baseline RAG using accuracy, precision, recall, and F1-score.

The expected outcome is a feasible six-month research prototype and evaluation framework rather than a production RAG system. Success will be demonstrated if the detector improves recall for stale answers without incorrectly flagging stable current facts. In the expanded pilot, the baseline RAG-only system achieved 0.5000 accuracy and 0.0000 stale F1 because it never flags staleness, while the RAG plus detector achieved 1.0000 accuracy and 1.0000 stale F1 on the controlled 60-question dataset. This perfect pilot result should not be interpreted as evidence of generalisation; it shows that the pipeline works end to end, while the full project will test whether the improvement survives larger TimeQA-derived examples.
""",
    ),
    (
        "2. Importance and Contribution to Knowledge",
        """Page allocation: 1 page.

The proposed work contributes to data mining and text analytics by treating temporal freshness as an explicit analytical layer in RAG evaluation. Current RAG research often evaluates answer correctness, retrieval relevance, and hallucination, but many practical failures arise when an answer is supported by stale evidence. This project contributes a distinction between retrieved factuality and current factuality. That distinction is valuable because many institutional RAG deployments use cached document stores, periodic index refreshes, and domain corpora that may lag behind real-world change.

The project has societal and economic relevance. Public-facing AI systems increasingly answer questions about government, health, finance, company leadership, sports, legal policy, and scientific guidance. In these domains, outdated information can mislead users even when the answer sounds fluent and cites a source. A staleness detector would support safer information access by warning that an answer should be rechecked against current structured knowledge. This is especially relevant to libraries, universities, civic information systems, journalism tools, and enterprise knowledge management platforms.

The knowledge contribution is methodological. The project combines four techniques usually considered separately: information retrieval, claim extraction, corpus linguistic analysis, and supervised classification. TF-IDF retrieval provides an interpretable baseline; claim extraction converts generated text into structured assertions; Wikidata verification tests whether the assertion is current; SketchEngine supports the discovery of temporal language patterns; and Weka provides a reproducible classifier for staleness prediction. The result is a practical framework for analysing temporal drift rather than relying only on larger language models or continuous retraining.

The work also contributes to evaluation practice. A RAG system can appear accurate if evaluated only against the corpus date, yet fail against the user date. The proposed evaluation compares baseline RAG with RAG plus staleness detection and reports accuracy, precision, recall, and F1 for the stale class. This is a clearer test of whether the system protects users from obsolete knowledge. The expanded pilot dataset is intentionally small but balanced, with 30 stale and 30 not-stale cases, making it suitable for transparent feasibility analysis before scaling to TimeQA.

The broader research value lies in connecting temporal question answering with RAG safety. Existing datasets such as TimeQA and StreamingQA address time-sensitive questions, while RAG benchmarks study retrieval robustness. This project positions temporal drift detection as the bridge between them: the system does not merely answer a question, but asks whether the answer retrieved from a past corpus remains valid now.
""",
    ),
    (
        "3. Background",
        """Page allocation: 1 page.

Retrieval-Augmented Generation was introduced as a way to combine parametric language models with non-parametric memory, allowing systems to retrieve external documents before generating answers (Lewis et al., 2020). RAG is attractive because retrieved evidence can improve specificity, reduce hallucination, and make answers more traceable. Yet the same architecture introduces a temporal problem: the retrieved corpus has a timestamp, while the user query may refer to the present. If the corpus is stale, the generated answer may be grounded but outdated.

Recent work has increasingly recognised this issue. FreshLLMs studies factuality for current-world questions and shows why static model knowledge struggles with changing facts (Vu et al., 2023). RAG benchmarking work also reports that retrieval does not automatically solve robustness problems, including counterfactual and misleading evidence (Chen et al., 2023). Temporal QA research provides datasets and methods for questions whose answers depend on time. TimeQA, for example, was designed for answering time-sensitive questions derived from Wikidata and Wikipedia contexts (Chen, Wang and Wang, 2021). StreamingQA similarly evaluates adaptation to new knowledge over time (Liska et al., 2022).

The project also builds on structured knowledge verification. Wikidata provides a collaborative knowledge graph that supports entities, properties, values, ranks, references, and temporal qualifiers (Vrandecic and Krotzsch, 2014). This makes it suitable for checking whether a claim such as `(United Kingdom, head_of_government, Boris Johnson)` is still current. Unlike free text, Wikidata can represent start and end times for many roles, which is essential for distinguishing historical truth from current truth.

For text analytics, BERT provides a strong basis for named entity recognition and claim component extraction because it uses contextual bidirectional representations (Devlin et al., 2019). SketchEngine supports corpus linguistic analysis through concordances and word sketches, making it useful for discovering temporal markers such as `as of`, `currently`, `former`, `since`, and `until` (Kilgarriff et al., 2014). Weka provides a standard workbench for data mining classification experiments and reproducible evaluation (Hall et al., 2009). CRISP-DM supplies the overall project methodology by organising the work into business understanding, data understanding, preparation, modelling, evaluation, and deployment planning (Chapman et al., 2000).

The project is therefore grounded in established methods but addresses a specific gap: detecting when a retrieved answer is not wrong historically, but wrong for the user's current temporal context.
""",
    ),
    (
        "4. Critical Analysis of Existing Solutions",
        """Page allocation: 1 page.

The first alternative is to refresh the whole RAG index frequently. This is attractive because fresh retrieval reduces the chance of stale answers. However, it is expensive for large corpora, difficult when documents require licensing or manual curation, and incomplete for temporal reasoning. Even a frequently refreshed index may contain historical statements alongside current statements. Refreshing therefore helps but does not solve the problem of recognising whether a specific retrieved claim is current. This approach is rejected as the sole solution because it manages data freshness at corpus level rather than claim level.

The second alternative is to rely on a stronger language model to infer whether an answer is outdated. This may work for high-profile facts, but it is not reproducible enough for a data mining assignment and risks replacing one black-box judgement with another. Large models may have hidden cut-off dates, may hallucinate current facts, and may not expose which relation or evidence caused a staleness decision. This approach is rejected as the main method because the project needs transparent features, measurable evaluation, and Weka-compatible classification.

The third alternative is to use only Wikidata lookup without RAG. This would be accurate for many entity-relation facts, but it would no longer evaluate RAG temporal drift. It would also fail for facts not cleanly represented as direct Wikidata properties, for ambiguous office-holder roles, and for natural-language answers that require contextual extraction. This approach is rejected because the research question concerns outdated knowledge in RAG systems, not knowledge graph question answering alone.

The proposed approach is preferable because it combines the strengths of all three alternatives while addressing their weaknesses. RAG provides realistic retrieved evidence; claim extraction makes the answer inspectable; Wikidata verification supplies current structured truth; temporal feature detection recognises time-sensitive language; and Weka classification creates an interpretable data mining experiment. The design is modest enough to implement in a six-month student project but still novel because it evaluates temporal drift at claim level.

The main limitation of the proposed approach is coverage. Some facts do not map neatly to Wikidata, and rule-based claim extraction may fail on complex generated answers. The methodology therefore starts with a controlled pilot and then scales cautiously to TimeQA examples where entity and relation structure is available. This makes the project feasible while keeping a clear path to improvement through BERT NER and relation-specific SPARQL templates.
""",
    ),
    (
        "5. Pilot Study",
        """Page allocation: 2 pages.

The pilot study implements a small end-to-end version of the proposed RAG Temporal Drift Detector. The purpose is to demonstrate feasibility before attempting a larger TimeQA experiment. The expanded pilot uses 60 manually curated time-sensitive question-answer pairs: 30 stale and 30 not-stale. Each row contains a question, a main entity, a relation, an answer expected from a January 2022 Wikipedia corpus, a current answer verified from Wikidata or an official source, a label, and source notes. The stale examples include changed political offices, organisation leadership, and sports title holders; the not-stale examples include stable CEOs and continuing office holders, including harder controls whose questions contain words such as `current`, `currently`, or `today`.

The pilot dataset is stored in `data/pilot_temporal_drift_qa.csv` and `data/pilot_temporal_drift_qa.jsonl`. A validation script checks that there are at least 30 rows, that identifiers are contiguous, that all required fields are present, that labels are valid, and that `stale` corresponds to a mismatch between the 2022 answer and current answer after normalisation. The validation output was: `Validated 60 rows: 30 stale, 30 not_stale`. This balanced design supports precision, recall, and F1 evaluation while remaining small enough for manual inspection.

For the baseline RAG system, the pilot builds a small 2022-style corpus from the curated rows. Each document is a short stale evidence sentence, for example: `As of January 2022, Boris Johnson was the answer to the question: Who is the Prime Minister of the United Kingdom.` The system tokenises documents, builds a TF-IDF index, retrieves the highest-scoring document for each question, and extracts the answer span using a transparent rule. This is not intended to replace a real Wikipedia index; it is a controlled feasibility proxy. In the full study, the same interface will point to chunks extracted from a January 2022 English Wikipedia dump and optionally to the Hugging Face Qdrant Wikipedia snapshot for scalable retrieval comparison.

Claim extraction converts each baseline answer into an entity-relation-value triple. For example, the answer `Boris Johnson` to the UK prime minister question becomes `(United Kingdom, head_of_government, Boris Johnson)`. In the pilot, the entity and relation are taken from dataset metadata and the value is extracted from the retrieved answer. This rule-based method is appropriate for the controlled pilot because the questions are relation-centred. The planned extension is BERT NER, which will identify candidate PERSON, ORG, and GPE spans in less controlled RAG outputs.

Temporal detection then computes features from the question, retrieved evidence, and relation type. The features include explicit year, date phrase, recency marker, past-tense marker, temporal keyword count, and whether the relation is time-sensitive. This stage produced `outputs/claims_temporal_features.csv`. An example row for the UK prime minister question has `has_explicit_year=true`, `has_date_phrase=true`, `has_past_tense_marker=true`, and `time_sensitive_relation=true`. This confirms that the system can transform unstructured answer text into data mining features.

Verification compares the extracted claim value with the current truth value. In the pilot this uses the curated `current_answer` field as an offline Wikidata-style truth layer, allowing the pipeline to run without network access. In the full experiment, this will be replaced by SPARQL queries to Wikidata using direct properties such as head of government, head of state, chief executive, and relation-specific office-holder queries with temporal qualifiers. The verification output marks claims as `verified_current` or `contradicted_current` and assigns a confidence score.

Staleness scoring combines answer mismatch, temporal signal, time-sensitive relation type, and verification confidence. The rule gives most weight to answer mismatch because a contradicted current fact is the strongest evidence of staleness. The threshold is 0.55: scores at or above this value are classified as stale. The pilot then exports Weka-compatible ARFF features and applies a transparent classifier-style decision rule. The baseline RAG-only system is treated as predicting `not_stale` for all answers because it has no temporal drift detector.

The pilot evaluation shows a clear improvement. Baseline RAG-only achieved accuracy 0.5000, stale precision 0.0000, stale recall 0.0000, and stale F1 0.0000. RAG plus staleness detector achieved accuracy 1.0000, stale precision 1.0000, stale recall 1.0000, and stale F1 1.0000 on the controlled dataset. These values should not be overclaimed as final generalisation results. The labels are derived from curated current-truth mismatches, so the perfect detector score mainly shows that the full pipeline is technically viable. A larger TimeQA-derived experiment with noisier retrieval, aliases, partial matches, and ambiguous verification cases is required before making a stronger performance claim.

Two findings surprised the pilot design. First, many questions did not contain explicit words such as `current` or `today`, yet were still temporally sensitive. `Who is the Prime Minister of the United Kingdom?` is a current-office question even without a recency word. This means the classifier must include relation type, not just temporal keywords. Second, some facts do not map neatly to a single current property. The Twitter/X leadership row became ambiguous after Linda Yaccarino stepped down in July 2025, which showed that company leadership may require manual notes or relation-specific verification. These findings improve the research plan by adding relation-aware SPARQL templates and a manual ambiguity flag for problematic entities.
""",
    ),
    (
        "6. Programme and Methodology",
        """Page allocation: 2 pages.

The six-month project will follow CRISP-DM because it is a recognised methodology for data mining projects and fits the assessment requirement. The business understanding phase defines the problem as temporal risk in RAG answers: users may receive answers that are grounded in retrieved evidence but no longer current. The project goal is to detect stale claims rather than to build a new large language model. Success criteria are measurable: improved stale F1 compared with baseline RAG, interpretable features, documented error analysis, and reproducible scripts.

The data understanding phase will examine four sources. The first is the provided Hugging Face `EmergentMethods/en_qdrant_wikipedia` dataset, which documents a Qdrant Wikipedia snapshot with BM25 and SPLADE sparse embeddings. The second is a frozen January 2022 English Wikipedia dump, used as the deliberately stale corpus. The third is TimeQA, used to sample time-sensitive question structures and expand beyond the custom pilot. The fourth is Wikidata, used as the current structured verification source. Data profiling will record question types, relation types, answer aliases, temporal expressions, and Wikidata property coverage.

The data preparation phase will clean and chunk the stale corpus, normalise answers, create metadata fields, and construct feature tables. The pilot data is already available in CSV and JSONL. For the larger experiment, a focused subset of Wikipedia pages will be extracted for TimeQA entities to avoid unnecessary processing of the full dump. Each chunk will store article title, entity, corpus date, text, and source URL. The output of this phase will be a reproducible data folder and a documented schema.

The modelling phase has four components. First, baseline RAG will use TF-IDF retrieval and simple answer extraction. This baseline is transparent and appropriate for comparison. Second, claim extraction will use rule-based templates for the pilot and BERT NER for the extension. Third, temporal detection will use keyword, date, tense, and relation features. SketchEngine will be used to explore concordances and word sketches for phrases such as `as of`, `currently`, `former`, `since`, and `until`; exported frequencies will refine the feature set. Fourth, staleness classification will use Weka. The initial classifiers will be ZeroR, Logistic Regression, and J48. ZeroR gives a sanity baseline, Logistic Regression gives interpretable feature weights, and J48 gives readable decision rules.

The evaluation phase will compare baseline RAG against RAG plus staleness detection. Metrics will be accuracy, precision, recall, and F1-score, with `stale` as the positive class. Additional analysis will include confusion matrices, error categories, and examples of false positives and false negatives. The primary acceptance criterion is improved stale F1 over baseline RAG. A secondary criterion is interpretability: the report must explain which features caused a stale decision.

The deployment phase is limited to research packaging. The final deliverables will be a report, pilot dataset, Python scripts, generated outputs, Weka ARFF file, and run guide. The system will not be deployed publicly, but it will be runnable locally by a marker or peer reviewer. This is appropriate for a six-month university proposal.

Stakeholders include RAG system developers, university information service users, librarians, and researchers evaluating temporal QA systems. User contribution will be represented through realistic question scenarios and a small qualitative review of flagged answers: a human reviewer will inspect whether the detector explanation is understandable and whether the stale warning is useful.

The main risks are manageable. Risk 1 is dataset scale: full Wikipedia and Qdrant snapshots are large. Mitigation: use a focused 2022 Wikipedia subset for experiments and keep Qdrant as an optional scalable comparison. Risk 2 is Wikidata property coverage. Mitigation: implement relation-specific SPARQL templates and manual ambiguity notes. Risk 3 is overfitting on the small pilot. Mitigation: report the pilot as feasibility only and evaluate larger TimeQA samples. Risk 4 is claim extraction failure on complex answers. Mitigation: begin with rule-based extraction, then add BERT NER and error categories. Risk 5 is Weka instability on small data. Mitigation: compare ZeroR, Logistic, and J48, and interpret Weka results cautiously. Risk 6 is report scope creep. Mitigation: keep the research question focused on stale claim detection, not full RAG generation quality.

Milestones are: month 1 dataset finalisation and literature review; month 2 baseline RAG and pilot validation; month 3 claim extraction and temporal feature design; month 4 Wikidata verification and scoring; month 5 Weka classification and evaluation; month 6 report writing, error analysis, and final packaging. Deliverables are aligned with these milestones and shown in the workplan diagram.
""",
    ),
    (
        "7. Workplan Diagram",
        """Page allocation: 1 page.

Six-month Gantt chart for the proposed research project.

| Work package | Month 1 | Month 2 | Month 3 | Month 4 | Month 5 | Month 6 | Deliverable |
|---|---|---|---|---|---|---|---|
| WP1 Literature review and problem definition | X | X |  |  |  |  | Refined hypothesis and annotated bibliography |
| WP2 Dataset acquisition and schema design | X | X |  |  |  |  | Pilot dataset, data schema, source log |
| WP3 Baseline RAG implementation |  | X | X |  |  |  | TF-IDF retrieval and answer extraction output |
| WP4 Claim extraction and temporal feature engineering |  |  | X | X |  |  | Extracted claims and temporal feature table |
| WP5 Wikidata verification and staleness scoring |  |  |  | X | X |  | Verification results and staleness scores |
| WP6 Weka classification and evaluation |  |  |  |  | X | X | ARFF file, Weka results, metrics table |
| WP7 Error analysis and report writing |  |  |  |  | X | X | Final proposal report and appendix |

Milestone M1 at the end of month 1: dataset sources confirmed and research question fixed. M2 at the end of month 2: pilot dataset validated and baseline corpus prepared. M3 at the end of month 3: baseline RAG produces answer outputs. M4 at the end of month 4: extracted claims and temporal features generated. M5 at the end of month 5: verification, scoring, and Weka classification complete. M6 at the end of month 6: final report, appendix, run guide, and reproducibility package complete.

Dependencies are sequential but partly overlapping. Dataset preparation must precede retrieval experiments; claim extraction depends on baseline outputs; verification depends on extracted claims; Weka classification depends on feature and score tables. Report drafting starts early but final writing follows evaluation so that the pilot study contains real outputs rather than a hypothetical design.
""",
    ),
    (
        "8. References",
        """Page allocation: 1 page.

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C. and Wirth, R. (2000). CRISP-DM 1.0: Step-by-step data mining guide. SPSS. https://www.the-modeling-agency.com/crisp-dm.pdf

Chen, J., Lin, H., Han, X. and Sun, L. (2023). Benchmarking Large Language Models in Retrieval-Augmented Generation. arXiv:2309.01431. https://arxiv.org/abs/2309.01431

Chen, W., Wang, X. and Wang, W. Y. (2021). A Dataset for Answering Time-Sensitive Questions. NeurIPS 2021 Datasets and Benchmarks Track. arXiv:2108.06314. https://arxiv.org/abs/2108.06314

Devlin, J., Chang, M.-W., Lee, K. and Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. Proceedings of NAACL-HLT 2019, pp. 4171-4186. https://aclanthology.org/N19-1423/

Emergent Methods (2025). Wikipedia English Embeddings Dataset (Qdrant Snapshot). Hugging Face dataset. https://huggingface.co/datasets/EmergentMethods/en_qdrant_wikipedia

Hall, M., Frank, E., Holmes, G., Pfahringer, B., Reutemann, P. and Witten, I. H. (2009). The WEKA data mining software: an update. ACM SIGKDD Explorations Newsletter, 11(1), 10-18. https://doi.org/10.1145/1656274.1656278

Kilgarriff, A., Baisa, V., Busta, J., Jakubicek, M., Kovar, V., Michelfeit, J., Rychly, P. and Suchomel, V. (2014). The Sketch Engine: ten years on. Lexicography, 1, 7-36. https://doi.org/10.1007/s40607-014-0009-9

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Kuttler, H., Lewis, M., Yih, W.-t., Rocktaschel, T., Riedel, S. and Kiela, D. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. https://arxiv.org/abs/2005.11401

Liska, A., Kocisky, T., Gribovskaya, E., Terber, T., Shutova, E. and Glaese, A. (2022). StreamingQA: A Benchmark for Adaptation to New Knowledge over Time in Question Answering Models. ICML 2022, PMLR. https://proceedings.mlr.press/v162/liska22a.html

Vrandecic, D. and Krotzsch, M. (2014). Wikidata: a free collaborative knowledgebase. Communications of the ACM, 57(10), 78-85. https://cacm.acm.org/research/wikidata/

Vu, T., Iyyer, M., Wang, X., Constant, N., Wei, J., Wei, J., Tar, C., Sung, Y.-H., Zhou, D., Le, Q. and Luong, T. (2023). FreshLLMs: Refreshing Large Language Models with Search Engine Augmentation. arXiv:2310.03214. https://arxiv.org/abs/2310.03214
""",
    ),
    (
        "9. Appendix",
        """Page allocation: 3 pages.

Appendix A: AI and data mining tools used in the pilot study.

The pilot study used Python scripts written in the project workspace to validate the dataset, run baseline retrieval, extract claims, detect temporal features, verify claims, score staleness, export Weka features, and evaluate results. The key files are `scripts/validate_pilot_dataset.py`, `scripts/run_parts2_4_pipeline.py`, and `scripts/run_parts5_8_pipeline.py`. The tools used were TF-IDF retrieval, rule-based claim extraction, rule-based temporal expression detection, Wikidata-style verification, Weka ARFF export, and classifier-style evaluation.

Example pilot prompt: `Create a 60-row pilot dataset for detecting temporal drift in RAG answers. Include question, 2022 answer, current answer, relation type, source link, and stale/not_stale label. Balance stale and not_stale examples, and include harder not-stale controls with current-time wording.`

Example pilot result: the dataset was saved as CSV and JSONL with 60 rows. Validation output: `Validated 60 rows: 30 stale, 30 not_stale`.

Example experiment prompt: `Implement a simple TF-IDF RAG baseline, extract entity-relation-value claims, compute temporal features, verify current truth, score staleness, export Weka ARFF, and report accuracy, precision, recall, and F1.`

Example pilot outputs:

| System | Accuracy | Precision stale | Recall stale | F1 stale |
|---|---:|---:|---:|---:|
| baseline_rag_only | 0.5000 | 0.0000 | 0.0000 | 0.0000 |
| rag_plus_staleness_detector | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

Appendix B: AI tools used for background research.

GenAI was used to help identify relevant areas of literature and to organise the research context. The final references were checked against external academic or dataset pages. Search queries included:

`Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks paper Lewis 2020`

`TimeQA A Dataset for Answering Time-Sensitive Questions arxiv`

`FreshLLMs current knowledge factuality search engine augmentation`

`The WEKA data mining software an update`

`The Sketch Engine ten years on DOI`

These queries helped locate sources on RAG, temporal QA, BERT, Weka, SketchEngine, Wikidata, and CRISP-DM. The sources were then used to support the Background, Critical Analysis, and Programme and Methodology sections. AI assistance was used for search planning and synthesis, but the proposal's argument, dataset design, and pilot implementation were adapted to the assessment brief and the local project files.

Appendix C: AI tools used for report drafting and presentation.

GenAI was used as a drafting assistant to convert the implemented project into an academic proposal structure. The assessment brief required the headings: Research Hypothesis & Objectives, Importance and Contribution to Knowledge, Background, Critical Analysis of Existing Solutions, Pilot Study, Programme and Methodology, Workplan Diagram, References, and Appendix. The AI assistant was instructed to follow this structure, use academic tone, include CRISP-DM, include BERT, Weka and SketchEngine, include risk analysis, and avoid blog-style writing.

Example drafting prompt: `Using the COMP5840 assessment brief, write a 13-page research proposal for RAG Temporal Drift Detector. Use Arial 11, single spacing, 2cm margins, exact section headings, detailed Pilot Study and Programme and Methodology, and include an appendix documenting AI tool use.`

Example style-improvement prompt: `Revise the pilot study section so it sounds like a research proposal, reports the actual Python outputs, and explains two unexpected findings without overclaiming the small pilot results.`

AI use was documented because the assessment brief marks the Appendix for explaining how data mining and text analytics tools supported pilot work, background research, and report drafting. The AI was not used to fabricate experimental results. The reported metrics come from the generated local output file `outputs/evaluation_metrics.csv`. Current factual claims in the dataset should be rechecked before final submission because temporal facts may change.
""",
    ),
]


RUN_GUIDE = """# Run Guide

This guide runs the local pilot implementation for the RAG Temporal Drift Detector.

## Requirements

- Windows PowerShell
- Python 3.10 or later
- No extra Python packages are required for the pilot scripts.
- Optional: Weka installed locally if you want to run J48 in Weka.

## 1. Open the project folder

```powershell
cd "C:\\Data mining and Text analysis\\RAG Temporal Drift"
```

## 2. Validate the pilot dataset

```powershell
python scripts\\validate_pilot_dataset.py
```

Expected output:

```text
Validated 60 rows: 30 stale, 30 not_stale
```

## 3. Run Parts 2-4

```powershell
python scripts\\run_parts2_4_pipeline.py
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
python scripts\\run_parts5_8_pipeline.py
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
$env:WEKA_JAR = "C:\\path\\to\\weka.jar"
.\\scripts\\run_weka_j48.ps1
```

This writes:

- `outputs/weka_j48_results.txt`

You can also open `outputs/weka_staleness_features.arff` manually in Weka Explorer, set `label` as the class attribute, and run ZeroR, Logistic, and J48 with 10-fold cross-validation.

## 6. Regenerate the Part 9 proposal document

```powershell
python scripts\\generate_part9_report.py
```

This creates:

- `reports/COMP5840_RAG_Temporal_Drift_Proposal.md`
- `reports/COMP5840_RAG_Temporal_Drift_Proposal.docx`
- `docs/run_guide.md`

Open the `.docx`, check the page layout, add your name/student details if required, then export it to PDF for Minerva submission.
"""


def write_markdown() -> None:
    lines = [
        "# RAG Temporal Drift Detector: Detecting Outdated Knowledge in Retrieval-Augmented Generation Systems",
        "",
        "Assessment formatting target: up to 13 pages, single-spaced Arial 11, 2cm margins.",
        "",
    ]
    for index, (heading, body) in enumerate(SECTIONS):
        lines.append(f"## {heading}")
        lines.append("")
        lines.append(body.strip())
        lines.append("")
        if index != len(SECTIONS) - 1:
            lines.append("\\newpage")
            lines.append("")
    MD_PATH.write_text("\n".join(lines), encoding="utf-8")


def set_document_style(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)
    style = document.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1
    style.paragraph_format.space_after = Pt(6)
    for style_name in ["Title", "Heading 1", "Heading 2"]:
        heading_style = document.styles[style_name]
        heading_style.font.name = "Arial"
        heading_style.font.size = Pt(12 if style_name == "Title" else 11)


def add_paragraph(document: Document, text: str) -> None:
    if not text.strip():
        return
    if text.startswith("|") and text.endswith("|"):
        paragraph = document.add_paragraph(text)
        paragraph.style = document.styles["Normal"]
        return
    paragraph = document.add_paragraph(text)
    paragraph.style = document.styles["Normal"]


def write_docx() -> None:
    document = Document()
    set_document_style(document)

    title = document.add_heading(
        "RAG Temporal Drift Detector: Detecting Outdated Knowledge in Retrieval-Augmented Generation Systems",
        level=0,
    )
    title.style.font.name = "Arial"
    title.style.font.size = Pt(14)
    document.add_paragraph("COMP5840M Data Mining and Text Analytics - Research Project Proposal")
    document.add_paragraph("Formatting target: up to 13 pages, Arial 11, single-spaced, 2cm margins.")

    for section_index, (heading, body) in enumerate(SECTIONS):
        if section_index > 0:
            document.add_page_break()
        document.add_heading(heading, level=1)
        for block in body.strip().split("\n\n"):
            for line in block.splitlines():
                add_paragraph(document, line)
            if block.startswith("|"):
                document.add_paragraph("")

    document.save(DOCX_PATH)


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    write_markdown()
    write_docx()
    GUIDE_PATH.write_text(RUN_GUIDE, encoding="utf-8")
    print(f"Wrote {MD_PATH.relative_to(ROOT)}")
    print(f"Wrote {DOCX_PATH.relative_to(ROOT)}")
    print(f"Wrote {GUIDE_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
