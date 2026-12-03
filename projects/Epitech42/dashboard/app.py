import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from impact import window
from labels import load_rules
from pipeline import PROCESSED, process
from steam import fetch_game, search_games

BLUE, RED, GREEN, TEXT = "#66C0F4", "#A34C25", "#A4D007", "#C7D5E0"
YEARS = alt.Axis(format="%Y", tickCount="year", labelAngle=0)
KIND_COLORS = alt.Scale(domain=["major", "patch", "other"], range=[GREEN, BLUE, "#8F98A0"])

st.set_page_config(page_title="Steam update impact", layout="wide")


def periods(df, column="month"):
    """Turns a column of "YYYY-MM" texts into monthly periods.

    @param df: table read from a CSV (DataFrame)
    @param column: name of the column to convert (str)
    @return: the same table (DataFrame)
    """
    df[column] = pd.PeriodIndex(df[column], freq="M")
    return df


@st.cache_data
def load_saved():
    """Reads the tables written by src/pipeline.py. Streamlit keeps them in cache.

    @return: (monthly, news, impact, snapshot name)
    """
    monthly = pd.concat(periods(pd.read_csv(p)) for p in sorted(PROCESSED.glob("monthly_*.csv")))
    news = periods(pd.read_csv(PROCESSED / "announcements.csv", parse_dates=["date"]))
    impact = periods(pd.read_csv(PROCESSED / "impact.csv"))
    snapshot = (PROCESSED / "snapshot.txt").read_text().strip()
    return monthly, news, impact, snapshot


@st.cache_data(ttl=3600, show_spinner="Getting the data from Steam...")
def load_live(appid, name):
    """Gets a game from Steam and runs the pipeline on it, for the search page. Kept in cache for one hour.

    @param appid: Steam app id (int)
    @param name: name of the game (str)
    @return: (monthly, news, impact), or None when Steam has no review data
    """
    game = fetch_game(appid, name)
    if not game["reviews"]:
        return None
    monthly, news, impact, _ = process(game, load_rules())
    return monthly, news, impact


def month_chart(monthly, news, kinds):
    """Draws the share of positive reviews and the reviews per month, with a line for each update.

    @param monthly: monthly table of one game (DataFrame)
    @param news: labelled announcements of the game (DataFrame)
    @param kinds: update types to show, such as ["major"] (list)
    @return: the Altair chart
    """
    m = monthly.assign(when=monthly["month"].dt.to_timestamp(), share=monthly["share_positive"] * 100)
    marks = news[news["label"].isin(kinds)].assign(when=lambda d: d["month"].dt.to_timestamp())
    base = alt.Chart(m).encode(x=alt.X("when:T", title=None, axis=YEARS))
    line = base.mark_line(color=BLUE, strokeWidth=2).encode(
        y=alt.Y("share:Q", title="Positive reviews (%)", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("share:Q", title="% positive", format=".1f"),
                 alt.Tooltip("total:Q", title="Reviews", format=",")])
    rules = alt.Chart(marks).mark_rule(strokeWidth=1, opacity=0.6).encode(
        x=alt.X("when:T", axis=YEARS), color=alt.Color("label:N", scale=KIND_COLORS, title="Update type"),
        tooltip=[alt.Tooltip("date:T", title="Date"), alt.Tooltip("title:N", title="Announcement"),
                 alt.Tooltip("label:N", title="Type")])
    bars = alt.Chart(m.melt(["when", "month"], ["positive", "negative"], "kind", "reviews")).mark_bar().encode(
        x=alt.X("when:T", title=None, axis=YEARS), y=alt.Y("reviews:Q", title="Reviews per month"),
        color=alt.Color("kind:N", scale=alt.Scale(domain=["positive", "negative"], range=[BLUE, RED]), title="Reviews"),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("kind:N", title="Type"),
                 alt.Tooltip("reviews:Q", title="Reviews", format=",")])
    top = (rules + line).properties(height=300)
    bottom = alt.layer(rules, bars).resolve_scale(color="independent").properties(height=180)
    return alt.vconcat(top, bottom).resolve_scale(color="independent")


