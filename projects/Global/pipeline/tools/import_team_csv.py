"""Use the team's collected dataset (Team_Global_YouTube_Collection notebook) instead of steps 1-2.

The notebook already collects AND cleans the comments, so this script only converts its
youtube_comments_clean.csv into the format 03/04/05 expect (data/clean/comments_clean.csv).

Run:
  python tools/import_team_csv.py path/to/youtube_comments_clean.csv            # team data only
  python tools/import_team_csv.py path/to/youtube_comments_clean.csv --append   # add team data to
        the comments you collected and cleaned yourself (01 + 02); duplicates are dropped
then continue with:
  python 03_build_places.py
  python 04_match_and_score.py
  python 05_evaluate.py
  python tools/embed_data.py

Column mapping (notebook -> pipeline):
  text_clean -> text        category -> category_hint     event_time -> published_at
  comment_id, video_id, lang, query_lang, query, like_count, retrieved_at, platform: unchanged
The notebook's "general" category (Seoul travel vlogs) is kept: shop mentions in those
comments still count; neighborhood-level places only count inside their own category.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

FIELDS = ["comment_id", "video_id", "lang", "query_lang", "category_hint", "query", "text",
          "like_count", "published_at", "retrieved_at", "platform"]


def main():
    args = [a for a in sys.argv[1:] if a != "--append"]
    append = "--append" in sys.argv[1:]
    if len(args) != 1:
        sys.exit("Usage: python tools/import_team_csv.py path/to/youtube_comments_clean.csv [--append]")
    src = Path(args[0])
    csv.field_size_limit(10_000_000)
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    need = {"comment_id", "video_id", "lang", "category", "text_clean", "event_time"}
    missing = need - set(rows[0].keys() if rows else [])
    if missing:
        sys.exit(f"{src.name} is missing columns {sorted(missing)} - is it the notebook's clean CSV?")

    dst = C.CLEAN / "comments_clean.csv"
    out, seen, counts, skipped = [], set(), Counter(), Counter()
    own = 0
    if append:
        if not dst.exists():
            sys.exit("--append needs your own cleaned comments first: run 01_collect_youtube.py and 02_clean_comments.py")
        with open(dst, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                out.append({k: r.get(k, "") for k in FIELDS}); seen.add(r["comment_id"])
                counts[(r["lang"], r["category_hint"])] += 1
        own = len(out)
    for r in rows:
        text = (r.get("text_clean") or "").strip()
        if r["lang"] not in C.LANGS:
            skipped["other language"] += 1; continue
        if not text:
            skipped["empty text"] += 1; continue
        if r["comment_id"] in seen:
            skipped["duplicate id"] += 1; continue
        seen.add(r["comment_id"])
        try:
            likes = int(float(r.get("like_count") or 0))
        except ValueError:
            likes = 0
        out.append({"comment_id": r["comment_id"], "video_id": r["video_id"], "lang": r["lang"],
                    "query_lang": r.get("query_lang", r["lang"]), "category_hint": r["category"],
                    "query": r.get("query", ""), "text": text, "like_count": likes,
                    "published_at": r["event_time"], "retrieved_at": r.get("retrieved_at", ""),
                    "platform": r.get("platform", "youtube")})
        counts[(r["lang"], r["category"])] += 1

    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader(); w.writerows(out)

    cats = sorted({c for _, c in counts})
    if append:
        print(f"Your new comments: {own} + team comments added: {len(out) - own} = {len(out)} total -> {dst}")
    else:
        print(f"Imported {len(out)} comments from {src.name} -> {dst}")
    print("lang  " + "".join(f"{c:>10s}" for c in cats) + "     total")
    for lang in C.LANGS:
        n = [counts[(lang, c)] for c in cats]
        print(f"{lang:5s} " + "".join(f"{x:10d}" for x in n) + f"{sum(n):10d}")
    if skipped:
        print("Skipped:", dict(skipped))


if __name__ == "__main__":
    main()
