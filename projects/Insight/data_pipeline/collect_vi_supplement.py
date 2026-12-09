#!/usr/bin/env python3
"""Supplementary Vietnamese collection. Run it after collect.py, then run build_dataset.py again.

Why: with the method's MIN_COMMENTS = 30, only 8 places had 30 or more Vietnamese comments in
period 1, and the method compares a language's top-10 only when at least 10 places qualify.
Almost every Vietnamese comment (963 of 968 in period 1) comes from a video found by the
Vietnamese search. That search covers the whole 24 months ranked by relevance, and it returned
mostly recent videos: only 564 of its 1,658 results were published in period 1, and period-1
comments can only come from videos published in period 1.

What it does: for every place in places.csv, one more Vietnamese search (same query, same
relevance ranking) limited to videos published in period 1. New videos go through the same title
matching (exactly one place in the title), and their comments through the same collection, as in
collect.py: same comment window, same 2,000-comment cap per video, same cache. Nothing in the
proposal's design changes; the Vietnamese sample just gets deeper. Videos found this way are
tagged "<place>|vi-p1" in data/raw/videos.json, so the report can state what the supplement added.

Quota: 35 searches (one per place) plus about 1 unit per 100 comments. If a daily limit stops the
run, run the same command again after midnight Pacific time (17:00 Korea time in winter): cached
answers are not requested again.

    python collect_vi_supplement.py --plan      # what it will do, no API calls
    python collect_vi_supplement.py             # run it
    python build_dataset.py                     # rebuild comments.csv
"""
import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

import collect
from collect import (Client, QuotaStop, SearchQuotaStop, describe_videos, fetch_pending, read_api_key,
                     rfc3339)
from places import load_places

TAG = "vi-p1"


def day_before(day):
    return (dt.date.fromisoformat(day) - dt.timedelta(days=1)).isoformat()


def search_params(query, start, split):
    return {
        "part": "snippet", "type": "video", "q": query, "maxResults": 50, "order": "relevance",
        "relevanceLanguage": collect.RELEVANCE_LANG["vi"],
        "publishedAfter": rfc3339(start), "publishedBefore": rfc3339(day_before(split), True),
    }


def selected_places(args):
    places = load_places(args.places)
    if not args.only:
        return places, places
    wanted = {p.strip().casefold() for p in args.only.split(",")}
    chosen = [p for p in places if p.name.casefold() in wanted]
    if not chosen:
        sys.exit(f"--only matched no place in {args.places}")
    return places, chosen


def plan(args):
    raw = Path(args.raw)
    _, chosen = selected_places(args)
    client = Client("plan", raw, args.daily_budget, args.daily_searches)
    todo = [p for p in chosen if p.queries.get("vi")]
    print(f"{len(todo)} Vietnamese searches limited to videos published {args.start} to "
          f"{day_before(args.split)} (period 1).")
    print(f"Comments kept: {args.start} to {args.end}, at most {args.max_comments_per_video} per video "
          "(same as collect.py).")
    print(f"Quota {client.status()}. Searches left today: "
          f"{args.daily_searches - client.used('searches')}.")


def run(args, client):
    raw = Path(args.raw)
    places, chosen = selected_places(args)
    videos_path = raw / "videos.json"
    if not videos_path.exists():
        sys.exit(f"{videos_path} not found: run collect.py first.")
    backup = raw / "videos.before_vi_supplement.json"
    if not backup.exists():
        shutil.copy2(videos_path, backup)  # the state collect.py left, kept untouched
    videos = json.loads(videos_path.read_text(encoding="utf-8"))
    (raw / "comments").mkdir(parents=True, exist_ok=True)

    def save():
        videos_path.write_text(json.dumps(videos, ensure_ascii=False, indent=1), encoding="utf-8")

    total_new = total_got = 0
    try:
        for i, place in enumerate(chosen, 1):
            query = place.queries.get("vi")
            if not query:
                continue
            try:
                data = client.get("search", search_params(query, args.start, args.split))
            except SearchQuotaStop:
                got = fetch_pending(client, videos, raw, args)
                save()
                print(f"Fetched {got} comments for videos already found | {client.status()}")
                raise
            tag = f"{place.name}|{TAG}"
            found = {}
            for item in data.get("items", []):
                vid = item.get("id", {}).get("videoId")
                if vid:
                    found.setdefault(vid, {tag})
            new_ids = [v for v in found if v not in videos]
            for v in found:
                if v in videos:
                    videos[v]["found_by"] = sorted(set(videos[v].get("found_by", [])) | {tag})
            describe_videos(client, places, new_ids, found, videos)
            save()
            got = fetch_pending(client, videos, raw, args)
            save()
            kept = sum(1 for v in new_ids if videos.get(v, {}).get("status") == "ok")
            total_new += kept
            total_got += got
            print(f"[{i}/{len(chosen)}] {place.name}: {len(found)} period-1 videos, {len(new_ids)} new, "
                  f"{kept} new kept, {got} new comments | {client.status()}", flush=True)
    except QuotaStop as exc:
        save()
        for part in (raw / "comments").glob("*.part"):
            part.unlink()
        print(f"\nStopped: {exc}. Everything so far is saved. Run the same command again after "
              "midnight Pacific time (17:00 Korea time in winter, 16:00 in summer) to continue.")
        return False
    print(f"\nDone. {total_new} new videos kept, {total_got} new comments. Next: python build_dataset.py")
    return True


def main(argv=None, session=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--places", default=None, help="default: the places file collect.py used")
    ap.add_argument("--start", default=None, help="default: the window collect.py used")
    ap.add_argument("--end", default=None)
    ap.add_argument("--split", default="2025-11-01", help="first day of period 2")
    ap.add_argument("--max-comments-per-video", type=int, default=None)
    ap.add_argument("--daily-budget", type=int, default=9500)
    ap.add_argument("--daily-searches", type=int, default=100)
    ap.add_argument("--only", default=None, help="comma-separated place names, for a small test run")
    ap.add_argument("--plan", action="store_true", help="print what would be done and exit (no API calls)")
    args = ap.parse_args(argv)
    cfg_path = Path(args.raw) / "run_config.json"
    cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    args.places = args.places or cfg.get("places_file", "places.csv")
    args.start = args.start or cfg.get("start", "2024-11-01")
    args.end = args.end or cfg.get("end", "2026-10-31")
    args.max_comments_per_video = args.max_comments_per_video or cfg.get("max_comments_per_video", 2000)
    if args.plan:
        return plan(args)
    key = "test" if session is not None else read_api_key()
    return run(args, Client(key, args.raw, args.daily_budget, args.daily_searches, session=session))


if __name__ == "__main__":
    main()
