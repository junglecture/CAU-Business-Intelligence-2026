"""Logic and charts for the Review Intelligence dashboard (Sanya's part).

No Streamlit import here, so everything can be tested on its own.
Positive class = "not recommended" (Recommended IND = 0), as defined by the BI Analyst.
"""
import json
import re
from collections import Counter
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.ticker import PercentFormatter
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

BLUE, ORANGE, GRAY, INK = "#257de0", "#f47230", "#bdbdbd", "#333333"
DEFAULT_THRESHOLD = 0.50   # project plan: sidebar slider default (change here if the team prefers 0.29)
MIN_REVIEWS = 30           # project plan: flag categories with fewer than 30 reviews
DEMO_REVIEW = "The design is pretty, but the fabric feels cheap and the size runs small. I am returning it."
MIN_WORDS = 3              # "Try a Review": shorter input is not predicted
LEVELS = {"Division": "Division Name", "Department": "Department Name", "Class": "Class Name"}
GRID = np.round(np.arange(0.05, 0.96, 0.01), 2)
STOP = set(ENGLISH_STOP_WORDS) | {"dress", "top", "shirt", "sweater", "wear", "just", "really", "like"}

sns.set_theme(style="whitegrid", rc={"axes.spines.top": False, "axes.spines.right": False,
                                     "axes.titleweight": "bold", "font.size": 10, "figure.dpi": 110})


# ---------------------------------------------------------------- data & model
def make_text(df):
    """Model input = Title + ' ' + Review Text (missing parts count as empty), same as the ML Engineer."""
    empty = pd.Series("", index=df.index)
    return (df.get("Title", empty).fillna("") + " " + df.get("Review Text", empty).fillna("")).str.strip()


def load_settings(root):
    p = Path(root) / "models" / "model_settings.json"
    return json.loads(p.read_text()) if p.exists() else {}


def load_model(root, train):
    """Load models/team_model.joblib; if missing or unreadable, train the plan's TF-IDF + LR instead."""
    path, note = Path(root) / "models" / "team_model.joblib", ""
    if path.exists():
        try:
            return joblib.load(path), "models/team_model.joblib (ML Engineer)", note
        except Exception as e:  # e.g. scikit-learn version mismatch
            note = f"Could not load models/team_model.joblib ({type(e).__name__}); a model trained on train.csv is used instead."
    s = load_settings(root)
    tf, lr = s.get("tfidf", {}), s.get("logistic_regression", {})
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=tuple(tf.get("ngram_range", (1, 2))), min_df=tf.get("min_df", 3),
                                  max_df=tf.get("max_df", 0.95), sublinear_tf=tf.get("sublinear_tf", True),
                                  stop_words=tf.get("stop_words"))),
        ("clf", LogisticRegression(C=lr.get("C", 3.0), class_weight=lr.get("class_weight"),
                                   max_iter=lr.get("max_iter", 2000)))])
    model.fit(make_text(train), train["Recommended IND"])
    return model, "fallback TF-IDF + Logistic Regression trained on train.csv", note


def p_not_rec(model, texts):
    """P(not recommended) = probability of class 0, whatever the class order."""
    return model.predict_proba(list(texts))[:, list(model.classes_).index(0)]


