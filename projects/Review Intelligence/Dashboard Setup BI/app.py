"""Team Review Intelligence: Streamlit dashboard, "command centre" edition.

Customer Review Sentiment Analysis for Business Decision Support.
Run from the project folder:   streamlit run app.py
Reads data/train.csv, data/validation.csv, data/test.csv and models/team_model.joblib.

Files: app.py (pages) - dashboard_core.py (data, model, metrics) - charts.py (Matplotlib / Seaborn) - theme.py (CSS + HTML parts).
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

import dashboard_core as core

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Review Intelligence", page_icon="🛍️", layout="wide")

try:
    import charts as ch
    import theme as th
except ImportError as e:  # a charting dependency is missing
    st.error(f"A required package is missing ({e}). Run:  pip install -r requirements.txt")
    st.stop()

st.markdown(th.css(), unsafe_allow_html=True)


@st.cache_resource(show_spinner="Booting model and loading reviews...")
def load():
    return core.load_bundle(ROOT)


try:
    B = load()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()


def plot(fig):
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def panel():
    return st.container(border=True)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


# ------------------------------------------------------------------- sidebar
PAGES = ["Dashboard", "Reviews Analysis", "Model Performance", "Business Insights", "Try a Review", "About Project"]
ICONS = {"Dashboard": "📊", "Reviews Analysis": "🧾", "Model Performance": "🧠", "Business Insights": "💡",
         "Try a Review": "⚡", "About Project": "ℹ️"}
TEAM = B["team_threshold"]
st.session_state.setdefault("threshold", core.DEFAULT_THRESHOLD)
with st.sidebar:
    html(th.sidebar_brand())
    html(th.side_label("NAVIGATION"))
    page = st.radio("Navigate", PAGES, label_visibility="collapsed", format_func=lambda p: f"{ICONS[p]}  {p}")
    html(th.side_label("DECISION THRESHOLD"))
    st.slider("Decision threshold on P(not recommended)", 0.05, 0.95, step=0.01, key="threshold",
              help="A review is flagged 'not recommended' when its probability is at or above this value.")
    st.button(f"Use team-selected threshold ({TEAM:.2f})", on_click=lambda: st.session_state.update(threshold=TEAM))
    thr = round(float(st.session_state["threshold"]), 2)
    st.caption(f"Threshold in use: **{thr:.2f}**. Model results are computed on the held-out test set "
               f"({B['n']['test']:,} reviews) at this threshold. The ML Engineer chose {TEAM:.2f} on the validation set.")
    html(th.side_label("SYSTEM"))
    html(th.sidebar_status(B["source"], B["n"]["test"]))
    if B["note"]:
        st.warning(B["note"])

A, TE = B["all"], B["test"]
Y, P = TE["not_rec"].to_numpy(), TE["p"].to_numpy()
M = core.metrics(Y, P >= thr)
N_NOT = int(A["not_rec"].sum())
N_REC = len(A) - N_NOT


def hero(title, subtitle):
    html(th.hero(title, subtitle, thr, n_test=B["n"]["test"]))


# --------------------------------------------------------------------- pages
def page_dashboard():
    hero("Customer Review Sentiment Analysis",
         "Business decision support for e-commerce product managers and customer experience teams.")
    cards = [
        ("👥", "Total reviews", f"{len(A):,}", f"{B['n']['train']:,} train · {B['n']['validation']:,} val · {B['n']['test']:,} test", th.BLUE, 100),
        ("✔", "Recommended", f"{N_REC:,}", f"<em>{N_REC / len(A):.1%}</em> of reviews", th.CYAN, N_REC / len(A) * 100),
        ("⚠", "Not recommended", f"{N_NOT:,}", f"<em>{N_NOT / len(A):.1%}</em> of reviews", th.CORAL, N_NOT / len(A) * 100),
        ("★", "Average rating", f"{A['Rating'].mean():.2f}<small> / 5</small>", "all reviews", th.AMBER, A["Rating"].mean() / 5 * 100),
        ("🎯", "Model accuracy", f"{M['Accuracy']:.1%}", f"test set · threshold <em>{thr:.2f}</em>", th.TEAL, M["Accuracy"] * 100),
        ("🧪", "F1 · Macro-F1", f"{M['F1']:.3f}<small> · {M['Macro-F1']:.3f}</small>", "main metrics (accuracy is a reference)", th.VIOLET, M["Macro-F1"] * 100),
    ]
    for c, (ic, lab, val, sub, acc, pct), i in zip(st.columns(6), cards, range(6)):
        c.markdown(th.kpi(ic, lab, val, sub, acc, pct, i * 0.07), unsafe_allow_html=True)

    st.write("")
    c1, c2, c3 = st.columns([1.25, 1, 1.25])
    with c1, panel():
        html(th.panel_title("Recommendation rate by category", "DEPARTMENT"))
        html(th.caption("Share of reviews that recommend the product. Coral = weakest category, grey = under 30 reviews."))
        plot(ch.rec_rate_by_category(core.category_table(A, "Department Name"), N_REC / len(A)))
    with c2, panel():
        html(th.panel_title("Sentiment distribution", "ALL REVIEWS"))
        html(th.caption("Customer-reported label: Recommended IND."))
        plot(ch.sentiment_donut(N_REC, N_NOT))
    with c3, panel():
        html(th.panel_title("Sentiment by reviewer age", "NO REVIEW DATES IN DATA"))
        html(th.caption("The dataset has no timestamps, so age band is used as the comparison axis."))
        plot(ch.age_trend(B["age"]))

    c4, c5, c6 = st.columns([1, 1.15, 1.15])
    with c4, panel():
        html(th.panel_title("Model performance", f"TEST · THR {thr:.2f}"))
        html(th.caption("TF-IDF + Logistic Regression on the held-out test set."))
        html(th.metric_rows({k: M[k] for k in ("Accuracy", "Precision", "Recall", "F1", "Macro-F1")}))
        html(th.caption(f"TP {M['TP']:,} · FP {M['FP']:,} · FN {M['FN']:,} · TN {M['TN']:,}"))
    with c5, panel():
        html(th.panel_title("Review prediction demo", "LIVE"))
        html(th.caption("Edit the text: the model re-scores it instantly."))
        st.session_state.setdefault("demo_text", core.DEMO_REVIEW)
        text = st.text_area("Review text", key="demo_text", height=96, label_visibility="collapsed")
        if len(text.split()) < core.MIN_WORDS:
            st.info(f"Write at least {core.MIN_WORDS} words to get a prediction.")
        else:
            r = core.predict_review(B["model"], "", text)
            if r["n_known"] == 0:
                st.warning("None of these words are in the model's vocabulary, so no prediction is shown.")
            else:
                g1, g2 = st.columns([1, 1.1])
                with g1:
                    plot(ch.gauge(r["p"], thr))
                with g2:
                    html(th.verdict(r["p"] >= thr, r["p"], thr))
                    html(th.caption("Words that moved the score (red = toward not recommended, blue = toward recommended)"))
                    html(th.word_chips(r["words"]))
    with c6, panel():
        html(th.panel_title("Business insights", "AUTO-GENERATED"))
        html(th.caption("Computed from the loaded data and model results."))
        html(th.insights(core.recommendations(B, thr)))

    c7, c8 = st.columns([1, 1.6])
    with c7, panel():
        html(th.panel_title("Rating distribution", "1-5 STARS"))
        html(th.caption("Share of all reviews at each star rating."))
        plot(ch.rating_dist(A))
    with c8, panel():
        html(th.panel_title("Negative reviews other shoppers found most helpful", "LIKELY SHARED PROBLEMS"))
        cols = st.columns(2)
        rows = B["high_fb"].head(4)
        cols[0].markdown(th.review_cards(rows.iloc[0::2], n=2), unsafe_allow_html=True)
        cols[1].markdown(th.review_cards(rows.iloc[1::2], n=2), unsafe_allow_html=True)


def page_category():
    hero("Reviews Analysis", "Where is dissatisfaction concentrated? Compare divisions, departments and classes.")
    level = st.radio("Group by", list(core.LEVELS), horizontal=True)
    col = core.LEVELS[level]
    tbl = core.category_table(A, col)
    out = tbl.reset_index().rename(columns={col: level, "reviews": "Reviews", "not_recommended": "Not recommended"})
    out["Not-recommended rate (%)"] = (out.pop("not_rec_rate") * 100).round(1)
    out["Average rating"] = out.pop("avg_rating").round(2)
    out["Flag"] = np.where(out.pop("low_sample"), f"< {core.MIN_REVIEWS} reviews", "")
    with panel():
        html(th.panel_title(f"{level} table"))
        html(th.caption(f"Categories with fewer than {core.MIN_REVIEWS} reviews are flagged and shown in grey."))
        st.dataframe(out, hide_index=True)
    left, right = st.columns(2)
    with left, panel():
        html(th.panel_title(f"Not-recommended rate by {level.lower()}"))
        plot(ch.rate_bars(tbl, A["not_rec"].mean()))
    with right, panel():
        html(th.panel_title("Rating mix (worst category on top)"))
        plot(ch.rating_stack(A, col))
    with panel():
        html(th.panel_title(f"Actual vs model-predicted rate by {level.lower()}", f"TEST · THR {thr:.2f}"))
        html(th.caption("Shows whether the model works equally well across categories (* = under 30 test reviews)."))
        plot(ch.actual_vs_pred(core.actual_vs_pred(TE, col, thr)))


def page_model():
    hero("Model Performance", "How good are the predictions, and what does the threshold change?")
    html(th.caption(f"Held-out test set, {B['n']['test']:,} reviews. Positive class = not recommended. F1 and Macro-F1 are the main "
                    "metrics; accuracy is a reference only, because about 82% of reviews are 'recommended'."))
    res = core.model_rows(B, thr)
    for c, (k, acc) in zip(st.columns(5), (("Accuracy", th.TEAL), ("Precision", th.BLUE), ("Recall", th.CYAN),
                                             ("F1", th.VIOLET), ("Macro-F1", th.AMBER))):
        c.markdown(th.kpi("◎", k, f"{M[k]:.3f}", f"threshold <em>{thr:.2f}</em>", acc, M[k] * 100), unsafe_allow_html=True)
    st.write("")
    with panel():
        html(th.panel_title("Baseline vs model"))
        st.dataframe(res.round(3))
        plot(ch.model_comparison(res))
    with panel():
        html(th.panel_title("Confusion matrices"))
        for c, (name, row) in zip(st.columns(len(res)), res.iterrows()):
            with c:
                plot(ch.confusion(row, name))
    with panel():
        html(th.panel_title("Threshold analysis"))
        html(th.caption("Moving the threshold trades precision against recall. Choose it by business need, e.g. a lower value to miss fewer complaints."))
        plot(ch.threshold_fig(B["sweep"], thr, TEAM))
        keys = sorted({0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, thr, TEAM})
        sw = B["sweep"][B["sweep"]["threshold"].isin(keys)][["threshold", "TP", "FP", "FN", "Precision", "Recall", "F1", "Macro-F1"]]
        st.dataframe(sw.round(3), hide_index=True)


def page_insights():
    hero("Business Insights", "What customers complain about, which products to inspect first, and where the model errs.")
    names = ["Model words", "Word frequency", "Complaint themes", "Helpful negative reviews", "Problem products", "Misclassified reviews"]
    tabs = st.tabs(names)
    with tabs[0]:
        html(th.caption("Words and phrases the model relies on most. Weights already account for the label encoding (class 0 = not recommended)."))
        l, r = st.columns(2)
        with l:
            plot(ch.terms_fig(B["terms"], True))
        with r:
            plot(ch.terms_fig(B["terms"], False))
    with tabs[1]:
        html(th.caption("Share of reviews that contain each word, computed on all reviews."))
        plot(ch.word_freq_fig(B["word_freq"]))
    with tabs[2]:
        if B["themes"] is None:
            st.info("evaluation_output/tables/complaint_themes.csv was not found, so complaint themes are not shown.")
        else:
            html(th.caption("How much more often a theme appears in not-recommended reviews than in recommended ones (BI Analyst's keyword themes)."))
            plot(ch.themes_fig(B["themes"]))
    with tabs[3]:
        html(th.caption("Not-recommended reviews that many other shoppers found helpful. They likely reflect shared problems."))
        c = st.columns(2)
        c[0].markdown(th.review_cards(B["high_fb"].iloc[0::2], n=4), unsafe_allow_html=True)
        c[1].markdown(th.review_cards(B["high_fb"].iloc[1::2], n=4), unsafe_allow_html=True)
        with st.expander("Show as a table"):
            st.dataframe(B["high_fb"], hide_index=True)
    with tabs[4]:
        by = st.radio("Rank products by", ["Number of not-recommended reviews", "Not-recommended rate"], horizontal=True)
        key = "count" if by.startswith("Number") else "rate"
        t = core.problem_products(B["pid"], key)
        plot(ch.products_fig(t, key, A["not_rec"].mean()))
        st.dataframe(t.reset_index().rename(columns={"cls": "class"}).round(3), hide_index=True)
    with tabs[5]:
        kind = st.radio("Error type", ["Missed unhappy customers (FN)", "False alarms (FP)"], horizontal=True)
        d = core.misclassified(TE, thr, "FN" if kind.startswith("Missed") else "FP")
        html(th.caption(f"{len(d)} reviews at threshold {thr:.2f}. Most confident mistakes first (top 50 shown)."))
        st.dataframe(d.head(50).round({"p": 3}).rename(columns={"p": "P(not recommended)"}), hide_index=True)


EXAMPLES = {
    "Positive": ("Love it", "Beautiful dress, fits perfectly and the fabric is soft and comfortable. I get compliments every time."),
    "Negative": ("Disappointed", "The design is pretty, but the fabric feels cheap and the size runs small. I am returning it."),
    "Mixed": ("Nice but", "I love the color and the cut is cute, but it is unflattering on me and a bit too long."),
}


def set_example(k):
    st.session_state["rv_title"], st.session_state["rv_text"] = EXAMPLES[k]


def page_try():
    hero("Try a Review", "Type a review (or pick an example) to see the model's prediction and the words behind it.")
    st.session_state.setdefault("rv_title", "")
    st.session_state.setdefault("rv_text", "")
    left, right = st.columns([1.1, 1])
    with left, panel():
        html(th.panel_title("Input", "TEXT"))
        cols = st.columns(len(EXAMPLES))
        for c, k in zip(cols, EXAMPLES):
            c.button(f"Example: {k}", on_click=set_example, args=(k,))
        title = st.text_input("Review title (optional)", key="rv_title")
        body = st.text_area("Review text", key="rv_text", height=150)
    text = f"{title} {body}".strip()
    with right, panel():
        html(th.panel_title("Prediction", "LIVE"))
        if not text:
            st.info("Enter a review on the left to get a prediction.")
            return
        if len(text.split()) < core.MIN_WORDS:
            st.warning(f"Please write at least {core.MIN_WORDS} words. Very short input is not predicted reliably.")
            return
        r = core.predict_review(B["model"], title, body)
        if r["n_known"] == 0:
            st.warning("None of these words are in the model's vocabulary, so no prediction is shown. Try describing the product in more detail.")
            return
        plot(ch.gauge(r["p"], thr))
        html(th.verdict(r["p"] >= thr, r["p"], thr))
        html(th.caption(f"P(not recommended) = {r['p']:.1%} · decision threshold {thr:.2f}"))
    with panel():
        html(th.panel_title("Words influencing the prediction"))
        html(th.caption("Red pushes toward 'not recommended', blue toward 'recommended'. Only words the model knows are shown."))
        plot(ch.contrib_fig(r["words"]))


def page_about():
    n = B["n"]
    hero("About Project", "Objective, data, method and limitations.")
    with panel():
        st.markdown(f"""