def window_chart(w):
    """Draws one update against its trend: the real share of positive reviews and the share the trend predicted.

    @param w: 9-month window from impact.window (DataFrame)
    @return: the Altair chart
    """
    d = w.assign(when=w["month"].dt.to_timestamp(), actual=w["share_positive"] * 100, trend=w["expected_share"] * 100)
    start = d.loc[d["offset"] == 0, ["when"]]
    d = d.melt(["when", "offset"], ["actual", "trend"], "series", "share")
    lines = alt.Chart(d).mark_line(point=True).encode(
        x=alt.X("when:T", title=None, axis=alt.Axis(format="%b %Y", tickCount="month", labelAngle=0)),
        y=alt.Y("share:Q", title="Positive reviews (%)", scale=alt.Scale(zero=False)),
        color=alt.Color("series:N", scale=alt.Scale(domain=["actual", "trend"], range=[BLUE, TEXT]), title=None),
        strokeDash=alt.StrokeDash("series:N", scale=alt.Scale(domain=["actual", "trend"], range=[[1, 0], [5, 4]]), legend=None),
        tooltip=[alt.Tooltip("when:T", title="Month", format="%b %Y"), "series:N", alt.Tooltip("share:Q", format=".1f")])
    marker = alt.Chart(start).mark_rule(color=GREEN, strokeWidth=2).encode(x="when:T")
    return (marker + lines).properties(height=260)


def update_table(impact):
    """Builds the table of updates with readable column names, newest first.

    @param impact: comparison with the trend (DataFrame)
    @return: the table to show (DataFrame)
    """
    t = impact.sort_values("month", ascending=False)
    return t.assign(month=t["month"].astype(str), reviews_after=t["reviews_after"].round().astype(int))[[
        "month", "kind", "updates", "share_after", "share_change_pp", "share_signal",
        "reviews_after", "reviews_change_pct", "reviews_signal", "other_major_nearby"]].rename(columns={
            "month": "Month", "kind": "Type", "updates": "Announcement", "share_after": "% positive after",
            "share_change_pp": "vs trend (points)", "share_signal": "Positive share", "reviews_after": "Reviews per month after",
            "reviews_change_pct": "Reviews vs trend (%)", "reviews_signal": "Review volume",
            "other_major_nearby": "Another major update within the window"})


def show_game(name, monthly, news, impact):
    """Shows the page of one game: filters in the sidebar, key numbers, charts and the table of updates.

    @param name: name of the game (str)
    @param monthly: monthly table of the game (DataFrame)
    @param news: labelled announcements of the game (DataFrame)
    @param impact: comparison with the trend for the game (DataFrame)
    """
    years = sorted(monthly["month"].dt.year.unique())
    start, end = st.sidebar.select_slider("Period", options=years, value=(years[0], years[-1]))
    kinds = st.sidebar.multiselect("Update type", ["major", "patch", "other"], default=["major"])
    alone = st.sidebar.checkbox("Only updates with no other major update in the window")
    keep = lambda d: d[(d["month"].dt.year >= start) & (d["month"].dt.year <= end)]
    m = keep(monthly[monthly["complete"]])
    n = keep(news)
    i = keep(impact) if len(impact) else impact
    if len(i):
        i = i[i["kind"].isin(kinds)]
    if alone and len(i):
        i = i[~i["other_major_nearby"]]

    total = int(m["total"].sum())
    c = st.columns(4)
    c[0].metric("Reviews in the period", f"{total:,}")
    c[1].metric("Positive", f"{m['positive'].sum() / max(total, 1):.1%}")
    c[2].metric("Update months compared", len(i))
    if len(i):
        c[3].metric("Median change in reviews after an update", f"{i['reviews_change_pct'].median():+.0f}%")

    st.subheader(f"{name}: reviews by month")
    st.altair_chart(month_chart(m, n, kinds), use_container_width=True)

    st.subheader("What happened after each update")
    st.caption("Each row compares the 3 months from the update month onwards with the trend of the 6 months before. "
               "An unusual rise or drop is a change at least twice as large as in an ordinary month for this game.")
    if not len(i):
        st.info("No update of this type can be compared in this period. An update needs 6 months of data before it and 3 after.")
        return
    st.dataframe(update_table(i), hide_index=True, use_container_width=True, column_config={
        "% positive after": st.column_config.NumberColumn(format="percent"),
        "vs trend (points)": st.column_config.NumberColumn(format="%+.1f"),
        "Reviews per month after": st.column_config.NumberColumn(format="localized"),
        "Reviews vs trend (%)": st.column_config.NumberColumn(format="%+.0f%%")})

    ordered = i.sort_values("month", ascending=False)
    labels = {f"{p} · {u[:70]}": p for p, u in zip(ordered["month"].astype(str), ordered["updates"])}
    pick = st.selectbox("Look at one update against its trend", list(labels))
    w = window(monthly, pd.Period(labels[pick], freq="M"))
    if w is not None:
        st.altair_chart(window_chart(w), use_container_width=True)


