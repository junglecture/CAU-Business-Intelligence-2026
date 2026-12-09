import hashlib
import json
import math
import os
import re
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import spearmanr

LABELS = ["hype", "intent", "friction", "post_visit"]
MIN_COMMENTS = 20

SYSTEM = (
    "Label each YouTube comment on a Seoul travel video. Return only a JSON list with one object per "
    "comment, in order, with boolean keys hype, intent, friction, post_visit. "
    "hype: aesthetic praise only. intent: plans or asks about a future visit. "
    "friction: practical obstacle such as cash only, queues, directions, language. "
    "post_visit: says the author already visited. Labels may overlap."
)

SHOTS = """Examples.
Input: ["so pretty!!", "going next month, is it open on Mondays?", "going next month, is it cash only?", "Mình sẽ đi vào tháng sau, có phải trả tiền mặt không?", "先週行ってきました、とても混んでいた", "我下个月去，需要提前预约吗？", "어제 다녀왔는데 줄이 너무 길었어요", "beautiful view 😍", "cash only and no English menu"]
Output: [{"hype":true,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":true,"friction":false,"post_visit":false},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":true},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":true},{"hype":true,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":false}]
Now label this input. Return only the JSON list."""


def load_comments(path, langs=None):
    df = pd.read_csv(path)
    missing = {"place", "lang", "published_at", "text"} - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if "comment_id" not in df.columns:
        df["comment_id"] = df.index
    df = df.dropna(subset=["text", "lang", "place", "comment_id"]).drop_duplicates("comment_id")
    df = df[~df["lang"].astype(str).str.lower().isin(["und", "undetermined", "unknown"])]
    if langs is not None:
        df = df[df["lang"].isin(langs)]
    return df.reset_index(drop=True)


def label_batch(chunk, client, model, shots, retries):
    prompt = shots + "\n" + json.dumps(chunk, ensure_ascii=False)
    extra = {"thinking": {"type": "disabled"}} if "haiku" in model else {}
    last = "no reply"
    for _ in range(retries):
        reply = client.messages.create(
            model=model,
            max_tokens=2000,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            **extra,
        )
        raw = "".join(b.text for b in reply.content if getattr(b, "type", "text") == "text")
        last = f"stop_reason={getattr(reply, 'stop_reason', None)} reply={raw[:300]!r}"
        try:
            parsed = json.loads(raw[raw.index("[") : raw.rindex("]") + 1])
        except ValueError:
            continue
        if len(parsed) == len(chunk) and all(set(LABELS) <= set(item) for item in parsed):
            return [{k: int(bool(item[k])) for k in LABELS} for item in parsed]
        last = f"expected {len(chunk)} items, got {len(parsed)}; {last}"
    if len(chunk) > 1:
        mid = len(chunk) // 2
        return label_batch(chunk[:mid], client, model, shots, retries) + label_batch(
            chunk[mid:], client, model, shots, retries
        )
    raise RuntimeError(f"labelling failed for comment {chunk[0][:200]!r}; {last}")


def label_comments(df, client, model, batch=20, shots=None, retries=3, checkpoint=None):
    shots = SHOTS if shots is None else shots
    df = df.reset_index(drop=True)
    parts = []
    done = 0
    if checkpoint and os.path.exists(checkpoint):
        saved = pd.read_csv(checkpoint)[LABELS]
        parts.append(saved)
        done = len(saved)
    for i in range(done, len(df), batch):
        chunk = df["text"].iloc[i : i + batch].astype(str).tolist()
        labels = pd.DataFrame(label_batch(chunk, client, model, shots, retries), columns=LABELS)
        if checkpoint:
            labels.to_csv(checkpoint, mode="a", header=not os.path.exists(checkpoint), index=False)
        parts.append(labels)
    return pd.concat([df, pd.concat(parts, ignore_index=True)], axis=1)


def f1_score(pred, gold):
    tp = int(((pred == 1) & (gold == 1)).sum())
    fp = int(((pred == 1) & (gold == 0)).sum())
    fn = int(((pred == 0) & (gold == 1)).sum())
    if tp == 0:
        return 0.0
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    return 2 * precision * recall / (precision + recall)


def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return np.nan if pe == 1 else (po - pe) / (1 - pe)


def classifier_report(pred, gold):
    report = {
        label: {"f1": f1_score(pred[label], gold[label]), "kappa": cohen_kappa(pred[label], gold[label])}
        for label in LABELS
    }
    report["macro_f1"] = float(np.mean([report[label]["f1"] for label in LABELS]))
    return report


