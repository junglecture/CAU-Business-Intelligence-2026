# %% [markdown]
# # Model Evaluation & Business Analysis — Team Review Intelligence
# Positive class = **not recommended** (Recommended IND = 0).
#
# Inputs: the Data Engineer's `train.csv / validation.csv / test.csv` (read only) and the ML Engineer's
# model settings (`models/model_settings.json`). The TF-IDF + LR model is rebuilt from those settings on
# train.csv (same as `train_team_model.py`) and checked against `results/test_predictions.csv`.

# %%
import json, re
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, precision_recall_curve)

# ---- paths: change these if your folders are different ----
# Repo layout: projects/Review Intelligence/{BI_Sentiment_Project, Model Training BI, Model Evaluation BI}
HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()   # src/ or notebooks/
EVAL_DIR  = HERE.parent                                   # Model Evaluation BI/
DATA_DIR  = EVAL_DIR.parent / "BI_Sentiment_Project" / "data"   # train.csv, validation.csv, test.csv
MODEL_DIR = EVAL_DIR.parent / "Model Training BI"         # the ML Engineer's folder (models/, results/)
OUT_DIR   = EVAL_DIR / "results"
FIG = OUT_DIR / "figures"; TAB = OUT_DIR / "tables"
FIG.mkdir(parents=True, exist_ok=True); TAB.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#bdbdbd", "#191919", "#666666"
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.titleweight": "bold", "axes.titlecolor": INK,
                     "font.size": 10, "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True})

tr, va, te = (pd.read_csv(DATA_DIR / f) for f in ["train.csv", "validation.csv", "test.csv"])
S = json.loads((MODEL_DIR / "models" / "model_settings.json").read_text())
T = S["decision_threshold"]
print({k: len(x) for k, x in zip(["train", "validation", "test"], [tr, va, te])}, "threshold:", T)

# %% [markdown]
# ## 0. Rebuild the team model from its saved settings

# %%
def text(x):  # same model input as train_team_model.py: Title + " " + Review Text
    return (x["Title"].fillna("") + " " + x["Review Text"].fillna("")).str.strip()

tf, lr = S["tfidf"], S["logistic_regression"]
model = Pipeline([("tfidf", TfidfVectorizer(ngram_range=tuple(tf["ngram_range"]), min_df=tf["min_df"],
                                            max_df=tf["max_df"], sublinear_tf=tf["sublinear_tf"],
                                            stop_words=tf["stop_words"])),
                  ("clf", LogisticRegression(C=lr["C"], class_weight=lr["class_weight"], max_iter=lr["max_iter"]))])
model.fit(text(tr), tr["Recommended IND"])
i0 = list(model.classes_).index(0)
p_va = model.predict_proba(text(va))[:, i0]
p_te = model.predict_proba(text(te))[:, i0]

y_va = (va["Recommended IND"] == 0).astype(int).to_numpy()   # 1 = not recommended
y_te = (te["Recommended IND"] == 0).astype(int).to_numpy()

ref = pd.read_csv(MODEL_DIR / "results" / "test_predictions.csv")
print("max |prob difference| vs ML Engineer's saved predictions:",
      float(np.abs(ref["p_not_recommended_lr"].to_numpy() - p_te).max()))
print("same 0/1 predictions:", bool(((p_te >= T).astype(int) == ref["pred_not_recommended_lr"]).all()))

# %% [markdown]
# ## 1. Metrics (positive class = not recommended)

# %%
def metrics(y, yhat):
    tn, fp, fn, tp = confusion_matrix(y, yhat, labels=[0, 1]).ravel()
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "Accuracy": accuracy_score(y, yhat),
            "Precision": precision_score(y, yhat, zero_division=0),
            "Recall": recall_score(y, yhat, zero_division=0),
            "F1": f1_score(y, yhat, zero_division=0),
            "Macro-F1": f1_score(y, yhat, average="macro", zero_division=0)}

preds = {"Majority-class baseline": np.zeros(len(y_te), int),           # always "recommended"
         f"TF-IDF + LR (threshold 0.5)": (p_te >= 0.5).astype(int),
         f"TF-IDF + LR (threshold {T})": (p_te >= T).astype(int)}
res = pd.DataFrame({k: metrics(y_te, v) for k, v in preds.items()}).T
res[["TP","FP","FN","TN"]] = res[["TP","FP","FN","TN"]].astype(int)
res.to_csv(TAB / "model_comparison_full.csv", float_format="%.4f")
print(res.round(4).to_string())

