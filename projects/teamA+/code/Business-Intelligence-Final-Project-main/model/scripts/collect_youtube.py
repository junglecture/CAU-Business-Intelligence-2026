"""Daily collection: count the comments posted since the last run and add them to
config/social/youtube_video_menu_counts.csv. Comment text is not stored anywhere.

    YOUTUBE_API_KEY=... python scripts/collect_youtube.py
    python scripts/collect_youtube.py --max-videos 20      # small trial run

Then run scripts/export_serving.py to refresh the recommendations the service reads.
"""
import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

from kbrec.collect import (VIDEOS_CSV, KeywordLabeler, QuotaExceeded, collect_new,  # noqa: E402
                           load_state, save_state)
from kbrec.social import append_period  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-videos", type=int, help="only the first N videos (trial run)")
    ap.add_argument("--dry-run", action="store_true", help="collect and report, write nothing")
    args = ap.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY (a YouTube Data API v3 key) in the environment.")

    videos = pd.read_csv(VIDEOS_CSV, encoding="utf-8-sig", dtype=str)["video_id"].tolist()
    if args.max_videos:
        videos = videos[:args.max_videos]
    state = load_state()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"{len(videos)} videos, comments published after {state['last_run_utc']}")
    try:
        counts, stats = collect_new(videos, state["last_run_utc"], key, KeywordLabeler())
    except QuotaExceeded:
        sys.exit("YouTube API quota exceeded: nothing written, the next run starts from the same point.")
    print(f"API calls {stats['api_calls']} (about {stats['api_calls']} quota units) | new comments "
          f"{stats['new_comments']} | kept after cleaning {stats['kept']} | about a menu {stats['about_a_menu']}")
    if args.dry_run or args.max_videos:
        print("Trial run: tables and state left unchanged.")
        return
    period = started[:10]
    append_period(counts, period)
    save_state({"last_run_utc": started, "runs": state.get("runs", 0) + 1, "last_period": period,
                "last_stats": stats})
    print(f"Added period {period} with {int(counts['n'].sum()) if len(counts) else 0} menu mentions.")


if __name__ == "__main__":
    main()
