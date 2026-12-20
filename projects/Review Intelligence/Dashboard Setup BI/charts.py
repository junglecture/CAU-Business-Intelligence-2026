"""Matplotlib and Seaborn charts for the Review Intelligence dashboard.

The chart API is kept independent of Streamlit so figures can be tested,
rendered in notebooks, or displayed by the dashboard. The dark neon palette
matches the CSS theme in theme.py.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle, Patch, Wedge
from matplotlib.ticker import PercentFormatter

import dashboard_core as core

# ------------------------------------------------------------------ palette
CYAN = "#22d3ee"
TEAL = "#2dd4bf"
BLUE = "#3b82f6"
VIOLET = "#8b5cf6"
CORAL = "#ff4d6d"
AMBER = "#fbbf24"
PINK = "#f472b6"
TEXT = "#dbe7ff"
MUTED = "#9aadd0"
GRID = "#263858"
GREY = "#64748b"
PANEL = "#0b1630"
BG = "#071126"

sns.set_theme(style="darkgrid", rc={
    "figure.facecolor": PANEL,
    "axes.facecolor": PANEL,
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": TEXT,
    "axes.titleweight": "bold",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TEXT,
    "grid.color": GRID,
    "grid.alpha": 0.55,
    "font.size": 10,
    "figure.dpi": 120,
})


def _fig(width=6.2, height=3.2):
    fig, ax = plt.subplots(figsize=(width, height), facecolor=PANEL)
    ax.set_facecolor(PANEL)
    return fig, ax


def _finish(fig, axes=None):
    """Apply readable dark-theme styling and return the figure."""
    axes = fig.axes if axes is None else axes
    for ax in axes:
        ax.tick_params(colors=MUTED, labelsize=9)
        ax.xaxis.label.set_color(MUTED)
        ax.yaxis.label.set_color(MUTED)
        ax.title.set_color(TEXT)
        for spine in ax.spines.values():
            spine.set_color(GRID)
        ax.grid(color=GRID, alpha=0.55, linewidth=0.7)
        ax.set_axisbelow(True)
    fig.patch.set_facecolor(PANEL)
    fig.tight_layout(pad=1.25)
    return fig


def _legend(ax, *args, **kwargs):
    leg = ax.legend(*args, frameon=False, labelcolor=TEXT, **kwargs)
    if leg:
        for t in leg.get_texts():
            t.set_color(TEXT)
    return leg


def _sample_text(n):
    return f"n={int(n):,}"


# ------------------------------------------------------------------ dashboard
def rec_rate_by_category(tbl, overall_rec):
    """Recommended share by department; the weakest reliable department is coral."""
    g = tbl.assign(rec_rate=1 - tbl["not_rec_rate"]).sort_values("rec_rate", ascending=True)
    reliable = g[~g["low_sample"]]
    worst = reliable["rec_rate"].idxmin() if len(reliable) else None
    colors = [GREY if row.low_sample else (CORAL if idx == worst else CYAN)
              for idx, row in g.iterrows()]
    fig, ax = _fig(6.2, max(2.9, 0.42 * len(g) + 1.05))
    bars = ax.barh(g.index.astype(str), g["rec_rate"], color=colors, height=0.62,
                   edgecolor="#0b1630", linewidth=1.0)
    for bar, (_, row) in zip(bars, g.iterrows()):
        ax.text(min(bar.get_width() + 0.012, 1.02), bar.get_y() + bar.get_height() / 2,
                f"{row.rec_rate:.1%}  ·  {_sample_text(row.reviews)}",
                va="center", ha="left", color=TEXT, fontsize=8.5)
    ax.axvline(overall_rec, color=AMBER, linestyle=(0, (4, 3)), linewidth=1.5,
               label=f"Overall {overall_rec:.1%}")
    ax.set_xlim(0, 1.28)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Reviews recommending the product")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _legend(ax, loc="lower right", fontsize=8)
    return _finish(fig)


def sentiment_donut(n_rec, n_not):
    """Donut chart of the customer-reported recommendation labels."""
    total = n_rec + n_not
    fig, ax = _fig(4.4, 3.15)
    wedges, _ = ax.pie([n_rec, n_not], startangle=90, counterclock=False,
                       colors=[CYAN, CORAL],
                       wedgeprops={"width": 0.34, "edgecolor": PANEL, "linewidth": 3})
    ax.text(0, 0.06, f"{total:,}", ha="center", va="center", color=TEXT,
            fontsize=19, fontweight="bold")
    ax.text(0, -0.19, "REVIEWS", ha="center", va="center", color=MUTED,
            fontsize=8, fontweight="bold")
    labels = [f"Recommended  {n_rec:,} ({n_rec / total:.1%})",
              f"Not recommended  {n_not:,} ({n_not / total:.1%})"]
    _legend(ax, wedges, labels, loc="lower center", bbox_to_anchor=(0.5, -0.10),
            fontsize=8, ncol=1)
    ax.set(aspect="equal")
    return _finish(fig)


def age_trend(ab):
    """Compare recommendation counts by reviewer age band (the data has no dates)."""
    fig, ax = _fig(6.1, 3.0)
    x = np.arange(len(ab))
    rec = ab["recommended"].to_numpy()
    not_rec = ab["not_recommended"].to_numpy()
    ax.fill_between(x, rec, color=CYAN, alpha=0.12)
    ax.fill_between(x, not_rec, color=CORAL, alpha=0.13)
    ax.plot(x, rec, color=CYAN, marker="o", markersize=5, linewidth=2.3,
            markeredgecolor=PANEL, label="Recommended")
    ax.plot(x, not_rec, color=CORAL, marker="o", markersize=5, linewidth=2.3,
            markeredgecolor=PANEL, label="Not recommended")
    ax.set_xticks(x, ab["band"].astype(str))
    ax.set_xlabel("Reviewer age band")
    ax.set_ylabel("Reviews")
    ax.grid(axis="x", visible=False)
    _legend(ax, loc="upper left", fontsize=8, ncol=2)
    return _finish(fig)


def gauge(p, thr):
    """Neon semicircle meter for a review's probability of being not recommended."""
    p = float(np.clip(p, 0, 1))
    thr = float(np.clip(thr, 0.01, 0.99))
    color = CORAL if p >= thr else CYAN
    angle = 180 - 180 * p
    threshold_angle = 180 - 180 * thr
    fig, ax = _fig(3.5, 2.05)
    ax.set_aspect("equal")
    ax.set_xlim(-1.18, 1.18)
    ax.set_ylim(-0.22, 1.12)
    ax.axis("off")
    # Background arc, then colored zones: low-risk left side and flag zone right side.
    ax.add_patch(Wedge((0, 0), 1.0, 0, 180, width=0.17, facecolor=GRID, edgecolor="none"))
    ax.add_patch(Wedge((0, 0), 1.0, threshold_angle, 180, width=0.17,
                       facecolor=CYAN, alpha=0.88, edgecolor="none"))
    ax.add_patch(Wedge((0, 0), 1.0, 0, threshold_angle, width=0.17,
                       facecolor=CORAL, alpha=0.82, edgecolor="none"))
    # Highlight the current probability along the arc.
    ax.add_patch(Wedge((0, 0), 0.79, angle, 180, width=0.07,
                       facecolor=color, alpha=0.95, edgecolor="none"))
    # Threshold marker and pointer.
    for a, col, lw in [(threshold_angle, TEXT, 1.8), (angle, color, 2.4)]:
        rad = np.deg2rad(a)
        ax.plot([0.76 * np.cos(rad), 0.99 * np.cos(rad)],
                [0.76 * np.sin(rad), 0.99 * np.sin(rad)], color=col, linewidth=lw,
                solid_capstyle="round", zorder=4)
    ax.add_patch(Circle((0, 0), 0.055, color=TEXT, zorder=5))
    ax.text(0, 0.30, f"{p:.1%}", ha="center", va="center", fontsize=25,
            fontweight="bold", color=color)
    ax.text(0, 0.06, "P(NOT RECOMMENDED)", ha="center", va="center", fontsize=7.5,
            color=MUTED, fontweight="bold")
    ax.text(-1.02, -0.07, "0%", ha="center", color=MUTED, fontsize=8)
    ax.text(1.02, -0.07, "100%", ha="center", color=MUTED, fontsize=8)
    ax.text(0, 1.04, f"Threshold {thr:.2f}", ha="center", color=AMBER, fontsize=8)
    return _finish(fig)


