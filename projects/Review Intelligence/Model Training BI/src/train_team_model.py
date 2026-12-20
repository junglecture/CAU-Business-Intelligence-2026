"""
Khayala's part (Machine Learning Engineer): baseline + TF-IDF / Logistic Regression.

Project : Customer Review Sentiment Analysis for Business Decision Support (Team Review Intelligence)
Inputs  : data/train.csv, data/validation.csv, data/test.csv from the Data Engineer
          (Choi Matia's preprocess_data.py). They are READ ONLY here: no new split,
          no change to his cleaned rows.
Positive class = "not recommended" (Recommended IND = 0).

Khayala's own text preprocessing (model input only):
    text = Title + " " + Review Text   (a missing title/text counts as empty)

Workflow
  train.csv      : fit models
  validation.csv : choose settings and the decision threshold
  test.csv       : evaluated ONCE, after all choices are fixed

Run from anywhere (paths follow the same convention as the Data Engineer's scripts):
    python src/train_team_model.py
"""
import argparse
import itertools
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.pipeline import Pipeline

PROJECT_DIR = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--data-dir", default=str(PROJECT_DIR / "data"))
ap.add_argument("--out-dir", default=str(PROJECT_DIR))
a = ap.parse_args()
D, O = Path(a.data_dir), Path(a.out_dir)
(O / "models").mkdir(exist_ok=True)
(O / "results").mkdir(exist_ok=True)

# ---- 1. load the Data Engineer's files and verify them (read only) ---------
tr, va, te = (pd.read_csv(D / f) for f in ["train.csv", "validation.csv", "test.csv"])
parts = {"train": tr, "validation": va, "test": te}