def load_bundle(root):
    """Load data + model once and precompute everything that does not depend on the threshold."""
    root, D = Path(root), Path(root) / "data"
    names = ("train", "validation", "test")
    missing = [f"data/{n}.csv" for n in names if not (D / f"{n}.csv").exists()]
    if missing:
        raise FileNotFoundError("Missing " + ", ".join(missing) + ". Put the Data Engineer's files in the data/ folder.")
    tr, va, te = (pd.read_csv(D / f"{n}.csv") for n in names)
    allr = pd.concat([tr, va, te], ignore_index=True)
    for df in (allr, te):
        df["not_rec"] = (df["Recommended IND"] == 0).astype(int)
        for c in LEVELS.values():
            df[c] = df[c].fillna("Unknown")
    model, source, note = load_model(root, tr)
    te["p"] = p_not_rec(model, make_text(te))
    majority = int(tr["Recommended IND"].mode()[0])
    return {
        "all": allr, "test": te, "model": model, "source": source, "note": note,
        "n": {"train": len(tr), "validation": len(va), "test": len(te)},
        "team_threshold": float(load_settings(root).get("decision_threshold", 0.29)),
        "base_pred": np.full(len(te), int(majority == 0)),       # majority-class baseline
        "sweep": sweep(te["not_rec"].to_numpy(), te["p"].to_numpy()),
        "terms": top_terms(model), "word_freq": word_freq(allr),
        "high_fb": high_feedback(allr), "pid": product_table(allr),
        "themes": load_themes(root), "age": age_bands(allr),
    }


def load_themes(root):
    """Complaint-theme table written by the BI Analyst (evaluation_output/tables/complaint_themes.csv), or None."""
    p = Path(root) / "evaluation_output" / "tables" / "complaint_themes.csv"
    try:
        t = pd.read_csv(p, index_col=0)
        return t if {"not_recommended_share", "recommended_share", "lift"} <= set(t.columns) else None
    except Exception:
        return None


AGE_EDGES = [17, 24, 34, 44, 54, 64, 200]
AGE_LABELS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]


def age_bands(df):
    """Reviews per reviewer age band. The data has no review dates, so age is the only honest 'trend' axis."""
    if "Age" not in df:
        return pd.DataFrame(columns=["band", "recommended", "not_recommended", "reviews", "not_rec_rate"])
    band = pd.cut(df["Age"], AGE_EDGES, labels=AGE_LABELS)
    g = df.groupby(band, observed=False)["not_rec"].agg(reviews="size", not_recommended="sum")
    g["recommended"] = g["reviews"] - g["not_recommended"]
    g["not_rec_rate"] = (g["not_recommended"] / g["reviews"]).fillna(0.0)
    return g.reset_index().rename(columns={"Age": "band"}).rename(columns={g.index.name or "Age": "band"})


# --------------------------------------------------------------------- metrics
def _div(a, b):
    return a / b if b else 0.0


def metrics_from_counts(tp, fp, fn, tn):
    p, r = _div(tp, tp + fp), _div(tp, tp + fn)
    f1 = _div(2 * p * r, p + r)
    p0, r0 = _div(tn, tn + fn), _div(tn, tn + fp)                # class 0 = "recommended"
    f10 = _div(2 * p0 * r0, p0 + r0)
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "Accuracy": _div(tp + tn, tp + fp + fn + tn),
            "Precision": p, "Recall": r, "F1": f1, "Macro-F1": (f1 + f10) / 2}


def metrics(y, yhat):
    """y, yhat: 1 = not recommended."""
    y, yhat = np.asarray(y) == 1, np.asarray(yhat) == 1
    return metrics_from_counts(int((y & yhat).sum()), int((~y & yhat).sum()), int((y & ~yhat).sum()), int((~y & ~yhat).sum()))


def sweep(y, p):
    return pd.DataFrame([{"threshold": t, **metrics(y, p >= t)} for t in GRID])


def model_rows(B, thr):
    """Baseline + model at the selected threshold (+ the team-selected threshold if different)."""
    te, team = B["test"], B["team_threshold"]
    y, p = te["not_rec"].to_numpy(), te["p"].to_numpy()
    rows = {"Majority-class baseline": metrics(y, B["base_pred"]),
            f"TF-IDF + LR (threshold {thr:.2f})": metrics(y, p >= thr)}
    if abs(thr - team) > 1e-9:
        rows[f"TF-IDF + LR (team-selected {team:.2f})"] = metrics(y, p >= team)
    return pd.DataFrame.from_dict(rows, orient="index")


