# -*- coding: utf-8 -*-
"""Score the hand-labelled validation sets.

Two separate jobs:

  1. AGREEMENT between the three of us on the English sheet.
     Cohen's kappa for each pair, plus Fleiss' kappa for all three at once.
     method_pipeline.py only has Cohen's kappa, which is two-rater. Slide 2
     promises agreement across three annotators, so Fleiss is added here.

  2. CLASSIFIER ACCURACY: our labels against the machine's labels.
     Needs out/labelled.csv from method_pipeline.py. Until that exists, only
     part 1 runs.

Usage:
    python score_labels.py <labelling_dir> [path/to/labelled.csv]
"""
import sys
import os
import glob
import numpy as np
import pandas as pd

LABELS = ["hype", "intent", "friction", "post_visit"]


def load_sheet(path):
    d = pd.read_csv(path, encoding="utf-8-sig")
    for c in LABELS:
        if c not in d.columns:
            raise ValueError("%s has no column %s" % (os.path.basename(path), c))
        d[c] = pd.to_numeric(d[c], errors="coerce")
    blank = d[LABELS].isna().any(axis=1)
    if blank.any():
        ids = d.loc[blank, "id"].tolist()
        raise ValueError("%s has %d unlabelled rows: %s"
                         % (os.path.basename(path), blank.sum(), ids[:10]))
    bad = ~d[LABELS].isin([0, 1]).all(axis=1)
    if bad.any():
        raise ValueError("%s has non 0/1 values in rows: %s"
                         % (os.path.basename(path), d.loc[bad, "id"].tolist()[:10]))
    return d.set_index("id")[LABELS].astype(int)


def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return np.nan if np.isclose(pe, 1) else (po - pe) / (1 - pe)


def fleiss_kappa(mat):
    """mat: rows = items, cols = categories, values = number of raters.
    For a binary label with 3 raters each row sums to 3."""
    n_items, n_cat = mat.shape
    n_raters = mat[0].sum()
    p_i = (np.square(mat).sum(axis=1) - n_raters) / (n_raters * (n_raters - 1))
    p_bar = p_i.mean()
    p_j = mat.sum(axis=0) / (n_items * n_raters)
    pe = np.square(p_j).sum()
    return np.nan if np.isclose(pe, 1) else (p_bar - pe) / (1 - pe)


def interpret(k):
    if np.isnan(k):
        return "undefined (no variation)"
    if k < 0.0:
        return "worse than chance"
    if k < 0.20:
        return "slight"
    if k < 0.40:
        return "fair"
    if k < 0.60:
        return "moderate"
    if k < 0.80:
        return "substantial"
    return "almost perfect"


def f1(pred, gold):
    tp = int(((pred == 1) & (gold == 1)).sum())
    fp = int(((pred == 1) & (gold == 0)).sum())
    fn = int(((pred == 0) & (gold == 1)).sum())
    if tp == 0:
        return 0.0
    p, r = tp / (tp + fp), tp / (tp + fn)
    return 2 * p * r / (p + r)