# %% [markdown]
# ## 2a. Confusion matrices

# %%
names = list(preds)
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, n in zip(axes, names):
    r = res.loc[n]
    cm = np.array([[r.TP, r.FN], [r.FP, r.TN]]).astype(int)
    lab = [["TP", "FN"], ["FP", "TN"]]
    ax.imshow([[1, 0], [0, 1]], cmap=matplotlib.colors.ListedColormap(["#fde3d6", "#d6e8fb"]))
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{lab[i][j]}\n{cm[i, j]:,}", ha="center", va="center", fontsize=13, color=INK)
    ax.set_xticks([0, 1], ["Pred: not rec.", "Pred: recommended"]); ax.set_yticks([0, 1], ["Actual: not rec.", "Actual: recommended"])
    ax.grid(False); ax.set_title(n, fontsize=10)
    for s in ax.spines.values(): s.set_visible(False)
fig.suptitle("Confusion matrices on the test set (n = 2,264)  ·  blue = correct, orange = error", color=INK)
fig.tight_layout(); fig.savefig(FIG / "1_confusion_matrices.png", bbox_inches="tight"); plt.close(fig)

# %% [markdown]
# ## 2b. Model comparison chart

# %%
mets = ["Accuracy", "Precision", "Recall", "F1", "Macro-F1"]
cols = ["#bdbdbd", "#84b9f3", BLUE]
x = np.arange(len(mets)); w = 0.26
fig, ax = plt.subplots(figsize=(10, 4.5))
for k, (n, c) in enumerate(zip(names, cols)):
    vals = res.loc[n, mets].astype(float).to_numpy()
    b = ax.bar(x + (k - 1) * w, vals, w - 0.02, color=c, label=n)
    ax.bar_label(b, labels=[f"{v:.2f}" for v in vals], fontsize=8, color=INK2, padding=2)
ax.set_xticks(x, mets); ax.set_ylim(0, 1.08); ax.set_ylabel("Score (test set)")
ax.set_title("Model comparison: the baseline has high accuracy but catches no unhappy customers", loc="left")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
fig.tight_layout(); fig.savefig(FIG / "2_model_comparison.png", bbox_inches="tight"); plt.close(fig)

# %% [markdown]
# ## 2c. Threshold analysis
# The threshold was chosen on the **validation** set (0.29 = best F1). The test-set curve is shown only to confirm it.

# %%
grid = np.round(np.arange(0.05, 0.96, 0.01), 2)
def sweep(y, p):
    return pd.DataFrame([{"threshold": t, **{k: v for k, v in metrics(y, (p >= t).astype(int)).items()}} for t in grid])
sw_va, sw_te = sweep(y_va, p_va), sweep(y_te, p_te)
pick = [0.2, 0.25, T, 0.35, 0.4, 0.5, 0.6]
thr_tab = sw_te[sw_te.threshold.isin(pick)][["threshold", "TP", "FP", "FN", "Precision", "Recall", "F1", "Macro-F1"]]
thr_tab.to_csv(TAB / "threshold_table_test.csv", index=False, float_format="%.4f")
# threshold that reaches recall >= 0.90 on validation (business option: "miss fewer complaints")
t90 = float(sw_va[sw_va.Recall >= 0.90].threshold.max())
print("Highest validation threshold with recall >= 0.90:", t90)
print(sw_te[sw_te.threshold == t90][["threshold","Precision","Recall","F1","FP","FN"]].round(3).to_string(index=False))
print(thr_tab.round(3).to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True)
for ax, d, title in [(axes[0], sw_va, "Validation set (used to choose)"), (axes[1], sw_te, "Test set (check only)")]:
    ax.plot(d.threshold, d.Precision, color=BLUE, lw=2, label="Precision")
    ax.plot(d.threshold, d.Recall, color=ORANGE, lw=2, label="Recall")
    ax.plot(d.threshold, d.F1, color=INK, lw=2, ls="--", label="F1")
    for t, lbl in [(T, f"chosen {T}"), (0.5, "default 0.5")]:
        ax.axvline(t, color=INK2, lw=1, ls=":"); ax.text(t + 0.01, 0.05, lbl, color=INK2, fontsize=8)
    ax.set_title(title, fontsize=10); ax.set_xlabel("Decision threshold on P(not recommended)"); ax.set_ylim(0, 1.02)