def show_overview(impact):
    """Shows the five games side by side: major update months against patch months, and the summary sentence.

    @param impact: comparison with the trend for all games (DataFrame)
    """
    st.subheader("All five games: major updates compared with patch months")
    g = impact.groupby(["game", "kind"]).agg(
        months=("month", "size"), reviews=("reviews_change_pct", "median"), share=("share_change_pp", "median"),
        above=("reviews_change_pct", lambda s: (s > 0).mean())).reset_index()
    for field, title, fmt in (("reviews", "Median change in reviews vs trend (%)", "+.0f"),
                              ("share", "Median change in positive share vs trend (points)", "+.1f")):
        st.altair_chart(alt.Chart(g).mark_bar().encode(
            x=alt.X("game:N", title=None, axis=alt.Axis(labelAngle=0)), xOffset="kind:N",
            y=alt.Y(f"{field}:Q", title=title), color=alt.Color("kind:N", scale=KIND_COLORS, title="Update month"),
            tooltip=["game", "kind", "months", alt.Tooltip(f"{field}:Q", format=fmt)]
        ).properties(height=260), use_container_width=True)
    major = impact[impact["kind"] == "major"]
    patch = impact[impact["kind"] == "patch"]
    st.markdown(
        f"Across the five games, reviews were above the trend after **{(major['reviews_change_pct'] > 0).mean():.0%}** "
        f"of the {len(major)} major update months (median {major['reviews_change_pct'].median():+.0f}%), "
        f"and after **{(patch['reviews_change_pct'] > 0).mean():.0%}** of the {len(patch)} patch-only months "
        f"(median {patch['reviews_change_pct'].median():+.0f}%). The share of positive reviews moved by "
        f"{major['share_change_pp'].median():+.1f} points after major updates and {patch['share_change_pp'].median():+.1f} after patches.")


monthly, news, impact, snapshot = load_saved()
games = dict(zip(monthly["game"].unique(), monthly["appid"].unique()))
st.sidebar.title("Steam update impact")
choice = st.sidebar.radio("Game", ["All five games", *games, "Search another game"])
st.sidebar.caption(f"Data collected on {snapshot}. Team Epitech42, BI 2026.")

if choice == "All five games":
    st.title("How do players react to game updates?")
    show_overview(impact)
elif choice == "Search another game":
    st.title("Search a Steam game")
    term = st.text_input("Game name")
    found = search_games(term) if term else []
    if term and not found:
        st.warning("Steam found no game with this name.")
    if found:
        pick = st.selectbox("Pick the game", found, format_func=lambda g: g["name"])
        live = load_live(pick["appid"], pick["name"])
        if live is None:
            st.warning(f"Steam shows no review data for {pick['name']}, so it cannot be analysed.")
        else:
            st.caption("Live data from Steam. Our checks only cover the five games, so read these results with care.")
            show_game(pick["name"], *live)
else:
    appid = games[choice]
    st.title(choice)
    show_game(choice, monthly[monthly["appid"] == appid], news[news["appid"] == appid], impact[impact["appid"] == appid])
