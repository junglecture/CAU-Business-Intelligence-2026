import json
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
from recommend import MIN_OWN, all_months, pct, recommend
from steam import fetch_game, search_games

BLUE, LIGHT, MUTED, GRID = "#66C0F4", "#C7D5E0", "#8F98A0", "#2A475E"
GREEN, RED, POSITIVE = "#A4D007", "#A34C25", "#417A9B"
FONT = "Motiva Sans, Arial, Helvetica, sans-serif"
YEARS = alt.Axis(format="%Y", tickCount="year", labelAngle=0)
KINDS = {"major": "Big update", "patch": "Patch", "other": "Other"}
KIND_COLOR = {"major": GREEN, "patch": BLUE, "other": MUTED}
OPTIONS = {"major": "A big content update", "patch": "Patches only"}
EXAMPLE = ("Terraria", "2020-05")

CSS = """
<style>
html, body, .stApp, button, input, textarea { font-family: "Motiva Sans", Arial, Helvetica, sans-serif; }
[data-testid="stHeader"] { background: #171A21; }
[data-testid="stMainBlockContainer"] { max-width: 1100px; padding-top: 4.5rem; }
h1 { color: #FFFFFF; }
h3 { color: #FFFFFF; font-size: 1.05rem !important; text-transform: uppercase; letter-spacing: 0.08em; }
</style>
"""

