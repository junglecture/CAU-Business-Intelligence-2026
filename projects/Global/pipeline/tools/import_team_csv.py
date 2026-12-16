"""Use the team's collected dataset (Team_Global_YouTube_Collection notebook) instead of steps 1-2.

The notebook already collects AND cleans the comments, so this script only converts its
youtube_comments_clean.csv into the format 03/04/05 expect (data/clean/comments_clean.csv).

Run:
  python tools/import_team_csv.py path/to/youtube_comments_clean.csv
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
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/import_team_csv.py path/to/youtube_comments_clean.csv")
    src = Path(sys.argv[1])
    csv.field_size_limit(10_000_000)
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    need = {"comment_id", "video_id", "lang", "category", "text_clean", "event_time"}
    missing = need - set(rows[0].keys() if rows else [])
    if missing:
        sys.exit(f"{src.name} is missing columns {sorted(missing)} - is it the notebook's clean CSV?")

    out, seen, counts, skipped = [], set(), Counter(), Counter()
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

    dst = C.CLEAN / "comments_clean.csv"
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader(); w.writerows(out)

    cats = sorted({c for _, c in counts})
    print(f"Imported {len(out)} comments from {src.name} -> {dst}")
    print("lang  " + "".join(f"{c:>10s}" for c in cats) + "     total")
    for lang in C.LANGS:
        n = [counts[(lang, c)] for c in cats]
        print(f"{lang:5s} " + "".join(f"{x:10d}" for x in n) + f"{sum(n):10d}")
    if skipped:
        print("Skipped:", dict(skipped))


if __name__ == "__main__":
    main()
