"""Dashboard checks. Run from the project folder:  python tests/test_dashboard.py [--root PATH] [--png DIR]
Runs every page with a stand-in Streamlit (tests/fake_streamlit.py), then checks numbers against the team's results."""
import argparse, runpy, shutil, sys, tempfile, warnings
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
ap.add_argument("--png", default=None)
args = ap.parse_args()
ROOT = Path(args.root).resolve()
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
warnings.filterwarnings("ignore", category=UserWarning)

import dashboard_core as core
from fake_streamlit import FakeSt, StopApp
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS  " if cond else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))


def run_app(page, thr=None, state=None, root=ROOT):
    st = FakeSt({"Navigate": page}, {"threshold": core.DEFAULT_THRESHOLD if thr is None else thr, **(state or {})}, args.png)
    sys.modules["streamlit"] = st
    try:
        runpy.run_path(str(root / "app.py"), run_name="__main__")
    except StopApp:
        pass
    return st


# ---- 1. numbers vs the ML Engineer / BI Analyst ------------------------------------------------
B = core.load_bundle(ROOT)
te = B["test"]; y = te["not_rec"].to_numpy(); p = te["p"].to_numpy()
m29, m50 = core.metrics(y, p >= 0.29), core.metrics(y, p >= 0.50)
check("test set size 2,264 with 410 not recommended", len(te) == 2264 and y.sum() == 410)
check("threshold 0.29 = ML Engineer / BI results (TP 346, FP 137, FN 64, TN 1717)",
      (m29["TP"], m29["FP"], m29["FN"], m29["TN"]) == (346, 137, 64, 1717))
check("F1 0.775 and Macro-F1 0.860 at 0.29", round(m29["F1"], 3) == 0.775 and round(m29["Macro-F1"], 3) == 0.860)
check("threshold 0.50 = BI results (TP 257, FP 44, FN 153, TN 1810)",
      (m50["TP"], m50["FP"], m50["FN"], m50["TN"]) == (257, 44, 153, 1810))
base = core.metrics(y, B["base_pred"])
check("baseline: accuracy 0.819, recall 0, Macro-F1 0.450", round(base["Accuracy"], 3) == 0.819 and base["Recall"] == 0 and round(base["Macro-F1"], 3) == 0.450)
tp_ = pd.read_csv(ROOT / "results" / "test_predictions.csv") if (ROOT / "results" / "test_predictions.csv").exists() else None
if tp_ is not None:
    tp_ = tp_.sort_values("row_in_test_csv")       # align on the row number, not on file order
    # her CSV stores probabilities rounded to 6 decimals, so allow 1e-6
    check("probabilities match ML Engineer's test_predictions.csv (to 6 decimals)", len(tp_) == len(p) and np.abs(tp_["p_not_recommended_lr"].to_numpy() - p).max() < 1e-6)
    check("0/1 predictions at 0.29 identical to ML Engineer's", ((p >= 0.29).astype(int) == tp_["pred_not_recommended_lr"].to_numpy()).all())

# ---- 2. internal consistency ------------------------------------------------------------------
yh = (p >= 0.29).astype(int)
check("metrics() agrees with scikit-learn", np.allclose(
    [m29["Accuracy"], m29["Precision"], m29["Recall"], m29["F1"], m29["Macro-F1"]],
    [accuracy_score(y, yh), precision_score(y, yh), recall_score(y, yh), f1_score(y, yh), f1_score(y, yh, average="macro")]))
sw = B["sweep"]
check("recall never rises as threshold rises", (sw["Recall"].diff().dropna() <= 1e-12).all())
terms = B["terms"].set_index("term")["weight"]
check("label encoding: 'disappointed' pushes to NOT recommended, 'love' to recommended", terms["disappointed"] > 0 and terms["love"] < 0)
check("model classes are [0, 1] (class 0 = not recommended)", list(B["model"].classes_) == [0, 1])
ct = core.category_table(B["all"], "Department Name")
check("category counts add up to all reviews", ct["reviews"].sum() == len(B["all"]))
check("low-sample flag uses < 30 reviews", (ct["low_sample"] == (ct["reviews"] < 30)).all())

import theme as th
ab = B["age"]
check("age bands add up to all reviews with an age", ab["reviews"].sum() == B["all"]["Age"].between(18, 199).sum() and (ab["recommended"] + ab["not_recommended"] == ab["reviews"]).all())
evil = pd.DataFrame([{"Class Name": "<img src=x onerror=1>", "Rating": 1, "Positive Feedback Count": 3, "Title": "<script>alert(1)</script>", "Review Text": "bad <b>fabric</b> & seams"}])
card = th.review_cards(evil)
check("review cards escape HTML from review text", "<script>" not in card and "<img" not in card and "&lt;script&gt;" in card)
check("recommendation markup is escaped and converted", th.md_inline("**5%** <b>x</b>") == "<b>5%</b> &lt;b&gt;x&lt;/b&gt;")
check("complaint themes table loaded", B["themes"] is not None and "lift" in B["themes"])

# ---- 3. every page, default / team / extreme thresholds ----------------------------------------
pages = ["Dashboard", "Reviews Analysis", "Model Performance", "Business Insights", "Try a Review", "About Project"]
for thr in (0.50, 0.29, 0.05, 0.95):
    for pg in pages:
        try:
            st = run_app(pg, thr)
            ok, d = not st.texts("error"), f"{st.figs} charts"
        except Exception as e:
            ok, d = False, f"{type(e).__name__}: {e}"
        check(f"page '{pg}' @ threshold {thr:.2f}", ok, d)