# ------------------------------------------------------------ reviews analysis
def rating_dist(df):
    """Share of all reviews at each one-to-five-star rating."""
    s = df["Rating"].value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0)
    colors = [CORAL, "#fb923c", GREY, BLUE, CYAN]
    fig, ax = _fig(6.2, 3.1)
    bars = ax.bar([f"{i}★" for i in s.index], s.values, color=colors,
                  edgecolor=PANEL, linewidth=1.2, width=0.68)
    for bar, value in zip(bars, s.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.012, f"{value:.1%}",
                ha="center", va="bottom", color=TEXT, fontsize=9)
    ax.set_ylim(0, max(float(s.max()) * 1.2, 0.15))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Customer rating")
    ax.set_ylabel("Share of reviews")
    ax.grid(axis="x", visible=False)
    return _finish(fig)


def rating_stack(df, col):
    """100% stacked rating mix by category, with low-sample groups marked."""
    ct = pd.crosstab(df[col], df["Rating"], normalize="index").reindex(
        columns=[1, 2, 3, 4, 5], fill_value=0)
    counts = df[col].value_counts()
    order = core.category_table(df, col).index[::-1]
    ct = ct.reindex(order)
    labels = [f"{name}{' *' if counts[name] < core.MIN_REVIEWS else ''}  (n={counts[name]:,})"
              for name in ct.index]
    colors = {1: CORAL, 2: "#fb923c", 3: GREY, 4: BLUE, 5: CYAN}
    fig, ax = _fig(7.0, max(3.0, 0.34 * len(ct) + 1.25))
    left = np.zeros(len(ct))
    for rating in [1, 2, 3, 4, 5]:
        vals = ct[rating].to_numpy()
        ax.barh(labels, vals, left=left, color=colors[rating], height=0.68,
                edgecolor=PANEL, linewidth=0.5, label=f"{rating}★")
        for y, (start, value) in enumerate(zip(left, vals)):
            if value >= 0.10:
                ax.text(start + value / 2, y, f"{value:.0%}", ha="center", va="center",
                        fontsize=7, color="#06101f" if rating in (3, 5) else "#ffffff")
        left += vals
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Share within category")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _legend(ax, loc="lower right", bbox_to_anchor=(1.0, 1.01), ncol=5, fontsize=8)
    return _finish(fig)


