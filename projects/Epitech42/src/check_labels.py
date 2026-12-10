import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "label_check.csv"
PER_GAME = 10


def make_sample():
    """Picks 10 random announcements per game and writes them to data/label_check.csv
    with an empty hand_label. Stops if the file already exists.
    """
    if SAMPLE.exists():
        sys.exit(f"{SAMPLE.relative_to(ROOT)} already exists. Delete it first if you really want a new sample.")
    news = pd.read_csv(ROOT / "data" / "processed" / "announcements.csv")
    sample = pd.concat(d.sample(min(PER_GAME, len(d)), random_state=42) for _, d in news.groupby("game"))
    sample = sample[["game", "date", "title", "label"]].rename(columns={"label": "rule_label"})
    sample["hand_label"] = ""
    sample.sort_values(["game", "date"]).to_csv(SAMPLE, index=False)
    print(f"{len(sample)} announcements written to {SAMPLE.relative_to(ROOT)}. Fill hand_label with major, patch or other.")


def score():
    """Compares the labels given by hand in data/label_check.csv with the labels from the rules.
    Prints the error rate and the wrong labels.
    """
    s = pd.read_csv(SAMPLE).dropna(subset=["hand_label"])
    if s.empty:
        sys.exit("No hand labels yet.")
    wrong = s[s["rule_label"] != s["hand_label"]]
    print(f"{len(wrong)} wrong out of {len(s)}: error rate {len(wrong) / len(s):.0%}\n")
    print(pd.crosstab(s["hand_label"], s["rule_label"], rownames=["by hand"], colnames=["by the rules"]), "\n")
    for _, r in wrong.iterrows():
        print(f"{r['game']}: \"{r['title']}\" rules said {r['rule_label']}, by hand {r['hand_label']}")


if __name__ == "__main__":
    {"sample": make_sample, "score": score}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(
        "Use: python src/check_labels.py sample, then python src/check_labels.py score"))()
