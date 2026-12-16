"""Offline evaluation: does the language-aware ranking beat the baseline?

Method:
  * Time split: mentions before the cutoff are "train", after it are "test".
    Nothing from the test period is used to score places (no future leakage).
  * Relevant places in the test period: places with >= --min-rel positive mentions
    in that language. Gain for NDCG = number of positive mentions.
  * Compared rankings (top K per language x category):
      popularity        total mentions in all languages (same list for everyone)
      general           the site's "general list": pooled share x positive rate
      language          share x positive rate in the user's language        (lambda = 0)
      language+exp      positive rate blended with the experience-weighted rate (lambda chosen
                        on a validation slice of the train period, never on the test period)
  * Metrics: Precision@K, Recall@K, NDCG@K, catalogue coverage@K.
  * Sensitivity: every lambda in 0, 0.25, 0.5, 0.75, 1 is reported, not only the best one.

Outputs: data/out/eval_results.csv, data/out/lambda_sensitivity.csv

Run:  python 05_evaluate.py            (after 04_match_and_score.py)
      python 05_evaluate.py --k 3 --cutoff 2026-06-01
"""
import argparse
import csv
import math
from collections import defaultdict

import config as C

LAMBDAS = [0.0, 0.25, 0.5, 0.75, 1.0]


def load():
    with open(C.OUT / "mentions.csv", encoding="utf-8") as f:
        ms = list(csv.DictReader(f))
    for m in ms:
        m["sentiment"] = int(m["sentiment"])
        m["experience_weight"] = float(m["experience_weight"])
        m["date"] = m["published_at"][:10]
    with open(C.OUT / "places.csv", encoding="utf-8") as f:
        places = {r["place_id"]: r for r in csv.DictReader(f)}
    return ms, places


def stats(ms):
    """Counts per (key, place) where key is a language or 'all'."""
    a = defaultdict(lambda: {"m": 0, "pos": 0, "neg": 0, "wpos": 0.0, "wneg": 0.0})
    tot = defaultdict(int)
    for m in ms:
        for key in (m["lang"], "all"):
            s = a[(key, m["place_id"])]
            s["m"] += 1; tot[key] += 1
            if m["sentiment"] > 0:
                s["pos"] += 1; s["wpos"] += m["experience_weight"]
            elif m["sentiment"] < 0:
                s["neg"] += 1; s["wneg"] += m["experience_weight"]
    return a, tot


def score(a, tot, key, pid, lam):
    s = a.get((key, pid))
    if not s or not tot[key]:
        return 0.0
    rate = (1 - lam) * (s["pos"] + 1) / (s["pos"] + s["neg"] + 2) + lam * (s["wpos"] + 1) / (s["wpos"] + s["wneg"] + 2)
    return s["m"] / tot[key] * rate


def rank(method, st, places, lang, cat, lam=0.0):
    a, tot = st
    cands = sorted(pid for pid, p in places.items() if p["category"] == cat)
    if method == "popularity":
        f = lambda pid: a.get(("all", pid), {"m": 0})["m"]
    elif method == "general":
        f = lambda pid: score(a, tot, "all", pid, 0.0)
    else:
        f = lambda pid: score(a, tot, lang, pid, lam)
    return sorted(cands, key=lambda pid: (-f(pid), pid))


def relevance(ms_test, lang, cat, places, min_rel):
    gain = defaultdict(int)
    for m in ms_test:
        if m["lang"] == lang and places[m["place_id"]]["category"] == cat and m["sentiment"] > 0:
            gain[m["place_id"]] += 1
    return {pid: g for pid, g in gain.items() if g >= min_rel}


