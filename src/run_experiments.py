"""Reproduce AAI-501 experiments. AI assistance: OpenAI Codex, Dec. 2026.

All model choices use training-fold average precision, never test outcomes.
Run from the repository root: python src/run_experiments.py.
"""

from pathlib import Path
import hashlib
import json
import platform

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
SEED = 42
NUMERIC = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
    "BounceRates",
    "ExitRates",
    "PageValues",
    "SpecialDay",
]
CATEGORY = [
    "Month",
    "OperatingSystems",
    "Browser",
    "Region",
    "TrafficType",
    "VisitorType",
]
FEATURES = NUMERIC + CATEGORY + ["Weekend"]
# Fixed a priori from the project question, not selected using test outcomes.
REDUCED = [
    "ProductRelated",
    "ProductRelated_Duration",
    "ExitRates",
    "Month",
    "VisitorType",
]


def load_data(path):
    """Validate, normalize and deduplicate the local source; retain row IDs."""
    data = pd.read_csv(path)
    if set(data.columns) != set(FEATURES + ["Revenue"]):
        raise ValueError("Unexpected source schema")
    for col in NUMERIC:
        data[col] = pd.to_numeric(data[col], errors="raise")
        values = data[col].dropna()
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Invalid numeric data: {col}")
    for col in ["BounceRates", "ExitRates", "SpecialDay"]:
        if not data[col].dropna().between(0, 1).all():
            raise ValueError(f"Invalid rate: {col}")
    for col in CATEGORY:
        data[col] = data[col].astype("string").str.strip().replace("", pd.NA)
        if col in ["OperatingSystems", "Browser", "Region", "TrafficType"]:
            values = pd.to_numeric(data[col], errors="raise")
            if ((values.dropna() < 1) | (values.dropna() % 1 != 0)).any():
                raise ValueError(f"Invalid category code: {col}")
            data[col] = values.astype("Int64").astype("string")
        data[col] = data[col].astype(object).where(data[col].notna(), np.nan)
    for col in ["Weekend", "Revenue"]:
        tokens = data[col].astype("string").str.strip().str.lower()
        mapping = {"true": 1, "false": 0, "1": 1, "0": 0}
        if (tokens.notna() & ~tokens.isin(mapping)).any():
            raise ValueError(f"Invalid boolean: {col}")
        data[col] = tokens.map(mapping).astype(float)
    if data.Revenue.isna().any():
        raise ValueError("Missing target")
    data["Revenue"] = data.Revenue.astype(int)
    return data.drop_duplicates(), {
        "raw_rows": len(data),
        "duplicates_removed": int(data.duplicated().sum()),
        "missing_values": int(data.isna().sum().sum()),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def preprocessor(columns):
    """Fresh preprocessing fitted inside each CV fold."""
    numeric = [c for c in NUMERIC if c in columns]
    category = [c for c in CATEGORY if c in columns]
    branches = [
        (
            "numeric",
            Pipeline(
                [
                    ("impute", SimpleImputer(strategy="median")),
                    ("scale", StandardScaler()),
                ]
            ),
            numeric,
        ),
        (
            "category",
            Pipeline(
                [
                    ("impute", SimpleImputer(strategy="most_frequent")),
                    ("encode", OneHotEncoder(handle_unknown="ignore")),
                ]
            ),
            category,
        ),
    ]
    if "Weekend" in columns:
        branches.append(
            ("weekend", SimpleImputer(strategy="most_frequent"), ["Weekend"])
        )
    return ColumnTransformer(branches)


def metrics(y, probability):
    """Purchase-class metrics at the prespecified threshold 0.5."""
    pred = (probability >= 0.5).astype(int)
    return {
        "accuracy": accuracy_score(y, pred),
        "balanced_accuracy": balanced_accuracy_score(y, pred),
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
        "roc_auc": roc_auc_score(y, probability),
        "average_precision": average_precision_score(y, probability),
    }


def main():
    """Tune six configurations, then evaluate frozen models on holdout."""
    OUT.mkdir(exist_ok=True)
    figures = OUT / "figures"
    figures.mkdir(exist_ok=True)
    data, audit = load_data(ROOT / "dataset/online_shoppers_intention.csv")
    train, test = train_test_split(
        data, test_size=0.2, random_state=SEED, stratify=data.Revenue
    )
    x_train, y_train = train[FEATURES], train.Revenue
    x_test, y_test = test[FEATURES], test.Revenue
    assert set(train.index).isdisjoint(test.index)
    pd.DataFrame(
        {
            "source_row": data.index,
            "partition": np.where(
                data.index.isin(train.index), "train", "test"
            ),
        }
    ).to_csv(OUT / "split_manifest.csv", index=False)
    train.groupby("VisitorType").Revenue.agg(["size", "sum", "mean"]).to_csv(
        OUT / "training_visitor_summary.csv"
    )
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    fitted, cv_rows = {}, []
    variants = {
        "full": FEATURES,
        "no_page_values": [c for c in FEATURES if c != "PageValues"],
        "reduced": REDUCED,
    }
    for variant, columns in variants.items():
        for algorithm in ["logistic", "forest"]:
            if algorithm == "logistic":
                model = LogisticRegression(max_iter=3000, random_state=SEED)
                grid = {
                    "model__C": [0.1, 1.0],
                    "model__class_weight": [None, "balanced"],
                }
            else:
                model = RandomForestClassifier(
                    n_estimators=150, random_state=SEED, n_jobs=1
                )
                grid = {
                    "model__min_samples_leaf": [1, 5],
                    "model__class_weight": [None, "balanced"],
                }
            name = f"{algorithm}_{variant}"
            pipeline = Pipeline(
                [("prepare", preprocessor(columns)), ("model", model)]
            )
            search = GridSearchCV(
                pipeline,
                grid,
                scoring="average_precision",
                cv=cv,
                n_jobs=2,
                return_train_score=True,
            )
            search.fit(x_train, y_train)
            fitted[name] = search.best_estimator_
            frame = pd.DataFrame(search.cv_results_)
            frame.insert(0, "experiment", name)
            cv_rows.append(frame)
            print(name, search.best_score_, search.best_params_, flush=True)
    cv_results = pd.concat(cv_rows, ignore_index=True)
    cv_results.to_csv(OUT / "cv_results.csv", index=False)
    # Choose the primary model solely by its training cross-validation score.
    best_row = cv_results.loc[cv_results.mean_test_score.idxmax()]
    selected = best_row.experiment
    dummy = DummyClassifier(strategy="prior").fit(x_train, y_train)
    fitted["dummy_prior"] = dummy
    rows, predictions = (
        [],
        pd.DataFrame({"source_row": test.index, "actual": y_test.to_numpy()}),
    )
    fig_pr, ax_pr = plt.subplots(figsize=(8, 6))
    fig_roc, ax_roc = plt.subplots(figsize=(8, 6))
    fig_cm, axes_cm = plt.subplots(2, 3, figsize=(12, 7))
    groups = []
    for name, model in fitted.items():
        probability = model.predict_proba(x_test)[:, 1]
        row = {"experiment": name, **metrics(y_test, probability)}
        rows.append(row)
        predictions[name] = probability
        if name != "dummy_prior":
            PrecisionRecallDisplay.from_predictions(
                y_test, probability, name=name, ax=ax_pr
            )
            RocCurveDisplay.from_predictions(
                y_test, probability, name=name, ax=ax_roc
            )
            axis = axes_cm.flat[list(fitted).index(name)]
            ConfusionMatrixDisplay.from_predictions(
                y_test, probability >= 0.5, ax=axis, colorbar=False
            )
            axis.set_title(name, fontsize=9)
        for visitor in sorted(x_test.VisitorType.unique()):
            mask = x_test.VisitorType == visitor
            yt, yp = y_test[mask], probability[mask]
            groups.append(
                {
                    "experiment": name,
                    "visitor": visitor,
                    "n": int(mask.sum()),
                    "purchases": int(yt.sum()),
                    "precision": precision_score(
                        yt, yp >= 0.5, zero_division=0
                    ),
                    "recall": recall_score(yt, yp >= 0.5, zero_division=0),
                    "f1": f1_score(yt, yp >= 0.5, zero_division=0),
                }
            )
    ax_pr.axhline(
        y_test.mean(),
        color="gray",
        linestyle="--",
        label="Test purchase prevalence",
    )
    ax_pr.legend(fontsize=8)
    for fig, name in [
        (fig_pr, "precision_recall"),
        (fig_roc, "roc"),
        (fig_cm, "confusion_matrices"),
    ]:
        fig.tight_layout()
        fig.savefig(figures / f"{name}.png", dpi=160)
        plt.close(fig)
    results = pd.DataFrame(rows)
    results.to_csv(OUT / "test_metrics.csv", index=False)
    predictions.to_csv(OUT / "test_predictions.csv", index=False)
    pd.DataFrame(groups).to_csv(OUT / "visitor_metrics.csv", index=False)
    axis = results.set_index("experiment")[
        ["average_precision", "f1", "balanced_accuracy"]
    ].plot.bar(figsize=(11, 6), ylim=(0, 1), rot=30)
    axis.set_ylabel("Held-out score")
    axis.figure.tight_layout()
    axis.figure.savefig(figures / "model_comparison.png", dpi=160)
    plt.close(axis.figure)
    importance = permutation_importance(
        fitted[selected],
        x_test,
        y_test,
        scoring="average_precision",
        n_repeats=5,
        random_state=SEED,
        n_jobs=2,
    )
    imp = pd.DataFrame(
        {
            "feature": FEATURES,
            "mean_ap_decrease": importance.importances_mean,
            "repeat_sd": importance.importances_std,
        }
    )
    imp.sort_values("mean_ap_decrease", ascending=False).to_csv(
        OUT / "permutation_importance.csv", index=False
    )
    ordered = imp.sort_values("mean_ap_decrease").tail(10)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(ordered.feature, ordered.mean_ap_decrease, xerr=ordered.repeat_sd)
    ax.set_xlabel("Decrease in test average precision (5 permutations; SD)")
    ax.set_title(f"Post-evaluation interpretation: {selected}")
    fig.tight_layout()
    fig.savefig(figures / "feature_importance.png", dpi=160)
    plt.close(fig)
    # Paired stratified bootstrap conditions on the fixed fitted models.
    rng = np.random.default_rng(SEED)
    positive = np.flatnonzero(y_test.to_numpy() == 1)
    negative = np.flatnonzero(y_test.to_numpy() == 0)
    boots = {name: [] for name in fitted}
    for _ in range(1000):
        idx = np.concatenate(
            [
                rng.choice(positive, len(positive)),
                rng.choice(negative, len(negative)),
            ]
        )
        for name in fitted:
            boots[name].append(
                average_precision_score(
                    y_test.to_numpy()[idx], predictions[name].to_numpy()[idx]
                )
            )
    intervals = []
    for name, values in boots.items():
        low, high = np.quantile(values, [0.025, 0.975])
        difference = np.asarray(boots[selected]) - values
        dl, dh = np.quantile(difference, [0.025, 0.975])
        intervals.append(
            {
                "experiment": name,
                "ap_low": low,
                "ap_high": high,
                "selected_minus_model_low": dl,
                "selected_minus_model_high": dh,
            }
        )
    pd.DataFrame(intervals).to_csv(
        OUT / "bootstrap_intervals.csv", index=False
    )
    audit.update(
        {
            "clean_rows": len(data),
            "train_rows": len(train),
            "test_rows": len(test),
            "train_purchases": int(y_train.sum()),
            "test_purchases": int(y_test.sum()),
            "seed": SEED,
            "selected_by_cv": selected,
            "python": platform.python_version(),
            "sklearn": sklearn.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "cv_folds": 3,
            "threshold": 0.5,
            "bootstrap_repetitions": 1000,
            "reduced_features": REDUCED,
        }
    )
    (OUT / "run_metadata.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
