"""Turn the labelled YouTube comments into the two count tables the model reads.

    python scripts/build_social_tables.py
    python scripts/build_social_tables.py --comments path/to/labelled_comments.csv

Writes the baseline rows of config/social/youtube_video_menu_counts.csv and
youtube_language_sub_menu.csv. They hold counts and public video ids only (no comment
text, no comment ids), so they can be committed. Periods appended by the daily
collector (scripts/collect_youtube.py) are kept.
"""
import argparse
import sys
from pathlib import Path

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

from kbrec.social import (LABELED_CSV, TABLE_DIR, build_tables, load_comments,  # noqa: E402
                          load_sub_names, save_tables)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comments", default=LABELED_CSV)
    ap.add_argument("--out", default=TABLE_DIR)
    args = ap.parse_args()
    comments = load_comments(args.comments)
    video_table, sub_table = build_tables(comments, load_sub_names())
    save_tables(video_table, sub_table, args.out)
    print(f"{len(comments):,} comments -> {len(video_table)} language x menu x video rows, "
          f"{len(sub_table)} language x menu x sub-menu rows in {args.out}")


if __name__ == "__main__":
    main()
