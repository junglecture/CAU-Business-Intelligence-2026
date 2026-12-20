"""Daily YouTube collection: new comments -> counts. No comment text is kept.

For every video in config/social/youtube_videos.csv the collector asks the YouTube
Data API for the newest comments (order=time), keeps those published after the last
run, labels each one with the keyword rules, and adds it to a count per
(language group, menu, video). Only the counts leave this module.

Same rules as the first collection (data bundle, 8_collection_scripts):
- language: langdetect on the comment text, mapped to the same language groups;
  Korean comments (domestic viewers), symbol-only and very short comments are dropped
- menu: a comment is about a menu when it contains one of that menu's keywords
  (config/social/label_keywords.csv). On the 50,537 comments of the first collection
  this reproduces the existing labels for 99.9% of comments.

API cost: commentThreads.list is 1 unit per page of 100 comments, so one page for
each of ~1,000 videos is ~1,000 of the default 10,000 units per day. Searching for
new videos (100 units per search) is not done here.
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from .data import MENUS
from .social import SOCIAL_MENUS, TABLE_DIR

API = "https://www.googleapis.com/youtube/v3/commentThreads"
KEYWORDS_CSV = TABLE_DIR / "label_keywords.csv"
VIDEOS_CSV = TABLE_DIR / "youtube_videos.csv"
STATE_JSON = TABLE_DIR / "collect_state.json"
FIRST_SINCE = "2026-11-20T00:00:00Z"   # the first collection ran on 2026-11-19
MAX_PAGES = 3                           # newest 300 comments per video per run at most

LANGUAGE_GROUP = {"en": "영어", "ja": "일본어", "zh-tw": "중국어 번체", "zh-cn": "중국어 간체",
                  "th": "태국어", "vi": "베트남어", "id": "인도네시아·말레이어",
                  "ms": "인도네시아·말레이어", "tl": "타갈로그어", "ko": "한국어"}
OTHER_GROUP = "기타·판별불가"


class QuotaExceeded(Exception):
    pass


# ---- labelling -------------------------------------------------------------

class KeywordLabeler:
    """Menu labels from keyword matches in the comment text (case-insensitive).
    ASCII keywords must stand alone ("spa" does not match "space"); keywords in
    other scripts match anywhere, since those languages do not put spaces between words."""

    def __init__(self, keywords_csv=KEYWORDS_CSV):
        kw = pd.read_csv(keywords_csv, encoding="utf-8-sig")
        self.patterns = {}
        for label, g in kw.groupby("라벨"):
            parts = []
            for k in sorted(set(g["키워드"].astype(str).str.lower()), key=len, reverse=True):
                e = re.escape(k)
                parts.append(rf"(?<![a-z0-9]){e}(?![a-z0-9])" if k.isascii() else e)
            self.patterns[label] = re.compile("|".join(parts))

    def labels(self, text):
        """All labels found (service menus and 'medical'), in menu order."""
        t = str(text).lower()
        return [m for m in MENUS + ["medical"] if m in self.patterns and self.patterns[m].search(t)]


def detect_language(text):
    """langdetect code, or '' when it cannot tell. Seeded so reruns agree."""
    if len(text) < 4:
        return ""
    try:
        import langdetect
        langdetect.DetectorFactory.seed = 0
        return langdetect.detect(text)
    except Exception:
        return ""


def keep_comment(text, group):
    core = re.sub(r"[\W_]+", "", text)
    return len(core) >= 2 and len(text.strip()) >= 5 and group != "한국어"


# ---- API -------------------------------------------------------------------

def fetch_page(video_id, key, page_token=None, timeout=30):
    """One page of the newest top-level comments: ([(published_at, text)], next token).
    Returns ([], None) when comments are disabled or the video is gone."""
    params = {"part": "snippet", "videoId": video_id, "maxResults": 100, "order": "time",
              "textFormat": "plainText", "key": key}
    if page_token:
        params["pageToken"] = page_token
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if "quotaExceeded" in body or "dailyLimitExceeded" in body:
                raise QuotaExceeded from None
            if e.code in (403, 404):        # comments disabled, private or deleted video
                return [], None
            time.sleep(2 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(2 * (attempt + 1))
    else:
        return [], None
    rows = []
    for it in data.get("items", []):
        s = it["snippet"]["topLevelComment"]["snippet"]
        rows.append((s.get("publishedAt", ""), s.get("textDisplay", "").replace("\r", " ").replace("\n", " ")))
    return rows, data.get("nextPageToken")


# ---- collection ------------------------------------------------------------

def collect_new(video_ids, since, key, labeler, fetch=fetch_page, detect=detect_language,
                max_pages=MAX_PAGES):
    """Counts of comments published after `since` (ISO 8601, UTC).

    Returns (counts, stats). counts: language_group, menu, video_id, n for the menus the
    social evidence uses. Comment text is read here and not returned or stored."""
    tally, stats = {}, {"videos": 0, "api_calls": 0, "new_comments": 0, "kept": 0, "about_a_menu": 0}
    for vid in video_ids:
        stats["videos"] += 1
        token, pages = None, 0
        while pages < max_pages:
            rows, token = fetch(vid, key, token)
            pages += 1
            stats["api_calls"] += 1
            fresh = [(p, t) for p, t in rows if p > since]   # ISO 8601 UTC strings sort by time
            for _, text in fresh:
                stats["new_comments"] += 1
                group = LANGUAGE_GROUP.get(detect(text), OTHER_GROUP)
                if not keep_comment(text, group):
                    continue
                stats["kept"] += 1
                menus = [m for m in labeler.labels(text) if m in SOCIAL_MENUS]
                stats["about_a_menu"] += bool(menus)
                for m in menus:
                    tally[(group, m, vid)] = tally.get((group, m, vid), 0) + 1
            if not token or len(fresh) < len(rows) or not rows:   # reached comments older than `since`
                break
    counts = pd.DataFrame([(g, m, v, n) for (g, m, v), n in sorted(tally.items())],
                          columns=["language_group", "menu", "video_id", "n"])
    return counts, stats


def load_state(path=STATE_JSON):
    if Path(path).exists():
        return json.loads(Path(path).read_text(encoding="utf-8"))
    return {"last_run_utc": FIRST_SINCE, "runs": 0}


def save_state(state, path=STATE_JSON):
    Path(path).write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