axes[0].set_ylabel("Score"); axes[0].legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 0.12))
fig.suptitle("Lower threshold → catch more unhappy customers (recall ↑) but more false alarms (precision ↓)", color=INK, x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "3_threshold_analysis.png", bbox_inches="tight"); plt.close(fig)

# %% [markdown]
# ## 3. Customer satisfaction by category
# Uses all cleaned reviews (train + validation + test). Categories with fewer than 50 reviews are flagged.

# %%
allr = pd.concat([tr, va, te], ignore_index=True)
allr["not_rec"] = (allr["Recommended IND"] == 0).astype(int)
MIN_N = 50
def cat_table(col):
    g = allr.groupby(col).agg(reviews=("not_rec", "size"), not_recommended=("not_rec", "sum"),
                              not_rec_rate=("not_rec", "mean"), avg_rating=("Rating", "mean"))
    g["low_sample_flag"] = np.where(g.reviews < MIN_N, f"< {MIN_N} reviews", "")
    return g.sort_values("not_rec_rate", ascending=False)
cat = {c: cat_table(c) for c in ["Division Name", "Department Name", "Class Name"]}
for c, g in cat.items():
    g.to_csv(TAB / f"category_{c.split()[0].lower()}.csv", float_format="%.4f")
    print(f"\n== {c}\n", g.round(3).to_string())
overall = allr.not_rec.mean(); print("\nOverall not-recommended rate:", round(overall, 4))

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 6.5), gridspec_kw={"width_ratios": [1, 1.6]})
for ax, c in [(axes[0], "Department Name"), (axes[1], "Class Name")]:
    g = cat[c][cat[c].reviews >= MIN_N].sort_values("not_rec_rate")
    ax.barh(g.index, g.not_rec_rate, color=BLUE, height=0.7)
    ax.axvline(overall, color=ORANGE, lw=1.5, ls="--", zorder=1)
    for yy, (r, n) in enumerate(zip(g.not_rec_rate, g.reviews)):
        ax.text(r + 0.003, yy, f"{r:.1%}  (n={n:,})", va="center", fontsize=8, color=INK2,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5), zorder=4)
    ax.text(overall, len(g) - 0.3, f" overall {overall:.1%}", color=ORANGE, fontsize=8)
    ax.set_title(c.replace(" Name", ""), fontsize=10); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0))
    ax.set_xlim(0, g.not_rec_rate.max() * 1.35); ax.grid(axis="y", visible=False)
fig.suptitle("Not-recommended rate by category (categories with fewer than 50 reviews are left out; see tables)", color=INK, x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "4_not_recommended_rate_by_category.png", bbox_inches="tight"); plt.close(fig)

# %%
# Rating distribution (1–5 stars) by department, 100% stacked
rcol = {1: "#dc3c3d", 2: "#f18a59", 3: "#cfcfcf", 4: "#84b9f3", 5: "#2370cd"}
dist = pd.crosstab(allr["Department Name"], allr["Rating"], normalize="index")
keep = cat["Department Name"][cat["Department Name"].reviews >= MIN_N].index
dist = dist.loc[keep[::-1]]
fig, ax = plt.subplots(figsize=(10, 4))
left = np.zeros(len(dist))
for r in [1, 2, 3, 4, 5]:
    ax.barh(dist.index, dist[r], left=left, color=rcol[r], edgecolor="white", linewidth=1.5, label=f"{r}★")
    for yy, (l, v) in enumerate(zip(left, dist[r])):
        if v > 0.06: ax.text(l + v / 2, yy, f"{v:.0%}", ha="center", va="center", fontsize=8,
                             color="#0b0b0b" if r == 3 else "white")
    left += dist[r].to_numpy()
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0)); ax.set_xlim(0, 1); ax.grid(False)
ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
ax.set_title("Rating distribution by department (sorted by not-recommended rate, worst on top)", loc="left")
fig.tight_layout(); fig.savefig(FIG / "5_rating_distribution_by_department.png", bbox_inches="tight"); plt.close(fig)
pd.crosstab(allr["Class Name"], allr["Rating"]).to_csv(TAB / "rating_counts_by_class.csv")