# ------------------------------------------------------------- analysis tables
def category_table(df, col):
    g = df.groupby(col).agg(reviews=("not_rec", "size"), not_recommended=("not_rec", "sum"),
                            not_rec_rate=("not_rec", "mean"), avg_rating=("Rating", "mean"))
    g["low_sample"] = g["reviews"] < MIN_REVIEWS
    return g.sort_values("not_rec_rate", ascending=False)


def actual_vs_pred(te, col, thr):
    t = te.assign(pred=(te["p"] >= thr).astype(int))
    g = t.groupby(col).agg(test_reviews=("not_rec", "size"), actual_rate=("not_rec", "mean"), predicted_rate=("pred", "mean"))
    g["low_sample"] = g["test_reviews"] < MIN_REVIEWS
    return g.sort_values("actual_rate", ascending=False)


def top_terms(model):
    """Weight > 0 pushes toward NOT recommended. sklearn's coef_ describes classes_[1], so the sign depends on the label encoding."""
    sign = 1 if model.classes_[1] == 0 else -1
    vec, clf = model.named_steps["tfidf"], model.named_steps["clf"]
    return (pd.DataFrame({"term": vec.get_feature_names_out(), "weight": sign * clf.coef_[0]})
            .sort_values("weight", ascending=False).reset_index(drop=True))


def word_freq(allr, min_count=50):
    docs = make_text(allr).map(lambda s: {w for w in re.findall(r"[a-z']+", s.lower()) if len(w) > 2 and w not in STOP})
    neg, pos = docs[allr["not_rec"] == 1], docs[allr["not_rec"] == 0]
    cn, cp = Counter(w for d in neg for w in d), Counter(w for d in pos for w in d)
    wf = pd.DataFrame({"word": [w for w, c in cn.items() if c >= min_count]})
    wf["share_not_rec"] = wf["word"].map(cn) / len(neg)
    wf["share_rec"] = wf["word"].map(lambda w: cp.get(w, 0)) / len(pos)
    wf["diff_pp"] = (wf["share_not_rec"] - wf["share_rec"]) * 100
    return wf.sort_values("diff_pp", ascending=False).reset_index(drop=True)


def high_feedback(allr, n=15):
    cols = ["Clothing ID", "Class Name", "Rating", "Positive Feedback Count", "Title", "Review Text"]
    return allr[allr["not_rec"] == 1].sort_values("Positive Feedback Count", ascending=False).head(n)[cols]


def product_table(allr):
    return allr.groupby("Clothing ID").agg(
        department=("Department Name", "first"), cls=("Class Name", "first"), reviews=("not_rec", "size"),
        not_recommended=("not_rec", "sum"), not_rec_rate=("not_rec", "mean"), avg_rating=("Rating", "mean"))


def problem_products(pid, by, n=15):
    if by == "count":
        return pid.sort_values("not_recommended", ascending=False).head(n)
    return pid[pid["reviews"] >= MIN_REVIEWS].sort_values("not_rec_rate", ascending=False).head(n)


def misclassified(te, thr, kind):
    """kind 'FN' = missed unhappy customer, 'FP' = false alarm; most confident mistakes first."""
    pred = te["p"] >= thr
    if kind == "FN":
        d = te[(te["not_rec"] == 1) & ~pred].sort_values("p")
    else:
        d = te[(te["not_rec"] == 0) & pred].sort_values("p", ascending=False)
    return d[["Rating", "Class Name", "p", "Title", "Review Text"]]


