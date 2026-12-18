import pandas as pd
import method_pipeline as mp
from method_pipeline import LABELS, label_batch, gold_report, f1_score

SYSTEM_V2 = (
    "Label each YouTube comment on a Seoul travel video. Return only a JSON list with one object per "
    "comment, in order, with boolean keys hype, intent, friction, post_visit. "
    "hype: aesthetic praise only. intent: plans or asks about a future visit. "
    "friction: the comment names a real obstacle or unpleasant experience that a visitor meets at the place: "
    "long waits or queues, crowds, cash only, hard directions, language barrier, danger or safety problems, "
    "bad hygiene, high prices, or a complaint about the experience. "
    "Not friction: a plain question (opening hours, whether something is sold), a remark about the video or its "
    "music or the creator, a general opinion or taste with no obstacle, a correction of a name, "
    "or a personal reason the writer cannot travel. "
    "post_visit: says the author already visited. Labels may overlap."
)

SHOTS_V2 = """Examples.
Input: ["so pretty!!", "going next month, is it open on Mondays?", "going next month, is it cash only?", "Mình sẽ đi vào tháng sau, có phải trả tiền mặt không?", "先週行ってきました、とても混んでいた", "我下个月去，需要提前预约吗？", "어제 다녀왔는데 줄이 너무 길었어요", "beautiful view 😍", "cash only and no English menu", "What time does the market close?", "please turn down the background music in your videos", "I think this place is overrated honestly", "the ride wait was two hours, not worth it", "the street is full of scooters, so dangerous", "I wanted to go but I cannot travel right now", "the name is spelled Garosu-gil, not Garosu-gill"]
Output: [{"hype":true,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":true,"friction":false,"post_visit":false},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":true},{"hype":false,"intent":true,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":true},{"hype":true,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":true,"post_visit":true},{"hype":false,"intent":false,"friction":true,"post_visit":false},{"hype":false,"intent":false,"friction":false,"post_visit":false},{"hype":false,"intent":false,"friction":false,"post_visit":false}]
Now label this input. Return only the JSON list."""


def relabel_gold(labelled, gold, client, model, batch=20, system=SYSTEM_V2, shots=SHOTS_V2):
    mp.SYSTEM = system
    rows = labelled[labelled["comment_id"].isin(gold["comment_id"])].reset_index(drop=True)
    parts = []
    for i in range(0, len(rows), batch):
        chunk = rows["text"].iloc[i : i + batch].astype(str).tolist()
        parts.append(pd.DataFrame(label_batch(chunk, client, model, shots, 3), columns=LABELS))
    return pd.concat([rows.drop(columns=LABELS), pd.concat(parts, ignore_index=True)], axis=1)


def friction_scores(pred, gold):
    g = gold.set_index("comment_id")["friction"]
    p = pred.set_index("comment_id")["friction"].reindex(g.index)
    tp = int(((p == 1) & (g == 1)).sum())
    fp = int(((p == 1) & (g == 0)).sum())
    fn = int(((p == 0) & (g == 1)).sum())
    return {
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "f1": f1_score(p, g),
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }


def compare(labelled, gold, client, model):
    new = relabel_gold(labelled, gold, client, model)
    old_report, new_report = gold_report(labelled, gold), gold_report(new, gold)
    print("old friction", friction_scores(labelled, gold))
    print("new friction", friction_scores(new, gold))
    print("old macro-F1", old_report["macro_f1"] if "macro_f1" in old_report else old_report)
    print("new macro-F1", new_report["macro_f1"] if "macro_f1" in new_report else new_report)
    return new, old_report, new_report


_orig_label_batch = getattr(mp, "_orig_label_batch", mp.label_batch)
mp._orig_label_batch = _orig_label_batch
SKIPPED = []


def safe_label_batch(chunk, client, model, shots, retries):
    try:
        return _orig_label_batch(chunk, client, model, shots, retries)
    except RuntimeError:
        if len(chunk) == 1:
            SKIPPED.append(chunk[0])
            return [{k: 0 for k in LABELS}]
        raise


def relabel_friction(labelled, client, model, out_dir, split_date="2026-01-01"):
    import os
    os.makedirs(out_dir, exist_ok=True)
    mp.SYSTEM = SYSTEM_V2
    mp.label_batch = safe_label_batch
    base = labelled.drop(columns=LABELS).reset_index(drop=True)
    new = mp.label_comments(base, client, model, shots=SHOTS_V2, checkpoint=os.path.join(out_dir, "friction_checkpoint.csv"))
    merged = labelled.reset_index(drop=True).copy()
    merged["friction"] = new["friction"].values
    merged.to_csv(os.path.join(out_dir, "labelled_friction_v2.csv"), index=False)
    print("skipped comments (model declined to label, set to no friction):", len(SKIPPED), SKIPPED[:10])
    return merged, mp.analyse(merged, split_date, out_dir)