# %%
# Actual vs predicted not-recommended rate per category (TEST set) — is the model equally good everywhere?
tp = te.copy(); tp["actual"] = y_te; tp["pred"] = (p_te >= T).astype(int)
def per_cat(col):
    rows = []
    for k, g in tp.groupby(col):
        m = metrics(g.actual.to_numpy(), g.pred.to_numpy())
        rows.append({col: k, "test_reviews": len(g), "actual_rate": g.actual.mean(), "predicted_rate": g.pred.mean(),
                     "Recall": m["Recall"] if g.actual.sum() else np.nan, "F1": m["F1"] if g.actual.sum() else np.nan})
    return pd.DataFrame(rows).set_index(col).sort_values("actual_rate", ascending=False)
pc_dep, pc_cls = per_cat("Department Name"), per_cat("Class Name")
pc_dep.to_csv(TAB / "actual_vs_predicted_department_test.csv", float_format="%.4f")
pc_cls.to_csv(TAB / "actual_vs_predicted_class_test.csv", float_format="%.4f")
print(pc_dep.round(3).to_string()); print(pc_cls.round(3).to_string())

fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), gridspec_kw={"width_ratios": [1, 1.6]})
for ax, g in [(axes[0], pc_dep[pc_dep.test_reviews >= 10]), (axes[1], pc_cls[pc_cls.test_reviews >= 20])]:
    g = g.sort_values("actual_rate"); yy = np.arange(len(g))
    ax.hlines(yy, g.actual_rate, g.predicted_rate, color=GRAY, lw=2)
    ax.scatter(g.actual_rate, yy, color=BLUE, s=45, label="Actual", zorder=3, edgecolor="white", linewidth=1.5)
    ax.scatter(g.predicted_rate, yy, color=ORANGE, s=45, label="Predicted by model", zorder=3, edgecolor="white", linewidth=1.5)
    ax.set_yticks(yy, [f"{i} (n={n})" for i, n in zip(g.index, g.test_reviews)], fontsize=8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0)); ax.grid(axis="y", visible=False)
axes[0].set_title("Department", fontsize=10); axes[1].set_title("Class (≥ 20 test reviews)", fontsize=10)
axes[0].legend(frameon=False, loc="lower right")
fig.suptitle("Actual vs model-predicted not-recommended rate per category (test set)", color=INK, x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "6_actual_vs_predicted_by_category.png", bbox_inches="tight"); plt.close(fig)

# %% [markdown]
# ## 4. Business insights

# %%
# 4a. Words/phrases pushing the model toward "not recommended" (largest coefficients toward class 0)
vocab = model.named_steps["tfidf"].get_feature_names_out()
coef = model.named_steps["clf"].coef_[0]          # positive = towards class 1 (recommended)
toward_nr = -coef if model.classes_[1] == 1 else coef
co = pd.DataFrame({"term": vocab, "weight_not_recommended": toward_nr}).sort_values("weight_not_recommended", ascending=False)
co.head(40).to_csv(TAB / "lr_top_negative_terms.csv", index=False, float_format="%.3f")
co.tail(20).iloc[::-1].to_csv(TAB / "lr_top_positive_terms.csv", index=False, float_format="%.3f")
print(co.head(30).round(2).to_string(index=False)); print(co.tail(15).round(2).to_string(index=False))

top, bot = co.head(20).iloc[::-1], co.tail(15)
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
axes[0].barh(top.term, top.weight_not_recommended, color=ORANGE, height=0.7)
axes[0].set_title("→ NOT recommended (top 20)", fontsize=10)
axes[1].barh(bot.term, -bot.weight_not_recommended, color=BLUE, height=0.7)
axes[1].set_title("→ Recommended (top 15)", fontsize=10)
for ax in axes: ax.set_xlabel("|LR coefficient|"); ax.grid(axis="y", visible=False)
fig.suptitle("Words and phrases the Logistic Regression model relies on most", color=INK, x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "7_lr_top_terms.png", bbox_inches="tight"); plt.close(fig)

# %%
# 4b. Word frequency: share of reviews containing each word, not recommended vs recommended (all cleaned data)
STOP = set(ENGLISH_STOP_WORDS) | {"dress", "top", "shirt", "sweater", "wear", "just", "really", "like"}
def doc_words(s): return set(w for w in re.findall(r"[a-z']+", s.lower()) if len(w) > 2 and w not in STOP)
docs = text(allr).map(doc_words)
neg, pos = docs[allr.not_rec == 1], docs[allr.not_rec == 0]
cn, cp = Counter(w for d in neg for w in d), Counter(w for d in pos for w in d)
wf = pd.DataFrame({"word": list(cn)})
wf["share_not_rec"] = wf.word.map(cn) / len(neg); wf["share_rec"] = wf.word.map(lambda w: cp.get(w, 0)) / len(pos)
wf = wf[wf.word.map(cn) >= 50]
wf["ratio"] = (wf.share_not_rec + 1e-3) / (wf.share_rec + 1e-3)
wf["diff_pp"] = (wf.share_not_rec - wf.share_rec) * 100
freq_top = wf.sort_values("share_not_rec", ascending=False).head(25)
over = wf.sort_values("diff_pp", ascending=False).head(20)
freq_top.to_csv(TAB / "word_freq_most_common_in_negative.csv", index=False, float_format="%.4f")
over.to_csv(TAB / "word_freq_overrepresented_in_negative.csv", index=False, float_format="%.4f")
print(over.round(3).to_string(index=False))

