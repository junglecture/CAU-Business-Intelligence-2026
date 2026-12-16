"""Shared settings for the TripSignal data kit.

API keys are read from environment variables so they never end up in the
repository:

    export YT_API_KEY="..."      # Google Cloud > APIs & Services > Credentials
    export TOUR_API_KEY="..."    # data.go.kr > 마이페이지 > 일반 인증키 (Decoding key)

On Windows PowerShell use:  $env:YT_API_KEY="..."
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Set TRIPSIGNAL_DATA=demo_data to run the pipeline on the synthetic demo set
DATA = ROOT / os.environ.get("TRIPSIGNAL_DATA", "data")
RAW = DATA / "raw"
CLEAN = DATA / "clean"
OUT = DATA / "out"
SITE = ROOT / "site"

for d in (RAW, CLEAN, OUT):
    d.mkdir(parents=True, exist_ok=True)

YT_API_KEY = os.environ.get("YT_API_KEY", "")
TOUR_API_KEY = os.environ.get("TOUR_API_KEY", "")

# Scope agreed in the proposal
LANGS = ["en", "ja"]
CATEGORIES = ["cafe", "clothing", "skincare"]

# Collection window and limits
PUBLISHED_AFTER = "2024-01-01T00:00:00Z"
VIDEOS_PER_QUERY = 50          # search.list maxResults (one call per query)
MIN_VIDEO_COMMENTS = 20        # skip videos with fewer comments
MAX_COMMENT_PAGES = 5          # 100 comments per page -> up to 500 per video
MAX_VIDEOS_PER_LANG = 80       # stop adding videos for a language after this

# Scoring
MIN_MENTIONS = 3               # a place needs this many mentions in a language (10 once data grows)
LIFT_BADGE = 1.5               # "Especially loved by ..." threshold
LAMBDA = 0.0                   # weight of experience-weighted positive rate; pick with 05_evaluate.py
ROUTE_STOPS = 4
NEAR_KM = 3.0                  # prefer stops within this distance of the top place
MAX_WALK_MIN = 25              # longer legs are shown as "subway / taxi" on the site
WALK_KMH = 4.5
DETOUR = 1.3                   # straight-line distance -> street distance