def recommendations(B, thr):
    """Plain-language recommendations generated from the loaded data and model results."""
    a, out = B["all"], []
    overall = a["not_rec"].mean()
    out.append(f"**{overall:.1%}** of the {len(a):,} reviews are not recommended; use this as the benchmark for every category.")
    seen = set()
    for lvl, col in (("department", "Department Name"), ("class", "Class Name")):
        t = category_table(a, col)
        t = t[(t["reviews"] >= 100) & ~t.index.isin(seen)]   # e.g. "Trend" is both a department and a class
        if len(t):
            seen.add(t.index[0])
            r = t.iloc[0]
            out.append(f"Highest-dissatisfaction {lvl} (at least 100 reviews): **{t.index[0]}** with {r.not_rec_rate:.1%} not recommended "
                       f"({int(r.reviews):,} reviews, average rating {r.avg_rating:.2f}).")
    prods = problem_products(B["pid"], "rate", 3)
    if len(prods):
        txt = "; ".join(f"ID {i} ({r.cls}, {r.not_rec_rate:.0%} of {int(r.reviews)} reviews)" for i, r in prods.iterrows())
        out.append(f"Products to inspect first (highest not-recommended rate, at least {MIN_REVIEWS} reviews): {txt}.")
    words = ", ".join(f"*{w}*" for w in B["word_freq"].head(3)["word"])
    if words:
        out.append(f"Words most over-represented in not-recommended reviews: {words}. Check product descriptions, fit and fabric for these themes.")
    te = B["test"]
    m = metrics(te["not_rec"].to_numpy(), te["p"].to_numpy() >= thr)
    out.append(f"At threshold **{thr:.2f}** the model catches {m['Recall']:.0%} of not-recommended reviews in the test set "
               f"and {m['Precision']:.0%} of its flags are correct. Lower the threshold to miss fewer complaints (more false alarms); "
               f"raise it to flag only confident cases.")
    low = int((category_table(a, "Class Name")["low_sample"]).sum())
    if low:
        out.append(f"{low} product classes have fewer than {MIN_REVIEWS} reviews; treat their rates as unreliable.")
    return out


# ----------------------------------------------------------------- Try a Review
def predict_review(model, title, body):
    """Return P(not recommended) and the words that moved the prediction (contribution > 0 = toward not recommended)."""
    text = f"{title} {body}".strip()[:5000]
    p = float(p_not_rec(model, [text])[0])
    vec, clf = model.named_steps["tfidf"], model.named_steps["clf"]
    x = vec.transform([text])
    idx = x.nonzero()[1]
    sign = 1 if model.classes_[1] == 0 else -1
    contrib = x[0, idx].toarray().ravel() * (sign * clf.coef_[0][idx])
    words = pd.DataFrame({"term": vec.get_feature_names_out()[idx], "contribution": contrib})
    return {"p": p, "n_known": len(idx), "words": words.sort_values("contribution", ascending=False).reset_index(drop=True)}


# ---------------------------------------------------------------------- charts
def _fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax


