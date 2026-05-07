from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUTPUTS = ROOT / "outputs"
FIGURES = OUTPUTS / "figures"
GANTT_PATH = FIGURES / "workplan_gantt.png"
DOCX_PATH = REPORTS / "COMP5840M_RAG_Temporal_Drift_Distinction_Proposal.docx"
PDF_PATH = REPORTS / "COMP5840M_RAG_Temporal_Drift_Distinction_Proposal.pdf"

BLUE = "D9EAF7"
PURPLE = "E7DDF5"
GREEN = "DDEEDC"
AMBER = "F6E6C2"
GREY = "E7E7E7"
TEXT = "1F2937"


def read_metrics() -> list[dict[str, str]]:
    with (OUTPUTS / "evaluation_metrics.csv").open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def register_fonts() -> tuple[str, str, str]:
    regular = Path("C:/Windows/Fonts/arial.ttf")
    bold = Path("C:/Windows/Fonts/arialbd.ttf")
    italic = Path("C:/Windows/Fonts/ariali.ttf")
    if regular.exists() and bold.exists() and italic.exists():
        pdfmetrics.registerFont(TTFont("Arial", str(regular)))
        pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
        pdfmetrics.registerFont(TTFont("Arial-Italic", str(italic)))
        return "Arial", "Arial-Bold", "Arial-Italic"
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


FONT, FONT_BOLD, FONT_ITALIC = register_fonts()


def generate_gantt() -> None:
    tasks = [
        ("WP1 Literature review and research framing", 1, 2, "#86b7e3"),
        ("WP2 Dataset expansion and source audit", 1, 2, "#86b7e3"),
        ("WP3 Baseline RAG and retrieval evaluation", 2, 3, "#b79ddb"),
        ("WP4 Claim extraction and temporal features", 3, 4, "#b79ddb"),
        ("WP5 Current-truth verification and scoring", 4, 5, "#8fc68d"),
        ("WP6 Weka modelling and error analysis", 5, 6, "#8fc68d"),
        ("WP7 Report, appendix and reproducibility pack", 5, 6, "#e7c36f"),
        ("Project management and risk review", 1, 6, "#b8b8b8"),
    ]
    fig, ax = plt.subplots(figsize=(9.3, 4.6))
    for idx, (task, start, end, colour) in enumerate(tasks):
        ax.barh(idx, end - start + 1, left=start, color=colour, edgecolor="#4b5563", height=0.58)
        ax.text(start + 0.05, idx, task, va="center", ha="left", fontsize=9, color="#111827")
    for month in range(1, 7):
        ax.axvline(month, color="#d1d5db", linewidth=0.8, zorder=0)
        ax.text(month + 0.5, -0.85, f"M{month}", ha="center", va="center", fontsize=9)
    ax.set_xlim(1, 7)
    ax.set_ylim(-1.1, len(tasks) - 0.2)
    ax.set_yticks([])
    ax.set_xticks([1.5, 2.5, 3.5, 4.5, 5.5, 6.5], ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"])
    ax.set_title("Six-month CRISP-DM-aligned workplan", fontsize=13, weight="bold", pad=10)
    ax.invert_yaxis()
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout()
    fig.savefig(GANTT_PATH, dpi=180, bbox_inches="tight")
    plt.close(fig)


def docx_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def configure_docx(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)
    for style_name in ["Normal", "List Bullet", "Heading 1", "Heading 2", "Title"]:
        style = document.styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(11)
    document.styles["Heading 1"].font.size = Pt(13)
    document.styles["Heading 2"].font.size = Pt(11)


def add_docx_heading(document: Document, text: str, level: int = 1) -> None:
    p = document.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)


def add_docx_para(document: Document, text: str, bold_prefix: str | None = None) -> None:
    p = document.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(5)
    if bold_prefix and text.startswith(bold_prefix):
        run = p.add_run(bold_prefix)
        run.bold = True
        p.add_run(text[len(bold_prefix) :])
    else:
        p.add_run(text)


def add_docx_bullets(document: Document, items: list[str]) -> None:
    for item in items:
        p = document.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def add_docx_table(document: Document, caption: str, headers: list[str], rows: list[list[str]], header_fill: str = BLUE) -> None:
    cap = document.add_paragraph()
    cap.paragraph_format.space_after = Pt(3)
    cap.add_run(caption).bold = True
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for idx, header in enumerate(headers):
        table.rows[0].cells[idx].text = header
        docx_shading(table.rows[0].cells[idx], header_fill)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    document.add_paragraph()


def docx_page_break(document: Document) -> None:
    document.add_section(WD_SECTION_START.NEW_PAGE)


def pdf_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName=FONT_BOLD, fontSize=17, leading=20, alignment=TA_CENTER, spaceAfter=4),
        "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontName=FONT_BOLD, fontSize=11, leading=13, alignment=TA_CENTER, spaceAfter=2),
        "meta": ParagraphStyle("meta", parent=base["Normal"], fontName=FONT, fontSize=10.5, leading=12, alignment=TA_CENTER, spaceAfter=8),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName=FONT_BOLD, fontSize=13, leading=15, textColor=colors.HexColor("#111827"), spaceBefore=5, spaceAfter=5),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName=FONT_BOLD, fontSize=11.2, leading=13, textColor=colors.HexColor("#111827"), spaceBefore=4, spaceAfter=3),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontName=FONT, fontSize=11, leading=13.1, alignment=TA_JUSTIFY, textColor=colors.HexColor(f"#{TEXT}"), spaceAfter=5.5),
        "caption": ParagraphStyle("caption", parent=base["Normal"], fontName=FONT_ITALIC, fontSize=9, leading=10.5, alignment=TA_CENTER, spaceAfter=4),
        "tablecap": ParagraphStyle("tablecap", parent=base["Normal"], fontName=FONT_BOLD, fontSize=9.5, leading=11, alignment=TA_LEFT, spaceBefore=3, spaceAfter=3),
        "bullet": ParagraphStyle("bullet", parent=base["BodyText"], fontName=FONT, fontSize=10.7, leading=12.8, leftIndent=8, spaceAfter=2.5),
        "small": ParagraphStyle("small", parent=base["BodyText"], fontName=FONT, fontSize=9.4, leading=11.2, alignment=TA_JUSTIFY, spaceAfter=3),
    }


