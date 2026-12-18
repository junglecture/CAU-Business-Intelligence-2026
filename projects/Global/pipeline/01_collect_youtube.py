"""Collect YouTube comments: from hand-picked video links, or from searches in queries.csv.

Uses only the official YouTube Data API v3 (no scraping):
  search.list          -> candidate videos per query   (search has its own ~100 calls/day limit)
  videos.list          -> title, description, comment count (1 unit per 50 videos)
  commentThreads.list  -> top-level comments           (1 unit per 100 comments)

Outputs (append-only, safe to re-run; already-fetched videos are skipped):
  data/raw/videos.csv
  data/raw/comments.jsonl     one JSON object per comment, no usernames

Run:
  python 01_collect_youtube.py --videos videos_to_add.csv --skip-team team.csv   # hand-picked videos
  python 01_collect_youtube.py                 # all queries
  python 01_collect_youtube.py --lang ja       # one language
  python 01_collect_youtube.py --max-queries 3 # quick first test
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import config as C

API = "https://www.googleapis.com/youtube/v3/"
REGION = {"en": "US", "ja": "JP"}
units_used = 0
searches_used = 0


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def call(endpoint, params, cost=1):
    """GET one API endpoint with simple retry. Returns parsed JSON or None."""
    global units_used
    params = dict(params, key=C.YT_API_KEY)
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                units_used += cost
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")
            if e.code == 403 and "commentsDisabled" in body:
                return None
            if e.code == 403 and "quotaExceeded" in body:
                sys.exit("Daily quota used up. Re-run tomorrow; finished videos are kept.")
            if e.code == 404:
                return None
            print(f"  HTTP {e.code} on {endpoint}: {body[:200]}")
        except urllib.error.URLError as e:
            print(f"  network error: {e}")
        time.sleep(2 * (attempt + 1))
    return None


def load_done():
    done, per_lang = set(), {l: 0 for l in C.LANGS}
    path = C.RAW / "videos.csv"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                done.add(row["video_id"])
                per_lang[row["query_lang"]] = per_lang.get(row["query_lang"], 0) + 1
    return done, per_lang


def search(query, lang):
    global searches_used
    searches_used += 1
    res = call("search", {
        "part": "snippet", "q": query, "type": "video", "maxResults": C.VIDEOS_PER_QUERY,
        "relevanceLanguage": lang, "regionCode": REGION[lang], "order": "relevance",
        "publishedAfter": C.PUBLISHED_AFTER,
    })
    return [it["id"]["videoId"] for it in (res or {}).get("items", [])]


def video_details(ids):
    out = []
    for i in range(0, len(ids), 50):
        res = call("videos", {"part": "snippet,statistics", "id": ",".join(ids[i:i + 50])})
        for it in (res or {}).get("items", []):
            sn, st = it["snippet"], it.get("statistics", {})
            out.append({
                "video_id": it["id"],
                "title": sn.get("title", ""),
                "description": sn.get("description", "")[:1000],
                "channel_title": sn.get("channelTitle", ""),
                "published_at": sn.get("publishedAt", ""),
                "default_audio_language": sn.get("defaultAudioLanguage", ""),
                "comment_count": int(st.get("commentCount", 0) or 0),
                "view_count": int(st.get("viewCount", 0) or 0),
            })
    return out


def comments(video_id):
    token, pages = None, 0
    while pages < C.MAX_COMMENT_PAGES:
        params = {"part": "snippet", "videoId": video_id, "maxResults": 100,
                  "order": "relevance", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        res = call("commentThreads", params)
        if not res:
            return
        for th in res.get("items", []):
            top = th["snippet"]["topLevelComment"]
            sn = top["snippet"]
            yield {
                "comment_id": top["id"],
                "text": sn.get("textDisplay", ""),
                "like_count": sn.get("likeCount", 0),
                "published_at": sn.get("publishedAt", ""),
                "reply_count": th["snippet"].get("totalReplyCount", 0),
            }
        token = res.get("nextPageToken")
        pages += 1
        if not token:
            return


VIDEO_ID = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")


def parse_video_id(link):
    """Accept a full YouTube link (watch, youtu.be, shorts, embed, live) or a bare 11-character ID."""
    link = link.strip()
    m = VIDEO_ID.search(link)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", link):
        return link
    return None


def team_video_ids(path):
    """Video IDs already in the team's youtube_comments_clean.csv, so they are not collected twice."""
    csv.field_size_limit(10_000_000)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["video_id"] for r in csv.DictReader(f) if r.get("video_id")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=C.LANGS)
    ap.add_argument("--max-queries", type=int, default=0)
    ap.add_argument("--videos", help="CSV of chosen videos (columns: link, lang, category) instead of searching")
    ap.add_argument("--skip-team", help="team youtube_comments_clean.csv: skip videos it already contains")
    args = ap.parse_args()
    if not C.YT_API_KEY:
        sys.exit("Set YT_API_KEY first (see config.py).")

    done, per_lang = load_done()
    if args.skip_team:
        team = team_video_ids(args.skip_team)
        done |= team
        print(f"Skipping {len(team)} videos already in the team dataset")

    vpath, cpath = C.RAW / "videos.csv", C.RAW / "comments.jsonl"
    new_vfile = not vpath.exists()
    vf = open(vpath, "a", newline="", encoding="utf-8")
    vw = csv.DictWriter(vf, fieldnames=[
        "video_id", "query", "query_lang", "category_hint", "title", "description",
        "channel_title", "published_at", "default_audio_language", "comment_count",
        "view_count", "retrieved_at"])
    if new_vfile:
        vw.writeheader()
    cf = open(cpath, "a", encoding="utf-8")
    total = {"comments": 0}

    def collect(v, query, lang, cat):
        n = 0
        for c in comments(v["video_id"]):
            c.update({"platform": "youtube", "video_id": v["video_id"], "query": query,
                      "query_lang": lang, "category_hint": cat, "retrieved_at": now()})
            cf.write(json.dumps(c, ensure_ascii=False) + "\n")
            n += 1
        v.update({"query": query, "query_lang": lang, "category_hint": cat, "retrieved_at": now()})
        vw.writerow(v)
        vf.flush(); cf.flush()
        done.add(v["video_id"]); per_lang[lang] = per_lang.get(lang, 0) + 1
        total["comments"] += n
        print(f"    {v['video_id']}  {n:4d} comments  {v['title'][:60]}")

    if args.videos:
        # ---- hand-picked videos
        with open(args.videos, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        picked = []
        for i, r in enumerate(rows, start=2):
            vid = parse_video_id(r.get("link", ""))
            lang, cat = r.get("lang", "").strip(), r.get("category", "").strip()
            if not vid:
                print(f"  row {i}: can't read a video ID from '{r.get('link', '')}' - skipped"); continue
            if lang not in C.LANGS or cat not in C.CATEGORIES + ["general"]:
                print(f"  row {i}: lang must be {C.LANGS}, category one of {C.CATEGORIES + ['general']} - skipped"); continue
            if vid in done:
                print(f"  row {i}: {vid} already collected - skipped"); continue
            picked.append((vid, lang, cat))
        print(f"{len(picked)} new videos to collect from {args.videos}")
        details = {v["video_id"]: v for v in video_details([p[0] for p in picked])}
        for vid, lang, cat in picked:
            if vid not in details:
                print(f"  {vid}: not found, private or deleted - skipped"); continue
            if details[vid]["comment_count"] == 0:
                print(f"  {vid}: comments are off or empty - skipped"); continue
            collect(details[vid], "manual pick", lang, cat)
    else:
        # ---- keyword searches from queries.csv
        with open(C.ROOT / "queries.csv", encoding="utf-8") as f:
            queries = [q for q in csv.DictReader(f) if not args.lang or q["lang"] == args.lang]
        if args.max_queries:
            queries = queries[: args.max_queries]
        for q in queries:
            lang, cat = q["lang"], q["category"]
            if per_lang.get(lang, 0) >= C.MAX_VIDEOS_PER_LANG:
                print(f"[{lang}] reached {C.MAX_VIDEOS_PER_LANG} videos, skipping '{q['query']}'")
                continue
            ids = [v for v in search(q["query"], lang) if v not in done]
            print(f"[{lang}/{cat}] '{q['query']}': {len(ids)} new videos")
            for v in video_details(ids):
                if v["comment_count"] < C.MIN_VIDEO_COMMENTS or per_lang.get(lang, 0) >= C.MAX_VIDEOS_PER_LANG:
                    continue
                collect(v, q["query"], lang, cat)

    vf.close(); cf.close()
    print(f"\nDone. New comments: {total['comments']}. Videos per language: {per_lang}")
    print(f"Quota used this run: ~{units_used} units + {searches_used} searches")


if __name__ == "__main__":
    main()