def rate_bars(tbl, overall):
    """Not-recommended rate by category; grey bars have fewer than 30 reviews."""
    g = tbl.sort_values("not_rec_rate", ascending=True)
    labels = [f"{name}{' *' if row.low_sample else ''}  ({int(row.reviews):,})"
              for name, row in g.iterrows()]
    colors = [GREY if row.low_sample else CORAL for _, row in g.iterrows()]
    fig, ax = _fig(6.4, max(2.9, 0.38 * len(g) + 1.15))
    bars = ax.barh(labels, g["not_rec_rate"], color=colors, height=0.62,
                   edgecolor=PANEL, linewidth=0.8)
    for bar, rate in zip(bars, g["not_rec_rate"]):
        ax.text(bar.get_width() + 0.006, bar.get_y() + bar.get_height() / 2,
                f"{rate:.1%}", va="center", color=TEXT, fontsize=8.5)
    ax.axvline(overall, color=AMBER, linestyle=(0, (4, 3)), linewidth=1.5,
               label=f"Overall {overall:.1%}")
    ax.set_xlim(0, max(float(g["not_rec_rate"].max()) * 1.35, overall * 1.25, 0.08))
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Not-recommended rate")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _legend(ax, loc="lower right", fontsize=8)
    return _finish(fig)


def actual_vs_pred(g):
    """Compare actual and predicted test-set complaint rates category by category."""
    g = g.sort_values("actual_rate", ascending=True).copy()
    labels = [f"{name}{' *' if row.low_sample else ''}  (n={int(row.test_reviews):,})"
              for name, row in g.iterrows()]
    fig, ax = _fig(7.0, max(3.0, 0.38 * len(g) + 1.2))
    for y, (_, row) in enumerate(g.iterrows()):
        ax.plot([row.actual_rate, row.predicted_rate], [y, y], color=GREY,
                linewidth=2.2, alpha=0.8, zorder=1)
    ax.scatter(g["actual_rate"], np.arange(len(g)), color=CYAN, s=48,
               edgecolor=PANEL, linewidth=0.9, label="Actual", zorder=3)
    ax.scatter(g["predicted_rate"], np.arange(len(g)), color=AMBER, s=52,
               marker="D", edgecolor=PANEL, linewidth=0.9, label="Predicted", zorder=3)
    ax.set_yticks(np.arange(len(g)), labels)
    ax.set_xlim(0, max(float(g[["actual_rate", "predicted_rate"]].to_numpy().max()) * 1.22, 0.1))
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Not-recommended rate")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _legend(ax, loc="lower right", fontsize=8, ncol=2)
    return _finish(fig)


