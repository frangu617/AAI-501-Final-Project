"""Exploratory analysis and K-Means session segmentation.

Adapted from Jagan Bakkiyanathan's notebook
(from jagan/7_1_Online_Shopper_purchasing_intention_v2.ipynb) and
refactored into a script by Claude (Anthropic), December 2026.
Uses the same cleaning, seed and 80/20 stratified split as
run_experiments.py. Revenue is never a clustering input; it is only
used afterward to compare purchase rates across clusters.

Run from the repository root: python src/run_clustering.py.
"""

from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.metrics import silhouette_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from run_experiments import NUMERIC, SEED, load_data  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
FIG = OUT / "figures"
CLUSTER_FEATURES = [c for c in NUMERIC if c != "PageValues"]
MONTHS = [
    "Feb",
    "Mar",
    "May",
    "June",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]
BLUE, ORANGE = "#2a6f97", "#e07a2f"


def bar(series, title, ylabel, filename, highlight=None, labels=None):
    """Save a simple labelled bar chart."""
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = [ORANGE if i == highlight else BLUE for i in series.index]
    ax.bar(
        [str(i) for i in (labels or series.index)], series.values, color=colors
    )
    for x, v in enumerate(series.values):
        ax.text(x, v, f"{v:.1f}", ha="center", va="bottom", fontsize=9)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / filename, dpi=160)
    plt.close(fig)


def exploratory(data, train):
    """Descriptive summaries; correlations use training rows only."""
    month = data.groupby("Month").Revenue.agg(["size", "sum", "mean"])
    month = month.reindex(MONTHS)
    month.to_csv(OUT / "eda_month_summary.csv")
    bar(
        month["mean"] * 100,
        "Purchase rate by month (all cleaned sessions)",
        "Purchase rate (%)",
        "eda_month.png",
        highlight=month["mean"].idxmax(),
    )

    behavior = (
        data.groupby("Revenue")[
            [
                "Administrative",
                "Informational",
                "ProductRelated",
                "ProductRelated_Duration",
                "BounceRates",
                "ExitRates",
                "PageValues",
            ]
        ]
        .mean()
        .T
    )
    behavior.columns = ["No purchase", "Purchase"]
    behavior.to_csv(OUT / "eda_behavior_by_revenue.csv")
    fig, ax = plt.subplots(figsize=(7, 4))
    pages = behavior.loc[["Administrative", "Informational", "ProductRelated"]]
    pages.plot.bar(ax=ax, color=[BLUE, ORANGE], rot=0)
    ax.set_title("Average pages visited per session")
    ax.set_ylabel("Pages")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "eda_pages.png", dpi=160)
    plt.close(fig)

    corr = train[NUMERIC].corr()
    fig, ax = plt.subplots(figsize=(8, 6.5))
    image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(
        range(len(NUMERIC)), NUMERIC, rotation=60, ha="right", fontsize=8
    )
    ax.set_yticks(range(len(NUMERIC)), NUMERIC, fontsize=8)
    for i in range(len(NUMERIC)):
        for j in range(len(NUMERIC)):
            ax.text(
                j,
                i,
                f"{corr.iloc[i, j]:.2f}",
                ha="center",
                va="center",
                fontsize=6,
            )
    fig.colorbar(image)
    ax.set_title("Correlation of numeric features (training data)")
    fig.tight_layout()
    fig.savefig(FIG / "eda_correlation.png", dpi=160)
    plt.close(fig)
    return month, behavior, corr


def clustering(train):
    """Choose k in 2..6 by silhouette, then profile clusters."""
    prep = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )
    matrix = prep.fit_transform(train[CLUSTER_FEATURES])
    rows = []
    for k in range(2, 7):
        model = KMeans(n_clusters=k, random_state=SEED, n_init=20)
        labels = model.fit_predict(matrix)
        rows.append(
            {
                "k": k,
                "inertia": model.inertia_,
                "silhouette": silhouette_score(
                    matrix, labels, sample_size=5000, random_state=SEED
                ),
            }
        )
    selection = pd.DataFrame(rows)
    selection.to_csv(OUT / "cluster_selection.csv", index=False)
    best_k = int(selection.loc[selection.silhouette.idxmax(), "k"])

    model = KMeans(n_clusters=best_k, random_state=SEED, n_init=20)
    frame = train[CLUSTER_FEATURES + ["Revenue"]].copy()
    frame["cluster"] = model.fit_predict(matrix)
    profile = (
        frame.groupby("cluster")
        .agg(
            sessions=("Revenue", "size"),
            purchases=("Revenue", "sum"),
            purchase_rate=("Revenue", "mean"),
            product_pages=("ProductRelated", "mean"),
            product_seconds=("ProductRelated_Duration", "mean"),
            bounce_rate=("BounceRates", "mean"),
            exit_rate=("ExitRates", "mean"),
        )
        .sort_values("purchase_rate", ascending=False)
    )
    profile.to_csv(OUT / "cluster_profiles.csv")

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    axes[0].plot(selection.k, selection.inertia, "o-", color=BLUE)
    axes[0].set_title("Inertia (elbow)")
    axes[1].plot(selection.k, selection.silhouette, "o-", color=ORANGE)
    axes[1].set_title("Silhouette score")
    for ax in axes:
        ax.set_xlabel("Number of clusters k")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "cluster_selection.png", dpi=160)
    plt.close(fig)

    bar(
        profile.purchase_rate * 100,
        f"Purchase rate by K-Means cluster (k = {best_k}, training data)",
        "Purchase rate (%)",
        "cluster_purchase_rate.png",
        highlight=profile.index[0],
        labels=[
            f"Cluster {c}\n(n={n:,})"
            for c, n in zip(profile.index, profile.sessions)
        ],
    )
    return selection, profile, best_k


def main():
    """Write EDA and clustering tables and figures to reports/."""
    FIG.mkdir(parents=True, exist_ok=True)
    data, _ = load_data(ROOT / "dataset/online_shoppers_intention.csv")
    train, _ = train_test_split(
        data, test_size=0.2, random_state=SEED, stratify=data.Revenue
    )
    month, behavior, _ = exploratory(data, train)
    selection, profile, best_k = clustering(train)
    summary = {
        "best_k": best_k,
        "silhouette": selection.set_index("k").silhouette.round(3).to_dict(),
        "overall_train_rate": float(train.Revenue.mean()),
        "profiles": profile.round(4).reset_index().to_dict("records"),
        "month_rate": (month["mean"] * 100).round(2).to_dict(),
        "month_sessions": month["size"].to_dict(),
        "behavior": behavior.round(3).to_dict(),
    }
    (OUT / "clustering_summary.json").write_text(
        json.dumps(summary, indent=2, default=int)
    )
    print(json.dumps(summary, indent=2, default=int))


if __name__ == "__main__":
    main()