def metrics(ranked, rel, k):
    top = ranked[:k]
    hits = [pid for pid in top if pid in rel]
    dcg = sum(rel.get(pid, 0) / math.log2(i + 2) for i, pid in enumerate(top))
    ideal = sorted(rel.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return {"P": len(hits) / k, "R": len(hits) / len(rel) if rel else 0.0, "NDCG": dcg / idcg if idcg else 0.0}


def evaluate(method, train, test, places, k, min_rel, lam=0.0):
    rows, shown, st = [], set(), stats(train)
    for lang in C.LANGS:
        for cat in C.CATEGORIES:
            rel = relevance(test, lang, cat, places, min_rel)
            if not rel:
                continue
            r = rank(method, st, places, lang, cat, lam)
            shown.update(r[:k])
            rows.append(dict(method=method, lang=lang, category=cat, relevant=len(rel), **metrics(r, rel, k)))
    return rows, len(shown) / len(places)


def mean(rows, key):
    return sum(r[key] for r in rows) / len(rows) if rows else 0.0


def split_by_date(ms, q):
    dates = sorted(m["date"] for m in ms)
    cut = dates[int(len(dates) * q)]
    return [m for m in ms if m["date"] < cut], [m for m in ms if m["date"] >= cut], cut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--cutoff", help="YYYY-MM-DD; default: date that leaves the last 25% as test")
    ap.add_argument("--min-rel", type=int, default=2)
    args = ap.parse_args()

    ms, places = load()
    if args.cutoff:
        train = [m for m in ms if m["date"] < args.cutoff]; test = [m for m in ms if m["date"] >= args.cutoff]
        cut = args.cutoff
    else:
        train, test, cut = split_by_date(ms, 0.75)

    # choose lambda on a validation slice inside the train period
    fit, val, vcut = split_by_date(train, 0.8)
    val_scores = {lam: mean(evaluate("language+exp", fit, val, places, args.k, args.min_rel, lam)[0], "NDCG")
                  for lam in LAMBDAS}
    best_lam = max(LAMBDAS, key=lambda l: (round(val_scores[l], 4), -l))

    print(f"Mentions: {len(ms)}  train < {cut} <= test  ({len(train)} / {len(test)})")
    print(f"Lambda chosen on validation (train split at {vcut}): {best_lam}\n")

    all_rows, summary = [], []
    for method, lam in [("popularity", 0), ("general", 0), ("language", 0), ("language+exp", best_lam)]:
        rows, cov = evaluate(method, train, test, places, args.k, args.min_rel, lam)
        all_rows += rows
        summary.append((method, lam, mean(rows, "P"), mean(rows, "R"), mean(rows, "NDCG"), cov, len(rows)))

    k = args.k
    print(f"{'method':14s} {'lambda':>6s} {'P@'+str(k):>7s} {'R@'+str(k):>7s} {'NDCG@'+str(k):>8s} {'coverage':>9s}  lists")
    for m, lam, p, r, n, cov, cnt in summary:
        print(f"{m:14s} {lam:6.2f} {p:7.3f} {r:7.3f} {n:8.3f} {cov:9.2f}  {cnt}")

    with open(C.OUT / "eval_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "lang", "category", "relevant", "P", "R", "NDCG"])
        w.writeheader(); w.writerows(all_rows)

    print("\nLambda sensitivity (test period):")
    sens = []
    for lam in LAMBDAS:
        rows, cov = evaluate("language+exp", train, test, places, k, args.min_rel, lam)
        sens.append({"lambda": lam, "validation_NDCG": round(val_scores[lam], 4), "test_P": round(mean(rows, "P"), 4),
                     "test_R": round(mean(rows, "R"), 4), "test_NDCG": round(mean(rows, "NDCG"), 4), "coverage": round(cov, 3)})
        print(f"  lambda={lam:.2f}  validation NDCG={val_scores[lam]:.3f}  test NDCG={sens[-1]['test_NDCG']:.3f}")
    with open(C.OUT / "lambda_sensitivity.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()))
        w.writeheader(); w.writerows(sens)
    print("\nWrote data/out/eval_results.csv and lambda_sensitivity.csv")
    print(f"To use the chosen lambda on the site: set LAMBDA = {best_lam} in config.py and re-run 04_match_and_score.py")


if __name__ == "__main__":
    main()