# ----------------------------------------------------------- model performance
def confusion(row, title):
    """Dark confusion matrix. Positive class is not recommended."""
    values = np.array([[row.TP, row.FN], [row.FP, row.TN]], dtype=float)
    correct = np.array([[1, 0], [0, 1]], dtype=int)
    cmap = ListedColormap(["#39223a", "#123d4b"])
    fig, ax = _fig(4.4, 3.25)
    sns.heatmap(correct, cmap=cmap, cbar=False, linewidths=2, linecolor=PANEL,
                annot=False, xticklabels=["Pred: not rec.", "Pred: rec."],
                yticklabels=["Actual: not rec.", "Actual: rec."], ax=ax)
    labels = [[f"TP\n{int(values[0, 0]):,}", f"FN\n{int(values[0, 1]):,}"],
              [f"FP\n{int(values[1, 0]):,}", f"TN\n{int(values[1, 1]):,}"]]
    for i in range(2):
        for j in range(2):
            ax.text(j + 0.5, i + 0.5, labels[i][j], ha="center", va="center",
                    color=TEXT, fontsize=12, fontweight="bold")
    ax.set_title(title, loc="left", fontsize=10, pad=10)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=0, labelsize=8)
    ax.tick_params(axis="y", rotation=0, labelsize=8)
    return _finish(fig)


def model_comparison(res):
    """Grouped comparison of accuracy, precision, recall, F1 and Macro-F1."""
    metrics = ["Accuracy", "Precision", "Recall", "F1", "Macro-F1"]
    palette = [GREY, BLUE, CYAN, VIOLET]
    names = list(res.index)
    x = np.arange(len(metrics))
    width = min(0.34, 0.78 / max(len(names), 1))
    fig, ax = _fig(8.2, 3.7)
    for i, name in enumerate(names):
        vals = res.loc[name, metrics].to_numpy(dtype=float)
        offset = (i - (len(names) - 1) / 2) * width
        bars = ax.bar(x + offset, vals, width=width, color=palette[i % len(palette)],
                      edgecolor=PANEL, linewidth=0.7, label=name)
        for bar, value in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.025, f"{value:.2f}",
                    ha="center", va="bottom", color=TEXT, fontsize=7)
    ax.set_xticks(x, metrics)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Score")
    ax.grid(axis="x", visible=False)
    _legend(ax, loc="upper center", bbox_to_anchor=(0.5, 1.20), ncol=2, fontsize=8)
    return _finish(fig)


def threshold_fig(sw, thr, team):
    """Precision, recall and F1 across decision thresholds."""
    fig, ax = _fig(8.0, 3.8)
    for col, color, ls in [("Precision", BLUE, "-"), ("Recall", CORAL, "-"), ("F1", CYAN, "--")]:
        ax.plot(sw["threshold"], sw[col], color=color, linewidth=2.2, linestyle=ls, label=col)
    ax.axvline(thr, color=TEXT, linewidth=1.5, linestyle="-", label=f"Current {thr:.2f}")
    if abs(thr - team) > 1e-9:
        ax.axvline(team, color=AMBER, linewidth=1.5, linestyle=":", label=f"Team {team:.2f}")
    ax.set_xlim(0.05, 0.95)
    ax.set_ylim(0, 1.04)
    ax.set_xlabel("Decision threshold on P(not recommended)")
    ax.set_ylabel("Test-set score")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    _legend(ax, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, fontsize=8)
    return _finish(fig)


# -------------------------------------------------------------- business insights
def terms_fig(terms, toward_not_rec, n=15):
    """Highest-weight terms on either side of the not-recommended decision."""
    if toward_not_rec:
        g = terms.head(n).iloc[::-1]
        title = "Pushes toward NOT recommended"
    else:
        g = terms.tail(n)
        title = "Pushes toward recommended"
    vals = g["weight"].to_numpy()
    colors = [CORAL if v > 0 else CYAN for v in vals]
    fig, ax = _fig(6.2, max(3.6, 0.30 * len(g) + 1.15))
    ax.barh(g["term"], vals, color=colors, height=0.68, edgecolor=PANEL, linewidth=0.8)
    ax.axvline(0, color=TEXT, linewidth=0.9, alpha=0.65)
    ax.set_title(title, loc="left", fontsize=10, pad=8)
    ax.set_xlabel("Coefficient (positive = not recommended)")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig)


