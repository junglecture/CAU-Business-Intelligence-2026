"""Compare comment labellers on the 600 gold comments, then label every comment
with the best one.

    python scripts/train_classifier.py              # all models (embedding ones if installed)
    python scripts/train_classifier.py --no-embedding

Writes to outputs/:
- classifier_cv.csv           cross-validated scores per labeller
- classifier_cv_predictions.csv   gold vs out-of-fold predictions for the 600 comments
- youtube_labels_pred.csv     comment_id, label_pred for all comments (best learned model)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

from kbrec.classifier import (COMMENTS_CSV, EmbeddingFeatures, MenuClassifier,  # noqa: E402
                              TfidfFeatures, cross_val_predict, cv_splits, embed_texts,
                              labels_to_matrix, load_gold, matrix_to_labels, score)
from kbrec.data import MENUS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-embedding", action="store_true")
    ap.add_argument("--out", default=AI_DIR / "outputs")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    gold = load_gold()
    Y = labels_to_matrix(gold["gold"])
    splits = cv_splits(gold)
    print(f"gold comments: {len(gold)} from {gold['video_id'].nunique()} videos; "
          f"positives per menu: {dict(zip(MENUS, Y.sum(axis=0)))}")

    makers = {
        "TF-IDF + LR (comment)": lambda: TfidfFeatures(use_title=False),
        "TF-IDF + LR (comment + title)": lambda: TfidfFeatures(use_title=True),
    }
    lookup = None
    if not args.no_embedding:
        try:
            lookup = embed_texts(list(gold["comment"]) + list(gold["title"]))
            makers["Embedding + LR (comment)"] = lambda: EmbeddingFeatures(False, lookup)
            makers["Embedding + LR (comment + title)"] = lambda: EmbeddingFeatures(True, lookup)
        except ImportError:
            print("[skip] sentence-transformers is not installed: embedding models not run")

    preds = {"Keyword rules (no training)": labels_to_matrix(gold["draft"])}
    for name, make in makers.items():
        preds[name] = cross_val_predict(make, gold, splits)
    table = pd.DataFrame([score(Y, p, n) for n, p in preds.items()]).set_index("model")
    table.to_csv(out / "classifier_cv.csv", encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    print("\n5-fold CV grouped by video (keyword rules need no training; same 600 comments):")
    print(table.round(3).to_string())

    cvp = gold[["comment_id", "language_group", "gold", "draft"]].copy()
    for name, p in preds.items():
        cvp[name] = matrix_to_labels(p)
    cvp.to_csv(out / "classifier_cv_predictions.csv", index=False, encoding="utf-8-sig")

    # Label every comment with the best learned model (chosen on macro-F1 only).
    learned = table.drop(index="Keyword rules (no training)")
    best = learned["macro_f1"].idxmax()
    print(f"\nbest learned model: {best} (macro-F1 {learned.loc[best, 'macro_f1']:.3f}; "
          f"keyword rules {table.loc['Keyword rules (no training)', 'macro_f1']:.3f})")
    allc = pd.read_csv(COMMENTS_CSV, encoding="utf-8-sig", low_memory=False,
                       usecols=["comment_id", "video_id", "댓글", "영상_제목"])
    allc = allc.rename(columns={"댓글": "comment", "영상_제목": "title"}).fillna({"comment": "", "title": ""})
    if best.startswith("Embedding"):
        lookup.update(embed_texts([t for t in list(allc["comment"]) + list(allc["title"])
                                   if t not in lookup]))
    clf = MenuClassifier(makers[best]()).fit(gold, Y, gold["video_id"].values)
    pred = clf.predict(allc)
    res = pd.DataFrame({"comment_id": allc["comment_id"], "label_pred": matrix_to_labels(pred)})
    res.to_csv(out / "youtube_labels_pred.csv", index=False, encoding="utf-8-sig")
    print(f"labelled {len(res)} comments -> {out / 'youtube_labels_pred.csv'}")
    print("C chosen per menu:", clf.best_c)
    print("menu comments:", dict(zip(MENUS, pred.sum(axis=0))),
          "| none:", int((pred.sum(axis=1) == 0).sum()))


if __name__ == "__main__":
    main()