def build_panel(df, split_date, min_comments=MIN_COMMENTS):
    df = df.assign(period=np.where(pd.to_datetime(df["published_at"]) < pd.Timestamp(split_date), 1, 2))
    p1 = (
        df[df["period"] == 1]
        .groupby(["place", "lang"])
        .agg(n1=("intent", "size"), intent1=("intent", "sum"), friction1=("friction", "sum"))
        .reset_index()
    )
    p2 = df[df["period"] == 2].groupby(["place", "lang"]).agg(post2=("post_visit", "sum")).reset_index()
    panel = p1.merge(p2, on=["place", "lang"], how="left").fillna({"post2": 0})
    panel = panel[panel["n1"] >= min_comments].copy()
    if panel.empty:
        raise ValueError(f"no place and language cell has {min_comments} comments in period 1")
    panel["intent_share"] = panel["intent1"] / panel["n1"]
    panel["friction_share"] = panel["friction1"] / panel["n1"]
    panel["log_volume"] = np.log1p(panel["n1"])
    return panel


def rankings(panel, k=10):
    pooled = panel.groupby("place").agg(n1=("n1", "sum"), intent1=("intent1", "sum")).reset_index()
    pooled["intent_share"] = pooled["intent1"] / pooled["n1"]
    out = {"pooled": pooled.nlargest(k, "intent_share")}
    for lang, g in panel.groupby("lang"):
        out[lang] = g.nlargest(k, "intent_share")[["place", "n1", "intent_share", "friction_share"]]
    return out


def friction_map(panel):
    return panel.pivot(index="place", columns="lang", values="friction_share")


def spearman_ci(x, y, n_boot=2000, seed=0):
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x), np.asarray(y)
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan, np.nan, np.nan
    rho = spearmanr(x, y).statistic
    draws = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(x), len(x))
        if np.ptp(x[idx]) == 0 or np.ptp(y[idx]) == 0:
            continue
        draws.append(spearmanr(x[idx], y[idx]).statistic)
    if not draws:
        return rho, np.nan, np.nan
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return rho, lo, hi


def volume_controlled_regression(panel):
    return smf.glm(
        "post2 ~ intent_share + log_volume + C(lang)",
        data=panel,
        family=sm.families.Poisson(),
    ).fit(cov_type="HC1")


def precision_at_k(rank_scores, truth, k=10):
    top = set(rank_scores.nlargest(k).index)
    real = set(truth.nlargest(k).index)
    return len(top & real) / k


def evaluate(panel):
    pooled = panel.groupby("place").agg(
        n1=("n1", "sum"), intent1=("intent1", "sum"), post2=("post2", "sum")
    )
    pooled["intent_share"] = pooled["intent1"] / pooled["n1"]
    rho_i, lo_i, hi_i = spearman_ci(pooled["intent_share"], pooled["post2"])
    rho_b, lo_b, hi_b = spearman_ci(pooled["n1"], pooled["post2"])
    reg = volume_controlled_regression(panel)
    tops = {
        lang: set(g.nlargest(10, "intent_share")["place"])
        for lang, g in panel.groupby("lang")
        if len(g) >= 10
    }
    pooled_top = set(pooled["intent_share"].nlargest(10).index)
    langs = sorted(tops)
    overlap = {
        f"{a}-{b}": len(tops[a] & tops[b]) / len(tops[a] | tops[b])
        for i, a in enumerate(langs)
        for b in langs[i + 1 :]
    }
    overlap_pooled = {lang: len(tops[lang] & pooled_top) / len(tops[lang] | pooled_top) for lang in langs}
    return {
        "places": len(pooled),
        "language_cells": len(panel),
        "places_per_language": panel.groupby("lang")["place"].nunique().to_dict(),
        "spearman_intent": (rho_i, lo_i, hi_i),
        "spearman_baseline_mentions": (rho_b, lo_b, hi_b),
        "precision10_intent": precision_at_k(pooled["intent_share"], pooled["post2"]),
        "precision10_baseline": precision_at_k(pooled["n1"], pooled["post2"]),
        "intent_coef": reg.params["intent_share"],
        "intent_p": reg.pvalues["intent_share"],
        "volume_coef": reg.params["log_volume"],
        "volume_p": reg.pvalues["log_volume"],
        "jaccard_between_languages": overlap,
        "jaccard_vs_pooled": overlap_pooled,
    }