def verify_inputs():
    lines, n = [], sum(len(x) for x in parts.values())
    for name, x in parts.items():
        assert {"Review Text", "Recommended IND"} <= set(x.columns), f"{name}: missing columns"
        assert x["Review Text"].notna().all(), f"{name}: missing review text"
        assert set(x["Recommended IND"].unique()) <= {0, 1}, f"{name}: label not 0/1"
    shares = {k: float((x["Recommended IND"] == 0).mean()) for k, x in parts.items()}
    assert max(shares.values()) - min(shares.values()) < 0.005, "split is not stratified"
    sizes = {k: len(x) / n for k, x in parts.items()}
    assert abs(sizes["train"] - 0.8) < 0.005 and abs(sizes["validation"] - 0.1) < 0.005, "not 80/10/10"
    texts = {k: set(x["Review Text"]) for k, x in parts.items()}
    for p, q in [("train", "validation"), ("train", "test"), ("validation", "test")]:
        assert not texts[p] & texts[q], f"review text shared between {p} and {q}"
    lines.append(f"total reviews: {n}")
    for k, x in parts.items():
        lines.append(f"{k}: {len(x)} reviews ({sizes[k]*100:.1f}%), not recommended {shares[k]*100:.2f}%, "
                     f"missing titles {int(x['Title'].isna().sum()) if 'Title' in x else 'n/a'}")
    lines.append("labels are 0/1 only; no missing review text; no review text shared between files")
    lines.append("checks passed: stratified 80/10/10 split, no leakage")
    (O / "results" / "data_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


verify_inputs()


def text(x):  # Khayala's text preprocessing: Title + Review Text
    title = x["Title"].fillna("") if "Title" in x else ""
    return (title + " " + x["Review Text"].fillna("")).str.strip()


Xtr, Xva, Xte = text(tr), text(va), text(te)
ytr, yva, yte = (x["Recommended IND"].to_numpy() for x in (tr, va, te))
nr = lambda y: (y == 0).astype(int)  # 1 = not recommended (positive class)


def metrics(y, p, t):
    yt, yp = nr(y), (p >= t).astype(int)
    return {"Accuracy": accuracy_score(yt, yp),
            "Precision": precision_score(yt, yp, zero_division=0),
            "Recall": recall_score(yt, yp, zero_division=0),
            "F1": f1_score(yt, yp, zero_division=0),
            "Macro-F1": f1_score(yt, yp, average="macro", zero_division=0)}


def p_nr(m, X):  # probability of class 0 = not recommended
    return m.predict_proba(X)[:, list(m.classes_).index(0)]


# ---- 2. majority-class baseline (fit on train) -----------------------------
majority = int(pd.Series(ytr).mode()[0])
def base_p(n):
    return np.full(n, 1.0 if majority == 0 else 0.0)


# ---- 3. TF-IDF + LR: choose settings and threshold on VALIDATION only ------
thresholds = np.round(np.arange(0.05, 0.951, 0.01), 2)
rows = []


def make_pipe(ngram, C, cw, sw):
    return Pipeline([("tfidf", TfidfVectorizer(ngram_range=ngram, min_df=3, max_df=0.95,
                                               sublinear_tf=True, stop_words=sw)),
                     ("clf", LogisticRegression(C=C, class_weight=cw, max_iter=2000))])


for ngram, C, cw, sw in itertools.product([(1, 1), (1, 2)], [0.3, 1, 3, 10],
                                          [None, "balanced"], [None, "english"]):
    m = make_pipe(ngram, C, cw, sw).fit(Xtr, ytr)
    p = p_nr(m, Xva)
    f1s = [metrics(yva, p, t)["F1"] for t in thresholds]
    i = int(np.argmax(f1s))
    m05, mb = metrics(yva, p, 0.5), metrics(yva, p, thresholds[i])
    rows.append({"ngram_range": str(ngram), "C": C, "class_weight": str(cw), "stop_words": str(sw),
                 "val_Precision@0.5": m05["Precision"], "val_Recall@0.5": m05["Recall"],
                 "val_F1@0.5": m05["F1"], "val_Macro-F1@0.5": m05["Macro-F1"],
                 "best_threshold": thresholds[i], "val_F1@best": mb["F1"],
                 "val_Macro-F1@best": mb["Macro-F1"]})
search = pd.DataFrame(rows).sort_values("val_F1@best", ascending=False).reset_index(drop=True)
search.round(4).to_csv(O / "results" / "validation_search.csv", index=False)
best = search.iloc[0]
ngram = eval(best["ngram_range"]); C = float(best["C"])
cw = None if best["class_weight"] == "None" else best["class_weight"]
sw = None if best["stop_words"] == "None" else best["stop_words"]
T = float(best["best_threshold"])

# final model: fitted on train only (validation stays untouched for the choices above)
model = make_pipe(ngram, C, cw, sw).fit(Xtr, ytr)
assert list(model.named_steps) == ["tfidf", "clf"] and hasattr(model, "predict_proba")
joblib.dump(model, O / "models" / "team_model.joblib")

# ---- 4. evaluate ONCE on test ---------------------------------------------
p_te = p_nr(model, Xte)
pb_te = base_p(len(yte))
res = pd.DataFrame({"Majority-class baseline": metrics(yte, pb_te, T),
                    "TF-IDF + Logistic Regression": metrics(yte, p_te, T)}).T
res.round(4).to_csv(O / "results" / "model_comparison.csv")
cms = {}
for name, p in [("Majority-class baseline", pb_te), ("TF-IDF + Logistic Regression", p_te)]:
    tn, fp, fn, tp = confusion_matrix(nr(yte), (p >= T).astype(int), labels=[0, 1]).ravel()
    cms[name] = dict(TP=int(tp), FP=int(fp), FN=int(fn), TN=int(tn))
pd.DataFrame(cms).T.to_csv(O / "results" / "confusion_matrices.csv")

# ---- 5. hand-off files ------------------------------------------------------
out = te[["Clothing ID", "Division Name", "Department Name", "Class Name", "Rating",
          "Positive Feedback Count", "Title", "Review Text", "Recommended IND"]].copy()
out.insert(0, "row_in_test_csv", np.arange(len(te)))
out["not_recommended_actual"] = nr(yte)
out["p_not_recommended_lr"] = p_te.round(6)
out["pred_not_recommended_lr"] = (p_te >= T).astype(int)
out["pred_not_recommended_baseline"] = (pb_te >= T).astype(int)
out["threshold_used"] = T
out.to_csv(O / "results" / "test_predictions.csv", index=False)

settings = {"positive_class": "not recommended (Recommended IND = 0)",
            "input_files": "data/train.csv, data/validation.csv, data/test.csv (Data Engineer's split, unchanged)",
            "text_preprocessing": "Title + ' ' + Review Text; missing parts treated as empty (Khayala's model-input step)",
            "tfidf": {"ngram_range": list(ngram), "min_df": 3, "max_df": 0.95, "sublinear_tf": True,
                      "stop_words": sw},
            "logistic_regression": {"C": C, "class_weight": cw, "max_iter": 2000},
            "decision_threshold": T, "threshold_rule": "maximizes F1 (not recommended) on validation",
            "rows": {"train": len(tr), "validation": len(va), "test": len(te)},
            "majority_class": majority,
            "environment": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                            "scipy": scipy.__version__, "pandas": pd.__version__,
                            "numpy": np.__version__, "joblib": joblib.__version__}}
(O / "models" / "model_settings.json").write_text(json.dumps(settings, indent=2))

print(search.head(6).round(3).to_string())
print("\nSelected:", settings["tfidf"], settings["logistic_regression"], "threshold", T)
print("\nTEST (threshold %.2f)\n" % T, res.round(3).to_string())
print(json.dumps(cms, indent=1))
