import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kbrec.classifier import (MenuClassifier, TfidfFeatures, cv_splits, labels_to_matrix,  # noqa: E402
                              load_gold, matrix_to_labels, score)
from kbrec.data import MENUS  # noqa: E402


def test_label_matrix_round_trip():
    import pandas as pd
    col = pd.Series(["hair|makeup", "none", "medical", None, "pc", "esth|spa"])
    Y = labels_to_matrix(col)
    assert Y.shape == (6, len(MENUS)) and Y.sum() == 5
    assert matrix_to_labels(Y) == ["hair|makeup", "none", "none", "none", "pc", "esth|spa"]


def test_gold_has_a_video_for_every_comment():
    gold = load_gold()
    assert len(gold) == 600 and gold["video_id"].notna().all()
    assert labels_to_matrix(gold["gold"]).sum(axis=0).min() >= 20


def test_folds_never_split_a_video():
    gold = load_gold()
    splits = cv_splits(gold)
    assert sorted(np.concatenate([te for _, te in splits])) == list(range(len(gold)))
    for train, test in splits:
        assert not set(gold["video_id"].iloc[train]) & set(gold["video_id"].iloc[test])


def test_classifier_learns_an_obvious_rule():
    import pandas as pd
    d = pd.DataFrame({"comment": ["love this nail art", "gel nail so cute", "nice haircut", "the perm looks good",
                                  "nail colour?", "where is this hair salon"] * 6,
                      "title": [""] * 36, "video_id": [f"v{i % 12}" for i in range(36)]})
    Y = labels_to_matrix(pd.Series(["nail", "nail", "hair", "hair", "nail", "hair"] * 6))
    clf = MenuClassifier(TfidfFeatures(use_title=False)).fit(d, Y, d["video_id"].values)
    pred = clf.predict(pd.DataFrame({"comment": ["cute nail", "great hair"], "title": ["", ""]}))
    assert matrix_to_labels(pred) == ["nail", "hair"]
    assert score(Y, clf.predict(d), "x")["macro_f1"] > 0  # menus with no positives score 0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