def analyse(df, split_date, out_dir="out", min_comments=MIN_COMMENTS):
    os.makedirs(out_dir, exist_ok=True)
    panel = build_panel(df, split_date, min_comments)
    panel.to_csv(os.path.join(out_dir, "panel.csv"), index=False)
    friction_map(panel).to_csv(os.path.join(out_dir, "friction_map.csv"))
    for name, table in rankings(panel).items():
        table.to_csv(os.path.join(out_dir, f"top10_{name}.csv"), index=False)
    return evaluate(panel)


def run(csv_path, client, model, split_date, out_dir="out", min_comments=MIN_COMMENTS):
    os.makedirs(out_dir, exist_ok=True)
    labelled_path = os.path.join(out_dir, "labelled.csv")
    if os.path.exists(labelled_path):
        df = pd.read_csv(labelled_path)
    else:
        checkpoint = os.path.join(out_dir, "labels_checkpoint.csv")
        df = label_comments(load_comments(csv_path), client, model, checkpoint=checkpoint)
        df.to_csv(labelled_path, index=False)
    return analyse(df, split_date, out_dir, min_comments)


HINT_TERMS = [
    "going to", "gonna", "will visit", "plan to", "planning", "next week", "next month", "next year",
    "can't wait", "cant wait", "is it open", "how to get", "how much", "reservation", "booking",
    "sẽ đi", "định đi", "muốn đi", "tháng sau", "tuần sau", "đặt vé",
    "다음", "갈 거", "갈게", "가고 싶", "가볼", "예약", "가려고",
    "打算", "计划", "想去", "下次", "下个月", "下周", "预约", "怎么去",
    "行きたい", "行く予定", "来月", "来週", "予約", "行ってみたい",
    "went", "visited", "was there", "been there", "last week", "last month", "yesterday", "came back",
    "다녀", "갔다", "갔었", "방문했", "어제", "지난",
    "去过", "去了", "昨天", "上周", "上个月", "刚回来",
    "行ってきた", "行った", "訪れた", "昨日", "先週",
    "đã đi", "vừa đi", "hôm qua", "tuần trước",
    "cash", "queue", "crowded", "closed", "ticket", "no english",
    "현금", "줄이", "혼잡", "휴관", "闭馆", "排队", "现金", "门票", "混雑", "閉館",
    "tiền mặt", "xếp hàng", "đóng cửa",
]
HINTS = re.compile("|".join(re.escape(t) for t in HINT_TERMS), re.IGNORECASE)


def make_gold_sample(df, per_lang=60, seed=0):
    parts = [g.sample(min(len(g), per_lang), random_state=seed) for _, g in df.groupby("lang")]
    return pd.concat(parts)