for lvl in ("Division", "Department", "Class"):
    st = FakeSt({"Navigate": "Reviews Analysis", "Group by": lvl}, {"threshold": 0.5}, args.png); sys.modules["streamlit"] = st
    runpy.run_path(str(ROOT / "app.py"), run_name="__main__")
    check(f"Reviews Analysis grouped by {lvl}", st.figs == 3)
st = run_app("Dashboard", 0.50)
md = " ".join(st.texts("markdown"))
check("Dashboard shows F1 for the selected threshold", f"{core.metrics(y, p >= 0.5)['F1']:.3f}" in md)
check("Dashboard shows total review count", f"{len(B['all']):,}" in md)
check("Dashboard recommendations are generated (not empty)", sum("catches" in t for t in st.texts("markdown")) == 1)
check("Dashboard has the leader's panels (6 KPI cards, rating distribution, 5+ charts)", md.count('class="kpi"') == 6 and "Rating distribution" in md and st.figs >= 5, f"{md.count('class=' + chr(34) + 'kpi' + chr(34))} cards, {st.figs} charts")
check("default slider value is 0.50 (project plan)", core.DEFAULT_THRESHOLD == 0.50)

def verdict(st):
    """'Not recommended' / 'Recommended' / None, read from the verdict badge the page draws."""
    md = " ".join(st.texts("markdown"))
    return "Not recommended" if 'class="verdict" data-verdict="not"' in md else ("Recommended" if 'class="verdict" data-verdict="rec"' in md else None)


# ---- 4. Try a Review inputs ---------------------------------------------------------------------
cases = {"empty": ("", "", "info"), "spaces only": ("  ", "   ", "info"), "very short": ("", "Nice", "warning"),
         "two words": ("", "love it", "warning"), "unknown words": ("", "zzzz qqqq xxxx", "warning"),
         "positive": ("Love it", "Beautiful dress, fits perfectly and the fabric is soft.", None),
         "negative": ("Disappointed", "The fabric feels cheap and the size runs small. I am returning it.", None),
         "mixed": ("", "I love the color but it is unflattering and huge on me.", None),
         "symbols / HTML": ("<b>x</b>", "Great!!! 😀 <script>alert(1)</script> fits well, soft & comfy", None),
         "very long": ("", "great fit " * 3000, None), "non-English": ("", "素晴らしい 服 です とても", "warning")}
for name, (t, b, expect) in cases.items():
    try:
        st = run_app("Try a Review", 0.5, {"rv_title": t, "rv_text": b})
        got = [k for k in ("info", "warning") if st.texts(k)]
        ok = (expect in got and verdict(st) is None) if expect else (not got and verdict(st) is not None)
        d = (verdict(st) or "-") if not expect else (got[0] if got else "no message")
    except Exception as e:
        ok, d = False, f"{type(e).__name__}: {e}"
    check(f"Try a Review: {name}", ok, d)
pos = core.predict_review(B["model"], "", "Beautiful dress, fits perfectly and the fabric is soft.")["p"]
neg = core.predict_review(B["model"], "", "Disappointed. The fabric feels cheap and it is unflattering. Returning it.")["p"]
check("clear negative scores higher than clear positive", neg > pos, f"{neg:.2f} vs {pos:.2f}")
mid = te[(te["p"] > 0.35) & (te["p"] < 0.45)].iloc[0]          # a real review the two thresholds disagree on
lab = {}
for t in (0.29, 0.50):
    st = run_app("Try a Review", t, {"rv_title": str(mid["Title"]) if pd.notna(mid["Title"]) else "", "rv_text": mid["Review Text"]})
    lab[t] = verdict(st)
check("slider changes the Try-a-Review label (P between 0.29 and 0.50)", lab[0.29] == "Not recommended" and lab[0.50] == "Recommended", f"P={mid['p']:.2f}: {lab}")

# ---- 5. robustness: missing data, missing / broken model ----------------------------------------
tmp = Path(tempfile.mkdtemp())
for f in ("app.py", "dashboard_core.py"):
    shutil.copy(ROOT / f, tmp / f)
st = run_app("Dashboard", root=tmp)
check("missing data/ folder shows an error instead of crashing", bool(st.texts("error")) and "data/train.csv" in st.texts("error")[0])
shutil.copytree(ROOT / "data", tmp / "data"); (tmp / "models").mkdir(); shutil.copy(ROOT / "models" / "model_settings.json", tmp / "models")
sys.path.insert(0, str(tmp))
Bf = core.load_bundle(tmp)
check("missing team_model.joblib: fallback TF-IDF + LR is trained", "fallback" in Bf["source"] and Bf["test"]["p"].between(0, 1).all(), Bf["source"])
(tmp / "models" / "team_model.joblib").write_bytes(b"not a model")
Bb = core.load_bundle(tmp)
check("broken team_model.joblib: fallback + visible note", "fallback" in Bb["source"] and "Could not load" in Bb["note"])
st = run_app("Try a Review", 0.5, {"rv_title": "", "rv_text": "The fabric feels cheap and small."}, root=tmp)
check("app runs with the fallback model", not st.texts("error") and verdict(st) is not None)

bad = [r for r in results if not r[1]]
print(f"\n{len(results) - len(bad)}/{len(results)} checks passed")
sys.exit(1 if bad else 0)