def main():
    d = sys.argv[1]
    sheets = sorted(glob.glob(os.path.join(d, "labels_en_*.csv")))
    if not sheets:
        print("No labels_en_*.csv found in %s" % d)
        print("Each person saves their finished sheet as labels_en_<name>.csv")
        return

    raters = {}
    for p in sheets:
        name = os.path.basename(p)[len("labels_en_"):-len(".csv")]
        raters[name] = load_sheet(p)
        print("loaded %-12s %d rows" % (name, len(raters[name])))

    names = sorted(raters)
    index = raters[names[0]].index
    for n in names[1:]:
        if not raters[n].index.equals(index):
            raise ValueError("%s has different ids, do not reorder or drop rows" % n)

    print("\n" + "=" * 62)
    print("PART 1  AGREEMENT BETWEEN ANNOTATORS  (n=%d)" % len(index))
    print("=" * 62)

    if len(names) < 2:
        print("Only one annotator so far. Agreement needs at least two.")
    else:
        print("\nCohen's kappa, per pair:")
        print("  %-22s %s" % ("PAIR", "  ".join("%-10s" % l for l in LABELS)))
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                cells = []
                for lab in LABELS:
                    k = cohen_kappa(raters[a][lab], raters[b][lab])
                    cells.append("%-10s" % ("%.3f" % k if not np.isnan(k) else "n/a"))
                print("  %-22s %s" % ("%s vs %s" % (a, b), "  ".join(cells)))

        if len(names) >= 3:
            print("\nFleiss' kappa, all %d annotators at once:" % len(names))
            for lab in LABELS:
                stack = np.vstack([raters[n][lab].values for n in names]).T
                ones = stack.sum(axis=1)
                mat = np.column_stack([len(names) - ones, ones])
                k = fleiss_kappa(mat)
                print("  %-12s %6.3f   %s" % (lab, k, interpret(k)))
            print("\n  Report these as the three-annotator agreement.")
        else:
            print("\nFleiss' kappa needs three annotators; %d loaded." % len(names))

        print("\nRaw agreement (all three identical):")
        for lab in LABELS:
            stack = np.vstack([raters[n][lab].values for n in names]).T
            same = (stack.min(axis=1) == stack.max(axis=1)).mean()
            print("  %-12s %5.1f%%" % (lab, same * 100))

        print("\nHow often each label was marked 1:")
        print("  %-12s %s" % ("LABEL", "  ".join("%-9s" % n for n in names)))
        for lab in LABELS:
            cells = ["%-9s" % ("%.1f%%" % (raters[n][lab].mean() * 100))
                     for n in names]
            print("  %-12s %s" % (lab, "  ".join(cells)))
        print("  (very different rates mean the definition is being read"
              " differently)")

    # ---- gold standard by majority vote
    if len(names) >= 3:
        gold = pd.DataFrame(index=index)
        for lab in LABELS:
            stack = np.vstack([raters[n][lab].values for n in names]).T
            gold[lab] = (stack.sum(axis=1) >= 2).astype(int)
        gold.to_csv(os.path.join(d, "gold_en_majority.csv"))
        print("\ngold standard (majority of %d) -> gold_en_majority.csv" % len(names))
    else:
        gold = raters[names[0]]

    # ---- part 2
    machine_path = sys.argv[2] if len(sys.argv) > 2 else None
    print("\n" + "=" * 62)
    print("PART 2  CLASSIFIER vs OUR LABELS")
    print("=" * 62)
    if not machine_path or not os.path.exists(machine_path):
        print("labelled.csv not available yet, skipping.")
        print("Once method_pipeline.py has produced it, rerun with:")
        print("  python score_labels.py <dir> path/to/out/labelled.csv")
        return

    m = pd.read_csv(machine_path, encoding="utf-8-sig")
    sheet = pd.read_csv(os.path.join(d, "sheet_en_300.csv"), encoding="utf-8-sig")

    # Preferred join: the real YouTube comment_id.
    # Fallback: place + published_at + text. Needed because
    # method_pipeline_v2.py line 33 overwrites comment_id with a row number,
    # which does not match the ids stored in our sheets. Verified on the
    # delivered corpus: all 400 hand-labelled rows match on the fallback key
    # and no key is ambiguous.
    pred_rows = None
    if "comment_id" in m.columns and m["comment_id"].astype(str).isin(
            sheet["comment_id"].astype(str)).any():
        link = sheet.set_index("id")["comment_id"].astype(str)
        mm = m.copy()
        mm["comment_id"] = mm["comment_id"].astype(str)
        mm = mm.drop_duplicates("comment_id").set_index("comment_id")
        common = [i for i in gold.index if link.get(i) in mm.index]
        if common:
            pred_rows = pd.DataFrame(
                [mm.loc[link[i], LABELS].tolist() for i in common],
                index=common, columns=LABELS)
            print("joined on comment_id: %d of %d" % (len(common), len(gold)))

    if pred_rows is None:
        KEY = [c for c in ("place", "published_at", "text") if c in m.columns
               and c in sheet.columns]
        if len(KEY) < 2:
            print("cannot join: labelled.csv lacks both a usable comment_id "
                  "and the fallback columns %s" % KEY)
            return
        print("comment_id unusable, falling back to %s" % " + ".join(KEY))
        # rename the machine's label columns so they cannot collide with the
        # sheet's own (empty) label columns during the merge
        ren = {lab: "__m_" + lab for lab in LABELS}
        mm = m.drop_duplicates(subset=KEY)[KEY + LABELS].rename(columns=ren)
        merged = sheet[["id"] + KEY].merge(mm, on=KEY, how="left")
        merged = merged.drop_duplicates("id").set_index("id")
        mcols = [ren[lab] for lab in LABELS]
        ok = merged[mcols].notna().all(axis=1)
        common = [i for i in gold.index if i in merged.index and ok.get(i, False)]
        if not common:
            print("no rows matched on the fallback key either.")
            return
        pred_rows = merged.loc[common, mcols].astype(int)
        pred_rows.columns = LABELS
        print("joined on fallback key: %d of %d" % (len(common), len(gold)))

    f1s = []
    print("\n  %-12s %8s %10s" % ("LABEL", "F1", "positives"))
    for lab in LABELS:
        npos = int(gold.loc[common, lab].sum())
        if npos == 0:
            f1s.append(float("nan"))
            print("  %-12s %8s %10d   undefined, no positive examples"
                  % (lab, "n/a", npos))
            continue
        score = f1(pred_rows[lab].astype(int), gold.loc[common, lab])
        f1s.append(score)
        print("  %-12s %8.3f %10d" % (lab, score, npos))
    valid = [s for s in f1s if s == s]
    print("  %-12s %8.3f  <- report this (over %d of %d labels)"
          % ("macro-F1", float(np.mean(valid)), len(valid), len(LABELS)))


if __name__ == "__main__":
    main()
