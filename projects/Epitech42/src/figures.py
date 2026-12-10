from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BG = "#1B2838"
PANEL = "#2A475E"
TEXT = "#C7D5E0"
BLUE = "#66C0F4"
RED = "#A34C25"
GREEN = "#A4D007"


def style(ax):
    """Puts the dark Steam colours on a chart.

    @param ax: matplotlib Axes
    """
    ax.set_facecolor(BG)
    ax.tick_params(colors=TEXT)
    for side in ax.spines.values():
        side.set_color(PANEL)
    ax.grid(color=PANEL, linewidth=0.6)
    ax.yaxis.label.set_color(TEXT)


def game_figure(monthly, news, path):
    """Chart of one game: positive share on top, reviews per month below, a green line per major update.

    @param monthly: monthly table of the game
    @param news: announcements of the game
    @param path: where to save the PNG
    """
    m = monthly[monthly["complete"]].copy()
    m["when"] = m["month"].dt.to_timestamp()
    major = news.loc[news["label"] == "major", "month"].drop_duplicates().dt.to_timestamp()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 6), sharex=True, facecolor=BG,
                                      gridspec_kw={"height_ratios": [3, 2]})
    for ax in (top, bottom):
        style(ax)
        for when in major:
            ax.axvline(when, color=GREEN, linewidth=0.8, alpha=0.7)
    top.plot(m["when"], m["share_positive"] * 100, color=BLUE, linewidth=1.6)
    top.set_ylabel("Positive reviews (%)")
    top.set_title(f"{m['game'].iloc[0]}: share of positive reviews by month, green lines = major updates",
                  color="white", loc="left", fontsize=12)
    bottom.bar(m["when"], m["positive"], width=25, color=BLUE)
    bottom.bar(m["when"], m["negative"], width=25, bottom=m["positive"], color=RED)
    bottom.set_ylabel("Reviews per month")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)


def summary_figure(impact, path):
    """Chart of all games: one dot per update month, the white bar is the median.

    @param impact: impact table
    @param path: where to save the PNG
    """
    games = list(dict.fromkeys(impact["game"]))
    fig, ax = plt.subplots(figsize=(11, 5), facecolor=BG)
    style(ax)
    for i, game in enumerate(games):
        for kind, shift, color in (("major", -0.15, GREEN), ("patch", 0.15, BLUE)):
            v = impact.loc[(impact["game"] == game) & (impact["kind"] == kind), "share_change_pp"]
            ax.scatter([i + shift] * len(v), v, color=color, alpha=0.7, s=22,
                       label=f"{kind} update months" if i == 0 else None)
            if len(v):
                ax.hlines(v.median(), i + shift - 0.12, i + shift + 0.12, color="white", linewidth=2)
    ax.axhline(0, color=TEXT, linewidth=0.8)
    ax.set_xticks(range(len(games)), games, color=TEXT)
    ax.set_ylabel("Change in positive share vs trend (points)")
    ax.set_title("Positive share in the 3 months after an update, compared with the trend (white bar = median)",
                 color="white", loc="left", fontsize=12)
    ax.legend(facecolor=PANEL, edgecolor=PANEL, labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)


def make_figures(processed, out):
    """Draws one chart per game and the summary chart from the processed CSV files.

    @param processed: folder with the processed CSV files (Path)
    @param out: folder for the PNG files (Path)
    """
    out.mkdir(parents=True, exist_ok=True)
    news = pd.read_csv(processed / "announcements.csv")
    news["month"] = pd.PeriodIndex(news["month"], freq="M")
    for path in sorted(processed.glob("monthly_*.csv")):
        monthly = pd.read_csv(path)
        monthly["month"] = pd.PeriodIndex(monthly["month"], freq="M")
        appid = monthly["appid"].iloc[0]
        game_figure(monthly, news[news["appid"] == appid], out / f"{appid}.png")
    summary_figure(pd.read_csv(processed / "impact.csv"), out / "summary.png")