def fig_rating_dist(df, col=None):
    if col is None:
        s = df["Rating"].value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0)
        fig, ax = _fig(7.5, 3.6)
        sns.barplot(x=s.index.astype(str), y=s.values, color=BLUE, ax=ax)
        ax.set(xlabel="Rating (stars)", ylabel="Share of reviews", title="Rating distribution")
        ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
        return fig
    ct = pd.crosstab(df[col], df["Rating"], normalize="index").reindex(columns=[1, 2, 3, 4, 5], fill_value=0)
    n = df[col].value_counts()
    ct = ct.loc[category_table(df, col).index[::-1]]
    colors = {1: "#dc3c3d", 2: "#f18a59", 3: "#cfcfcf", 4: "#84b9f3", 5: "#2370cd"}
    fig, ax = _fig(7.5, max(3, 0.34 * len(ct) + 1.2))
    left = np.zeros(len(ct))
    for r in (1, 2, 3, 4, 5):
        ax.barh([f"{i} (n={n[i]})" for i in ct.index], ct[r], left=left, color=colors[r], edgecolor="white", label=f"{r}★")
        left += ct[r].to_numpy()
    ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(PercentFormatter(1, 0)); ax.grid(False)
    ax.legend(ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    ax.set_title("Rating distribution (worst not-recommended rate on top)")
    return fig


def fig_rate_bars(tbl, title, overall):
    g = tbl.sort_values("not_rec_rate")
    fig, ax = _fig(7.5, max(3, 0.34 * len(g) + 1))
    ax.barh(g.index.astype(str), g["not_rec_rate"], color=[GRAY if s else BLUE for s in g["low_sample"]], height=0.7)
    ax.axvline(overall, color=ORANGE, ls="--", lw=1.5)
    for y, (r, n) in enumerate(zip(g["not_rec_rate"], g["reviews"])):
        ax.text(r + 0.003, y, f"{r:.1%} (n={n:,})", va="center", fontsize=8, color=INK,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax.set_xlim(0, max(g["not_rec_rate"].max() * 1.35, overall * 1.2, 0.05)); ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_title(f"{title} (dashed = overall {overall:.1%}; grey = < {MIN_REVIEWS} reviews)", fontsize=10)
    return fig


def fig_actual_vs_pred(g):
    g = g.sort_values("actual_rate")
    y = np.arange(len(g))
    fig, ax = _fig(7.5, max(3, 0.34 * len(g) + 1.2))
    ax.hlines(y, g["actual_rate"], g["predicted_rate"], color=GRAY, lw=2)
    ax.scatter(g["actual_rate"], y, color=BLUE, s=40, label="Actual", zorder=3)
    ax.scatter(g["predicted_rate"], y, color=ORANGE, s=40, label="Predicted by model", zorder=3)
    ax.set_yticks(y, [f"{i}{'*' if s else ''} (n={n})" for i, s, n in zip(g.index, g["low_sample"], g["test_reviews"])], fontsize=8)
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0)); ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("Actual vs predicted not-recommended rate (test set; * = < 30 test reviews)", fontsize=10)
    return fig


def fig_confusion(res):
    n = len(res)
    fig, axes = plt.subplots(1, n, figsize=(4.4 * n, 3.6), squeeze=False)
    for ax, (name, r) in zip(axes[0], res.iterrows()):
        labels = np.array([[f"TP\n{int(r.TP):,}", f"FN\n{int(r.FN):,}"], [f"FP\n{int(r.FP):,}", f"TN\n{int(r.TN):,}"]])
        sns.heatmap([[1, 0], [0, 1]], annot=labels, fmt="", cmap=ListedColormap(["#fde3d6", "#d6e8fb"]), cbar=False,
                    vmin=0, vmax=1, linewidths=2, linecolor="white", ax=ax, annot_kws={"fontsize": 12})
        ax.set_xticklabels(["Pred: not rec.", "Pred: rec."], fontsize=8); ax.set_yticklabels(["Actual: not rec.", "Actual: rec."], fontsize=8, rotation=0)
        ax.set_title(name, fontsize=9)
    fig.tight_layout()
    return fig