g = over.iloc[::-1]; yy = np.arange(len(g))
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.barh(yy + 0.2, g.share_not_rec, 0.38, color=ORANGE, label="Not-recommended reviews")
ax.barh(yy - 0.2, g.share_rec, 0.38, color=BLUE, label="Recommended reviews")
ax.set_yticks(yy, g.word); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0)); ax.grid(axis="y", visible=False)
ax.set_xlabel("Share of reviews that contain the word")
ax.legend(frameon=False, loc="lower right")
ax.set_title("Words most over-represented in not-recommended reviews", loc="left")
fig.tight_layout(); fig.savefig(FIG / "8_word_frequency_comparison.png", bbox_inches="tight"); plt.close(fig)

# %%
# Complaint themes: share of NOT-recommended reviews mentioning each theme (simple keyword groups)
THEMES = {"Size / fit": r"\b(?:small|large|big|tight|loose|huge|tiny|size|sizing|fit|fits|boxy|baggy|short|long)\b",
          "Fabric / material": r"\b(?:fabric|material|thin|cheap|itchy|scratchy|polyester|see[- ]through|sheer|stiff|rough)\b",
          "Quality / construction": r"\b(?:quality|seam|seams|stitching|hole|holes|ripped|tear|pilling|pilled|unravel\w*|cheaply|poorly)\b",
          "Looks different from photo": r"\b(?:picture|photo|online|model|pictured|website)\b",
          "Color": r"\bcolou?rs?\b",
          "Unflattering shape": r"\b(?:unflattering|frumpy|maternity|shapeless|tent|sack|pregnant)\b",
          "Price / value": r"\b(?:price|expensive|overpriced|worth|money|pricey)\b",
          "Return intent": r"\b(?:return|returned|returning|send(?:ing)? (?:it )?back|sent (?:it )?back)\b"}
tx = text(allr).str.lower()
theme = pd.DataFrame({k: tx.str.contains(v, regex=True) for k, v in THEMES.items()})
th = pd.DataFrame({"not_recommended_share": theme[allr.not_rec == 1].mean(), "recommended_share": theme[allr.not_rec == 0].mean()})
th["lift"] = th.not_recommended_share / th.recommended_share
th = th.sort_values("not_recommended_share", ascending=False); th.to_csv(TAB / "complaint_themes.csv", float_format="%.4f")
print(th.round(3).to_string())

# %%
# 4c. High-feedback negative reviews (many other customers found them helpful)
negr = allr[allr.not_rec == 1].sort_values("Positive Feedback Count", ascending=False)
hf = negr.head(15)[["Clothing ID", "Department Name", "Class Name", "Rating", "Positive Feedback Count", "Title", "Review Text"]]
hf.to_csv(TAB / "high_feedback_negative_reviews.csv", index=False)
print(hf[["Clothing ID", "Class Name", "Rating", "Positive Feedback Count", "Title"]].to_string(index=False))
print("Median feedback count: not rec", negr["Positive Feedback Count"].median(),
      "| rec", allr[allr.not_rec == 0]["Positive Feedback Count"].median())

# %%
# 4d. Problem products: Clothing IDs with many not-recommended reviews (min 20 reviews)
pid = allr.groupby("Clothing ID").agg(department=("Department Name", "first"), cls=("Class Name", "first"),
                                     reviews=("not_rec", "size"), not_recommended=("not_rec", "sum"),
                                     not_rec_rate=("not_rec", "mean"), avg_rating=("Rating", "mean"),
                                     helpful_votes_on_negatives=("Positive Feedback Count", lambda s: s[allr.loc[s.index, "not_rec"] == 1].sum()))
