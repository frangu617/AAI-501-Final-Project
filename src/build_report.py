"""Build a Word report from saved results; assisted by OpenAI Codex."""

from pathlib import Path
import json

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"


def main():
    """Generate a ten-page draft plus a contributions appendix."""
    metadata = json.loads((OUT / "run_metadata.json").read_text())
    metrics = pd.read_csv(OUT / "test_metrics.csv").set_index("experiment")
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = section.right_margin = Inches(1)
    style = doc.styles["Normal"]
    style.font.name, style.font.size = "Times New Roman", Pt(12)
    style.paragraph_format.line_spacing = 2
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.first_line_indent = Inches(0.5)
    for name in ["Heading 1", "Heading 2"]:
        doc.styles[name].font.name = "Times New Roman"
        doc.styles[name].font.size = Pt(12)
        doc.styles[name].font.color.rgb = None
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    header._p.append(field)
    plain = []

    def paragraph(text):
        doc.add_paragraph(text)
        plain.append(text)

    def heading(text, new_page=True):
        if new_page:
            doc.add_page_break()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)
        p.add_run(text).bold = True
        plain.append("\n" + text + "\n")

    def figure(filename, caption, width=6):
        p = doc.add_paragraph(caption)
        p.paragraph_format.first_line_indent = Inches(0)
        p.runs[0].italic = True
        doc.add_picture(str(OUT / "figures" / filename), width=Inches(width))
        plain.append(caption + f" [figures/{filename}]")

    heading(
        "Predicting E-commerce Purchases and Interpreting Visitor Behavior "
        "Using Machine Learning",
        False,
    )
    for text in [
        "Jagan Bakkiyanathan, Francisco Gutierrez, and Shahbaj Singh",
        "University of San Diego",
        "AAI-501: Introduction to Artificial Intelligence "
        "and Machine Learning",
        "Prof. Andrew Van Benschoten, Ph.D.",
        "December 3, 2026",
        "ROUGH DRAFT — Team review and contribution confirmation required",
        "Repository: https://github.com/frangu617/AAI-501-Final-Project",
    ]:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)
        plain.append(text)

    heading("Abstract and Project Objectives")
    paragraph(
        "This project evaluates whether recorded shopping-session "
        "behavior can "
        "distinguish purchasing from nonpurchasing sessions. Two supervised "
        "algorithms, logistic regression and random forest, were implemented "
        "with training-only preprocessing and hyperparameter selection. The "
        "local dataset contained 12,330 rows; removing 125 exact duplicate "
        "records left 12,205 observations. A stratified split reserved 2,441 "
        "sessions for final testing. Three feature configurations tested the "
        "complete predictor set, exclusion of PageValues, and a fixed subset "
        "of five browsing and visitor attributes. The full random forest "
        "achieved test average precision of 0.746 and F1 of 0.636, compared "
        "with 0.663 and 0.623 for full logistic regression. "
        "Removing PageValues "
        "substantially weakened ranking performance. The results support "
        "retrospective classification while leaving operational feature "
        "availability unresolved."
    )
    paragraph(
        "The business objective is to help an online retailer understand "
        "purchase-associated browsing patterns and the tradeoff between "
        "finding likely purchasers and contacting uninterested visitors. "
        "The research questions are whether nonlinear trees outperform a "
        "linear classifier, whether fewer predictors retain useful signal, "
        "and whether observed performance depends on a "
        "potentially problematic "
        "analytics variable. The study estimates associations and prediction "
        "quality; it does not estimate the effect of a marketing action."
    )

    heading("Dataset and Preparation")
    paragraph(
        "The source is the Online Shoppers Purchasing Intention Dataset "
        "(Sakar & Kastro, 2018). UCI describes session-level browsing and "
        "analytics measurements and a binary Revenue label. The target "
        "indicates a purchase rather than its monetary value. The local "
        "CSV audit confirmed 17 predictors, one target, and no missing "
        "values. Predictors include page counts, browsing durations, "
        "analytics rates, month, visitor type, and coded device or traffic "
        "categories. The study exceeds the course minimum of 1,000 examples."
    )
    paragraph(
        "Preparation rejects invalid numeric measurements and boolean tokens, "
        "normalizes nominal codes, and removes exact duplicate labeled "
        "records before splitting. Deduplication limits identical-record "
        "overlap between partitions, although identical observations may "
        "represent separate real sessions. Keeping the first source index "
        "provides traceability. This choice changes the frequency of repeated "
        "patterns and should be acknowledged when interpreting prevalence."
    )
    paragraph(
        "Using seed 42, stratification produced 9,764 training sessions with "
        "1,526 purchases and 2,441 test sessions with 382 "
        "purchases. Numerical "
        "features use median imputation and standardization; nominal features "
        "use mode imputation and one-hot encoding. Weekend remains binary. "
        "Imputation is a safeguard because this CSV has no missing values. "
        "All transformations are fitted within the current training fold. "
        "Unseen categories are ignored by the encoder. Test data never "
        "determine scaling parameters, category vocabularies, or "
        "model choices."
    )

    heading("Experimental Design and Evaluation")
    paragraph(
        "The experiment crosses two algorithms with three feature sets. Full "
        "models use 17 predictors. The sensitivity configuration excludes "
        "PageValues. The fixed reduced configuration uses ProductRelated, "
        "ProductRelated_Duration, ExitRates, Month, and VisitorType. These "
        "five inputs were specified from the project question before running "
        "experiments. This is a predefined subset comparison, not a claim "
        "that an optimal five-feature combination was discovered. Comparing "
        "the reduced set with the no-PageValues set separates some of the "
        "feature-reduction question from dependence on PageValues."
    )
    paragraph(
        "Three-fold shuffled stratified cross-validation uses the same seed "
        "for every configuration. Four hyperparameter combinations per "
        "configuration yield 24 candidates and 72 validation fits, followed "
        "by six refits on all training data. Average precision selects the "
        "best candidate within each configuration and the primary model "
        "across configurations. Cross-validation scores used for selection "
        "may be optimistic; the reserved test set provides the final "
        "comparison. A prior-probability dummy model establishes a reference."
    )
    paragraph(
        "Average precision summarizes precision at successive recall gains; "
        "it is not the trapezoidal area under a plotted precision-recall "
        "curve. Accuracy, balanced accuracy, precision, recall, F1, and "
        "ROC AUC provide complementary evidence. Thresholded metrics use "
        "0.5 for every model without test-set tuning. One thousand paired, "
        "class-stratified bootstrap resamples estimate conditional test "
        "uncertainty. These intervals do not include retraining variation, "
        "future population shifts, or model-selection uncertainty."
    )

    heading("Algorithms and Implementation")
    paragraph(
        "Logistic regression models p(y = 1 | x) = 1 / "
        "[1 + exp(−(b + wᵀx))]. Its linear log-odds relationship provides "
        "a comparatively simple baseline for mixed session attributes. "
        "Training minimizes regularized logistic loss; L2 regularization "
        "discourages large coefficients. The grid evaluates inverse "
        "regularization C in {0.1, 1.0} and class_weight in {None, balanced}. "
        "Numeric standardization keeps measurement scales from dominating "
        "the penalty. One-hot encoding avoids treating browser or region "
        "codes as ordered quantities. A limitation is that nonlinear "
        "relationships require explicit transformations or interactions."
    )
    paragraph(
        "Random forest combines decision trees trained with bootstrap "
        "sampling and random feature subsets (Breiman, 2001). Splits reduce "
        "node impurity; averaging tree probabilities captures nonlinear "
        "relationships and interactions. Each candidate uses 150 trees, "
        "with minimum leaf size in {1, 5} and class_weight in "
        "{None, balanced}. The shared preprocessing supports consistent "
        "comparisons, although trees do not require standardization. "
        "Compared with logistic regression, the ensemble is harder to "
        "interpret directly and takes more computation."
    )
    paragraph(
        "The implementation uses established scikit-learn algorithms "
        "(Pedregosa et al., 2011), rather than proposing a new learning "
        "algorithm. Pipeline and ColumnTransformer isolate preprocessing "
        "inside each fit. The experiment script exports all candidate "
        "validation scores, held-out probabilities, split indices, "
        "subgroup metrics, figures, and a source hash. Recorded runtime "
        f"versions include Python {metadata['python']} and scikit-learn "
        f"{metadata['sklearn']}. The separate report builder consumes saved "
        "results and does not retrain the models."
    )

    heading("Results and Algorithm Comparison")
    paragraph(
        "Cross-validation selected the full random forest with unweighted "
        "classes and minimum leaf size 5 (mean average precision 0.741). "
        "Full logistic regression selected C = 0.1 with balanced weights "
        "(0.646). Both no-PageValues and reduced forests selected balanced "
        "weights and leaf size 5. Their validation average precision was "
        "0.378 and 0.339, respectively. Both corresponding logistic models "
        "selected C = 0.1 without class weighting. Detailed fold scores and "
        "training scores are retained in cv_results.csv."
    )
    p = doc.add_paragraph("Table 1\nHeld-out performance at threshold 0.5")
    p.paragraph_format.first_line_indent = Inches(0)
    table = doc.add_table(rows=1, cols=6)
    table.style = "Light Shading Accent 1"
    for cell, label in zip(
        table.rows[0].cells, ["Model", "Acc.", "Prec.", "Recall", "F1", "AP"]
    ):
        cell.text = label
    labels = {
        "logistic_full": "LR full",
        "forest_full": "RF full",
        "logistic_no_page_values": "LR no PV",
        "forest_no_page_values": "RF no PV",
        "logistic_reduced": "LR reduced",
        "forest_reduced": "RF reduced",
        "dummy_prior": "Dummy",
    }
    for name, row in metrics.iterrows():
        cells = table.add_row().cells
        values = [labels[name]] + [
            f"{row[key]:.3f}"
            for key in [
                "accuracy",
                "precision",
                "recall",
                "f1",
                "average_precision",
            ]
        ]
        for cell, value in zip(cells, values):
            cell.text = value
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.first_line_indent = Inches(0)
                for run in p.runs:
                    run.font.size = Pt(10)
    plain.append(metrics.to_string())
    paragraph(
        "The full forest produced 210 true positives, 68 false positives, "
        "172 false negatives, and 1,991 true negatives. Logistic regression "
        "recovered more purchasers but generated more false alarms. Thus, "
        "the best ranking model does not necessarily provide the most useful "
        "operating point for every business objective. The dummy model "
        "achieved 84.35% accuracy while detecting no purchases, demonstrating "
        "why accuracy alone is inadequate."
    )

    heading("Graphical Comparison and Uncertainty")
    figure(
        "precision_recall.png",
        "Figure 1. Precision-recall curves on the held-out sessions.",
        5.8,
    )
    paragraph(
        "The full random forest achieved average precision 0.746 with a "
        "95% bootstrap interval [0.704, 0.785]. Full logistic regression "
        "achieved 0.663 [0.613, 0.711]. The paired difference favored the "
        "forest, with interval [0.046, 0.119]. This is evidence of a "
        "difference under this sampling design, rather than a guarantee "
        "for a different retailer or future period. All comparisons "
        "reuse the same test sessions; no model was retuned using these "
        "curves. Separate ROC, metric-comparison, and confusion-matrix "
        "figures are supplied alongside the report."
    )

    heading("Feature Interpretation and Visitor Analysis")
    figure(
        "feature_importance.png",
        "Figure 2. Permutation importance for the CV-selected forest.",
        5.5,
    )
    paragraph(
        "Shuffling PageValues reduced average precision by 0.515 on average "
        "over five permutations. ExitRates (0.040) and Month (0.034) followed "
        "at a much smaller scale. Error bars show permutation-repeat "
        "standard deviations, not confidence intervals. Correlated features "
        "can share predictive information, so small individual importance "
        "does not establish irrelevance. These post-evaluation findings "
        "were used for interpretation, not another round of feature "
        "selection on the same holdout."
    )
    paragraph(
        "Training purchase rates were 24.1% for new visitors and 14.2% for "
        "returning visitors. On test sessions, full-forest recall was "
        "76.3% for new visitors and 47.7% for returning visitors. These "
        "descriptive differences require further investigation. The Other "
        "test group contained only 13 observations and no purchases; its "
        "recall is undefined. CSV exports use zero_division=0 as a numerical "
        "convention and should not be interpreted as evidence of measured "
        "zero sensitivity in that group."
    )

    heading("Discussion, Limitations, and Conclusions")
    paragraph(
        "The fixed five-feature forest achieved average precision 0.346, "
        "compared with 0.374 for the broader no-PageValues forest. This "
        "suggests that the subset retains some non-PageValues signal, "
        "although it does not match the complete model. Because the subset "
        "also excludes PageValues, its large difference from the full "
        "configuration cannot be attributed solely to reducing the number "
        "of inputs. No equivalence margin was specified, so the study "
        "cannot establish that either smaller configuration is equivalent "
        "to its larger comparator."
    )
    paragraph(
        "The strongest result depends on an analytics measure whose "
        "construction and timestamp require an operational audit. Removing "
        "PageValues does not prove the remaining session summaries are "
        "available early enough for intervention. The random split evaluates "
        "held-out observations, not later calendar periods. Session IDs, "
        "complete timestamps, intervention costs, and independent deployment "
        "data are unavailable in this analysis. The source describes "
        "distinct users, but this cannot be independently verified from "
        "the local table. Observational associations do not establish "
        "causal relationships."
    )
    paragraph(
        "The project meets the development objective by implementing two "
        "classifiers with controlled feature and hyperparameter experiments. "
        "The full forest is the strongest ranker in this evaluation; "
        "logistic regression offers a different precision-recall tradeoff "
        "at 0.5. Future work should define a prediction time, audit all "
        "feature timestamps, obtain temporal validation data, and select "
        "thresholds from training validation against explicit error costs. "
        "Calibration and a prospective intervention study would be needed "
        "before claiming reliable probabilities or business benefit."
    )

    heading("References")
    references = [
        "Breiman, L. (2001). Random forests. Machine Learning, 45, 5–32. "
        "https://doi.org/10.1023/A:1010933404324",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., "
        "Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., "
        "Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., "
        "& Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. "
        "Journal of Machine Learning Research, 12, 2825–2830. "
        "https://www.jmlr.org/papers/v12/pedregosa11a.html",
        "Sakar, C., & Kastro, Y. (2018). Online shoppers purchasing intention "
        "dataset [Data set]. UCI Machine Learning Repository. "
        "https://doi.org/10.24432/C5F88Q",
        "OpenAI. (2026). Codex [AI coding assistant]. https://openai.com/codex/",
    ]
    for reference in references:
        p = doc.add_paragraph(reference)
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        plain.append(reference)
    paragraph(
        "Draft formatting note: Verify reference italics, institutional "
        "title-page expectations, final pagination, and any instructor "
        "requirements before submission. The title page, eight content "
        "pages, and reference page are arranged as a ten-page draft; "
        "actual pagination must be checked in Word. Appendices are excluded."
    )

    heading("Appendix A: Contributions, Reproducibility, and AI Assistance")
    paragraph(
        "Jagan Bakkiyanathan: Team representative and named proposal "
        "contributor. Detailed completed implementation, analysis, writing, "
        "and presentation contributions require team confirmation."
    )
    paragraph(
        "Francisco Gutierrez: Existing status records identify repository "
        "requirements documentation and dataset-selection planning. "
        "Additional contributions to model review, interpretation, and "
        "writing require confirmation by the team."
    )
    paragraph(
        "Shahbaj Singh: Named proposal contributor. Detailed completed "
        "implementation, analysis, writing, and presentation contributions "
        "require team confirmation. Do not treat proposed responsibilities "
        "as completed work."
    )
    paragraph(
        "AI assistance disclosure: OpenAI Codex assisted on December 3, "
        "2026, with experimental design, Python implementation, running "
        "experiments, generating plots, and drafting this report. Reported "
        "metrics come from actual local code execution. Team members must "
        "review, understand, justify, and revise the assisted work and "
        "follow the course disclosure rules (OpenAI, 2026). No undocumented "
        "individual contribution is asserted."
    )
    paragraph(
        "Reproduce from the repository root: python src/run_experiments.py; "
        "then python src/build_report.py. Use the project environment and "
        "requirements-report.txt. See reports/run_metadata.json for source "
        "SHA-256 and versions, split_manifest.csv for source indices, "
        "cv_results.csv for tuning results, and test_predictions.csv for "
        "held-out probabilities. The analysis scripts and exported files "
        "are the supporting appendix artifacts."
    )
    doc.save(OUT / "final_report_rough_draft.docx")
    (OUT / "final_report_rough_draft.txt").write_text(
        "\n\n".join(plain) + "\n", encoding="utf-8"
    )
    print("Saved reports/final_report_rough_draft.docx and .txt")


if __name__ == "__main__":
    main()