def fig_model_comparison(res):
    mets = ["Accuracy", "Precision", "Recall", "F1", "Macro-F1"]
    long = res[mets].reset_index(names="model").melt(id_vars="model", var_name="metric", value_name="score")
    fig, ax = _fig(8.5, 4)
    sns.barplot(data=long, x="metric", y="score", hue="model", palette=[GRAY, "#84b9f3", BLUE, ORANGE][:len(res)], ax=ax)
    for c in ax.containers:
        ax.bar_label(c, fmt="%.2f", fontsize=7, padding=2)
    ax.set(ylim=(0, 1.1), xlabel="", ylabel="Score (test set)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=len(res), fontsize=8)
    return fig


def fig_threshold(sw, thr, team):
    fig, ax = _fig(8, 3.8)
    for col, color, ls in (("Precision", BLUE, "-"), ("Recall", ORANGE, "-"), ("F1", INK, "--")):
        ax.plot(sw["threshold"], sw[col], color=color, ls=ls, lw=2, label=col)
    ax.axvline(thr, color="#555555", lw=1.5, label=f"selected {thr:.2f}")
    if abs(thr - team) > 1e-9:
        ax.axvline(team, color="#555555", lw=1, ls=":", label=f"team-selected {team:.2f}")
    ax.set(xlabel="Decision threshold on P(not recommended)", ylabel="Score (test set)", ylim=(0, 1.02))
    ax.legend(frameon=False, ncol=5, loc="lower center", bbox_to_anchor=(0.5, -0.32), fontsize=8)
    ax.set_title("Lower threshold: higher recall, lower precision")
    return fig


def fig_terms(terms, n=15):
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.3 * n + 1.5))
    top, bot = terms.head(n).iloc[::-1], terms.tail(n)
    axes[0].barh(top["term"], top["weight"], color=ORANGE); axes[0].set_title("Pushes toward NOT recommended", fontsize=10)
    axes[1].barh(bot["term"], -bot["weight"], color=BLUE); axes[1].set_title("Pushes toward recommended", fontsize=10)
    for ax in axes:
        ax.set_xlabel("|model weight|"); ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def fig_word_freq(wf, n=15):
    g = wf.head(n).iloc[::-1]
    y = np.arange(len(g))
    fig, ax = _fig(7.5, 0.4 * n + 1.5)
    ax.barh(y + 0.2, g["share_not_rec"], 0.38, color=ORANGE, label="Not-recommended reviews")
    ax.barh(y - 0.2, g["share_rec"], 0.38, color=BLUE, label="Recommended reviews")
    ax.set_yticks(y, g["word"]); ax.xaxis.set_major_formatter(PercentFormatter(1, 0)); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Share of reviews containing the word"); ax.legend(frameon=False, loc="lower right")
    ax.set_title("Words most over-represented in not-recommended reviews", fontsize=10)
    return fig


def fig_products(tbl, by, overall):
    g = tbl.iloc[::-1]
    fig, ax = _fig(7.5, 0.34 * len(g) + 1.2)
    labels = [f"ID {i} · {c}" for i, c in zip(g.index, g["cls"])]
    if by == "count":
        ax.barh(labels, g["not_recommended"], color=ORANGE, height=0.7)
        for y, (n, r, t) in enumerate(zip(g["not_recommended"], g["not_rec_rate"], g["reviews"])):
            ax.text(n + 0.5, y, f"{n} ({r:.0%} of {t})", va="center", fontsize=8)
        ax.set_xlim(0, g["not_recommended"].max() * 1.35); ax.set_xlabel("Not-recommended reviews")
        ax.set_title("Products with the most not-recommended reviews", fontsize=10)
    else:
        ax.barh(labels, g["not_rec_rate"], color=ORANGE, height=0.7)
        ax.axvline(overall, color=INK, ls="--", lw=1)
        for y, (n, r, t, a) in enumerate(zip(g["not_recommended"], g["not_rec_rate"], g["reviews"], g["avg_rating"])):
            ax.text(r + 0.004, y, f"{r:.0%} ({n} of {t}, avg {a:.1f}★)", va="center", fontsize=8)
        ax.set_xlim(0, g["not_rec_rate"].max() * 1.45); ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
        ax.set_xlabel("Not-recommended rate")
        ax.set_title(f"Highest not-recommended rate (at least {MIN_REVIEWS} reviews; dashed = overall {overall:.0%})", fontsize=10)
    ax.grid(axis="y", visible=False)
    return fig


def fig_contrib(words, n=8):
    g = pd.concat([words.head(n), words.tail(n)]).drop_duplicates("term").sort_values("contribution")
    fig, ax = _fig(7.5, max(2.5, 0.32 * len(g) + 1))
    ax.barh(g["term"], g["contribution"], color=[ORANGE if c > 0 else BLUE for c in g["contribution"]])
    ax.axvline(0, color=INK, lw=0.8); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Push toward not recommended (right) / recommended (left)")
    return fig
