"""Build the project slide deck from saved experiment results.

AI assistance: OpenAI Codex assisted with presentation design, synthesis,
and this builder on December 4, 2026. Team review is required.
"""

from pathlib import Path
import json
import shutil
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
ASSETS = OUT / "presentation_assets"
ASSETS.mkdir(exist_ok=True)
M = pd.read_csv(OUT / "test_metrics.csv").set_index("experiment")
META = json.loads((OUT / "run_metadata.json").read_text())
NAVY, TEAL, GOLD = "#10273A", "#007F82", "#D39336"
INK, GRAY, LIGHT = "#203648", "#5E7180", "#F3F6F8"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 13,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": GRAY,
        "ytick.color": GRAY,
    }
)


def chart(name, labels, values, colors, xlabel, xmax=1):
    fig, ax = plt.subplots(figsize=(8.8, 4.5), layout="constrained")
    ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.53)
    for i, v in enumerate(values[::-1]):
        ax.text(v + 0.012, i, f"{v:.3f}", va="center", fontweight="bold")
    ax.set_xlim(0, xmax)
    ax.set_xlabel(xlabel)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.15)
    fig.savefig(ASSETS / name, dpi=180, facecolor="white")
    plt.close(fig)


chart(
    "ap.png",
    [
        "Forest · full",
        "Logistic · full",
        "Forest · no PageValues",
        "Logistic · no PageValues",
        "Forest · five features",
        "Logistic · five features",
        "Prior baseline",
    ],
    [
        M.loc[k, "average_precision"]
        for k in [
            "forest_full",
            "logistic_full",
            "forest_no_page_values",
            "logistic_no_page_values",
            "forest_reduced",
            "logistic_reduced",
            "dummy_prior",
        ]
    ],
    [TEAL, NAVY, TEAL, NAVY, TEAL, NAVY, "#B6C2CB"],
    "Held-out average precision (higher is better)",
    0.87,
)
chart(
    "sensitivity.png",
    ["All 17 features", "Without PageValues", "Five predefined features"],
    [
        M.loc[k, "average_precision"]
        for k in ["forest_full", "forest_no_page_values", "forest_reduced"]
    ],
    [TEAL, GOLD, NAVY],
    "Random forest · held-out average precision",
    0.9,
)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
prs.core_properties.title = "Predicting Online Shopping Purchases"
prs.core_properties.author = (
    "Jagan Bakkiyanathan; Francisco Gutierrez; Shahbaj Singh"
)
prs.core_properties.subject = (
    "AAI-501 final project: methods, evidence, and limitations"
)
previews = []
SCALE = 120
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def box(x, y, w, h, color):
    shape = slide.shapes.add_shape(
        1, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(
        ("FFFFFF" if color == "white" else color.lstrip("#"))
    )
    shape.line.fill.background()
    draw.rectangle(
        (x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE), fill=color
    )


def text(s, x, y, w, h, size=22, color=INK, bold=False):
    shape = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(s.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Arial"
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(
            ("FFFFFF" if color == "white" else color.lstrip("#"))
        )
        p.space_after = Pt(6)
    font = ImageFont.truetype(BOLD if bold else FONT, round(size * SCALE / 72))
    yy = y * SCALE
    for paragraph in s.split("\n"):
        words = paragraph.split()
        line = ""
        lines = []
        for word in words:
            candidate = (line + " " + word).strip()
            if draw.textlength(candidate, font=font) > w * SCALE and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
        for line in lines:
            draw.text((x * SCALE, yy), line, fill=color, font=font)
            yy += size * SCALE / 72 * 1.12
        yy += 6 * SCALE / 72


def picture(path, x, y, w, h):
    slide.shapes.add_picture(
        str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h)
    )
    img = (
        Image.open(path)
        .convert("RGB")
        .resize((round(w * SCALE), round(h * SCALE)))
    )
    canvas.paste(img, (round(x * SCALE), round(y * SCALE)))


def new(title, section, takeaway=None, dark=False):
    global slide, canvas, draw
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    canvas = Image.new("RGB", (1600, 900), NAVY if dark else "white")
    draw = ImageDraw.Draw(canvas)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(
        (NAVY if dark else "#FFFFFF")[1:]
    )
    text(
        "AAI–501  /  " + section.upper(),
        0.55,
        0.28,
        12,
        0.3,
        11,
        "#8DD7D2" if dark else TEAL,
        True,
    )
    text(title, 0.55, 0.91, 12.15, 1.4, 32, "white" if dark else NAVY, True)
    box(0.55, 6.98, 12.2, 0.015, "#365064" if dark else "#DAE3E9")
    text(
        "USD  •  ONLINE SHOPPERS PURCHASING INTENTION",
        0.55,
        7.13,
        10.5,
        0.22,
        9,
        "#A9BCCB" if dark else GRAY,
    )
    text(
        f"{len(prs.slides):02}",
        12.1,
        7.08,
        0.55,
        0.3,
        11,
        "white" if dark else TEAL,
        True,
    )
    if takeaway:
        box(0.55, 6.13, 12.2, 0.63, "#EAF4F3")
        text(takeaway, 0.76, 6.27, 11.78, 0.39, 17, TEAL, True)


def finish(notes):
    slide.notes_slide.notes_text_frame.text = notes
    previews.append(canvas.copy())


def cards(items, y=2.45):
    width = (12.2 - 0.25 * (len(items) - 1)) / len(items)
    for i, (heading, body) in enumerate(items):
        x = 0.55 + i * (width + 0.25)
        box(x, y, width, 3.0, LIGHT)
        box(x, y, width, 0.055, TEAL)
        text(heading, x + 0.22, y + 0.25, width - 0.44, 0.8, 21, NAVY, True)
        text(body, x + 0.22, y + 1.08, width - 0.44, 1.9, 18)


new("Predicting online\nshopping purchases", "Final team project", dark=True)
text(
    "What session behavior reveals—and what it cannot yet prove",
    0.6,
    3.05,
    11.7,
    0.8,
    25,
    "#8DD7D2",
)
text(
    "Jagan Bakkiyanathan  •  Francisco Gutierrez  •  Shahbaj Singh",
    0.6,
    4.32,
    12,
    0.6,
    19,
    "white",
)
text(
    "University of San Diego  |  Prof. Andrew Van Benschoten, Ph.D.\nDecember 2026",
    0.6,
    5.05,
    11.8,
    0.8,
    17,
    "#C2D0DA",
)
text(
    "Recording URL: [add the team’s presentation link before submission]",
    0.6,
    6.35,
    11.9,
    0.35,
    13,
    "#C2D0DA",
)
finish(
    "Opening — 45 seconds. Introduce the team and the business question. This deck is designed for approximately 27 minutes. Suggested balanced handoffs: presenter 1 slides 1–8, presenter 2 slides 9–16, presenter 3 slides 17–24; references and appendix are optional. Team members should agree on the final allocation. Add the recording URL to this title slide before submission."
)

new("Three questions guide the investigation", "Research objectives")
cards(
    [
        (
            "Prediction",
            "Can recorded session behavior distinguish purchasers from nonpurchasers?",
        ),
        (
            "Comparison",
            "Does a nonlinear forest outperform a regularized linear model?",
        ),
        (
            "Practicality",
            "How much signal survives without PageValues or other inputs?",
        ),
        (
            "Segmentation",
            "Do unsupervised K-Means session groups differ in purchase rate?",
        ),
    ]
)
finish(
    "60 seconds. Frame this as a supervised binary classification project. A retailer could eventually use scores to prioritize attention, but this analysis does not measure the effect of a marketing action. The comparison includes two supervised algorithm families, three feature configurations, and an unsupervised K-Means segmentation of sessions."
)

new(
    "The data describe shopping sessions",
    "Dataset",
    "Revenue is a purchase label, not the amount of money spent.",
)
cards(
    [
        (
            "12,330",
            "Raw records in the local UCI dataset; 17 predictors and one binary target.",
        ),
        (
            "12,205",
            "Sessions retained after removing 125 exact duplicate labeled records.",
        ),
        (
            "0 missing",
            "No missing values in the audited CSV. Imputation remains a pipeline safeguard.",
        ),
    ]
)
text(
    "Source: Sakar & Kastro (2018), UCI dataset. Local audit: reports/run_metadata.json.",
    0.6,
    5.65,
    12,
    0.3,
    12,
    GRAY,
)
finish(
    "70 seconds. Predictors include page counts, durations, rates, month, visitor type, and device or traffic categories. Deduplication reduces identical-record overlap across partitions; identical records might still represent distinct genuine sessions. That choice changes the frequency of repeated patterns. There are no identifiers with which to independently establish user separation."
)

new(
    "Accuracy alone hides the minority class",
    "Class imbalance",
    "An 84.35% accurate model can still detect zero purchases.",
)
text("15.65%", 0.65, 2.3, 5.3, 1, 58, TEAL, True)
text("of held-out sessions ended in a purchase", 0.65, 3.5, 5.2, 1.0, 25)
box(6.4, 2.5, 6.1, 0.7, "#DCE4EA")
box(6.4, 2.5, 6.1 * 382 / 2441, 0.7, TEAL)
text("382 purchases\n2,059 nonpurchases", 6.4, 3.55, 5.8, 1.4, 27, NAVY, True)
text("Held-out test set: 2,441 sessions", 6.4, 5.1, 5.8, 0.4, 17, GRAY)
finish(
    "60 seconds. The prior-probability dummy predicts no positives at the 0.5 threshold. Its accuracy is 84.35 percent, but recall and F1 are zero. This is why the main selection metric is average precision, supplemented by precision, recall, F1, and ROC AUC. The purchase rate shown here is for the deduplicated test partition."
)

new(
    "Purchasers browse more, and November converts best",
    "Exploratory analysis",
    "Descriptive patterns only: these comparisons do not show that browsing causes purchases.",
)
picture(OUT / "figures/eda_pages.png", 0.55, 2.2, 5.95, 3.4)
picture(OUT / "figures/eda_month.png", 6.8, 2.2, 5.95, 3.4)
finish(
    "75 seconds. Purchasing sessions visit about 48 product pages on average versus 29 for nonpurchasing sessions, and spend roughly 1,876 versus 1,083 seconds on product pages. Purchase rates range from 1.7 percent in February (181 sessions) to 25.5 percent in November (2,982 sessions). New visitors convert at 24.9 percent versus 14.1 percent for returning visitors. Months with few sessions give less stable rates. The training-data correlation matrix shows BounceRates and ExitRates correlate at 0.90 and ProductRelated with its duration at 0.85, which matters when interpreting feature importance. Sources: eda_behavior_by_revenue.csv, eda_month_summary.csv, figures/eda_correlation.png."
)

new(
    "Keep the test set outside model selection",
    "Experimental design",
    "Seed 42 • stratified 80/20 split • preprocessing fitted inside each training fold",
)
for i, (a, b) in enumerate(
    [
        ("01  Audit", "Validate records\nand deduplicate"),
        ("02  Reserve", "9,764 training\n2,441 test"),
        ("03  Tune", "Three-fold CV\non training only"),
        ("04  Evaluate", "Final holdout\ncomparison"),
    ]
):
    x = 0.55 + i * 3.1
    box(x, 2.65, 2.9, 2.3, LIGHT)
    text(a, x + 0.2, 2.9, 2.5, 0.5, 23, TEAL, True)
    text(b, x + 0.2, 3.65, 2.5, 1.0, 20)
finish(
    "80 seconds. All six configurations use the same stratified split and CV structure. Average precision selects hyperparameters within each configuration and the primary model across configurations. Thresholded comparisons use a fixed 0.5. The holdout is evaluated after selection, rather than being used to choose the model. Class-stratified bootstrapping later quantifies uncertainty conditional on fitted models."
)

new("Preprocessing respects feature meaning", "Implementation")
cards(
    [
        (
            "Numeric",
            "Median imputation and standardization of counts, durations, and rates.",
        ),
        (
            "Nominal",
            "Mode imputation and one-hot encoding for categories and coded categories.",
        ),
        (
            "Binary",
            "Weekend remains binary. Encoders ignore unseen categories.",
        ),
    ]
)
text(
    "Pipeline + ColumnTransformer fit every learned transformation within the current fold.",
    0.6,
    5.65,
    12,
    0.4,
    18,
    TEAL,
    True,
)
finish(
    "60 seconds. Numeric codes such as browser identifiers should not be interpreted as an ordered continuous scale. One-hot encoding addresses this. Scaling supports regularized logistic regression; trees do not require scaling but share the preprocessing design for consistency. Fitting transformations on all rows before cross-validation would contaminate validation estimates."
)

new("Three algorithms test different assumptions", "Algorithm theory")
cards(
    [
        (
            "Logistic regression",
            "p(purchase | x) = 1 / (1 + exp(−z))\nz = b + wᵀx\nL2 regularization; linear log-odds.",
        ),
        (
            "Random forest",
            "Averages 150 decision trees built on bootstrap samples and random feature subsets.",
        ),
        (
            "K-Means",
            "Minimize Σ ||x − μ_c||² over k centroids.\nUnsupervised; Revenue not used.",
        ),
    ],
    y=2.25,
)
text(
    "Logistic: simpler structure, limited implicit interactions. Forest: flexible, harder to interpret.",
    0.6,
    5.5,
    12,
    0.5,
    18,
    GRAY,
)
finish(
    "90 seconds. Logistic regression learns a weighted combination of inputs and maps it to a probability with a sigmoid. The L2 penalty discourages large weights. Random forests reduce individual tree instability by averaging trees built on bootstrap samples with randomized feature subsets. Each split reduces node impurity. K-Means alternates between assigning each standardized session to its nearest centroid and recomputing centroids, minimizing within-cluster squared distance. It never sees the Revenue label. These are established scikit-learn implementations, not newly invented algorithms. References: Breiman (2001); Lloyd (1982); Pedregosa et al. (2011)."
)

new(
    "Six configurations isolate feature dependence",
    "Feature experiment",
    "The five-feature subset was predefined; it is not an optimized feature selection result.",
)
cards(
    [
        (
            "Full · 17 inputs",
            "All available predictors, including PageValues.",
        ),
        ("Sensitivity · 16", "Everything except PageValues."),
        (
            "Reduced · 5",
            "ProductRelated\nProductRelated_Duration\nExitRates, Month, VisitorType",
        ),
    ]
)
finish(
    "75 seconds. Cross the two algorithms with these three feature sets. The reduced set also omits PageValues, so its decline relative to the full model cannot be attributed only to fewer features. The more informative reduction comparison is between the no-PageValues model and the five-feature model. No equivalence margin was specified."
)

new("Small, controlled grids select the candidates", "Hyperparameter tuning")
cards(
    [
        (
            "Logistic grid",
            "C: 0.1 or 1.0\nClass weights: none or balanced\nFour combinations per feature set.",
        ),
        (
            "Forest grid",
            "Minimum leaf size: 1 or 5\nClass weights: none or balanced\n150 trees per candidate.",
        ),
    ],
    y=2.3,
)
text(
    "24 candidates × 3 folds = 72 validation fits, followed by six training-set refits.",
    0.6,
    5.5,
    12,
    0.5,
    20,
    TEAL,
    True,
)
finish(
    "70 seconds. Larger C means weaker regularization. Balanced class weights change the learning objective by giving minority-class errors more weight. Minimum leaf size controls the granularity of tree partitions. Cross-validation selected the full forest with no class weighting and minimum leaf size 5, mean AP approximately 0.741. Full logistic regression selected C 0.1 and balanced weights, mean AP approximately 0.646. See cv_results.csv for all candidates."
)

new("Ranking and decisions answer different questions", "Evaluation metrics")
cards(
    [
        (
            "Average precision",
            "How well are purchasers ranked?\nPrimary CV selection metric; summarizes precision across recall gains.",
        ),
        (
            "Precision",
            "Of sessions flagged as purchases, what share actually purchased?",
        ),
        (
            "Recall",
            "Of all actual purchasers, what share did the model identify?",
        ),
    ]
)
text(
    "All decision metrics use threshold 0.5. Average precision is not trapezoidal PR area.",
    0.6,
    5.65,
    12,
    0.4,
    17,
    TEAL,
    True,
)
finish(
    "65 seconds. Average precision is useful for this imbalanced target because it emphasizes positive-class retrieval. Precision matters when false alerts consume scarce resources. Recall matters when missed purchasers are costly. F1 balances precision and recall at the specified threshold, while ROC AUC summarizes ordering of positives versus negatives. Scores do not by themselves demonstrate calibrated purchase probabilities."
)

new(
    "The full forest has the strongest ranking",
    "Held-out results",
    "Full forest AP 0.746 • full logistic AP 0.663 • prior baseline AP 0.156",
)
picture(ASSETS / "ap.png", 0.65, 2.04, 8.35, 3.95)
text("Two patterns", 9.35, 2.55, 3.1, 0.5, 24, TEAL, True)
text(
    "Forests lead within each feature set.\nRemoving PageValues sharply lowers both models.",
    9.35,
    3.3,
    3.15,
    2.4,
    22,
)
finish(
    "90 seconds. The full forest is the primary model chosen by training CV and also has the highest held-out average precision. The full forest gains approximately 0.083 AP over full logistic regression. Forests also outperform logistic regression within the two smaller feature configurations. Do not describe AP as accuracy or as the percentage of correctly classified sessions. Source: test_metrics.csv."
)

new(
    "Higher precision comes with lower recall",
    "Operating point",
    "At 0.5, the forest flags fewer sessions; logistic regression finds more purchasers.",
)
for x, label, p, r, f in [
    (0.55, "FULL RANDOM FOREST", 0.755, 0.550, 0.636),
    (6.8, "FULL LOGISTIC REGRESSION", 0.512, 0.796, 0.623),
]:
    box(x, 2.3, 5.95, 3.45, LIGHT)
    text(label, x + 0.25, 2.55, 5.45, 0.4, 17, TEAL, True)
    text(f"{p:.1%} precision", x + 0.25, 3.2, 5.4, 0.6, 31, NAVY, True)
    text(f"{r:.1%} recall", x + 0.25, 4.05, 5.4, 0.6, 31, NAVY, True)
    text(f"F1 = {f:.3f}", x + 0.25, 5.0, 5.4, 0.4, 21, GRAY)
finish(
    "85 seconds. The forest makes more precise positive predictions, while logistic regression identifies almost 80 percent of purchasers. Model selection by AP does not establish the best operational threshold. Different class weighting and score distributions contribute to this contrast. A business-specific choice needs costs, capacity constraints, and validation-based threshold selection rather than test-set tuning."
)

new(
    "The forest misses 172 of 382 purchasers",
    "Confusion matrix",
    "2,441 held-out sessions • 278 positive predictions • fixed threshold 0.5",
)
text("ACTUAL", 0.6, 2.25, 2.0, 0.4, 14, GRAY, True)
text("Predicted: no purchase", 3.25, 2.25, 4, 0.4, 18, GRAY)
text("Predicted: purchase", 7.6, 2.25, 4, 0.4, 18, GRAY)
for y, label, cells in [
    (
        2.95,
        "No purchase",
        [(1991, "True negatives", LIGHT), (68, "False positives", "#FFF0DC")],
    ),
    (
        4.4,
        "Purchase",
        [
            (172, "False negatives", "#FFF0DC"),
            (210, "True positives", "#E2F2EF"),
        ],
    ),
]:
    text(label, 0.6, y + 0.4, 2.2, 0.5, 22, NAVY, True)
    for j, (v, lab, col) in enumerate(cells):
        x = 3.2 + j * 4.35
        box(x, y, 4.1, 1.25, col)
        text(f"{v:,}", x + 0.2, y + 0.12, 3.7, 0.55, 32, NAVY, True)
        text(lab, x + 0.2, y + 0.8, 3.7, 0.3, 16, GRAY)
finish(
    "80 seconds. The top row contains the nonpurchasing sessions and the bottom row the purchasing sessions. Forest precision is 210 divided by 278, and recall is 210 divided by 382. The counts make the tradeoff tangible. A false positive is only a classification error here; no campaign costs or customer response outcomes were measured."
)

new(
    "The AP advantage has sampling uncertainty",
    "Conditional uncertainty",
    "Paired forest − logistic AP difference: 95% interval 0.046–0.119",
)
cards(
    [
        ("Forest · full", "AP 0.746\n95% interval: 0.704–0.785"),
        ("Logistic · full", "AP 0.663\n95% interval: 0.613–0.711"),
        (
            "What is included",
            "1,000 paired, class-stratified resamples of the same held-out sessions.",
        ),
    ]
)
finish(
    "75 seconds. The paired interval, rather than simply comparing two separate intervals, addresses the performance difference on the same sessions. The interval excludes zero under this resampling design. These are conditional bootstrap intervals: they keep fitted models fixed and omit retraining variation, selection variation, and population shift. This is not a promise of performance for a different retailer or time period. Source: bootstrap_intervals.csv."
)

new(
    "Performance depends heavily on PageValues",
    "Sensitivity analysis",
    "Removing PageValues reduces forest AP by 0.372, approximately half the full-model score.",
)
picture(ASSETS / "sensitivity.png", 0.65, 2.1, 8.35, 3.8)
text("The operational question", 9.25, 2.5, 3.4, 0.9, 24, TEAL, True)
text(
    "Was each feature available at the intended prediction time?",
    9.25,
    3.6,
    3.25,
    1.8,
    25,
    NAVY,
    True,
)
finish(
    "95 seconds. The no-PageValues forest reaches AP 0.374; the fixed five-feature forest reaches 0.346. There is predictive signal beyond PageValues, but substantially less than in the full model. The construction and timing of PageValues need auditing before operational use. The experiment demonstrates sensitivity, not proof of leakage. Removing this feature alone also does not establish that remaining session aggregates are available early in a visit."
)

new(
    "Permutation importance tells the same story",
    "Interpretation",
    "Importance describes model reliance; it does not establish causes of purchasing.",
)
picture(OUT / "figures/feature_importance.png", 0.65, 2.05, 8.25, 3.95)
text("AP decrease after shuffle", 9.15, 2.3, 3.5, 0.8, 22, TEAL, True)
text(
    "PageValues  ≈ 0.515\nExitRates  ≈ 0.040\nMonth  ≈ 0.034",
    9.15,
    3.3,
    3.5,
    1.8,
    23,
)
finish(
    "80 seconds. Permutation importance shuffles a raw input and measures deterioration in the fitted forest’s average precision. PageValues dominates. The plotted error bars are standard deviations over five permutation repeats, not confidence intervals. Correlated predictors can share information, so small individual importance does not mean a feature is useless. The holdout interpretation was not used to retune the model or optimize the reduced feature list. Source: permutation_importance.csv."
)

new(
    "Visitor groups show different retrieval rates",
    "Subgroup analysis",
    "These are descriptive subgroup results; the analysis does not explain the cause of the gap.",
)
cards(
    [
        (
            "New visitors",
            "344 test sessions\n97 purchases\nForest recall: 76.3%",
        ),
        (
            "Returning visitors",
            "2,084 test sessions\n285 purchases\nForest recall: 47.7%",
        ),
        ("Other", "13 test sessions\n0 purchases\nRecall: undefined"),
    ]
)
finish(
    "80 seconds. Group sizes and purchase prevalence differ. At threshold 0.5, the forest recovers a larger fraction of new-visitor purchasers than returning-visitor purchasers. This warrants further investigation, but does not prove a causal or fairness mechanism. The Other group has no actual positive labels, so its recall is undefined even though the CSV exports zero under the numerical zero_division convention. Source: visitor_metrics.csv."
)

new(
    "Silhouette selects three session segments",
    "Clustering · model selection",
    "k = 3 has the highest silhouette score (0.485) among k = 2–6.",
)
picture(OUT / "figures/cluster_selection.png", 0.9, 2.1, 10.3, 3.9)
finish(
    "70 seconds. K-Means used nine standardized browsing features: page counts and durations for the three page types, BounceRates, ExitRates, and SpecialDay. PageValues was excluded so segments reflect browsing behavior rather than the analytics value already dominating the classifiers. Clustering was fitted on the 9,764 training sessions only. Inertia always falls as k grows; silhouette measures separation and peaked at k = 3. Silhouette was estimated on a seeded 5,000-session sample. Source: cluster_selection.csv. Adapted from Jagan's notebook analysis."
)

new(
    "Engaged sessions convert at 27%; bouncers rarely do",
    "Clustering · segment profiles",
    "Segments were built without Revenue; purchase rates were compared only afterward.",
)
picture(OUT / "figures/cluster_purchase_rate.png", 0.55, 2.1, 6.9, 3.9)
for i, (head, body) in enumerate(
    [
        ("Engaged · 1,295", "≈97 product pages, ≈64 min\n26.8% purchase"),
        ("Typical · 7,735", "≈24 product pages, ≈15 min\n15.2% purchase"),
        ("Bounce · 734", "≈3 pages, bounce ≈0.16\n0.5% purchase"),
    ]
):
    y = 2.15 + i * 1.3
    box(7.75, y, 5.0, 1.15, LIGHT)
    text(head, 7.95, y + 0.12, 4.6, 0.4, 19, NAVY, True)
    text(body, 7.95, y + 0.52, 4.6, 0.6, 15)
finish(
    "85 seconds. The three training-set segments are a highly engaged group, a large typical group, and a small bounce group. Purchase rates differ sharply even though Revenue was not a clustering input: 26.8, 15.2, and 0.5 percent against an overall 15.6 percent. A retailer could use segments for descriptive targeting or reporting, but they are observational and do not show that increasing engagement causes purchases. Cluster numbers are arbitrary labels. Source: cluster_profiles.csv."
)

new("The evidence supports a bounded conclusion", "Limitations")
cards(
    [
        (
            "Feature availability",
            "PageValues and other session aggregates need timestamp and construction audits.",
        ),
        (
            "Generalization",
            "A random holdout tests similar observations, not later time periods or new retailers.",
        ),
        (
            "Business impact",
            "No intervention experiment, cost model, or calibration validation was performed.",
        ),
    ]
)
finish(
    "90 seconds. We have demonstrated retrospective classification under a controlled split. We have not established a deployable early-session targeting system. The lack of detailed timestamps limits temporal validation. The lack of intervention outcomes means that better predictive ranking cannot be translated into measured incremental revenue. Dataset-specific patterns, deduplication choices, and conditional uncertainty all limit extrapolation."
)

new("Turn the retrospective model into a testable pilot", "Next steps")
steps = [
    ("01", "Define the prediction time and action."),
    ("02", "Audit timestamps and rebuild eligible features."),
    ("03", "Validate on later, independent sessions."),
    (
        "04",
        "Choose thresholds on validation data using costs; assess calibration.",
    ),
    ("05", "Run a prospective intervention study and monitor drift."),
]
for i, (n, s) in enumerate(steps):
    y = 2.15 + i * 0.76
    text(n, 0.7, y, 0.6, 0.45, 23, TEAL, True)
    text(s, 1.6, y, 10.9, 0.6, 22)
finish(
    "80 seconds. Specify the exact decision first: for example, when a score is needed and what action would follow. Recompute inputs using only information available at that time. Temporal validation should precede threshold optimization. Calibration matters if scores are interpreted as probabilities. A prospective controlled intervention is needed to demonstrate business benefit, with monitoring for data and outcome drift."
)

new("Every result has a reproducible trail", "Project artifacts")
cards(
    [
        (
            "Code",
            "src/run_experiments.py\nsrc/run_clustering.py\nModels, clustering, and exports.",
        ),
        (
            "Evidence",
            "Split manifest, CV scores, predictions, metrics, bootstrap intervals, and figures.",
        ),
        (
            "Rebuild slides",
            "src/build_presentation.py\nConsumes saved results; does not retrain models.",
        ),
    ]
)
text(
    "github.com/frangu617/AAI-501-Final-Project",
    0.6,
    5.65,
    12,
    0.4,
    18,
    TEAL,
    True,
)
finish(
    "60 seconds. The experiment uses seed 42 and records package versions and the source data hash. Reproduce the analysis with python src/run_experiments.py and python src/run_clustering.py in the project environment, and rebuild slides with python src/build_presentation.py. The experiment command rewrites saved outputs. This presentation builder uses those outputs without training. Team members must verify their own contributions and review and understand the assisted material."
)

new(
    "Strong ranking. Clear limits. A focused next step.",
    "Conclusions",
    dark=True,
)
for y, num, body in [
    (2.2, "01", "The full random forest ranks purchasers best: AP 0.746."),
    (3.1, "02", "Its advantage depends strongly on PageValues."),
    (4.0, "03", "K-Means finds an engaged segment converting at 27%."),
    (4.9, "04", "Audit feature timing, then validate a prospective use case."),
]:
    text(num, 0.65, y, 0.8, 0.6, 31, "#8DD7D2", True)
    text(body, 1.8, y, 10.8, 0.9, 27, "white", True)
text("Discussion", 0.65, 6.2, 12, 0.5, 22, "#8DD7D2")
finish(
    "60 seconds plus discussion. Revisit the three original questions: recorded session signals are useful; the nonlinear forest leads in ranking; and smaller feature sets retain some signal but cannot match the full model; and unsupervised segments built without the label still separate high- and low-converting sessions. The strongest next step is a feature availability audit linked to an explicit decision time. Invite questions. Main presentation total target is approximately 24–27 minutes depending on transitions and team pacing."
)

new("References and assistance disclosure", "Supporting material")
refs = [
    "Sakar, C., & Kastro, Y. (2018). Online shoppers purchasing intention dataset [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q",
    "Breiman, L. (2001). Random forests. Machine Learning, 45, 5–32. https://doi.org/10.1023/A:1010933404324",
    "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830. https://www.jmlr.org/papers/v12/pedregosa11a.html",
    "Lloyd, S. (1982). Least squares quantization in PCM. IEEE Transactions on Information Theory, 28(2), 129–137. https://doi.org/10.1109/TIT.1982.1056489",
    "Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics, 20, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7",
    "OpenAI. (2026). Codex [AI coding assistant]. https://openai.com/codex/",
    "Anthropic. (2026). Claude [Large language model]. https://claude.ai",
]
for i, r in enumerate(refs):
    text(r, 0.65, 1.95 + i * 0.52, 12, 0.5, 12)
text(
    "AI disclosure: Codex assisted with the experiments, report draft, and slide builder (Dec. 3–4, 2026). Claude (Anthropic) adapted the team's K-Means/EDA notebook into src/run_clustering.py and updated slides and report (Dec. 4, 2026). Team review is required.",
    0.65,
    5.75,
    12,
    1,
    14,
    TEAL,
)
finish(
    "Supporting slide. References are carried forward from the project report. Team members should review the complete APA references in the written report. Explicitly disclose AI assistance in accordance with the course requirements. Do not present proposed team roles as confirmed completed contributions."
)

new("Appendix · complete held-out comparison", "Reference table")
headers = ["Model", "Accuracy", "Precision", "Recall", "F1", "AP"]
xs = [0.7, 5.1, 6.65, 8.2, 9.75, 11.25]
for x, h in zip(xs, headers):
    text(h, x, 2.1, 4 if x < 1 else 1.4, 0.45, 17, TEAL, True)
labels = {
    "logistic_full": "Logistic · full",
    "forest_full": "Forest · full",
    "logistic_no_page_values": "Logistic · no PageValues",
    "forest_no_page_values": "Forest · no PageValues",
    "logistic_reduced": "Logistic · five features",
    "forest_reduced": "Forest · five features",
    "dummy_prior": "Prior baseline",
}
for i, (key, row) in enumerate(M.iterrows()):
    y = 2.7 + i * 0.43
    if i % 2 == 0:
        box(0.6, y - 0.02, 12.1, 0.42, LIGHT)
    vals = [labels[key]] + [
        f"{row[k]:.3f}"
        for k in ["accuracy", "precision", "recall", "f1", "average_precision"]
    ]
    for x, v in zip(xs, vals):
        text(v, x, y, 4.3 if x < 1 else 1.4, 0.4, 16)
text(
    "Source: reports/test_metrics.csv. Threshold = 0.5; AP is threshold independent.",
    0.7,
    6.05,
    12,
    0.5,
    16,
    GRAY,
)
finish(
    "Optional appendix, not part of the main timed talk. Use this table when asked about all configurations. The prior reference has high accuracy because most sessions do not purchase, but its precision, recall, and F1 are zero at the threshold. ROC AUC and balanced accuracy are available in the saved CSV."
)

path = OUT / "project_presentation.pptx"
if path.exists() and not (OUT / "project_presentation_original.pptx").exists():
    shutil.copy2(path, OUT / "project_presentation_original.pptx")
prs.save(path)
for i, img in enumerate(previews, 1):
    img.save(ASSETS / f"slide_{i:02}.png")
thumbs = Image.new("RGB", (1600, ((len(previews) + 3) // 4) * 245), "#DAE3E9")
for i, img in enumerate(previews):
    thumbs.paste(
        img.resize((384, 216)), ((i % 4) * 400 + 8, (i // 4) * 245 + 8)
    )
thumbs.save(OUT / "presentation_preview.jpg", quality=90)
print(f"Saved {len(prs.slides)} slides to {path}")