by_count = pid.sort_values("not_recommended", ascending=False).head(15)
by_rate = pid[pid.reviews >= 30].sort_values("not_rec_rate", ascending=False).head(15)
by_count.to_csv(TAB / "problem_products_by_count.csv", float_format="%.3f")
by_rate.to_csv(TAB / "problem_products_by_rate_min30.csv", float_format="%.3f")
print(by_count.round(3).to_string()); print(by_rate.round(3).to_string())

g = by_count.iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.barh([f"ID {i} · {c}" for i, c in zip(g.index, g.cls)], g.not_recommended, color=ORANGE, height=0.7)
for yy, (n, r, t) in enumerate(zip(g.not_recommended, g.not_rec_rate, g.reviews)):
    ax.text(n + 1, yy, f"{n}  ({r:.0%} of {t} reviews)", va="center", fontsize=8, color=INK2)
ax.set_xlim(0, g.not_recommended.max() * 1.35); ax.grid(axis="y", visible=False)
ax.set_xlabel("Number of not-recommended reviews")
ax.set_title(f"Products with the most not-recommended reviews (overall rate {overall:.0%})", loc="left")
fig.tight_layout(); fig.savefig(FIG / "9_problem_products.png", bbox_inches="tight"); plt.close(fig)

g = by_rate.iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.barh([f"ID {i} · {c}" for i, c in zip(g.index, g.cls)], g.not_rec_rate, color=ORANGE, height=0.7)
ax.axvline(overall, color=INK2, lw=1.2, ls="--", zorder=1)
for yy, (n, r, t, a) in enumerate(zip(g.not_recommended, g.not_rec_rate, g.reviews, g.avg_rating)):
    ax.text(r + 0.004, yy, f"{r:.0%}  ({n} of {t}, avg {a:.1f}★)", va="center", fontsize=8, color=INK2)
ax.set_xlim(0, g.not_rec_rate.max() * 1.4); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, 0)); ax.set_xlabel("Not-recommended rate")
ax.set_title(f"Products with the highest not-recommended rate (≥ 30 reviews; dashed = overall {overall:.0%})", loc="left")
fig.tight_layout(); fig.savefig(FIG / "10_problem_products_by_rate.png", bbox_inches="tight"); plt.close(fig)

# %%
# 4e. Error analysis on the test set
err = tp.assign(p=p_te.round(3))
err["type"] = np.select([(err.actual == 1) & (err.pred == 0), (err.actual == 0) & (err.pred == 1)], ["FN (missed unhappy)", "FP (false alarm)"], "correct")
e = err[err.type != "correct"].copy()
POS_WORDS = r"\b(?:love|loved|beautiful|gorgeous|great|perfect|cute|pretty|soft|lovely|nice)\b"
NEG_WORDS = r"\b(?:but|however|unfortunately|disappoint\w*|return\w*|wanted to love|too|sadly)\b"
e["tag_rating_label_mismatch"] = ((e.actual == 1) & (e.Rating >= 4)) | ((e.actual == 0) & (e.Rating <= 2))
e["tag_mixed_opinion"] = e["Review Text"].str.lower().str.contains(POS_WORDS) & e["Review Text"].str.lower().str.contains(NEG_WORDS)
e["tag_wanted_to_love"] = e["Review Text"].str.lower().str.contains(r"wanted to love|really wanted|so wanted|had high hopes")
e["tag_short_review"] = e["Review Text"].str.split().str.len() < 25
summary = e.groupby("type")[[c for c in e if c.startswith("tag_")]].mean()
summary["count"] = e.groupby("type").size()
summary["avg_rating"] = e.groupby("type").Rating.mean()
summary.to_csv(TAB / "error_analysis_summary.csv", float_format="%.3f")
print(summary.round(3).to_string())
print(pd.crosstab(e.type, e.Rating))
e.sort_values("p").to_csv(TAB / "misclassified_reviews_test.csv", index=False,
                          columns=["type", "p", "Rating", "Recommended IND", "Class Name", "Title", "Review Text"] + [c for c in e if c.startswith("tag_")])

# %%
# Most confident mistakes — read these by hand
for t, asc in [("FN (missed unhappy)", True), ("FP (false alarm)", False)]:
    print(f"\n######## {t}")
    for _, r in e[e.type == t].sort_values("p", ascending=asc).head(8).iterrows():
        print(f"[P(not rec)={r.p:.2f} | rating {r.Rating}] {r.Title} :: {str(r['Review Text'])[:300]}\n")
