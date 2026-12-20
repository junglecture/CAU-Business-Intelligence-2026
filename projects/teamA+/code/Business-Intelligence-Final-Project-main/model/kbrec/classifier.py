"""Comment classifier: which of the 6 service menus is a YouTube comment about?

Multi-label (a comment can be about hair and makeup; none of the six = "none").
Gold labels: the 600 comments in data/KBeauty_labeling_final/3_labeling
(`최종_라벨`; `medical` and `none` count as no menu).

Compared labellers
- Keyword rules: the draft labels (`초안_라벨`), no training. The existing approach.
- TF-IDF + logistic regression: character 1-3-grams, so Japanese, Chinese and Thai
  need no tokenizer.
- Embedding + logistic regression: a pretrained multilingual sentence encoder
  (optional, needs `sentence-transformers`).
Each learned model is run on the comment alone and on comment + video title:
the gold labels were made with the video in view ("how much is it?" is about
whatever the video shows).

Evaluation: 5-fold cross-validation grouped by video, so a test comment's video
(and its title) never appears in training. The regularisation strength C is chosen
inside each training fold, again grouped by video.
"""
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_recall_fscore_support
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedGroupKFold

from .data import AI_DIR, MENUS

LABEL_DIR = AI_DIR / "data" / "KBeauty_labeling_final"
GOLD_CSV = LABEL_DIR / "3_labeling" / "labeling_sample_600_labeled.csv"
COMMENTS_CSV = LABEL_DIR / "4_youtube_labeled" / "youtube_comments_labeled_v2_2.csv"
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
C_GRID = [0.3, 1.0, 3.0, 10.0, 30.0]
SEED = 0


def labels_to_matrix(col):
    """'hair|makeup' -> one 0/1 column per service menu (medical, none -> all 0)."""
    parts = col.fillna("none").astype(str).str.split("|")
    return np.array([[int(m in [x.strip() for x in p]) for m in MENUS] for p in parts])


def matrix_to_labels(Y):
    return ["|".join(m for m, v in zip(MENUS, row) if v) or "none" for row in Y]


def load_gold(gold_csv=GOLD_CSV, comments_csv=COMMENTS_CSV):
    g = pd.read_csv(gold_csv, encoding="utf-8-sig")
    vid = pd.read_csv(comments_csv, encoding="utf-8-sig", usecols=["comment_id", "video_id"],
                      low_memory=False)
    g = g.merge(vid, on="comment_id", how="left")
    if g["video_id"].isna().any():
        raise ValueError("gold comments missing from the comment file")
    return pd.DataFrame({
        "comment_id": g["comment_id"], "video_id": g["video_id"],
        "language_group": g["언어묶음"],
        "comment": g["댓글"].fillna("").astype(str), "title": g["영상_제목"].fillna("").astype(str),
        "gold": g["최종_라벨"], "draft": g["초안_라벨"],
    })


# ---- features -------------------------------------------------------------

class TfidfFeatures:
    def __init__(self, use_title):
        self.use_title = use_title
        kw = dict(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True, lowercase=True)
        self.vc, self.vt = TfidfVectorizer(**kw), TfidfVectorizer(**kw)

    def fit_transform(self, d):
        x = self.vc.fit_transform(d["comment"])
        return sparse.hstack([x, self.vt.fit_transform(d["title"])]).tocsr() if self.use_title else x

    def transform(self, d):
        x = self.vc.transform(d["comment"])
        return sparse.hstack([x, self.vt.transform(d["title"])]).tocsr() if self.use_title else x


class EmbeddingFeatures:
    """Precomputed sentence embeddings, looked up by text (nothing is fitted)."""

    def __init__(self, use_title, lookup):
        self.use_title, self.lookup = use_title, lookup

    def transform(self, d):
        x = np.vstack([self.lookup[t] for t in d["comment"]])
        if self.use_title:
            x = np.hstack([x, np.vstack([self.lookup[t] for t in d["title"]])])
        return x

    fit_transform = transform


def embed_texts(texts, model_name=EMBED_MODEL, batch_size=64):
    """{text: unit-length embedding} for the unique texts. Imports lazily."""
    from sentence_transformers import SentenceTransformer
    uniq = sorted(set(texts))
    model = SentenceTransformer(model_name, device="cpu")
    emb = model.encode(uniq, batch_size=batch_size, normalize_embeddings=True,
                       show_progress_bar=False)
    return dict(zip(uniq, np.asarray(emb, dtype=np.float32)))


# ---- model ----------------------------------------------------------------

class MenuClassifier:
    """One logistic regression per menu on shared features."""

    def __init__(self, features):
        self.features = features
        self.models, self.best_c = {}, {}

    def fit(self, d, Y, groups):
        X = self.features.fit_transform(d)
        for j, menu in enumerate(MENUS):
            y = Y[:, j]
            if y.min() == y.max():          # a menu with no positive in this fold
                self.models[menu] = None
                continue
            lr = LogisticRegression(class_weight="balanced", solver="liblinear", max_iter=3000)
            n_splits = min(3, len(set(groups)))
            gs = GridSearchCV(lr, {"C": C_GRID}, scoring="f1", cv=GroupKFold(n_splits),
                              error_score=0.0)
            gs.fit(X, y, groups=groups)
            self.models[menu], self.best_c[menu] = gs.best_estimator_, gs.best_params_["C"]
        return self

    def predict(self, d):
        X = self.features.transform(d)
        cols = [np.zeros(X.shape[0], dtype=int) if self.models[m] is None
                else self.models[m].predict(X) for m in MENUS]
        return np.column_stack(cols)


# ---- evaluation -----------------------------------------------------------

def cv_splits(gold, n_splits=5, seed=SEED):
    """Folds grouped by video and roughly balanced on each comment's first label."""
    first = gold["gold"].fillna("none").str.split("|").str[0]
    first = first.where(first.isin(MENUS), "none")
    cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    return list(cv.split(gold, first, groups=gold["video_id"]))


def cross_val_predict(make_features, gold, splits):
    Y = labels_to_matrix(gold["gold"])
    pred = np.zeros_like(Y)
    for train, test in splits:
        clf = MenuClassifier(make_features())
        clf.fit(gold.iloc[train], Y[train], gold["video_id"].values[train])
        pred[test] = clf.predict(gold.iloc[test])
    return pred


def score(Y, pred, name):
    p, r, f, n = precision_recall_fscore_support(Y, pred, average=None, zero_division=0)
    row = {"model": name,
           "macro_f1": f.mean(), "micro_f1": f1_score(Y, pred, average="micro", zero_division=0),
           "macro_precision": p.mean(), "macro_recall": r.mean(),
           "exact_match": float((Y == pred).all(axis=1).mean())}
    row.update({f"f1_{m}": v for m, v in zip(MENUS, f)})
    return row
