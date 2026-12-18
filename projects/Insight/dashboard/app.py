# -*- coding: utf-8 -*-
"""Buzz vs Intent - guide planning dashboard.

The demo moment from slide 8: change the language and both rankings change.

Reads panel.csv as produced by build_panel() in method_pipeline.py. Point
BVI_DATA at mock_data/ until the real run exists, then at the pipeline's out/.

Run:
    streamlit run app.py
"""
import os
import altair as alt
import pandas as pd
import streamlit as st
from scipy.stats import spearmanr

# ---------------------------------------------------------------- config
HERE = os.path.dirname(os.path.abspath(__file__))

# Default to the real pipeline output. mock_data is only a fallback, so a
# plain `streamlit run app.py` during the demo never shows simulated numbers.
_REAL = os.path.abspath(os.path.join(HERE, os.pardir, "bi_out"))
_MOCK = os.path.join(HERE, "mock_data")
_default = _REAL if os.path.exists(os.path.join(_REAL, "panel.csv")) else _MOCK
DATA_DIR = os.environ.get("BVI_DATA", _default)
PANEL = os.path.join(DATA_DIR, "panel.csv")

MIN_PLACES = 10

# Sequential teal ramp, validated with the dataviz validator (--ordinal):
# monotone lightness, adjacent dL >= 0.06, light end 2.01:1 on #fcfcfb.
RAMP = ["#8fbdba", "#64a39f", "#3d8884", "#1d6d69", "#07504d"]
TEAL = "#0F6E6E"
AMBER = "#C4721A"
GRAY = "#9A9A92"
INK = "#1C1C1A"

LANG_NAMES = {
    "en": "English", "ko": "Korean", "ja": "Japanese", "zh": "Chinese",
    "vi": "Vietnamese", "tl": "Tagalog", "id": "Indonesian", "es": "Spanish",
    "fr": "French", "de": "German", "pt": "Portuguese", "ru": "Russian",
    "th": "Thai", "ar": "Arabic", "it": "Italian", "nl": "Dutch",
    "pl": "Polish", "tr": "Turkish", "hi": "Hindi",
}

