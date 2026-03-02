"""Generate charts for the auction analysis."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path


# Colors
BG_COLOR = "#fafaf8"
TEXT_COLOR = "#1a1a1a"
ACCENT = "#8b6914"
ACCENT_LIGHT = "#c4a44a"
MUTED = "#9a9a94"
GRID_COLOR = "#e8e8e4"

ABOVE_COLOR = "#8b6914"
BELOW_COLOR = "#c8c4b8"


def _apply_style():
    """Set global matplotlib style."""
    plt.rcParams.update({
        "figure.facecolor": BG_COLOR,
        "axes.facecolor": BG_COLOR,
        "savefig.facecolor": BG_COLOR,
        "axes.edgecolor": GRID_COLOR,
        "axes.labelcolor": TEXT_COLOR,
        "text.color": TEXT_COLOR,
        "xtick.color": TEXT_COLOR,
        "ytick.color": TEXT_COLOR,
        "grid.color": GRID_COLOR,
        "grid.linewidth": 0.5,
        "axes.grid": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "serif",
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "figure.dpi": 150,
    })


def chart_price_distribution(results, output_dir):
    """Box plot of hammer ratio by medium."""
    _apply_style()
    df = results["df"]

    mediums_sorted = (
        df.groupby("medium")["hammer_ratio"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )

    fig, ax = plt.subplots(figsize=(9, 5.5))

    bp = ax.boxplot(
        [df[df["medium"] == m]["hammer_ratio"].values for m in mediums_sorted],
        labels=[m.replace(" / ", "/\n") for m in mediums_sorted],
        patch_artist=True,
        widths=0.6,
        medianprops={"color": ACCENT, "linewidth": 2},
        whiskerprops={"color": MUTED},
        capprops={"color": MUTED},
        flierprops={"markeredgecolor": MUTED, "markersize": 4},
    )

    for patch in bp["boxes"]:
        patch.set_facecolor(BELOW_COLOR)
        patch.set_edgecolor(MUTED)

    ax.axhline(y=1.0, color=ACCENT, linestyle="--", linewidth=1, alpha=0.6)
    ax.set_ylabel("Hammer / Estimate Ratio")
    ax.set_title("Price Performance by Medium")
    ax.tick_params(axis="x", rotation=30)

    plt.tight_layout()
    path = output_dir / "chart_medium_distribution.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_keyword_frequency(results, output_dir):
    """Horizontal bar: keyword frequency in above vs below estimate lots."""
    _apply_style()
    kdf = results["keyword_df"]

    if kdf.empty:
        return None

    top = kdf.head(15).copy()
    top = top.sort_values("lift", ascending=True)

    fig, ax = plt.subplots(figsize=(8, 6))

    y_pos = np.arange(len(top))
    bar_height = 0.35

    ax.barh(
        y_pos + bar_height / 2, top["above_freq"].values,
        height=bar_height, color=ABOVE_COLOR, label="Above estimate",
    )
    ax.barh(
        y_pos - bar_height / 2, top["below_freq"].values,
        height=bar_height, color=BELOW_COLOR, label="Below estimate",
        edgecolor=MUTED, linewidth=0.5,
    )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(top["keyword"].values)
    ax.set_xlabel("Frequency (proportion of lots)")
    ax.set_title("Keyword Frequency: Above vs. Below Estimate")
    ax.legend(frameon=False, loc="lower right")

    plt.tight_layout()
    path = output_dir / "chart_keyword_frequency.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_year_trend(results, output_dir):
    """Line chart of hammer ratio trend over sale years."""
    _apply_style()
    ys = results["year_stats"]

    fig, ax = plt.subplots(figsize=(9, 4.5))

    ax.plot(
        ys["sale_year"], ys["mean_ratio"],
        color=ACCENT, linewidth=2, marker="o", markersize=4,
    )

    ax.axhline(y=1.0, color=MUTED, linestyle="--", linewidth=1, alpha=0.5)
    ax.fill_between(
        ys["sale_year"], 1.0, ys["mean_ratio"],
        where=ys["mean_ratio"] >= 1.0,
        alpha=0.15, color=ACCENT,
    )

    ax.set_xlabel("Sale Year")
    ax.set_ylabel("Mean Hammer / Estimate Ratio")
    ax.set_title("Auction Performance Over Time")

    plt.tight_layout()
    path = output_dir / "chart_year_trend.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_top_premium_keywords(results, output_dir):
    """Bar chart of top keywords by lift (premium signal strength)."""
    _apply_style()
    kdf = results["keyword_df"]

    if kdf.empty:
        return None

    top = kdf[kdf["lift"] > 1.0].head(15).copy()
    if top.empty:
        return None

    top = top.sort_values("lift", ascending=True)

    fig, ax = plt.subplots(figsize=(8, 5.5))

    colors = [ACCENT if l > 1.5 else ACCENT_LIGHT for l in top["lift"].values]

    ax.barh(top["keyword"].values, top["lift"].values, color=colors, height=0.6)
    ax.axvline(x=1.0, color=MUTED, linestyle="--", linewidth=1)
    ax.set_xlabel("Lift (frequency ratio: above-estimate / below-estimate)")
    ax.set_title('Keywords That Signal Premium Pricing')

    for i, (v, kw) in enumerate(zip(top["lift"].values, top["keyword"].values)):
        ax.text(v + 0.05, i, f"{v:.1f}x", va="center", fontsize=9, color=TEXT_COLOR)

    plt.tight_layout()
    path = output_dir / "chart_premium_keywords.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_medium_heatmap(results, output_dir):
    """Heatmap of medium vs. performance metrics."""
    _apply_style()
    ms = results["medium_stats"].copy()

    if ms.empty:
        return None

    ms = ms.set_index("medium")
    heat_data = ms[["mean_ratio", "pct_above"]].copy()
    heat_data.columns = ["Mean Ratio", "% Above Estimate"]

    fig, ax = plt.subplots(figsize=(7, 5))

    cmap = sns.color_palette("YlOrBr", as_cmap=True)
    sns.heatmap(
        heat_data, annot=True, fmt=".2f", cmap=cmap,
        linewidths=1, linecolor=BG_COLOR,
        cbar_kws={"shrink": 0.8},
        ax=ax,
    )

    ax.set_title("Medium Performance Heatmap")
    ax.tick_params(axis="y", rotation=0)

    plt.tight_layout()
    path = output_dir / "chart_medium_heatmap.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def create_charts(results, output_dir):
    """Generate all charts, return dict of name -> path."""
    output_dir = Path(output_dir)
    charts = {}

    print("  Chart 1/5: Price distribution by medium...")
    charts["medium_distribution"] = chart_price_distribution(results, output_dir)

    print("  Chart 2/5: Keyword frequency comparison...")
    path = chart_keyword_frequency(results, output_dir)
    if path:
        charts["keyword_frequency"] = path

    print("  Chart 3/5: Year trend...")
    charts["year_trend"] = chart_year_trend(results, output_dir)

    print("  Chart 4/5: Premium keywords...")
    path = chart_top_premium_keywords(results, output_dir)
    if path:
        charts["premium_keywords"] = path

    print("  Chart 5/5: Medium heatmap...")
    path = chart_medium_heatmap(results, output_dir)
    if path:
        charts["medium_heatmap"] = path

    print(f"  Generated {len(charts)} charts.")
    return charts