**Objective.** Analyse customer reviews with machine learning, predict whether a customer would recommend a product,
and show where dissatisfaction is concentrated so product managers can decide what to investigate or improve.

**Dataset.** Women's E-Commerce Clothing Reviews (Kaggle). After cleaning: {len(A):,} reviews
(train {n['train']:,} / validation {n['validation']:,} / test {n['test']:,}, stratified 80/10/10).

**Method.** Review title and text are combined and turned into TF-IDF features (1-2 word phrases); a Logistic Regression
predicts P(not recommended). "Not recommended" is the positive class. A majority-class baseline shows why accuracy alone is misleading.
The ML Engineer chose the decision threshold ({TEAM:.2f}) on the validation set; the sidebar slider lets you change it
(default {core.DEFAULT_THRESHOLD:.2f}). Model source: `{B['source']}`.

**Limitations.**
- One women's clothing retailer, so results may not generalise to other stores or products.
- Imbalanced classes (about 18% not recommended) and some missing text.
- Labels are customer-reported and can contradict the review text.
- Sarcasm and mixed opinions are hard for a word-based model.
- The data has no review dates, so no time trends are shown (the dashboard compares reviewer age bands instead).
- Predictions help decide what to investigate; they cannot prove the exact cause of dissatisfaction.
""")


{"Dashboard": page_dashboard, "Reviews Analysis": page_category, "Model Performance": page_model,
 "Business Insights": page_insights, "Try a Review": page_try, "About Project": page_about}[page]()