def word_freq_fig(wf, n=15):
    """Compare the share of recommended and not-recommended reviews using each word."""
    g = wf.head(n).iloc[::-1]
    y = np.arange(len(g))
    h = 0.34
    fig, ax = _fig(7.2, max(3.8, 0.32 * len(g) + 1.25))
    ax.barh(y - h / 2, g["share_not_rec"], height=h, color=CORAL,
            edgecolor=PANEL, label="Not recommended")
    ax.barh(y + h / 2, g["share_rec"], height=h, color=CYAN,
            edgecolor=PANEL, label="Recommended")
    ax.set_yticks(y, g["word"])
    xmax = float(g[["share_not_rec", "share_rec"]].to_numpy().max())
    ax.set_xlim(0, max(xmax * 1.22, 0.05))
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Share of reviews containing the word")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _legend(ax, loc="lower right", fontsize=8, ncol=2)
    return _finish(fig)


def themes_fig(themes):
    """Complaint themes ranked by lift in not-recommended reviews."""
    t = themes.sort_values("lift", ascending=True)
    fig, ax = _fig(6.6, max(3.0, 0.42 * len(t) + 1.2))
    colors = [CORAL if v >= 1.5 else (AMBER if v >= 1 else GREY) for v in t["lift"]]
    bars = ax.barh(t.index.astype(str), t["lift"], color=colors, height=0.62,
                   edgecolor=PANEL, linewidth=0.8)
    for bar, value in zip(bars, t["lift"]):
        ax.text(bar.get_width() + 0.035, bar.get_y() + bar.get_height() / 2,
                f"{value:.1f}×", color=TEXT, va="center", fontsize=8.5)
    ax.axvline(1, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.2)
    ax.set_xlim(0, max(float(t["lift"].max()) * 1.25, 1.6))
    ax.set_xlabel("Lift vs recommended reviews  ·  1× = equal share")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig)


def products_fig(tbl, by, overall):
    """Rank products by complaint count or complaint rate."""
    g = tbl.iloc[::-1]
    labels = [f"ID {i} · {c}" for i, c in zip(g.index, g["cls"])]
    fig, ax = _fig(7.2, max(3.6, 0.36 * len(g) + 1.2))
    if by == "count":
        values = g["not_recommended"]
        bars = ax.barh(labels, values, color=CORAL, height=0.62, edgecolor=PANEL)
        for bar, (_, row) in zip(bars, g.iterrows()):
            ax.text(bar.get_width() + max(float(values.max()) * 0.015, 0.2),
                    bar.get_y() + bar.get_height() / 2,
                    f"{int(row.not_recommended)}  ·  {row.not_rec_rate:.0%} of {int(row.reviews)}",
                    color=TEXT, va="center", fontsize=8)
        ax.set_xlim(0, max(float(values.max()) * 1.48, 1))
        ax.set_xlabel("Not-recommended reviews")
    else:
        values = g["not_rec_rate"]
        bars = ax.barh(labels, values, color=CORAL, height=0.62, edgecolor=PANEL)
        for bar, (_, row) in zip(bars, g.iterrows()):
            ax.text(bar.get_width() + 0.008, bar.get_y() + bar.get_height() / 2,
                    f"{row.not_rec_rate:.0%}  ·  {int(row.not_recommended)}/{int(row.reviews)}  ·  {row.avg_rating:.1f}★",
                    color=TEXT, va="center", fontsize=8)
        ax.axvline(overall, color=AMBER, linestyle=(0, (4, 3)), linewidth=1.4,
                   label=f"Overall {overall:.1%}")
        ax.set_xlim(0, max(float(values.max()) * 1.62, overall * 1.3, 0.08))
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.set_xlabel("Not-recommended rate")
        _legend(ax, loc="lower right", fontsize=8)
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig)


def contrib_fig(words, n=8):
    """Show review words that push toward either prediction."""
    g = pd.concat([words.head(n), words.tail(n)]).drop_duplicates("term").sort_values("contribution")
    vals = g["contribution"].to_numpy()
    colors = [CORAL if value > 0 else CYAN for value in vals]
    fig, ax = _fig(7.0, max(2.8, 0.34 * len(g) + 1.15))
    ax.barh(g["term"], vals, color=colors, height=0.64, edgecolor=PANEL, linewidth=0.8)
    ax.axvline(0, color=TEXT, linewidth=0.9, alpha=0.75)
    ax.set_xlabel("← toward recommended       toward NOT recommended →")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig)