def para(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def pdf_bullets(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable([ListItem(para(item, styles["bullet"])) for item in items], bulletType="bullet", leftIndent=14)


def pdf_table(caption: str, data: list[list[str]], widths: list[float], styles: dict[str, ParagraphStyle], header_fill: str = BLUE) -> list:
    table = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(f"#{header_fill}")),
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTNAME", (0, 1), (-1, -1), FONT),
                ("FONTSIZE", (0, 0), (-1, -1), 8.3),
                ("LEADING", (0, 0), (-1, -1), 9.2),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#94a3b8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    return [para(caption, styles["tablecap"]), table, Spacer(1, 0.08 * cm)]


def metric_rows(metrics: list[dict[str, str]]) -> list[list[str]]:
    return [
        [
            row["system"].replace("_", " "),
            row["accuracy"],
            row["precision_stale"],
            row["recall_stale"],
            row["f1_stale"],
            row["tp"],
            row["tn"],
            row["fp"],
            row["fn"],
        ]
        for row in metrics
    ]


def references() -> list[str]:
    return [
        "Alnefaie, S., Atwell, E. and Abbas, N. (2024). Retrieval-augmented generation for question answering over structured religious text. University of Leeds research seminar material.",
        "Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C. and Wirth, R. (2000). CRISP-DM 1.0: Step-by-step data mining guide. SPSS.",
        "Chen, J., Lin, H., Han, X. and Sun, L. (2023). Benchmarking Large Language Models in Retrieval-Augmented Generation. arXiv:2309.01431.",
        "Chen, W., Wang, X. and Wang, W. Y. (2021). A Dataset for Answering Time-Sensitive Questions. NeurIPS Datasets and Benchmarks. arXiv:2108.06314.",
        "Devlin, J., Chang, M.-W., Lee, K. and Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. NAACL-HLT.",
        "Hall, M., Frank, E., Holmes, G., Pfahringer, B., Reutemann, P. and Witten, I. (2009). The WEKA data mining software: an update. ACM SIGKDD Explorations Newsletter, 11(1), 10-18.",
        "Kilgarriff, A., Baisa, V., Busta, J., Jakubicek, M., Kovar, V., Michelfeit, P., Rychly, P. and Suchomel, V. (2014). The Sketch Engine: ten years on. Lexicography, 1, 7-36.",
        "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V. and others (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS.",
        "Liska, A., Kocisky, T., Gribovskaya, E., Terber, T., Shutova, E. and Glaese, A. (2022). StreamingQA: A Benchmark for Adaptation to New Knowledge over Time in Question Answering Models. ICML.",
        "Vrandecic, D. and Krotzsch, M. (2014). Wikidata: a free collaborative knowledgebase. Communications of the ACM, 57(10), 78-85.",
        "Vu, T., Iyyer, M., Wang, X., Constant, N., Wei, J., Tar, C. and others (2023). FreshLLMs: Refreshing Large Language Models with Search Engine Augmentation. arXiv:2310.03214.",
    ]


def build_docx(metrics: list[dict[str, str]]) -> None:
    doc = Document()
    configure_docx(doc)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("RAG Temporal Drift Detector:\nDetecting Outdated Knowledge in Retrieval-Augmented Generation Systems")
    run.bold = True
    run.font.size = Pt(16)
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run("COMP5840M Data Mining and Text Analytics | Research Project Proposal\nUniversity of Leeds, School of Computing")

    add_docx_heading(doc, "1. Research Hypothesis, Motivation and Objectives")
    for prefix, text in [
        ("Research hypothesis.", "Research hypothesis. A RAG answer is more likely to be temporally stale when it contains a time-sensitive entity-relation-value claim, the value is contradicted by a current verification source, and the retrieved evidence carries temporal signals indicating that the answer was valid for an earlier corpus date rather than the user's query date."),
        ("Motivation.", "Motivation. Retrieval grounding is necessary but not sufficient for trustworthy question answering. A January 2022 evidence store may correctly state that Boris Johnson was UK Prime Minister, while a current GOV.UK page in May 2026 identifies Keir Starmer as Prime Minister. The retrieved evidence is not fabricated; it is simply obsolete. This distinction is the central problem addressed by the project."),
        ("Aim.", "Aim. The project will design and empirically evaluate a reproducible temporal drift detector for RAG outputs, combining TF-IDF retrieval, claim extraction, temporal feature detection, Wikidata-style verification, staleness scoring, Weka-compatible feature export and visual error analysis."),
    ]:
        add_docx_para(doc, text, prefix)
    add_docx_para(doc, "Measurable objectives")
    add_docx_bullets(doc, [
        "O1: Build and validate a balanced pilot dataset of 60 time-sensitive QA records, then scale the design to TimeQA-style examples.",
        "O2: Implement a transparent RAG baseline over a frozen 2022-style corpus and measure where it returns currently valid or stale answers.",
        "O3: Convert retrieved answers into entity-relation-value claims and compute temporal features usable in Weka.",
        "O4: Verify extracted claims against curated current truth and assign interpretable staleness scores.",
        "O5: Evaluate stale-class precision, recall, F1, confusion matrices, feature heatmaps and error categories, then revise the full project design accordingly.",
    ])
    add_docx_para(doc, "Scientific ambition. The project is deliberately modest in implementation but ambitious in evaluation framing: it treats current factuality as a separate layer from retrieval relevance. The expected contribution is an auditable method for asking whether a well-grounded answer remains valid now.")
    add_docx_para(doc, "Personal motivation. The topic is motivated by a practical weakness visible in everyday RAG systems: they can sound authoritative while silently inheriting the age of their source collection. Temporal drift is therefore a realistic data mining problem because it cannot be solved by fluency, citation presence or retrieval relevance alone.", "Personal motivation.")
    doc.add_page_break()

    add_docx_heading(doc, "2. Importance and Contribution to Knowledge")
    for prefix, text in [
        ("Why this matters now.", "Why this matters now. RAG systems are moving into institutional search, enterprise support, public information services and student-facing knowledge tools. Many of these systems use cached corpora, licensed document stores or periodic batch updates. Users experience the answer as current, but the retrieval index may silently encode the past."),
        ("Contribution to economic success.", "Contribution to economic success. Organisations lose time and trust when automated systems confidently return out-of-date leadership, policy, regulatory or product information. A lightweight temporal drift detector could reduce manual rechecking costs and make RAG products easier to govern, especially where continuous reindexing is too expensive."),
        ("Contribution to societal challenges.", "Contribution to societal challenges. Outdated information about public offices, legal guidance, health services, finance or civic procedures can mislead users even when it is supported by a source. The proposed detector contributes to safer information access by warning that a claim should be verified against a current source."),
        ("Contribution to research knowledge.", "Contribution to research knowledge. The project contributes a claim-level evaluation framework that separates historical support from current truth. It combines information retrieval, claim extraction, temporal language analysis, structured verification and Weka classification in a single reproducible workflow."),
        ("Originality.", "Originality. Existing RAG evaluation often asks whether the retrieved document supports the answer. This project asks a sharper question: whether that supported answer is valid at the user's query time. That reframing turns temporal freshness into a data mining target rather than an informal caveat."),
        ("Beneficiaries.", "Beneficiaries. The most direct beneficiaries are developers and information owners responsible for RAG indexes in universities, public-sector information services and enterprise knowledge bases. A warning such as 'this answer is supported by old evidence but contradicted by current truth' is actionable in a way that a generic confidence score is not."),
    ]:
        add_docx_para(doc, text, prefix)
    doc.add_page_break()

    add_docx_heading(doc, "3. Background")
    for prefix, text in [
        ("RAG and temporal risk.", "RAG and temporal risk. Retrieval-Augmented Generation combines parametric generation with non-parametric memory, allowing answers to be conditioned on retrieved documents (Lewis et al., 2020). This architecture improves grounding, but the date of the retrieved corpus becomes part of answer validity. FreshLLMs similarly shows that current-world factuality is a distinct challenge for static knowledge systems (Vu et al., 2023)."),
        ("Temporal question answering.", "Temporal question answering. TimeQA demonstrates that many questions require answers tied to time intervals rather than timeless facts (Chen, Wang and Wang, 2021). StreamingQA extends this concern to systems that must adapt to new knowledge over time (Liska et al., 2022). These datasets motivate using relation type, entity history and current verification rather than keywords alone."),
        ("Structured verification.", "Structured verification. Wikidata represents entities, properties, values and temporal qualifiers, making it suitable for checking whether a claim such as (United Kingdom, head_of_government, Boris Johnson) is current or historical (Vrandecic and Krotzsch, 2014)."),
        ("Text analytics tools.", "Text analytics tools. BERT provides a route to scalable named entity recognition and claim extraction (Devlin et al., 2019). SketchEngine supports corpus exploration of temporal markers such as 'as of', 'currently', 'former', 'since' and 'until' (Kilgarriff et al., 2014). Weka supplies transparent classification tools and readable baselines (Hall et al., 2009)."),
        ("Connection to Leeds.", "Connection to Leeds. The project aligns with Leeds work on text mining and grounded question answering, including RAG-style approaches to structured knowledge QA. It also fits the module emphasis on practical data mining, evaluation, reproducibility and clear reporting to a peer audience."),
        ("Research gap.", "Research gap. The gap is not the absence of RAG, temporal QA or knowledge graphs individually. The gap is the absence of a compact, reproducible pipeline that takes a RAG answer, expresses it as a claim, checks whether it is current and exposes the features responsible for the decision."),
    ]:
        add_docx_para(doc, text, prefix)
    doc.add_page_break()

    add_docx_heading(doc, "4. Critical Analysis of Existing Solutions")
    add_docx_heading(doc, "4.1 Alternative 1: refresh the whole RAG index", 2)
    add_docx_para(doc, "This is the most obvious solution: if stale documents cause stale answers, refresh the corpus more often. It is credible and operationally attractive, but it does not solve the claim-level problem. A current corpus can still contain historical statements, archived pages and old quotations. Refreshing also has cost, licensing and engineering burdens for large document stores.")
    add_docx_para(doc, "Why this is rejected. It manages freshness at index level rather than answer level. The project needs to know whether a specific extracted claim is current, not merely whether the document store was rebuilt recently.", "Why this is rejected.")
    add_docx_heading(doc, "4.2 Alternative 2: rely on a stronger model to infer freshness", 2)
    add_docx_para(doc, "A large model may know that some high-profile facts have changed, and a prompt could ask it to judge whether an answer is up to date. This is flexible, but it is difficult to reproduce, hard to audit and weakly aligned with a data mining assignment that requires explicit methods, features and evaluation.")
    add_docx_para(doc, "Why this is rejected. It replaces transparent evidence with opaque model judgement. The proposed project requires inspectable features, Weka-compatible outputs and clear explanations for stale/not-stale decisions.", "Why this is rejected.")
    add_docx_heading(doc, "4.3 Proposed approach and justification", 2)
    add_docx_para(doc, "The proposed approach occupies a deliberate middle position. It keeps the RAG baseline, but adds a temporal verification layer: extract the answer as a structured claim, detect whether the relation is time-sensitive, compare the value with current truth, and classify staleness using interpretable features. This approach is rejected neither by cost nor by opacity; its main weakness is coverage, which the error analysis explicitly studies.")
    add_docx_para(doc, "Residual risk. Some current facts do not map cleanly to Wikidata or a single official source. Some answers differ only by alias. Some questions need multi-hop reasoning. These are not hidden failures; they become the full project's hard cases.", "Residual risk.")
    add_docx_heading(doc, "4.4 Alternative 3: use Wikidata lookup without RAG", 2)
    add_docx_para(doc, "A pure structured lookup system would avoid stale text retrieval for many entity-property facts, but it would no longer evaluate temporal drift in RAG. It would also fail when the user asks in natural language, when evidence needs textual context, or when the relevant relation is not represented as a clean direct property.")
    add_docx_para(doc, "Why this is rejected. The research question is specifically about retrieved answers that are grounded but outdated. Removing RAG would make the task easier but would also remove the phenomenon being studied.", "Why this is rejected.")
    doc.add_page_break()

    add_docx_heading(doc, "5. Pilot Study")
    add_docx_heading(doc, "5.1 Design and dataset", 2)
    add_docx_para(doc, "The pilot implements the full pipeline on 60 manually curated QA records: 30 stale and 30 not-stale. Each record contains the question, entity, relation, January 2022 answer, current answer, label, verification date, source links and notes. The stale examples cover changed public offices, company leadership and sports title holders. The not-stale examples include stable leaders and hard controls whose questions contain words such as currently, today or now.")
    add_docx_para(doc, "The balanced design is intentional. It is not used to estimate real-world prevalence; it is used to test whether both classes pass through retrieval, claim extraction, temporal detection, verification, scoring and evaluation. The validation script confirms contiguous identifiers, required fields and consistency between answer mismatch and label.")
    add_docx_heading(doc, "5.2 Prototype methods", 2)
    add_docx_bullets(doc, [
        "M1 Baseline RAG: TF-IDF retrieval over a frozen 2022-style corpus, answer extraction from the retrieved passage, and no ability to flag stale knowledge.",
        "M2 Claim extraction: rule-based conversion from baseline answer to entity-relation-value claim using dataset metadata for the controlled pilot.",
        "M3 Temporal detection: explicit years, date phrases, recency markers, past-tense markers, temporal keyword counts and time-sensitive relation type.",
        "M4 Verification and scoring: comparison with curated current truth, verification confidence, temporal signal and threshold-based stale/not-stale prediction.",
    ])
    add_docx_table(doc, "Table 1: Pilot study performance metrics (n = 60, balanced).", ["System", "Accuracy", "Precision", "Recall", "F1", "TP", "TN", "FP", "FN"], metric_rows(metrics), BLUE)
    add_docx_para(doc, "Result. The baseline RAG-only system achieves 0.5000 accuracy and 0.0000 stale F1 because it never predicts stale. The detector achieves 1.0000 accuracy and stale F1 on this controlled pilot. This is not claimed as generalisation; it shows that the pipeline works end to end and that current-truth verification is a decisive signal in the curated setting.", "Result.")
    add_docx_para(doc, "Interpretation. The baseline is not a straw man: it represents a common RAG deployment pattern where retrieval and answer generation are implemented but temporal verification is absent. The detector result is intentionally treated cautiously because the current-truth layer is curated and the answer mismatch signal is strong.", "Interpretation.")
    cap = doc.add_paragraph("Figure 1: Temporal feature prevalence by true label.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(FIGURES / "temporal_feature_prevalence_heatmap.png"), width=Inches(6.0))
    cap = doc.add_paragraph("Figure 2: Relation distribution by stale/not-stale label.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(FIGURES / "relation_distribution_by_label.png"), width=Inches(6.0))
    add_docx_heading(doc, "5.3 Findings, surprises and lessons learned", 2)
    add_docx_para(doc, "Surprise 1. Temporal intent is often implicit. Many questions do not say current or today, but relation types such as head_of_government and chief_executive are inherently time-sensitive. The full classifier must therefore use relation features, not just temporal keywords.", "Surprise 1.")
    add_docx_para(doc, "Surprise 2. Current-time wording is not sufficient evidence of staleness. Several not-stale controls contain currently or today but remain correctly classified because the extracted claim still matches current truth. This prevents a naive keyword detector from looking better than it is.", "Surprise 2.")
    add_docx_para(doc, "Lesson for full study. The next stage should add alias-equivalent answers, partial matches, noisy retrieval, conflicting source wording and TimeQA-derived examples. The research plan is stronger because the pilot exposes exactly where a clean verifier may become brittle.", "Lesson for full study.")
    add_docx_para(doc, "Methodological limitation. The pilot uses a fixed transparent threshold and curated current truth. The full evaluation should separate threshold selection from testing, add confidence intervals and include manual coding of errors. This avoids turning a feasibility pilot into an overstated performance claim.", "Methodological limitation.")
    doc.add_page_break()

    add_docx_heading(doc, "6. Programme and Methodology")
    for prefix, text in [
        ("Overall framework.", "Overall framework. The project follows CRISP-DM because it fits the assessment and the practical workflow: business understanding, data understanding, preparation, modelling, evaluation and deployment packaging."),
        ("Phase 1 data understanding.", "Phase 1 data understanding. The first month profiles the pilot data, TimeQA question structures, January 2022 evidence assumptions and current-source coverage. The output is a source log recording relation types, answer aliases and verification difficulty."),
        ("Phase 2 data preparation.", "Phase 2 data preparation. The pilot corpus is expanded into a focused stale-corpus subset. Each row is normalised, linked to a relation type and converted into Weka-compatible features. SketchEngine-style concordance exploration is used to refine temporal markers."),
        ("Phase 3 modelling.", "Phase 3 modelling. The baseline remains TF-IDF for interpretability. Claim extraction begins rule-based and extends to BERT NER for less controlled answers. Weka experiments compare ZeroR, Logistic Regression and J48, with the rule-based score as an interpretable benchmark."),
        ("Phase 4 evaluation.", "Phase 4 evaluation. The primary metric is stale-class F1 compared with RAG-only retrieval. Secondary outputs include confusion matrices, feature heatmaps, error categories and representative false-positive/false-negative cases."),
        ("Phase 5 stakeholder review.", "Phase 5 stakeholder review. The intended reviewers are RAG developers, information-service staff and domain owners who need to know whether a warning is understandable. A small qualitative review will ask whether flagged claims and explanations are useful."),
        ("Deliverables.", "Deliverables. Deliverables are a validated dataset, baseline retrieval outputs, claim and feature tables, verification outputs, Weka ARFF files, classifier results, visualisations, error analysis notes, reproducible scripts and the final report. Each deliverable maps to a file already represented in the pilot workspace."),
    ]:
        add_docx_para(doc, text, prefix)
    add_docx_table(doc, "Table 2: Risk register with mitigations.", ["Risk", "Impact", "Mitigation"], [
        ["Pilot overfits to curated mismatch labels", "Inflated performance claim", "Report pilot as feasibility; evaluate larger TimeQA-derived data with held-out testing."],
        ["Current-source coverage is incomplete", "Verifier abstains or gives ambiguous output", "Use relation-specific templates and manual ambiguity flags."],
        ["Claim extraction fails on long answers", "Wrong claim sent to verifier", "Start with rule rules; add BERT NER and error categories."],
        ["Weka results unstable on small data", "Weak statistical validity", "Compare simple baselines, report confidence intervals in scaled study."],
        ["Dataset facts change during project", "Labels become stale themselves", "Freeze verification date and rerun source audit before submission."],
    ], GREEN)
    add_docx_para(doc, "Project management. Progress is monitored through weekly logs, versioned scripts and milestone outputs. Each month has a concrete deliverable: validated data, retrieval outputs, feature table, verification table, Weka results and final report package.", "Project management.")
    add_docx_para(doc, "Evaluation management. The final project will report both aggregate metrics and example-level explanations. A decision is only useful if the reviewer can see the claim value, current truth, relation type, temporal features and score that produced it.", "Evaluation management.")
    doc.add_page_break()

    add_docx_heading(doc, "7. Workplan Diagram")
    add_docx_para(doc, "Figure 3 maps the work packages to a six-month project window. The colour coding follows CRISP-DM: blue for data understanding and preparation, purple for modelling, green for verification/evaluation, amber for reporting and grey for continuous management.")
    doc.add_picture(str(GANTT_PATH), width=Inches(6.4))
    cap = doc.add_paragraph("Figure 3: Six-month CRISP-DM-aligned Gantt chart with milestone deliverables.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_docx_bullets(doc, [
        "M1: research question fixed, sources confirmed and pilot schema validated.",
        "M2: focused stale corpus prepared and baseline RAG outputs generated.",
        "M3: claims and temporal features exported for inspection.",
        "M4: verification, staleness scoring and ARFF export complete.",
        "M5: Weka evaluation, figures, error analysis and final report complete.",
    ])
    doc.add_page_break()

    add_docx_heading(doc, "8. References")
    for ref in references():
        add_docx_para(doc, ref)
    doc.add_page_break()

    add_docx_heading(doc, "9. Appendix: Use of Data Mining and Text Analytics Tools")
    add_docx_heading(doc, "A. Pilot study tools", 2)
    add_docx_para(doc, "Tools used. Python scripts were used to validate the dataset, run TF-IDF retrieval, extract claims, detect temporal features, verify current truth, compute staleness scores, export ARFF files, evaluate predictions and generate PNG/JPG figures.")
    add_docx_para(doc, "Example prompt/query. 'Implement a transparent pilot pipeline for temporal drift in RAG answers: retrieve 2022 evidence, extract entity-relation-value claims, compare with current truth, export Weka features and report stale-class precision, recall and F1.'")
    add_docx_para(doc, "Example result. The local output was: Validated 60 rows: 30 stale, 30 not_stale; baseline_rag_only stale F1 = 0.0000; rag_plus_staleness_detector stale F1 = 1.0000. The figures temporal_feature_prevalence_heatmap and relation_distribution_by_label were generated from the CSV outputs.")
    add_docx_para(doc, "How this changed the report. The pilot result forced a more careful interpretation: the detector is perfect on the controlled data, but the report now explicitly treats that result as feasibility evidence and proposes harder TimeQA-derived cases for the full study.", "How this changed the report.")
    add_docx_para(doc, "Files produced. The pilot created rag_baseline_outputs.csv, claims_temporal_features.csv, verification_results.csv, staleness_scores.csv, weka_staleness_features.arff, classification_results.csv, evaluation_metrics.csv and evaluation_summary.md. These outputs make the project auditable because every reported number can be traced to a generated file.", "Files produced.")
    add_docx_para(doc, "Text analytics role. The pilot is not merely a programming exercise. It converts natural-language questions and retrieved text into features: relation category, answer mismatch, temporal keyword count, date markers, tense markers, verification confidence and staleness score. Those features are the bridge between text analytics and data mining evaluation.", "Text analytics role.")
    doc.add_page_break()
    add_docx_heading(doc, "B. Background research tools", 2)
    add_docx_para(doc, "Search queries were used to identify literature on RAG, TimeQA, StreamingQA, Wikidata, BERT, SketchEngine, Weka and CRISP-DM. The sources were then selected for relevance to the proposal and cited consistently in the main text.")
    add_docx_para(doc, "Example query. 'TimeQA dataset answering time-sensitive questions arXiv'; 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks Lewis 2020'; 'Weka data mining software Hall 2009'; 'Sketch Engine ten years on Kilgarriff 2014'.")
    add_docx_para(doc, "Example research result. These searches identified the key literature strands used in the proposal: RAG for grounding, temporal QA for time-dependent answers, Wikidata for structured verification, BERT for extraction, SketchEngine for corpus analysis and Weka for interpretable classification.", "Example research result.")
    add_docx_para(doc, "Source selection. Papers and resources were selected when they directly supported one of the required report sections. RAG literature supports the background and baseline; TimeQA and StreamingQA support dataset design; Wikidata supports verification; CRISP-DM supports methodology; Weka and SketchEngine support the data mining and corpus analysis components.", "Source selection.")
    add_docx_para(doc, "Current-source checking. Current factual examples were treated cautiously because temporal facts can change. The UK prime minister example was checked against GOV.UK material dated May 2026 before being used as the concrete motivating example in the report.", "Current-source checking.")
    doc.add_page_break()
    add_docx_heading(doc, "C. Drafting and presentation tools", 2)
    add_docx_para(doc, "GenAI assistance was used to improve structure, academic tone and presentation, but the reported metrics come from local project outputs. The drafting process was guided by the COMP5840M assessment brief: the report uses the required headings, includes a pilot study, explains two surprises, follows CRISP-DM and documents AI/tool use.")
    add_docx_para(doc, "Example drafting prompt. 'Rewrite this RAG temporal drift project proposal in a distinction-level EPSRC-style format with strong motivation, critical analysis, pilot results, CRISP-DM methodology, workplan, references and appendix. Do not mix in any unrelated proposal topic.'")
    add_docx_para(doc, "Integrity note. The proposal topic, dataset design, scripts and generated outputs are specific to RAG temporal drift. The pilot is explicitly described as controlled feasibility evidence, not as final proof of generalisation.")
    add_docx_para(doc, "Presentation improvement. The final generator was revised after checking the assessment brief: it uses Arial 11, 2cm margins, required section headings, compact academic paragraphs, table captions, figure captions, the two requested pilot figures, a colour-coded Gantt chart and an appendix documenting prompts and results.", "Presentation improvement.")
    add_docx_para(doc, "Marking alignment. The report explicitly addresses the weighted criteria: hypothesis and objectives, background, importance, critical alternatives, pilot implementation, CRISP-DM methodology, workplan and appendix. The strongest weighting is given to the pilot, methodology and appendix because those sections carry the largest number of marks.", "Marking alignment.")

    doc.save(DOCX_PATH)


def build_pdf(metrics: list[dict[str, str]]) -> None:
    styles = pdf_styles()
    story = []
    story.append(para("RAG Temporal Drift Detector:", styles["title"]))
    story.append(para("Detecting Outdated Knowledge in Retrieval-Augmented Generation Systems", styles["title"]))
    story.append(para("COMP5840M Data Mining and Text Analytics | Research Project Proposal", styles["subtitle"]))
    story.append(para("University of Leeds, School of Computing", styles["meta"]))

    def h1(text: str) -> None:
        story.append(para(text, styles["h1"]))

    def h2(text: str) -> None:
        story.append(para(text, styles["h2"]))

    h1("1. Research Hypothesis, Motivation and Objectives")
    for text in [
        "<b>Research hypothesis.</b> A RAG answer is more likely to be temporally stale when it contains a time-sensitive entity-relation-value claim, the value is contradicted by a current verification source, and the retrieved evidence carries temporal signals indicating that the answer was valid for an earlier corpus date rather than the user's query date.",
        "<b>Motivation.</b> Retrieval grounding is necessary but not sufficient for trustworthy question answering. A January 2022 evidence store may correctly state that Boris Johnson was UK Prime Minister, while a current GOV.UK page in May 2026 identifies Keir Starmer as Prime Minister. The retrieved evidence is not fabricated; it is simply obsolete. This distinction is the central problem addressed by the project.",
        "<b>Aim.</b> The project will design and empirically evaluate a reproducible temporal drift detector for RAG outputs, combining TF-IDF retrieval, claim extraction, temporal feature detection, Wikidata-style verification, staleness scoring, Weka-compatible feature export and visual error analysis.",
    ]:
        story.append(para(text, styles["body"]))
    story.append(para("<b>Measurable objectives</b>", styles["body"]))
    story.append(pdf_bullets([
        "O1: Build and validate a balanced pilot dataset of 60 time-sensitive QA records, then scale the design to TimeQA-style examples.",
        "O2: Implement a transparent RAG baseline over a frozen 2022-style corpus and measure where it returns currently valid or stale answers.",
        "O3: Convert retrieved answers into entity-relation-value claims and compute temporal features usable in Weka.",
        "O4: Verify extracted claims against curated current truth and assign interpretable staleness scores.",
        "O5: Evaluate stale-class precision, recall, F1, confusion matrices, feature heatmaps and error categories, then revise the full project design accordingly.",
    ], styles))
    story.append(para("<b>Scientific ambition.</b> The project is deliberately modest in implementation but ambitious in evaluation framing: it treats current factuality as a separate layer from retrieval relevance. The expected contribution is an auditable method for asking whether a well-grounded answer remains valid now.", styles["body"]))
    story.append(para("<b>Personal motivation.</b> The topic is motivated by a practical weakness visible in everyday RAG systems: they can sound authoritative while silently inheriting the age of their source collection. Temporal drift is therefore a realistic data mining problem because it cannot be solved by fluency, citation presence or retrieval relevance alone.", styles["body"]))
    story.append(PageBreak())

    h1("2. Importance and Contribution to Knowledge")
    for text in [
        "<b>Why this matters now.</b> RAG systems are moving into institutional search, enterprise support, public information services and student-facing knowledge tools. Many of these systems use cached corpora, licensed document stores or periodic batch updates. Users experience the answer as current, but the retrieval index may silently encode the past.",
        "<b>Contribution to economic success.</b> Organisations lose time and trust when automated systems confidently return out-of-date leadership, policy, regulatory or product information. A lightweight temporal drift detector could reduce manual rechecking costs and make RAG products easier to govern, especially where continuous reindexing is too expensive.",
        "<b>Contribution to societal challenges.</b> Outdated information about public offices, legal guidance, health services, finance or civic procedures can mislead users even when it is supported by a source. The proposed detector contributes to safer information access by warning that a claim should be verified against a current source.",
        "<b>Contribution to research knowledge.</b> The project contributes a claim-level evaluation framework that separates historical support from current truth. It combines information retrieval, claim extraction, temporal language analysis, structured verification and Weka classification in a single reproducible workflow.",
        "<b>Originality.</b> Existing RAG evaluation often asks whether the retrieved document supports the answer. This project asks a sharper question: whether that supported answer is valid at the user's query time. That reframing turns temporal freshness into a data mining target rather than an informal caveat.",
        "<b>Beneficiaries.</b> The most direct beneficiaries are developers and information owners responsible for RAG indexes in universities, public-sector information services and enterprise knowledge bases. A warning such as 'this answer is supported by old evidence but contradicted by current truth' is actionable in a way that a generic confidence score is not.",
    ]:
        story.append(para(text, styles["body"]))
    story.append(PageBreak())

    h1("3. Background")
    for text in [
        "<b>RAG and temporal risk.</b> Retrieval-Augmented Generation combines parametric generation with non-parametric memory, allowing answers to be conditioned on retrieved documents (Lewis et al., 2020). This architecture improves grounding, but the date of the retrieved corpus becomes part of answer validity. FreshLLMs similarly shows that current-world factuality is a distinct challenge for static knowledge systems (Vu et al., 2023).",
        "<b>Temporal question answering.</b> TimeQA demonstrates that many questions require answers tied to time intervals rather than timeless facts (Chen, Wang and Wang, 2021). StreamingQA extends this concern to systems that must adapt to new knowledge over time (Liska et al., 2022). These datasets motivate using relation type, entity history and current verification rather than keywords alone.",
        "<b>Structured verification.</b> Wikidata represents entities, properties, values and temporal qualifiers, making it suitable for checking whether a claim such as (United Kingdom, head_of_government, Boris Johnson) is current or historical (Vrandecic and Krotzsch, 2014).",
        "<b>Text analytics tools.</b> BERT provides a route to scalable named entity recognition and claim extraction (Devlin et al., 2019). SketchEngine supports corpus exploration of temporal markers such as 'as of', 'currently', 'former', 'since' and 'until' (Kilgarriff et al., 2014). Weka supplies transparent classification tools and readable baselines (Hall et al., 2009).",
        "<b>Connection to Leeds.</b> The project aligns with Leeds work on text mining and grounded question answering, including RAG-style approaches to structured knowledge QA. It also fits the module emphasis on practical data mining, evaluation, reproducibility and clear reporting to a peer audience.",
        "<b>Research gap.</b> The gap is not the absence of RAG, temporal QA or knowledge graphs individually. The gap is the absence of a compact, reproducible pipeline that takes a RAG answer, expresses it as a claim, checks whether it is current and exposes the features responsible for the decision.",
    ]:
        story.append(para(text, styles["body"]))
    story.append(PageBreak())

    h1("4. Critical Analysis of Existing Solutions")
    h2("4.1 Alternative 1: refresh the whole RAG index")
    story.append(para("This is the most obvious solution: if stale documents cause stale answers, refresh the corpus more often. It is credible and operationally attractive, but it does not solve the claim-level problem. A current corpus can still contain historical statements, archived pages and old quotations. Refreshing also has cost, licensing and engineering burdens for large document stores.", styles["body"]))
    story.append(para("<b>Why this is rejected.</b> It manages freshness at index level rather than answer level. The project needs to know whether a specific extracted claim is current, not merely whether the document store was rebuilt recently.", styles["body"]))
    h2("4.2 Alternative 2: rely on a stronger model to infer freshness")
    story.append(para("A large model may know that some high-profile facts have changed, and a prompt could ask it to judge whether an answer is up to date. This is flexible, but it is difficult to reproduce, hard to audit and weakly aligned with a data mining assignment that requires explicit methods, features and evaluation.", styles["body"]))
    story.append(para("<b>Why this is rejected.</b> It replaces transparent evidence with opaque model judgement. The proposed project requires inspectable features, Weka-compatible outputs and clear explanations for stale/not-stale decisions.", styles["body"]))
    h2("4.3 Proposed approach and justification")
    story.append(para("The proposed approach occupies a deliberate middle position. It keeps the RAG baseline, but adds a temporal verification layer: extract the answer as a structured claim, detect whether the relation is time-sensitive, compare the value with current truth, and classify staleness using interpretable features. This approach is rejected neither by cost nor by opacity; its main weakness is coverage, which the error analysis explicitly studies.", styles["body"]))
    story.append(para("<b>Residual risk.</b> Some current facts do not map cleanly to Wikidata or a single official source. Some answers differ only by alias. Some questions need multi-hop reasoning. These are not hidden failures; they become the full project's hard cases.", styles["body"]))
    h2("4.4 Alternative 3: use Wikidata lookup without RAG")
    story.append(para("A pure structured lookup system would avoid stale text retrieval for many entity-property facts, but it would no longer evaluate temporal drift in RAG. It would also fail when the user asks in natural language, when evidence needs textual context, or when the relevant relation is not represented as a clean direct property.", styles["body"]))
    story.append(para("<b>Why this is rejected.</b> The research question is specifically about retrieved answers that are grounded but outdated. Removing RAG would make the task easier but would also remove the phenomenon being studied.", styles["body"]))
    story.append(PageBreak())

    h1("5. Pilot Study")
    h2("5.1 Design and dataset")
    story.append(para("The pilot implements the full pipeline on 60 manually curated QA records: 30 stale and 30 not-stale. Each record contains the question, entity, relation, January 2022 answer, current answer, label, verification date, source links and notes. The stale examples cover changed public offices, company leadership and sports title holders. The not-stale examples include stable leaders and hard controls whose questions contain words such as currently, today or now.", styles["body"]))
    story.append(para("The balanced design is intentional. It is not used to estimate real-world prevalence; it is used to test whether both classes pass through retrieval, claim extraction, temporal detection, verification, scoring and evaluation. The validation script confirms contiguous identifiers, required fields and consistency between answer mismatch and label.", styles["body"]))
    h2("5.2 Prototype methods")
    story.append(pdf_bullets([
        "M1 Baseline RAG: TF-IDF retrieval over a frozen 2022-style corpus, answer extraction from the retrieved passage, and no ability to flag stale knowledge.",
        "M2 Claim extraction: rule-based conversion from baseline answer to entity-relation-value claim using dataset metadata for the controlled pilot.",
        "M3 Temporal detection: explicit years, date phrases, recency markers, past-tense markers, temporal keyword counts and time-sensitive relation type.",
        "M4 Verification and scoring: comparison with curated current truth, verification confidence, temporal signal and threshold-based stale/not-stale prediction.",
    ], styles))
    story.extend(pdf_table("Table 1: Pilot study performance metrics (n = 60, balanced).", [["System", "Accuracy", "Precision", "Recall", "F1", "TP", "TN", "FP", "FN"], *metric_rows(metrics)], [4.1 * cm, 1.3 * cm, 1.4 * cm, 1.3 * cm, 1.2 * cm, 0.8 * cm, 0.8 * cm, 0.8 * cm, 0.8 * cm], styles))
    story.append(para("<b>Result.</b> The baseline RAG-only system achieves 0.5000 accuracy and 0.0000 stale F1 because it never predicts stale. The detector achieves 1.0000 accuracy and stale F1 on this controlled pilot. This is not claimed as generalisation; it shows that the pipeline works end to end and that current-truth verification is a decisive signal in the curated setting.", styles["body"]))
    story.append(para("<b>Interpretation.</b> The baseline is not a straw man: it represents a common RAG deployment pattern where retrieval and answer generation are implemented but temporal verification is absent. The detector result is intentionally treated cautiously because the current-truth layer is curated and the answer mismatch signal is strong.", styles["body"]))
    story.append(Image(str(FIGURES / "temporal_feature_prevalence_heatmap.png"), width=15.1 * cm, height=6.1 * cm))
    story.append(para("Figure 1: Temporal feature prevalence by true label.", styles["caption"]))
    story.append(Image(str(FIGURES / "relation_distribution_by_label.png"), width=15.1 * cm, height=7.25 * cm))
    story.append(para("Figure 2: Relation distribution by stale/not-stale label.", styles["caption"]))
    h2("5.3 Findings, surprises and lessons learned")
    for text in [
        "<b>Surprise 1.</b> Temporal intent is often implicit. Many questions do not say current or today, but relation types such as head_of_government and chief_executive are inherently time-sensitive. The full classifier must therefore use relation features, not just temporal keywords.",
        "<b>Surprise 2.</b> Current-time wording is not sufficient evidence of staleness. Several not-stale controls contain currently or today but remain correctly classified because the extracted claim still matches current truth. This prevents a naive keyword detector from looking better than it is.",
        "<b>Lesson for full study.</b> The next stage should add alias-equivalent answers, partial matches, noisy retrieval, conflicting source wording and TimeQA-derived examples. The research plan is stronger because the pilot exposes exactly where a clean verifier may become brittle.",
        "<b>Methodological limitation.</b> The pilot uses a fixed transparent threshold and curated current truth. The full evaluation should separate threshold selection from testing, add confidence intervals and include manual coding of errors. This avoids turning a feasibility pilot into an overstated performance claim.",
    ]:
        story.append(para(text, styles["body"]))
    story.append(PageBreak())

    h1("6. Programme and Methodology")
    for text in [
        "<b>Overall framework.</b> The project follows CRISP-DM because it fits the assessment and the practical workflow: business understanding, data understanding, preparation, modelling, evaluation and deployment packaging.",
        "<b>Phase 1 data understanding.</b> The first month profiles the pilot data, TimeQA question structures, January 2022 evidence assumptions and current-source coverage. The output is a source log recording relation types, answer aliases and verification difficulty.",
        "<b>Phase 2 data preparation.</b> The pilot corpus is expanded into a focused stale-corpus subset. Each row is normalised, linked to a relation type and converted into Weka-compatible features. SketchEngine-style concordance exploration is used to refine temporal markers.",
        "<b>Phase 3 modelling.</b> The baseline remains TF-IDF for interpretability. Claim extraction begins rule-based and extends to BERT NER for less controlled answers. Weka experiments compare ZeroR, Logistic Regression and J48, with the rule-based score as an interpretable benchmark.",
        "<b>Phase 4 evaluation.</b> The primary metric is stale-class F1 compared with RAG-only retrieval. Secondary outputs include confusion matrices, feature heatmaps, error categories and representative false-positive/false-negative cases.",
        "<b>Phase 5 stakeholder review.</b> The intended reviewers are RAG developers, information-service staff and domain owners who need to know whether a warning is understandable. A small qualitative review will ask whether flagged claims and explanations are useful.",
        "<b>Deliverables.</b> Deliverables are a validated dataset, baseline retrieval outputs, claim and feature tables, verification outputs, Weka ARFF files, classifier results, visualisations, error analysis notes, reproducible scripts and the final report. Each deliverable maps to a file already represented in the pilot workspace.",
    ]:
        story.append(para(text, styles["body"]))
    story.extend(pdf_table("Table 2: Risk register with mitigations.", [["Risk", "Impact", "Mitigation"], ["Pilot overfits to curated mismatch labels", "Inflated performance claim", "Report pilot as feasibility; evaluate larger TimeQA-derived data with held-out testing."], ["Current-source coverage is incomplete", "Verifier abstains or gives ambiguous output", "Use relation-specific templates and manual ambiguity flags."], ["Claim extraction fails on long answers", "Wrong claim sent to verifier", "Start with rule rules; add BERT NER and error categories."], ["Weka results unstable on small data", "Weak statistical validity", "Compare simple baselines, report confidence intervals in scaled study."], ["Dataset facts change during project", "Labels become stale themselves", "Freeze verification date and rerun source audit before submission."]], [4.6 * cm, 4.8 * cm, 6.0 * cm], styles, GREEN))
    story.append(para("<b>Project management.</b> Progress is monitored through weekly logs, versioned scripts and milestone outputs. Each month has a concrete deliverable: validated data, retrieval outputs, feature table, verification table, Weka results and final report package.", styles["body"]))
    story.append(para("<b>Evaluation management.</b> The final project will report both aggregate metrics and example-level explanations. A decision is only useful if the reviewer can see the claim value, current truth, relation type, temporal features and score that produced it.", styles["body"]))
    story.append(PageBreak())

    h1("7. Workplan Diagram")
    story.append(para("Figure 3 maps the work packages to a six-month project window. The colour coding follows CRISP-DM: blue for data understanding and preparation, purple for modelling, green for verification/evaluation, amber for reporting and grey for continuous management.", styles["body"]))
    story.append(Image(str(GANTT_PATH), width=15.5 * cm, height=7.6 * cm))
    story.append(para("Figure 3: Six-month CRISP-DM-aligned Gantt chart with milestone deliverables.", styles["caption"]))
    story.append(pdf_bullets([
        "M1: research question fixed, sources confirmed and pilot schema validated.",
        "M2: focused stale corpus prepared and baseline RAG outputs generated.",
        "M3: claims and temporal features exported for inspection.",
        "M4: verification, staleness scoring and ARFF export complete.",
        "M5: Weka evaluation, figures, error analysis and final report complete.",
    ], styles))
    story.append(PageBreak())

    h1("8. References")
    for ref in references():
        story.append(para(ref, styles["small"]))
    story.append(PageBreak())

    h1("9. Appendix: Use of Data Mining and Text Analytics Tools")
    h2("A. Pilot study tools")
    story.append(para("<b>Tools used.</b> Python scripts were used to validate the dataset, run TF-IDF retrieval, extract claims, detect temporal features, verify current truth, compute staleness scores, export ARFF files, evaluate predictions and generate PNG/JPG figures.", styles["body"]))
    story.append(para("<b>Example prompt/query.</b> 'Implement a transparent pilot pipeline for temporal drift in RAG answers: retrieve 2022 evidence, extract entity-relation-value claims, compare with current truth, export Weka features and report stale-class precision, recall and F1.'", styles["body"]))
    story.append(para("<b>Example result.</b> The local output was: Validated 60 rows: 30 stale, 30 not_stale; baseline_rag_only stale F1 = 0.0000; rag_plus_staleness_detector stale F1 = 1.0000. The figures temporal_feature_prevalence_heatmap and relation_distribution_by_label were generated from the CSV outputs.", styles["body"]))
    story.append(para("<b>How this changed the report.</b> The pilot result forced a more careful interpretation: the detector is perfect on the controlled data, but the report now explicitly treats that result as feasibility evidence and proposes harder TimeQA-derived cases for the full study.", styles["body"]))
    story.append(para("<b>Files produced.</b> The pilot created rag_baseline_outputs.csv, claims_temporal_features.csv, verification_results.csv, staleness_scores.csv, weka_staleness_features.arff, classification_results.csv, evaluation_metrics.csv and evaluation_summary.md. These outputs make the project auditable because every reported number can be traced to a generated file.", styles["body"]))
    story.append(para("<b>Text analytics role.</b> The pilot is not merely a programming exercise. It converts natural-language questions and retrieved text into features: relation category, answer mismatch, temporal keyword count, date markers, tense markers, verification confidence and staleness score. Those features are the bridge between text analytics and data mining evaluation.", styles["body"]))
    story.append(PageBreak())
    h2("B. Background research tools")
    story.append(para("Search queries were used to identify literature on RAG, TimeQA, StreamingQA, Wikidata, BERT, SketchEngine, Weka and CRISP-DM. The sources were then selected for relevance to the proposal and cited consistently in the main text.", styles["body"]))
    story.append(para("<b>Example query.</b> 'TimeQA dataset answering time-sensitive questions arXiv'; 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks Lewis 2020'; 'Weka data mining software Hall 2009'; 'Sketch Engine ten years on Kilgarriff 2014'.", styles["body"]))
    story.append(para("<b>Example research result.</b> These searches identified the key literature strands used in the proposal: RAG for grounding, temporal QA for time-dependent answers, Wikidata for structured verification, BERT for extraction, SketchEngine for corpus analysis and Weka for interpretable classification.", styles["body"]))
    story.append(para("<b>Source selection.</b> Papers and resources were selected when they directly supported one of the required report sections. RAG literature supports the background and baseline; TimeQA and StreamingQA support dataset design; Wikidata supports verification; CRISP-DM supports methodology; Weka and SketchEngine support the data mining and corpus analysis components.", styles["body"]))
    story.append(para("<b>Current-source checking.</b> Current factual examples were treated cautiously because temporal facts can change. The UK prime minister example was checked against GOV.UK material dated May 2026 before being used as the concrete motivating example in the report.", styles["body"]))
    story.append(PageBreak())
    h2("C. Drafting and presentation tools")
    story.append(para("GenAI assistance was used to improve structure, academic tone and presentation, but the reported metrics come from local project outputs. The drafting process was guided by the COMP5840M assessment brief: the report uses the required headings, includes a pilot study, explains two surprises, follows CRISP-DM and documents AI/tool use.", styles["body"]))
    story.append(para("<b>Example drafting prompt.</b> 'Rewrite this RAG temporal drift project proposal in a distinction-level EPSRC-style format with strong motivation, critical analysis, pilot results, CRISP-DM methodology, workplan, references and appendix. Do not mix in any unrelated proposal topic.'", styles["body"]))
    story.append(para("<b>Integrity note.</b> The proposal topic, dataset design, scripts and generated outputs are specific to RAG temporal drift. The pilot is explicitly described as controlled feasibility evidence, not as final proof of generalisation.", styles["body"]))
    story.append(para("<b>Presentation improvement.</b> The final generator was revised after checking the assessment brief: it uses Arial 11, 2cm margins, required section headings, compact academic paragraphs, table captions, figure captions, the two requested pilot figures, a colour-coded Gantt chart and an appendix documenting prompts and results.", styles["body"]))
    story.append(para("<b>Marking alignment.</b> The report explicitly addresses the weighted criteria: hypothesis and objectives, background, importance, critical alternatives, pilot implementation, CRISP-DM methodology, workplan and appendix. The strongest weighting is given to the pilot, methodology and appendix because those sections carry the largest number of marks.", styles["body"]))

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="RAG Temporal Drift Detector",
        author="COMP5840M",
    )
    doc.build(story)


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    generate_gantt()
    metrics = read_metrics()
    build_docx(metrics)
    build_pdf(metrics)
    print(f"Wrote {DOCX_PATH.relative_to(ROOT)}")
    print(f"Wrote {PDF_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