st.set_page_config(page_title="Update impact · Epitech42", layout="wide")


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

    @return: (monthly, news, impact, snapshot name, every month compared with its trend, results of the checks)
    """
    monthly = pd.concat(periods(pd.read_csv(p)) for p in sorted(PROCESSED.glob("monthly_*.csv")))
    news = periods(pd.read_csv(PROCESSED / "announcements.csv", parse_dates=["date"]))
    impact = periods(pd.read_csv(PROCESSED / "impact.csv"))
    snapshot = (PROCESSED / "snapshot.txt").read_text().strip()
    months = periods(pd.read_csv(PROCESSED / "months.csv"))
    results = json.loads((PROCESSED / "validation.json").read_text())
    return monthly, news, impact, snapshot, months, results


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


def styled(chart):
    """Puts the colours of the dashboard on an Altair chart.

    @param chart: Altair chart
    @return: the same chart, configured
    """
    return (chart.configure(background="transparent", font=FONT)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, gridOpacity=0.6, domainColor=GRID,
                            tickColor=GRID, titleFontWeight="normal", labelFontSize=11, titleFontSize=12)
            .configure_legend(labelColor=LIGHT, labelFontSize=12, orient="top", title=None)
            .configure_view(stroke=None))


def show(chart):
    """Draws an Altair chart at full width.

    @param chart: Altair chart
    """
    st.altair_chart(styled(chart), width="stretch", theme=None)


def kind_scale(kinds):
    """Colour scale for the update types shown.

    @param kinds: update types, such as ["major", "patch"] (list)
    @return: Altair scale
    """
    return alt.Scale(domain=[KINDS[k] for k in kinds], range=[KIND_COLOR[k] for k in kinds])


def month_chart(monthly, news, kinds):
    """Reviews per month and share of positive reviews, with a vertical line for each update.

    @param monthly: monthly table of one game (DataFrame)
    @param news: labelled announcements of the game (DataFrame)
    @param kinds: update types to show (list)
    @return: the Altair chart
    """
    m = monthly.assign(when=monthly["month"].dt.to_timestamp(), share=monthly["share_positive"] * 100)
    marks = news[news["label"].isin(kinds)].assign(when=lambda d: d["month"].dt.to_timestamp(),
                                                   type=lambda d: d["label"].map(KINDS))
    rules = alt.Chart(marks).mark_rule(strokeWidth=1, opacity=0.7).encode(
        x=alt.X("when:T", axis=YEARS), color=alt.Color("type:N", scale=kind_scale(kinds)),
        tooltip=[alt.Tooltip("date:T", title="Date"), alt.Tooltip("title:N", title="Announcement"),
                 alt.Tooltip("type:N", title="Type")])
    bars = alt.Chart(m.rename(columns={"positive": "Positive reviews", "negative": "Negative reviews"}).melt(["when", "month"], ["Positive reviews", "Negative reviews"], "review", "count")).mark_bar().encode(
        x=alt.X("yearmonth(when):T", title=None, axis=YEARS), y=alt.Y("count:Q", title="Reviews per month"),
        color=alt.Color("review:N", scale=alt.Scale(domain=["Positive reviews", "Negative reviews"], range=[POSITIVE, RED])),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("review:N", title="Review"),
                 alt.Tooltip("count:Q", title="Reviews", format=",")])
    line = alt.Chart(m).mark_line(color=LIGHT, strokeWidth=1.5).encode(
        x=alt.X("when:T", title=None, axis=YEARS),
        y=alt.Y("share:Q", title="Positive reviews (%)", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("share:Q", title="% positive", format=".1f")])
    top = alt.layer(rules, bars).resolve_scale(color="independent").properties(height=230)
    bottom = alt.layer(rules.encode(color=alt.Color("type:N", scale=kind_scale(kinds), legend=None)), line).properties(height=150)
    return alt.vconcat(top, bottom).resolve_scale(color="independent")


def window_chart(w, real, expected, title, fmt):
    """One update against what the six months before it predicted.

    @param w: 9-month window from impact.window (DataFrame)
    @param real: column with what happened (str)
    @param expected: column with what the trend predicted (str)
    @param title: title of the y axis (str)
    @param fmt: number format for the tooltip (str)
    @return: the Altair chart
    """
    scale = 100 if real == "share_positive" else 1
    d = w.assign(when=w["month"].dt.to_timestamp(), **{"What happened": w[real] * scale, "Expected": w[expected] * scale})
    start = d.loc[d["offset"] == 0, ["when"]]
    d = d.melt(["when", "offset"], ["What happened", "Expected"], "series", "value")
    lines = alt.Chart(d).mark_line(point=True).encode(
        x=alt.X("when:T", title=None, axis=alt.Axis(format="%b %Y", tickCount="month", labelAngle=0)),
        y=alt.Y("value:Q", title=title, scale=alt.Scale(zero=False)),
        color=alt.Color("series:N", scale=alt.Scale(domain=["What happened", "Expected"], range=[BLUE, MUTED])),
        strokeDash=alt.StrokeDash("series:N", scale=alt.Scale(domain=["What happened", "Expected"], range=[[1, 0], [5, 4]]), legend=None),
        tooltip=[alt.Tooltip("when:T", title="Month", format="%b %Y"), alt.Tooltip("series:N", title="Line"),
                 alt.Tooltip("value:Q", title=title, format=fmt)])
    marker = alt.Chart(start).mark_rule(color=GREEN, strokeWidth=2).encode(x="when:T")
    return (marker + lines).properties(height=240)


def update_pair(monthly, month):
    """Draws one update twice: reviews per month, and share of positive reviews.

    @param monthly: monthly table of the game (DataFrame)
    @param month: month of the update (Period)
    """
    w = window(monthly, month)
    if w is None:
        st.info("This update does not have 6 months of data before it and 3 after.")
        return
    left, right = st.columns(2)
    with left:
        show(window_chart(w, "total", "expected_total", "Reviews per month", ",.0f"))
    with right:
        show(window_chart(w, "share_positive", "expected_share", "Positive reviews (%)", ".1f"))
    st.caption("Blue line: what happened. Dashed grey line: what the six months before the update predicted. Green line: the update.")


def history_chart(rows):
    """Each past update of a game: reviews in the 3 months after, compared with what was expected.

    @param rows: rows of months.csv for one game (DataFrame)
    @return: the Altair chart
    """
    d = rows[rows["kind"] != "none"].assign(when=lambda x: x["month"].dt.to_timestamp(), times=lambda x: 10 ** x["volume"],
                                            gap=lambda x: pct(x["volume"]), type=lambda x: x["kind"].map(KINDS))
    points = alt.Chart(d).mark_circle(size=80, opacity=0.9).encode(
        x=alt.X("when:T", title=None, axis=YEARS),
        y=alt.Y("times:Q", title="Reviews after the update, × expected", scale=alt.Scale(type="log"),
                axis=alt.Axis(values=[0.125, 0.25, 0.5, 1, 2, 4, 8, 16])),
        color=alt.Color("type:N", scale=kind_scale(["major", "patch"])),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("type:N", title="Update"),
                 alt.Tooltip("gap:Q", title="Reviews vs expected (%)", format="+.0f")])
    expected = alt.Chart(pd.DataFrame({"y": [1]})).mark_rule(color=MUTED, strokeDash=[4, 4]).encode(y="y:Q")
    return (expected + points).properties(height=260)


def update_table(impact):
    """The table of updates with readable column names, newest first.

    @param impact: comparison with the trend (DataFrame)
    @return: the table to show (DataFrame)
    """
    t = impact.sort_values("month", ascending=False)
    return t.assign(month=t["month"].astype(str), kind=t["kind"].map(KINDS),
                    reviews_after=t["reviews_after"].round().astype(int))[[
        "month", "kind", "updates", "reviews_change_pct", "reviews_after", "share_change_pp", "other_major_nearby"]].rename(columns={
            "month": "Month", "kind": "Type", "updates": "Announcement", "reviews_change_pct": "Reviews vs expected",
            "reviews_after": "Reviews per month after", "share_change_pp": "Positive share vs expected",
            "other_major_nearby": "Other big update nearby"})


def stat(col, label, value, note):
    """One key figure in a bordered box, with a sentence under it.

    @param col: Streamlit column to draw in
    @param label: short title of the figure (str)
    @param value: the figure (str)
    @param note: what the figure means (str)
    """
    with col.container(border=True):
        st.metric(label, value)
        st.caption(note)


def pick_game():
    """Lets the user pick one of the five games. The choice is kept from page to page.

    @return: name of the game (str)
    """
    names = list(GAMES)
    if "game_pick" not in st.session_state:
        st.session_state["game_pick"] = st.session_state.get("game", names[0])
    game = st.segmented_control("Game", names, key="game_pick")
    st.session_state["game"] = game or st.session_state.get("game", names[0])
    return st.session_state["game"]


def glossary():
    """The words used on every page, in a box that opens on demand."""
    with st.expander("Words used in this dashboard"):
        st.markdown(
            "- **Big update**: an announcement whose title says new content is out, such as \"1.4 Content Update\".\n"
            "- **Patch**: a fix or a small version step, such as \"Hotfix 1.12\".\n"
            "- **Expected**: what the game would have had without the update. We draw a straight line through the "
            "6 months before the update and extend it over the 3 months from the update on.\n"
            "- **Reviews vs expected**: how many more (or fewer) reviews the game got than expected. Reviews show "
            "attention: players who come back and write about the game.\n"
            "- **Positive share**: the share of reviews that recommend the game, the basis of the Steam review score.")


def page_overview():
    """Page: the question, the answer and what to do with it, for someone who opens the dashboard for the first time."""
    g = RESULTS["groups"]
    major, patch = g["major"], g["patch"]
    st.title("Do big updates bring players back?")
    st.write("We looked at five Steam games and every update they announced. For each update, we compared the "
             "reviews of the three months after it with what the months before predicted.")
    c = st.columns(3)
    stat(c[0], "After a big update", f"{major['above_trend']:.0%}",
         f"got more reviews than expected. Median: {major['median_reviews_pct']:+.0f}% reviews, "
         f"over {major['months']} big updates.")
    stat(c[1], "After a patch", f"{patch['above_trend']:.0%}",
         f"got more reviews than expected. Median: {patch['median_reviews_pct']:+.0f}% reviews, "
         f"over {patch['months']} months with patches only.")
    stat(c[2], "Positive share after a big update", f"{major['median_share_pp']:+.1f} pts",
         "median change against what was expected: the score barely moves.")

    st.subheader("What it means for a studio")
    st.markdown(
        "1. **To bring players back, ship content.** Big updates bring a clear rise in reviews; patches do not.\n"
        "2. **Do not expect a better score.** The share of positive reviews stays where it was after either kind of update.\n"
        "3. **Use patches for what they are for:** fixing problems, not drawing attention.")

    game, month = EXAMPLE
    row = IMPACT[(IMPACT["game"] == game) & (IMPACT["month"] == pd.Period(month, "M"))].iloc[0]
    st.subheader("How to read one update")
    st.write(f"{game}, {pd.Period(month, 'M').strftime('%B %Y')}: \"{row['updates']}\". In the three months from "
             f"the update on, the game got {row['reviews_change_pct']:+.0f}% reviews compared with what was expected, "
             f"and its positive share moved by {row['share_change_pp']:+.1f} points.")
    appid = GAMES[game]
    update_pair(MONTHLY[MONTHLY["appid"] == appid], pd.Period(month, "M"))

    st.subheader("How sure we are")
    passed = sum(c["passed"] for c in checks())
    st.write(f"The advice passed {passed} of {len(checks())} checks, including a test on later updates it had never "
             "seen. It shows a link, not a proof that the update caused the rise.")
    st.page_link(CHECKS, label="See the checks")
    glossary()


def show_advice(game, history, lam):
    """The advice for one game: the recommended option, both options side by side, and the past updates.

    @param game: name of the game (str)
    @param history: rows of months.csv, with the game in it (DataFrame)
    @param lam: weight of all games in the estimate (float)
    """
    a = recommend(history, game, lam)
    best = a["choice"]
    st.success(f"**Recommended for {game}: {OPTIONS[best].lower()}.** It is the option that brought more players "
               "back after past updates.")
    c = st.columns(2)
    for col, kind in zip(c, ("major", "patch")):
        e = a[kind]
        source = "this game" if e["own_updates"] >= MIN_OWN else "all games"
        with col.container(border=True):
            st.markdown(f"**{OPTIONS[kind]}**" + ("  ·  recommended" if kind == best else ""))
            st.metric("Reviews in the 3 months after, vs expected", f"{e['reviews_pct']:+.0f}%",
                      help="Mix of this game's past updates and those of all five games.")
            st.caption(f"Usual range: {e['low_pct']:+.0f}% to {e['high_pct']:+.0f}% (half of past results, from {source}). "
                       f"Positive share: {e['share_pp']:+.1f} points.")
            st.caption(f"Based on {e['own_updates']} past updates of {game}, out of {e['all_updates']} in the data.")
    if a[best]["share_pp"] <= -2:
        st.warning("For this game, the positive share tends to drop after this kind of update. "
                   "Plan a quick fix and a message to the players.")
    st.subheader(f"Past updates of {game}")
    st.caption("One dot per update. Above the dashed line, the game got more reviews than expected.")
    show(history_chart(history[history["game"] == game]))


def page_advice():
    """Page: what to ship next for one of the five games."""
    st.title("What to ship next")
    game = pick_game()
    show_advice(game, MONTHS, RESULTS["lambda"])
    glossary()


def show_history(name, monthly, news, impact):
    """Month by month view of one game: filters, charts, the table of updates and one update in detail.

    @param name: name of the game, used for the file name (str)
    @param monthly: monthly table of the game (DataFrame)
    @param news: labelled announcements of the game (DataFrame)
    @param impact: comparison with the trend for the game (DataFrame)
    """
    years = sorted(monthly["month"].dt.year.unique())
    c = st.columns([2, 2, 1.5], vertical_alignment="bottom")
    start, end = c[0].select_slider("Period", options=years, value=(years[0], years[-1]))
    kinds = c[1].multiselect("Update type", list(KINDS), default=["major", "patch"], format_func=KINDS.get)
    alone = c[2].checkbox("Isolated updates only",
                          help="Hides updates with another big update in the months around them, so their effects do not mix.")
    if not kinds:
        st.info("Pick at least one update type.")
        return
    keep = lambda d: d[(d["month"].dt.year >= start) & (d["month"].dt.year <= end)]
    m, n = keep(monthly[monthly["complete"]]), keep(news)
    i = keep(impact) if len(impact) else impact
    if len(i):
        i = i[i["kind"].isin(kinds)]
    if alone and len(i):
        i = i[~i["other_major_nearby"]]
    st.subheader("Reviews by month")
    show(month_chart(m, n, kinds))
    st.subheader("After each update")
    if not len(i):
        st.info("No update of this type can be compared in this period. An update needs 6 months of data before it and 3 after.")
        return
    table = update_table(i)
    st.dataframe(table, hide_index=True, width="stretch", column_config={
        "Reviews vs expected": st.column_config.NumberColumn(format="%+.0f%%"),
        "Reviews per month after": st.column_config.NumberColumn(format="localized"),
        "Positive share vs expected": st.column_config.NumberColumn(format="%+.1f pts")})
    st.download_button("Download this table (CSV)", table.to_csv(index=False), f"{name} updates.csv", "text/csv")
    ordered = i.sort_values("month", ascending=False)
    labels = {f"{p} · {u[:80]}": p for p, u in zip(ordered["month"].astype(str), ordered["updates"])}
    st.subheader("One update in detail")
    pick = st.selectbox("Update", list(labels))
    update_pair(monthly, pd.Period(labels[pick], freq="M"))


def page_history():
    """Page: month by month view of one of the five games."""
    st.title("Update history")
    game = pick_game()
    appid = GAMES[game]
    show_history(game, MONTHLY[MONTHLY["appid"] == appid], NEWS[NEWS["appid"] == appid], IMPACT[IMPACT["appid"] == appid])
    glossary()


def checks():
    """The checks of the advice, read from validation.json.

    @return: list of dicts with name, value, text and passed
    """
    r = RESULTS
    g, perm, dec, rob, cold = r["groups"], r["permutation"], r["decision"], r["robustness"], r["cold_start"]
    placebo, luck = g["none (placebo)"], perm["major_vs_none"]
    hits = round(luck["p_value"] * (luck["draws"] + 1)) - 1
    beaten = sum(v["mae"] < v["mae_trend_only"] for v in cold.values())
    return [
        {"name": "Months with no update", "value": f"{placebo['above_trend']:.0%}",
         "text": f"Of {placebo['months']} months with no update, this share got more reviews than expected. "
                 "Near 50%, so the method does not invent rises.", "passed": 0.4 <= placebo["above_trend"] <= 0.6},
        {"name": "Could it be luck?", "value": f"{hits} in {luck['draws']:,}",
         "text": f"Update types shuffled {luck['draws']:,} times inside each game: this is how often a gap between big "
                 f"updates and months with no update was as large as the real one (p = {luck['p_value']:.4f}).", "passed": luck["p_value"] < 0.05},
        {"name": "Updates the advice had never seen", "value": f"{dec['followed']['above_trend']:.0%}",
         "text": f"From {pd.Period(r['test_period'][0], 'M').strftime('%B %Y')} on, with earlier data only: updates that matched the advice beat the "
                 f"expected reviews this often, against {dec['not_followed']['above_trend']:.0%} for the others.",
         "passed": dec["followed"]["above_trend"] > dec["not_followed"]["above_trend"]},
        {"name": "The usual range", "value": f"{r['test']['inside_range']:.0%}",
         "text": "Later results inside the announced range, which holds half of past results. The target is 50%.",
         "passed": 0.4 <= r["test"]["inside_range"] <= 0.6},
        {"name": "A game the advice had never seen", "value": f"{beaten} of {len(cold)}",
         "text": "Each game hidden in turn and predicted from the other four: games where the advice did better "
                 "than expecting no change.", "passed": beaten == len(cold)},
        {"name": "Steam sales", "value": f"{rob['major_sale_month']['above_trend']:.0%}",
         "text": f"Big updates released in a sale month beat the expected reviews this often, against "
                 f"{rob['major_other_month']['above_trend']:.0%} in other months.",
         "passed": abs(rob["major_sale_month"]["above_trend"] - rob["major_other_month"]["above_trend"]) < 0.1},
        {"name": "Size of the effect of one update", "value": f"{r['test']['mae']:.3f}",
         "text": f"Prediction error on later updates, against {r['test']['mae_trend_only']:.3f} when expecting no "
                 "change. The direction holds, the exact size does not, so the advice gives a range.",
         "passed": r["test"]["mae"] < r["test"]["mae_trend_only"]},
    ]


def percent_table(rows, columns):
    """Shows a small table where some columns are shares.

    @param rows: list of dicts (list)
    @param columns: names of the columns to show as percentages (list)
    """
    df = pd.DataFrame(rows)
    df[columns] = df[columns] * 100
    errors = [c for c in df.columns if c.startswith("Error")]
    st.dataframe(df, hide_index=True, width="stretch", column_config={
        **{c: st.column_config.NumberColumn(format="%.0f%%") for c in columns},
        **{c: st.column_config.NumberColumn(format="%.3f") for c in errors}})


def page_checks():
    """Page: the checks that show whether the advice can be trusted."""
    r = RESULTS
    st.title("How reliable is the advice?")
    st.write("A rule that sounds right is not enough, so we tested it. Each line is one test, computed by "
             f"`src/recommend.py` from the data of {SNAPSHOT}.")
    for c in checks():
        with st.container(border=True):
            left, mid, right = st.columns([1.2, 6, 1.2], vertical_alignment="center")
            left.markdown(f"#### {c['value']}")
            mid.markdown(f"**{c['name']}**  \n{c['text']}")
            right.markdown(":green-badge[Passed]" if c["passed"] else ":orange-badge[Limit]")

    st.subheader("Details")
    g, test, rob, cold = r["groups"], r["test_by_kind"], r["robustness"], r["cold_start"]
    with st.expander("Big updates, patches and months with no update"):
        percent_table([{"Months": k, "Count": v["months"], "More reviews than expected": v["above_trend"],
                        "Median reviews vs expected (%)": round(v["median_reviews_pct"], 1)} for k, v in g.items()],
                      ["More reviews than expected"])
    with st.expander("Prediction error on later updates"):
        rows = [(f"The advice (λ = {r['lambda']})", r["test"]), ("This game only (λ = 0)", r["ablation"]["own_game_only"]),
                ("All games only (λ = 1)", r["ablation"]["all_games_only"]), ("Big updates", test["major"]), ("Patches", test["patch"])]
        percent_table([{"Version": n, "Updates": e["updates"], "Error": round(e["mae"], 3),
                        "Error when expecting no change": round(e["mae_trend_only"], 3),
                        "Right direction": e["right_direction"], "Inside the range": e["inside_range"]} for n, e in rows],
                      ["Right direction", "Inside the range"])
        st.caption("Error: mean gap between predicted and real, in log10 of the review count (0.30 is about a factor of two). "
                   f"λ is the weight of all five games against the game's own history. It was chosen on the "
                   f"{r['validation_period'][0][:4]} to {int(r['validation_period'][1][:4]) - 1} updates, before the test.")
    with st.expander("Each game hidden in turn"):
        percent_table([{"Hidden game": k, "Updates": v["updates"], "Error": round(v["mae"], 3),
                        "Error when expecting no change": round(v["mae_trend_only"], 3), "Right direction": v["right_direction"]}
                       for k, v in cold.items()], ["Right direction"])
    with st.expander("Sales and nearby updates"):
        percent_table([{"Big updates": n, "Months": v["months"], "More reviews than expected": v["above_trend"],
                        "Median reviews vs expected (%)": round(v["median_reviews_pct"], 1)} for n, v in (
            ("Released in a sale month (Jan, Jun, Jul, Dec)", rob["major_sale_month"]),
            ("Released in another month", rob["major_other_month"]),
            ("No other big update nearby", rob["major_alone"]))], ["More reviews than expected"])
    st.subheader("Limits")
    st.markdown("- It shows a link, not a cause: studios choose when to release, and sales or seasons move reviews too.\n"
                "- Update types come from announcement titles, with 12% errors on 50 posts checked by hand.\n"
                "- Five successful games are not all games.")


def page_search():
    """Page: any Steam game, with live data and advice built from the five games."""
    st.title("Any Steam game")
    st.write("Type the name of a game. Its reviews and announcements come live from Steam, and the advice also "
             "uses the five games we studied. Our checks only cover those five, so read the result with care.")
    term = st.text_input("Game name", placeholder="For example: Palworld")
    found = search_games(term) if term else []
    if term and not found:
        st.warning("No game found with this name.")
    if not found:
        return
    pick = st.selectbox("Game", found, format_func=lambda g: g["name"])
    live = load_live(pick["appid"], pick["name"])
    if live is None:
        st.warning(f"Steam shows no review data for {pick['name']}, so it cannot be analysed.")
        return
    advice, history = st.tabs(["What to ship next", "Update history"])
    with advice:
        show_advice(pick["name"], pd.concat([MONTHS[MONTHS["game"] != pick["name"]], all_months(live[0], live[1])]),
                    RESULTS["lambda"])
    with history:
        show_history(pick["name"], *live)


def page_developers():
    """Page: how the project is built and run, for a developer who wants to reuse or check it."""
    st.title("For developers")
    st.write("Everything shown here is rebuilt from a dated snapshot of public Steam data by one command.")
    st.graphviz_chart(f"""
    digraph {{
      rankdir=LR; bgcolor="transparent";
      node [shape=box style="filled" fillcolor="{GRID}" color="{GRID}" fontcolor="{LIGHT}" fontname="Arial" fontsize=11];
      edge [color="{MUTED}"];
      steam [label="Steam\\nreviews + news"]; raw [label="data/raw/\\ndated snapshot"];
      clean [label="clean.py\\nmonthly tables"]; labels [label="labels.py\\nbig update / patch"];
      impact [label="impact.py\\nvs expected"]; rec [label="recommend.py\\nadvice + checks"]; app [label="dashboard/app.py"];
      steam -> raw [label=" collect.py" fontcolor="{MUTED}" fontname="Arial" fontsize=10];
      raw -> clean -> labels -> impact -> rec -> app;
    }}""")
    st.subheader("Run it")
    st.code("python3 -m venv .venv && source .venv/bin/activate\npip install -r requirements.txt\n"
            "python src/pipeline.py          # rebuilds data/processed from the latest snapshot\n"
            "streamlit run dashboard/app.py  # opens this dashboard\n"
            "python src/collect.py           # optional: saves a new snapshot from Steam", language="bash")
    st.subheader("Data files")
    files = [("impact.csv", "One row per update month: reviews and positive share against what was expected."),
             ("months.csv", "Every month of every game against what was expected, used for the checks."),
             ("announcements.csv", "Every announcement with its date, title and type."),
             ("validation.json", "Results of the checks of the advice.")]
    for name, text in files:
        c = st.columns([4, 1], vertical_alignment="center")
        c[0].markdown(f"**`data/processed/{name}`**  \n{text}")
        c[1].download_button("Download", (PROCESSED / name).read_bytes(), name, key=f"dl_{name}")
    st.subheader("Settings you can change")
    st.markdown("- `config/games.json`: the games and their Steam app ids.\n"
                "- `config/label_rules.json`: the title rules that decide what counts as a big update or a patch.\n"
                "- `src/impact.py`: `PRE = 6` months before and `POST = 3` months after each update.")


st.markdown(CSS, unsafe_allow_html=True)
MONTHLY, NEWS, IMPACT, SNAPSHOT, MONTHS, RESULTS = load_saved()
order = [g["appid"] for g in json.loads((ROOT / "config" / "games.json").read_text())]
GAMES = {name: appid for appid, name in sorted(zip(MONTHLY["appid"].unique(), MONTHLY["game"].unique()),
                                               key=lambda x: order.index(x[0]))}
CHECKS = st.Page(page_checks, title="How reliable", url_path="checks")
page = st.navigation([
    st.Page(page_overview, title="Overview", default=True),
    st.Page(page_advice, title="What to ship next", url_path="advice"),
    st.Page(page_history, title="Update history", url_path="history"),
    CHECKS,
    st.Page(page_search, title="Any Steam game", url_path="search"),
    st.Page(page_developers, title="For developers", url_path="developers"),
], position="top")
page.run()
st.divider()
st.caption(f"Team Epitech42 · Business Intelligence 2026 · Chung-Ang University · Public Steam data collected on "
           f"{SNAPSHOT}. Steam is a trademark of Valve Corporation. This project is not affiliated with Valve.")