def pick_seed(df, exclude_ids, skip_langs, per_lang, seed=0):
    pool = df[~df["comment_id"].isin(exclude_ids) & ~df["lang"].isin(skip_langs)]
    parts = []
    for _, g in pool.groupby("lang"):
        hits = g[g["text"].astype(str).str.contains(HINTS)]
        rest = g.drop(hits.index)
        n_hit = min(len(hits), per_lang // 2)
        parts.append(hits.sample(n_hit, random_state=seed))
        parts.append(rest.sample(min(len(rest), per_lang - n_hit), random_state=seed))
    return pd.concat(parts)


def ids_digest(ids):
    return hashlib.md5("|".join(map(str, ids)).encode()).hexdigest()[:10]


def embed_texts(texts, name="paraphrase-multilingual-MiniLM-L12-v2", batch_size=128):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(name)
    return model.encode(list(texts), batch_size=batch_size, show_progress_bar=True, normalize_embeddings=True)


def load_embeddings(texts, path, embedder):
    if os.path.exists(path):
        cached = np.load(path)
        if len(cached) == len(texts):
            return cached
    X = np.asarray(embedder(texts))
    np.save(path, X)
    return X


def fit_predict(X_train, Y_train, X_all):
    from sklearn.linear_model import LogisticRegression

    probs = np.zeros((X_all.shape[0], len(LABELS)))
    for j, label in enumerate(LABELS):
        y = Y_train[label].to_numpy()
        if y.min() == y.max():
            probs[:, j] = float(y[0])
            continue
        model = LogisticRegression(max_iter=1000, class_weight="balanced").fit(X_train, y)
        probs[:, j] = model.predict_proba(X_all)[:, 1]
    return probs


def holdout_report(X, Y, seed=0):
    from sklearn.model_selection import train_test_split

    train_idx, test_idx = train_test_split(np.arange(len(X)), test_size=0.2, random_state=seed)
    probs = fit_predict(X[train_idx], Y.iloc[train_idx], X[test_idx])
    pred = (probs >= 0.5).astype(int)
    truth = Y.iloc[test_idx].reset_index(drop=True)
    return {
        label: {"f1": f1_score(pd.Series(pred[:, j]), truth[label]), "positives": int(truth[label].sum())}
        for j, label in enumerate(LABELS)
    }


def gold_report(labelled, gold):
    gold = gold[gold["comment_id"].isin(labelled["comment_id"])].reset_index(drop=True)
    pred = labelled.set_index("comment_id").loc[gold["comment_id"], LABELS].reset_index(drop=True)
    report = classifier_report(pred, gold[LABELS].reset_index(drop=True))
    report["n"] = len(gold)
    return report


def run_hybrid(
    csv_path,
    client,
    model,
    split_date,
    out_dir="out",
    langs=None,
    llm_langs=("vi",),
    seed_per_lang=750,
    review_size=1500,
    gold_per_lang=60,
    min_comments=MIN_COMMENTS,
    embedder=embed_texts,
    gold_path=None,
):
    os.makedirs(out_dir, exist_ok=True)
    df = load_comments(csv_path, langs)
    pos = pd.Series(np.arange(len(df)), index=df["comment_id"])

    gold_ids_path = os.path.join(out_dir, "gold_ids.csv")
    if gold_path is not None:
        gold_ids = set(pd.read_csv(gold_path)["comment_id"])
        pd.DataFrame({"comment_id": sorted(gold_ids)}).to_csv(gold_ids_path, index=False)
    elif os.path.exists(gold_ids_path):
        gold_ids = set(pd.read_csv(gold_ids_path)["comment_id"])
    else:
        gold = make_gold_sample(df, gold_per_lang)
        gold[["comment_id"]].to_csv(gold_ids_path, index=False)
        gold[["comment_id", "lang", "text"]].to_csv(os.path.join(out_dir, "to_label.csv"), index=False)
        gold_ids = set(gold["comment_id"])

    seed = pick_seed(df, gold_ids, llm_langs, seed_per_lang)
    llm_df = pd.concat([seed, df[df["lang"].isin(llm_langs)]]).drop_duplicates("comment_id")
    llm_labelled = label_comments(
        llm_df,
        client,
        model,
        checkpoint=os.path.join(out_dir, f"stage1_{ids_digest(llm_df['comment_id'])}.csv"),
    )

    embeddings_path = os.path.join(out_dir, f"embeddings_{ids_digest(df['comment_id'])}.npy")
    X = load_embeddings(df["text"].astype(str).tolist(), embeddings_path, embedder)
    train = llm_labelled[~llm_labelled["comment_id"].isin(gold_ids)]
    X_train = X[pos[train["comment_id"]].to_numpy()]
    holdout = holdout_report(X_train, train[LABELS].reset_index(drop=True))
    probs = fit_predict(X_train, train[LABELS].reset_index(drop=True), X)

    margin = np.abs(probs - 0.5).min(axis=1)
    candidates = np.flatnonzero(~df["comment_id"].isin(llm_df["comment_id"]).to_numpy())
    chosen = candidates[np.argsort(margin[candidates])[:review_size]]
    review_df = df.iloc[chosen]
    review_labelled = label_comments(
        review_df,
        client,
        model,
        checkpoint=os.path.join(out_dir, f"stage3_{ids_digest(review_df['comment_id'])}.csv"),
    )

    out = df.copy()
    out[LABELS] = (probs >= 0.5).astype(int)
    out["source"] = "clf"
    label_cols = out.columns.get_indexer(LABELS)
    source_col = out.columns.get_loc("source")
    for part in (llm_labelled, review_labelled):
        rows = pos[part["comment_id"]].to_numpy()
        out.iloc[rows, label_cols] = part[LABELS].to_numpy()
        out.iloc[rows, source_col] = "llm"
    out.to_csv(os.path.join(out_dir, "labelled.csv"), index=False)

    llm_rows = len(llm_labelled) + len(review_labelled)
    info = {
        "rows": len(df),
        "llm_rows": llm_rows,
        "llm_calls": math.ceil(len(llm_labelled) / 20) + math.ceil(len(review_labelled) / 20),
        "train_rows": len(train),
        "gold_ids": len(gold_ids),
        "gold_ids_in_data": len(gold_ids & set(df["comment_id"])),
        "holdout_vs_llm": holdout,
        "source_counts": out["source"].value_counts().to_dict(),
    }
    return info, analyse(out, split_date, out_dir, min_comments)