#!/usr/bin/env python3
"""Step 1 of the Data role: collect YouTube comments per place.

For each place and search language: search.list for videos, keep the videos whose title
names exactly one place, then page through commentThreads.list for their top-level comments
inside the study window.

Quota (YouTube Data API v3 defaults, per Google's quota page updated 2026-11-12):
  search.list          its own bucket: 100 calls per day (one call per place x language)
  videos.list            1 unit per 50 videos        } shared pool of
  commentThreads.list    1 unit per page of 100      } 10,000 units per day
Quotas reset at midnight Pacific time (17:00 Korea time in winter, 16:00 in summer).
Every response is cached under data/raw/cache, so a run that stops at a daily limit
picks up where it left off when you run the same command after the reset.

The API key is read from the YOUTUBE_API_KEY environment variable or a .env file in the
current folder. It is never printed or written to disk by this script.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from places import load_places, match_places

API = "https://www.googleapis.com/youtube/v3/"
BUCKET = {"search": "searches", "videos": "units", "commentThreads": "units"}  # 1 per call each
RELEVANCE_LANG = {"en": "en", "zh": "zh-Hans", "ja": "ja", "vi": "vi", "ko": "ko"}
PACIFIC = ZoneInfo("America/Los_Angeles")  # YouTube quota resets at midnight Pacific time

RETRY_BASE = 1  # seconds; doubled on each retry
QUOTA_REASONS = {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded", "RATE_LIMIT_EXCEEDED"}
FATAL_REASONS = {
    "keyInvalid", "API_KEY_INVALID", "accessNotConfigured", "SERVICE_DISABLED",
    "API_KEY_SERVICE_BLOCKED", "ipRefererBlocked", "API_KEY_HTTP_REFERRER_BLOCKED", "keyExpired",
}


class QuotaStop(Exception):
    pass


class SearchQuotaStop(QuotaStop):
    """Only the search bucket is used up; comments can still be fetched from the unit pool."""


class Skip(Exception):
    pass


def read_api_key():
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    env = Path(".env")
    if not key and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("YOUTUBE_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    if not key:
        sys.exit("No API key. Put YOUTUBE_API_KEY=... in a .env file here, or export YOUTUBE_API_KEY.")
    return key


def _reasons(response):
    try:
        err = response.json().get("error", {})
    except ValueError:
        return set(), ""
    reasons = {e.get("reason") for e in err.get("errors", [])}
    reasons |= {d.get("reason") for d in err.get("details", []) if isinstance(d, dict)}
    return {r for r in reasons if r}, err.get("message", "")


class Client:
    def __init__(self, key, raw_dir, budget, search_budget=100, session=None):
        self.key = key
        self.cache = Path(raw_dir) / "cache"
        self.quota_file = Path(raw_dir) / "quota.json"
        self.limits = {"units": budget, "searches": search_budget}
        self.session = session or requests.Session()
        self.quota = json.loads(self.quota_file.read_text()) if self.quota_file.exists() else {}
        self.calls = 0

    def today(self):
        return dt.datetime.now(PACIFIC).date().isoformat()

    def used(self, bucket="units"):
        day = self.quota.get(self.today())
        return day.get(bucket, 0) if isinstance(day, dict) else 0

    def status(self):
        return (f"today: searches {self.used('searches')}/{self.limits['searches']}, "
                f"units {self.used('units')}/{self.limits['units']}")

    def _charge(self, bucket):
        day = self.quota.get(self.today())
        day = day if isinstance(day, dict) else {}
        day[bucket] = day.get(bucket, 0) + 1
        self.quota[self.today()] = day
        self.quota_file.write_text(json.dumps(self.quota, indent=1))

    def get(self, endpoint, params):
        ident = json.dumps([endpoint, sorted(params.items())], ensure_ascii=False)
        path = self.cache / endpoint / (hashlib.sha1(ident.encode()).hexdigest() + ".json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        bucket = BUCKET[endpoint]
        if self.used(bucket) + 1 > self.limits[bucket]:
            if bucket == "searches":
                raise SearchQuotaStop(f"today's {self.limits['searches']} searches are used up")
            raise QuotaStop(f"today's budget of {self.limits['units']} units is used up")
        response = None
        for attempt in range(4):
            if attempt:
                time.sleep(RETRY_BASE * 2 ** (attempt - 1))
            try:
                response = self.session.get(API + endpoint, params={**params, "key": self.key}, timeout=30)
            except requests.RequestException as exc:  # message would contain the URL with the key
                if attempt == 3:
                    raise RuntimeError(f"network error on {endpoint}: {type(exc).__name__}") from None
                continue
            self.calls += 1
            self._charge(bucket)  # every request counts against quota, failed ones too
            # 5xx and processingFailure are often transient: try again a few times
            transient = response.status_code >= 500 or (
                response.status_code == 400 and "processingFailure" in _reasons(response)[0])
            if not transient:
                break
        if response.status_code == 200:
            data = response.json()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            return data
        reasons, message = _reasons(response)
        if reasons & QUOTA_REASONS:
            if bucket == "searches":
                raise SearchQuotaStop("YouTube says today's search quota is used up")
            raise QuotaStop("YouTube says today's quota is used up")
        if reasons & FATAL_REASONS or response.status_code == 401:
            sys.exit(f"API key rejected ({', '.join(sorted(reasons)) or response.status_code}): {message}\n"
                     "Check that the key in .env is right and that YouTube Data API v3 is enabled for its project.")
        if endpoint == "commentThreads" and response.status_code in (400, 403, 404):
            # a problem with this one video (comments off, processingFailure, ...): skip the video
            raise Skip(",".join(sorted(reasons)) or str(response.status_code))
        if response.status_code == 400:
            sys.exit(f"YouTube rejected a {endpoint} request ({', '.join(sorted(reasons))}): {message}")
        if response.status_code in (403, 404):
            raise Skip(",".join(sorted(reasons)) or str(response.status_code))
        raise RuntimeError(f"{endpoint} failed with HTTP {response.status_code}: {message}")


def rfc3339(day, end_of_day=False):
    t = "23:59:59" if end_of_day else "00:00:00"
    return f"{day}T{t}Z"


def search_place(client, place, langs, video_after, end):
    found = {}
    for lang in langs:
        query = place.queries.get(lang)
        if not query:
            continue
        data = client.get("search", {
            "part": "snippet", "type": "video", "q": query, "maxResults": 50, "order": "relevance",
            "relevanceLanguage": RELEVANCE_LANG.get(lang, lang),
            "publishedAfter": rfc3339(video_after), "publishedBefore": rfc3339(end, True),
        })
        for item in data.get("items", []):
            vid = item.get("id", {}).get("videoId")
            if vid:
                found.setdefault(vid, set()).add(f"{place.name}|{lang}")
    return found


def describe_videos(client, places, ids, found_by, videos):
    for i in range(0, len(ids), 50):
        chunk = ids[i : i + 50]
        data = client.get("videos", {"part": "snippet,statistics", "id": ",".join(chunk), "maxResults": 50})
        seen = set()
        for item in data.get("items", []):
            vid, snip, stats = item["id"], item.get("snippet", {}), item.get("statistics", {})
            seen.add(vid)
            matched = match_places(places, snip.get("title", ""))
            count = stats.get("commentCount")
            if len(matched) != 1:
                status = "no_place_in_title" if not matched else "several_places_in_title"
            elif count is None:
                status = "comments_disabled"
            elif int(count) == 0:
                status = "no_comments"
            else:
                status = "ok"
            videos[vid] = {
                "status": status, "place": matched[0] if len(matched) == 1 else None, "matched": matched,
                "title": snip.get("title", ""), "channel_id": snip.get("channelId", ""),
                "video_published_at": snip.get("publishedAt", ""),
                "comment_count": int(count) if count is not None else None,
                "found_by": sorted(found_by.get(vid, [])),
            }
        for vid in chunk:
            if vid not in seen:
                videos[vid] = {"status": "unavailable", "found_by": sorted(found_by.get(vid, []))}


def fetch_comments(client, vid, start, end, cap, out_dir):
    """Newest first; stop once comments are older than the window. Written to a temp file and
    renamed at the end, so a run cut off mid-video leaves no partial file behind."""
    final = Path(out_dir) / f"{vid}.jsonl"
    tmp = final.with_suffix(".part")
    n, token, note = 0, None, ""
    with open(tmp, "w", encoding="utf-8") as f:
        while True:
            params = {"part": "snippet", "videoId": vid, "maxResults": 100, "order": "time",
                      "textFormat": "plainText"}
            if token:
                params["pageToken"] = token
            try:
                data = client.get("commentThreads", params)
            except Skip as exc:
                if token is None:
                    raise  # first page failed: nothing to keep
                note = f"partial:{exc}"  # a later page failed: keep the pages already fetched
                break
            stop = False
            for item in data.get("items", []):
                top = item["snippet"]["topLevelComment"]
                s = top["snippet"]
                day = s.get("publishedAt", "")[:10]
                if day > end:
                    continue
                if day < start:
                    stop = True
                    break
                f.write(json.dumps({
                    "comment_id": top["id"], "video_id": vid,
                    "author_channel_id": (s.get("authorChannelId") or {}).get("value", ""),
                    "published_at": s.get("publishedAt", ""),
                    "text": s.get("textOriginal") or s.get("textDisplay", ""),
                    "like_count": s.get("likeCount", 0),
                    "reply_count": item["snippet"].get("totalReplyCount", 0),
                }, ensure_ascii=False) + "\n")
                n += 1
                if n >= cap:
                    stop = True
                    break
            token = data.get("nextPageToken")
            if stop or not token:
                break
    tmp.replace(final)
    return n, note


def fetch_pending(client, videos, raw, args):
    got = 0
    for vid, info in videos.items():
        if info.get("status") != "ok" or (raw / "comments" / f"{vid}.jsonl").exists():
            continue
        try:
            n, note = fetch_comments(client, vid, args.start, args.end, args.max_comments_per_video,
                                     raw / "comments")
            got += n
            if note:
                info["note"] = note
        except Skip as exc:
            info["status"] = f"skipped:{exc}"
            (raw / "comments" / f"{vid}.part").unlink(missing_ok=True)
    return got


def run(args, client):
    raw = Path(args.raw)
    (raw / "comments").mkdir(parents=True, exist_ok=True)
    places = load_places(args.places)
    if args.only:
        wanted = {p.strip().casefold() for p in args.only.split(",")}
        selected = [p for p in places if p.name.casefold() in wanted]
        if not selected:
            sys.exit(f"--only matched no place in {args.places}")
    else:
        selected = places
    langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    video_after = args.video_after or args.start

    (raw / "run_config.json").write_text(json.dumps({
        "start": args.start, "end": args.end, "video_after": video_after, "langs": langs,
        "max_comments_per_video": args.max_comments_per_video, "places_file": str(args.places),
    }, indent=1))
    videos_path = raw / "videos.json"
    videos = json.loads(videos_path.read_text(encoding="utf-8")) if videos_path.exists() else {}

    def save():
        videos_path.write_text(json.dumps(videos, ensure_ascii=False, indent=1), encoding="utf-8")

    try:
        for i, place in enumerate(selected, 1):
            try:
                found_by = search_place(client, place, langs, video_after, args.end)
            except SearchQuotaStop:
                got = fetch_pending(client, videos, raw, args)  # comments use the other pool
                save()
                print(f"Fetched {got} comments for videos already found | {client.status()}")
                raise
            new_ids = [v for v in found_by if v not in videos]
            for v in found_by:
                if v in videos:
                    videos[v]["found_by"] = sorted(set(videos[v].get("found_by", [])) | found_by[v])
            describe_videos(client, places, new_ids, found_by, videos)
            save()
            got = fetch_pending(client, videos, raw, args)
            save()
            kept = sum(1 for v in found_by if videos.get(v, {}).get("status") == "ok")
            print(f"[{i}/{len(selected)}] {place.name}: {len(found_by)} videos found, {kept} kept, "
                  f"{got} new comments | {client.status()}", flush=True)
    except QuotaStop as exc:
        save()
        for part in (raw / "comments").glob("*.part"):
            part.unlink()
        print(f"\nStopped: {exc}. Everything so far is saved. Run the same command again after "
              "midnight Pacific time (17:00 Korea time in winter, 16:00 in summer) to continue.")
        return False
    done = len(list((raw / "comments").glob("*.jsonl")))
    print(f"\nDone. {done} videos with comments saved in {raw / 'comments'}. Next: python build_dataset.py")
    return True


def estimate(args):
    places = load_places(args.places)
    langs = [x for x in args.langs.split(",") if x.strip()]
    n_search = sum(1 for p in places for lang in langs if p.queries.get(lang))
    print(f"{len(places)} places x {len(langs)} languages = {n_search} searches "
          f"(limit {args.daily_searches} a day -> {-(-n_search // args.daily_searches)} quota day(s))")
    print("comments and video details: about 1 unit per 100 comments, roughly 1,500 to 3,000 units "
          f"in total, well inside {args.daily_budget:,} a day")
    print("quota days reset at midnight Pacific = 17:00 Korea time in winter")


def main(argv=None, session=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--places", default="places.csv")
    ap.add_argument("--langs", default="en,zh,ja,vi", help="search languages (comma-separated)")
    ap.add_argument("--start", default="2024-11-01", help="first comment date, YYYY-MM-DD")
    ap.add_argument("--end", default="2026-10-31", help="last comment date, YYYY-MM-DD")
    ap.add_argument("--video-after", default=None, help="only videos published on/after this date (default: --start)")
    ap.add_argument("--max-comments-per-video", type=int, default=2000)
    ap.add_argument("--daily-budget", type=int, default=9500, help="stop before using more units than this today")
    ap.add_argument("--daily-searches", type=int, default=100, help="search.list calls allowed per day")
    ap.add_argument("--only", default=None, help="comma-separated place names, for a small test run")
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--estimate", action="store_true", help="print the quota estimate and exit")
    args = ap.parse_args(argv)
    if args.estimate:
        return estimate(args)
    Path(args.raw).mkdir(parents=True, exist_ok=True)
    key = "test" if session is not None else read_api_key()
    return run(args, Client(key, args.raw, args.daily_budget, args.daily_searches, session=session))


if __name__ == "__main__":
    main()