st.set_page_config(page_title="Buzz vs Intent", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
  .block-container {padding-top: 3.4rem; max-width: 1280px;}
  h1 {font-family: Georgia, serif; font-weight: 700; letter-spacing: -.5px;
      margin-bottom: .1rem;}
  .kicker {color:#0F6E6E; font-size:.75rem; font-weight:700;
           letter-spacing:.12em; text-transform:uppercase; margin-bottom:.1rem;}
  .sub {color:#6B6B64; font-size:.92rem;}
  .flag {font-size:.82rem; color:#8a7a5e; background:#FAF0E2;
         border-left:3px solid #C4721A; padding:.45rem .8rem; border-radius:3px;}
  [data-testid="stMetricValue"] {font-size: 1.75rem;}
  [data-testid="stMetricLabel"] {font-size: .78rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load(path):
    d = pd.read_csv(path)
    need = {"place", "lang", "n1", "intent1", "post2",
            "intent_share", "friction_share"}
    missing = need - set(d.columns)
    if missing:
        raise ValueError("panel.csv is missing columns: %s" % sorted(missing))
    return d


if not os.path.exists(PANEL):
    st.error("No panel.csv at %s" % PANEL)
    st.caption("Run method_pipeline.py first, or set BVI_DATA to a folder "
               "containing panel.csv.")
    st.stop()

panel = load(PANEL)
is_mock = os.path.basename(DATA_DIR) == "mock_data"
label = lambda c: LANG_NAMES.get(c, c)

# ---------------------------------------------------------------- header
st.markdown('<div class="kicker">Seoul Tourism Organization</div>',
            unsafe_allow_html=True)
st.title("Which places belong in next quarter's guide")
st.markdown('<div class="sub">Two ways to rank the same places: how often '
            'they are mentioned, and how many commenters say they plan to '
            'go. Read them together.</div>',
            unsafe_allow_html=True)
st.write("")

counts = panel.groupby("lang")["place"].nunique().sort_values(ascending=False)
usable = [c for c in counts.index if counts[c] >= MIN_PLACES]
thin = [c for c in counts.index if counts[c] < MIN_PLACES]

top = st.columns([1.1, 1, 1, 1, 1])
with top[0]:
    lang = st.selectbox("Guide language", usable,
                        format_func=lambda c: label(c),
                        label_visibility="visible")

g = panel[panel["lang"] == lang].copy()
by_intent = g.nlargest(10, "intent_share").reset_index(drop=True)
by_mentions = g.nlargest(10, "n1").reset_index(drop=True)
set_i, set_m = list(by_intent["place"]), list(by_mentions["place"])
differ = len(set(set_i) ^ set(set_m)) // 2
moved = sum(1 for p in set_i if p in set_m and set_i.index(p) != set_m.index(p))
capped = len(g) <= 10

top[1].metric("Places ranked", len(g))
top[2].metric("Comments", format(int(g["n1"].sum()), ","))
if capped:
    top[3].metric("Swapped in / out", "n/a",
                  help="Only %d places qualify, so both lists must hold the "
                       "same places. Read the ordering instead." % len(g))
else:
    top[3].metric("Swapped in / out", differ,
                  help="Places the intention ranking promotes that the "
                       "mention ranking would miss, and vice versa.")
top[4].metric("Re-ordered", moved,
              help="In both top tens, but at a different rank.")

if is_mock:
    st.markdown('<div class="flag"><b>Mock data</b> &nbsp;·&nbsp; layout and '
                'logic are real, numbers are simulated until the pipeline '
                'finishes</div>', unsafe_allow_html=True)

st.caption("Intention measured Nov 2024 to Dec 2025 (period 1). "
           "Post-visit comments counted Jan to Oct 2026 (period 2). "
           "Places need at least 20 period-1 comments in that language.")
st.write("")

# ---------------------------------------------------------------- rankings
rank_i = by_intent.assign(
    rank=range(1, len(by_intent) + 1),
    pct=by_intent["intent_share"] * 100,
    only=[p not in set_m for p in by_intent["place"]])
rank_m = by_mentions.assign(
    rank=range(1, len(by_mentions) + 1),
    only=[p not in set_i for p in by_mentions["place"]])

L, R = st.columns(2)


def bars(df, value, title, caption, fmt, colour_only):
    st.markdown('<div class="kicker">%s</div>' % title, unsafe_allow_html=True)
    st.markdown('<div class="sub" style="font-size:.84rem">%s</div>' % caption,
                unsafe_allow_html=True)
    # label the bar with its value, and for the intention chart also show how
    # many comments it rests on: 8% of 24 is not 8% of 1,400
    if value == "pct":
        df = df.assign(_lbl=df.apply(
            lambda r: "%.1f%%  (n=%s)" % (r["pct"], f"{int(r['n1']):,}"),
            axis=1))
    else:
        df = df.assign(_lbl=df["n1"].map(lambda v: f"{int(v):,}"))
    # Name the row order explicitly. sort=None only preserves data order, which
    # is easy to lose silently; an explicit list cannot drift from the ranking.
    row_order = df["place"].tolist()
    base = alt.Chart(df)
    bar = base.mark_bar(height=16, cornerRadiusEnd=4).encode(
        x=alt.X("%s:Q" % value, title=None,
                axis=alt.Axis(grid=True, gridColor="#ECE9E2", tickCount=4,
                              labelColor="#8A8A82", domain=False, ticks=False)),
        y=alt.Y("place:N", sort=row_order, title=None,
                axis=alt.Axis(labelColor=INK, labelFontSize=12, domain=False,
                              ticks=False, labelLimit=180)),
        color=alt.condition(alt.datum.only, alt.value(colour_only),
                            alt.value(RAMP[1])),
        tooltip=[alt.Tooltip("place:N", title="Place"),
                 alt.Tooltip("rank:Q", title="Rank"),
                 alt.Tooltip("pct:Q", title="Intent share", format=".1f")
                 if value == "pct" else
                 alt.Tooltip("n1:Q", title="Comments", format=","),
                 alt.Tooltip("post2:Q", title="Post-visit, period 2",
                             format=",")],
    )
    text = base.mark_text(align="left", dx=5, fontSize=11, color="#6B6B64",
                          font="Verdana").encode(
        x=alt.X("%s:Q" % value), y=alt.Y("place:N", sort=row_order),
        text=alt.Text("_lbl:N"))
    st.altair_chart((bar + text).properties(height=330)
                    .configure_view(stroke=None), width="stretch")


with L:
    bars(rank_i, "pct", "Ranked by visit intention",
         "Share of comments showing a real plan", ".1f", TEAL)
with R:
    bars(rank_m, "n1", "Ranked by mention count",
         "Current practice", ",.0f", AMBER)

only_intent = [p for p in set_i if p not in set_m]
only_mention = [p for p in set_m if p not in set_i]
if capped:
    st.caption("**%s** · only %d places qualify, so both lists hold the same "
               "places and only the order differs. Leading place: **%s** by "
               "intention, **%s** by mentions."
               % (label(lang), len(g), set_i[0], set_m[0]))
elif only_intent or only_mention:
    st.caption("Teal bars are promoted **only** by intention (%s). "
               "Amber bars are promoted **only** by mention count (%s)."
               % (", ".join(only_intent) or "none",
                  ", ".join(only_mention) or "none"))
else:
    st.caption("Both methods pick the same ten places for %s."
               % label(lang))

st.write("")

# ---------------------------------------------------------------- evidence
# Does ranking on period-1 data actually pick the places that get more
# post-visit comments in period 2? This is the "prove it is useful" panel.
st.markdown('<div class="kicker">Does the ranking predict later visits?</div>',
            unsafe_allow_html=True)

gi = g.set_index("place")
total_post2 = int(gi["post2"].sum())

if total_post2 < 20 or gi["post2"].nunique() < 3:
    st.markdown(
        '<div class="flag">Too few period-2 comments for %s to validate the '
        'ranking (%d post-visit comments in total). The ranking is still '
        'shown, but we cannot test it for this language.</div>'
        % (label(lang), total_post2), unsafe_allow_html=True)
else:
    def p_at_k(score, truth, k=10):
        return len(set(score.nlargest(k).index)
                   & set(truth.nlargest(k).index)) / k

    rho_i = spearmanr(gi["intent_share"], gi["post2"]).statistic
    rho_m = spearmanr(gi["n1"], gi["post2"]).statistic
    p10_i = p_at_k(gi["intent_share"], gi["post2"])
    p10_m = p_at_k(gi["n1"], gi["post2"])

    ev = pd.DataFrame({
        "Measured against period-2 post-visit comments":
            ["Spearman correlation", "Precision@10"],
        "By intention": ["%.2f" % rho_i, "%.2f" % p10_i],
        "By mention count": ["%.2f" % rho_m, "%.2f" % p10_m],
    })
    st.dataframe(ev, hide_index=True, width="stretch")

    if rho_m > rho_i:
        verdict = ("Mention count predicts later visits better overall. "
                   "Intention points to places it misses.")
    else:
        verdict = ("Intention predicts later visits better than mention "
                   "count for %s." % label(lang))
    st.caption("%s Based on %d post-visit comments across %d places."
               % (verdict, total_post2, len(gi)))

st.write("")

# ---------------------------------------------------------------- friction
st.markdown('<div class="kicker">What to warn this audience about</div>',
            unsafe_allow_html=True)
st.markdown('<div class="sub" style="font-size:.84rem">Share of comments '
            'reporting a practical obstacle: cash only, queues, directions, '
            'language</div>', unsafe_allow_html=True)

fr = g.nlargest(8, "friction_share").assign(
    pct=lambda d: d["friction_share"] * 100)
fchart = alt.Chart(fr).mark_bar(height=15, cornerRadiusEnd=4).encode(
    x=alt.X("pct:Q", title=None,
            axis=alt.Axis(grid=True, gridColor="#ECE9E2", tickCount=4,
                          labelColor="#8A8A82", format=".0f", domain=False,
                          ticks=False)),
    y=alt.Y("place:N", sort="-x", title=None,
            axis=alt.Axis(labelColor=INK, labelFontSize=12, domain=False,
                          ticks=False, labelLimit=180)),
    color=alt.Color("pct:Q", legend=None,
                    scale=alt.Scale(range=RAMP)),
    tooltip=[alt.Tooltip("place:N", title="Place"),
             alt.Tooltip("pct:Q", title="Friction share %", format=".1f"),
             alt.Tooltip("n1:Q", title="Comments", format=",")],
).properties(height=250)
ftext = alt.Chart(fr).mark_text(align="left", dx=5, fontSize=11,
                                color="#6B6B64", font="Verdana").encode(
    x="pct:Q", y=alt.Y("place:N", sort="-x"),
    text=alt.Text("pct:Q", format=".1f"))
st.altair_chart((fchart + ftext).configure_view(stroke=None),
                width="stretch")

# Read the actual complaints behind the top bar, and warn when one video
# dominates a cell so a single viral upload is not mistaken for a pattern.
RAW = os.path.join(os.path.dirname(DATA_DIR), "bi_out", "labelled.csv") \
    if os.path.basename(DATA_DIR) != "bi_out" \
    else os.path.join(DATA_DIR, "labelled.csv")


@st.cache_data
def load_raw(path):
    if not os.path.exists(path):
        return None
    cols = ["place", "lang", "published_at", "text", "friction", "video_id"]
    d = pd.read_csv(path, encoding="utf-8-sig", usecols=cols)
    return d[pd.to_datetime(d["published_at"]) < pd.Timestamp("2026-01-01")]


@st.cache_data
def load_translations(path):
    """English glosses for the non-English friction examples, prepared once
    offline. Keyed on the exact comment text."""
    if not os.path.exists(path):
        return {}
    t = pd.read_csv(path, encoding="utf-8-sig")
    return dict(zip(t["text"].astype(str).str.strip(), t["english"]))


@st.cache_data
def load_examples(path):
    """A few friction comments for the top friction place in each language,
    prepared offline from the stricter friction labels (method/friction.py).
    No author, comment id or video id. This is what the online app uses,
    because labelled.csv is not published."""
    if not os.path.exists(path):
        return None
    return pd.read_csv(path, encoding="utf-8-sig").fillna({"english": ""})


TRANSLATIONS = load_translations(
    os.path.join(HERE, "friction_translations.csv"))
EXAMPLES = load_examples(os.path.join(HERE, "friction_examples.csv"))

# Collect, for the top friction place: how concentrated its comments are in
# one video, and some example complaints with English glosses.
cell_n, top_share, examples, selected = 0, 0.0, [], False
if len(fr):
    top_place = fr.iloc[0]["place"]
    pre = None if EXAMPLES is None else EXAMPLES[
        (EXAMPLES["place"] == top_place) & (EXAMPLES["lang"] == lang)]
    if pre is not None and len(pre):
        cell_n = int(pre["cell_comments"].iloc[0])
        top_share = float(pre["top_video_share"].iloc[0])
        examples = [(t, en or None) for t, en in zip(pre["text"], pre["english"])]
        selected = True
    else:
        raw = load_raw(RAW)
        if raw is not None:
            cell = raw[(raw["place"] == top_place) & (raw["lang"] == lang)]
            if len(cell):
                cell_n = len(cell)
                top_share = cell["video_id"].value_counts().iloc[0] / cell_n
                ex = cell[cell["friction"] == 1]["text"].dropna().astype(str)
                ex = [t.strip().replace("\n", " ") for t in ex
                      if 15 < len(t.strip()) < 180]
                examples = [(t, TRANSLATIONS.get(t)) for t in ex[:6]]

    if cell_n and top_share >= 0.40:
        st.markdown(
            '<div class="flag"><b>Read %s with care.</b> %.0f%% of the '
            '%s %s comments come from a single video, so this figure '
            'reflects one viral upload more than the place itself.</div>'
            % (top_place, top_share * 100, f"{cell_n:,}", label(lang)),
            unsafe_allow_html=True)
    if examples:
        with st.expander("What do the complaints about %s actually say?"
                         % top_place):
            for t, en in examples:
                st.markdown("- %s" % t)
                if en:
                    st.markdown(
                        '<div style="margin:-.5rem 0 .6rem 1.6rem;'
                        'font-size:.82rem;color:#8A8A82">%s</div>' % en,
                        unsafe_allow_html=True)
            st.caption(("A selection of comments" if selected else "Comments")
                       + " the classifier marked as friction, shown unedited."
                       + ("" if lang == "en" else
                          " English translations in grey."))

st.write("")

# ---------------------------------------------------------------- overlap
st.markdown('<div class="kicker">Do the guides actually need to differ?</div>',
            unsafe_allow_html=True)
st.markdown('<div class="sub" style="font-size:.84rem">How much each pair of '
            'language top-10 lists overlap. <b>Darker means more alike.</b> '
            'Mostly pale means each language wants different places, which is '
            'what this project set out to test.</div>', unsafe_allow_html=True)

tops = {lg: set(panel[panel["lang"] == lg].nlargest(10, "intent_share")["place"])
        for lg in usable}
cells = []
for a in usable:
    for b in usable:
        if a == b:
            continue
        shared = tops[a] & tops[b]
        cells.append({
            "a": label(a), "b": label(b),
            "pct": len(shared) / len(tops[a] | tops[b]) * 100,
            "shared": len(shared),
            "names": ", ".join(sorted(shared)) if shared else "nothing",
        })
cdf = pd.DataFrame(cells)
order = [label(c) for c in usable]

heat = alt.Chart(cdf).mark_rect(stroke="#FAF8F4", strokeWidth=3).encode(
    x=alt.X("b:N", sort=order, title=None,
            axis=alt.Axis(orient="top", labelAngle=0, labelColor=INK,
                          labelFontSize=12, domain=False, ticks=False)),
    y=alt.Y("a:N", sort=order, title=None,
            axis=alt.Axis(labelColor=INK, labelFontSize=12, domain=False,
                          ticks=False)),
    color=alt.Color("pct:Q", scale=alt.Scale(range=RAMP, domain=[0, 60]),
                    legend=alt.Legend(title="Overlap %", orient="right",
                                      gradientLength=150)),
    tooltip=[alt.Tooltip("a:N", title="Language"),
             alt.Tooltip("b:N", title="Compared with"),
             alt.Tooltip("pct:Q", title="Overlap %", format=".0f"),
             alt.Tooltip("shared:Q", title="Places in both"),
             alt.Tooltip("names:N", title="Which places")],
).properties(height=250)
htext = alt.Chart(cdf).mark_text(fontSize=12, font="Verdana").encode(
    x=alt.X("b:N", sort=order), y=alt.Y("a:N", sort=order),
    text=alt.Text("shared:Q"),
    color=alt.condition(alt.datum.pct > 35, alt.value("white"),
                        alt.value(INK)))
st.altair_chart((heat + htext).configure_view(stroke=None),
                width="stretch")

worst = cdf.loc[cdf["pct"].idxmin()]
best = cdf.loc[cdf["pct"].idxmax()]
st.caption("Numbers are how many of the ten places both languages share. "
           "Most alike: **%s and %s** (%d of 10). Least alike: **%s and %s** "
           "(%d of 10). Hover any square for the place names."
           % (best["a"], best["b"], best["shared"],
              worst["a"], worst["b"], worst["shared"]))

st.write("")

# Hand the planner the shortlist she is going to work from.
export = g.sort_values("intent_share", ascending=False)[
    ["place", "n1", "intent1", "intent_share", "friction_share", "post2"]]
export = export.rename(columns={
    "n1": "comments_period1", "intent1": "intent_comments",
    "intent_share": "intent_share", "friction_share": "friction_share",
    "post2": "post_visit_period2"})
st.download_button(
    "Download the %s shortlist (CSV)" % label(lang),
    export.to_csv(index=False).encode("utf-8-sig"),
    file_name="buzz_vs_intent_%s.csv" % lang,
    mime="text/csv")

st.write("")
with st.expander("Method notes and limits"):
    st.markdown(
        "- **Language is not nationality.** We group by the language a comment "
        "was written in, which is observable. English spans many countries and "
        "many non-native speakers, so treat it as a mixed group.\n"
        "- **Languages below %d places are excluded**: %s. A top-10 cannot be "
        "built from fewer than ten places.\n"
        "- Rankings cover places with at least 20 period-1 comments.\n"
        "- Intent share is measured in period 1; post-visit comments are "
        "counted in period 2.\n"
        "- **Can the labels be trusted?** Three of us hand-labelled the same "
        "400 comments independently. Fleiss' kappa 0.935 to 0.978. The "
        "classifier matches that majority standard at macro-F1 0.684 across "
        "all five languages, 0.734 on English alone.\n"
        "- **Does intention add anything beyond volume?** In a Poisson "
        "regression on all 97 place-language cells, intent share still "
        "predicts period-2 post-visit comments after controlling for mention "
        "volume: coefficient +3.53, p = 0.014.\n"
        "- Comment counts are not capped per video, so a place whose comments "
        "come mostly from one viral upload can show an extreme share. The "
        "dashboard flags that case where it occurs."
        % (MIN_PLACES, ", ".join(label(c) for c in thin) if thin else "none"))
