"""Offline test: runs collect.py and build_dataset.py against a fake YouTube API.

    python tests/test_offline.py
"""
import json
import sys
import tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import build_dataset  # noqa: E402
import collect  # noqa: E402

VIDEOS = {
    "v_gj": ("Gwangjang Market street food tour", "ch_gj", 120),
    "v_gj_zh": ("首尔vlog｜广藏市场吃到撑", "ch_zh", 40),
    "v_multi": ("Seoul vlog: Myeongdong, Hongdae and Gyeongbokgung", "ch_m", 300),
    "v_none": ("Top 10 things to do in Korea", "ch_n", 500),
    "v_off": ("Myeongdong night market", "ch_off", None),
    "v_blocked": ("Lotte World Tower Seoul Sky", "ch_b", 10),
    "v_fail": ("Starfield Library at COEX", "ch_f", 25),
}
FAILING = {("v_fail", None), ("v_gj_zh", "zp2")}  # YouTube answers 400 processingFailure


def comment(cid, day, text, author="UCa", vid="v_gj"):
    return {"snippet": {"totalReplyCount": 0, "topLevelComment": {"id": cid, "snippet": {
        "videoId": vid, "textOriginal": text, "textDisplay": text, "publishedAt": f"{day}T10:00:00Z",
        "likeCount": 1, "authorChannelId": {"value": author}}}}}


PAGES = {
    ("v_gj", None): {"nextPageToken": "p2", "items": [
        comment("c1", "2026-12-01", "after the window, dropped"),
        comment("c2", "2026-10-20", "going next month, is it cash only?", "UC1"),
        comment("c3", "2026-09-01", "Thanks for watching! more at https://example.com", "ch_gj"),
        comment("c4", "2026-08-01", "check my channel www.spam.example", "UC2"),
        comment("c5", "2026-07-01", "I went last week, the bindaetteok was amazing", "UC3"),
        comment("c6", "2026-06-01", "😍😍😍", "UC4"),
    ]},
    ("v_gj", "p2"): {"nextPageToken": "p3", "items": [
        comment("c7", "2025-12-01", "so pretty!!", "UC5"),
        comment("c8", "2025-11-30", "so pretty!!", "UC5"),
        comment("c9", "2025-03-01", "Mình sẽ đi vào tháng sau, có phải trả tiền mặt không?", "UC6"),
        comment("c10", "2025-02-01", "@SomeHandle 어제 다녀왔는데 줄이 너무 길었어요", "UC7"),
        comment("c11", "2024-10-01", "before the window: paging stops here", "UC8"),
    ]},
    ("v_gj", "p3"): {"items": [comment("c12", "2024-09-01", "never fetched", "UC9")]},
    ("v_gj_zh", None): {"nextPageToken": "zp2", "items": [
        comment("z1", "2026-01-05", "我下个月去，需要提前预约吗？", "UCz1", "v_gj_zh"),
        comment("z2", "2025-01-05", "先週行ってきました、とても混んでいた", "UCz2", "v_gj_zh"),
    ]},
}


class Resp:
    def __init__(self, status, body):
        self.status_code, self._body = status, body

    def json(self):
        return self._body


class FakeSession:
    def __init__(self):
        self.calls = []

    def get(self, url, params, timeout):
        endpoint = url.rsplit("/", 1)[1]
        self.calls.append(endpoint)
        if endpoint == "search":
            ids = list(VIDEOS) if params["relevanceLanguage"] == "en" else ["v_gj_zh"]
            return Resp(200, {"items": [{"id": {"kind": "youtube#video", "videoId": v}} for v in ids]})
        if endpoint == "videos":
            items = []
            for vid in params["id"].split(","):
                title, ch, count = VIDEOS[vid]
                stats = {} if count is None else {"commentCount": str(count)}
                items.append({"id": vid, "snippet": {"title": title, "channelId": ch,
                                                      "publishedAt": "2025-01-01T00:00:00Z"},
                              "statistics": stats})
            return Resp(200, {"items": items})
        if endpoint == "commentThreads":
            if (params["videoId"], params.get("pageToken")) in FAILING:
                return Resp(400, {"error": {"code": 400, "message": "The API server failed",
                                            "errors": [{"reason": "processingFailure"}]}})
            if params["videoId"] == "v_blocked":
                return Resp(403, {"error": {"code": 403, "message": "disabled",
                                            "errors": [{"reason": "commentsDisabled"}]}})
            return Resp(200, PAGES[(params["videoId"], params.get("pageToken"))])
        raise AssertionError(endpoint)


def main():
    collect.RETRY_BASE = 0
    with tempfile.TemporaryDirectory() as tmp:
        raw, out = Path(tmp) / "raw", Path(tmp) / "out"
        common = ["--places", str(HERE / "places.csv"), "--raw", str(raw), "--only", "Gwangjang Market",
                  "--langs", "en,zh"]
        session = FakeSession()
        # one search allowed today: the second search stops the run cleanly, nothing lost
        assert collect.main(common + ["--daily-searches", "1"], session=session) is False
        assert session.calls == ["search"]
        assert collect.main(common + ["--daily-budget", "9500"], session=session) is True
        assert session.calls.count("search") == 2, "cached search must not be requested again"
        assert "p3" not in json.dumps(session.calls)

        videos = json.loads((raw / "videos.json").read_text())
        status = {k: v["status"] for k, v in videos.items()}
        assert status["v_gj"] == "ok" and status["v_gj_zh"] == "ok"
        assert status["v_multi"] == "several_places_in_title"
        assert status["v_none"] == "no_place_in_title"
        assert status["v_off"] == "comments_disabled"
        assert status["v_blocked"].startswith("skipped:commentsDisabled")
        assert status["v_fail"] == "skipped:processingFailure", status["v_fail"]
        assert status["v_gj_zh"] == "ok" and videos["v_gj_zh"]["note"] == "partial:processingFailure"

        df, summary, log = build_dataset.build(raw, out, "2024-11-01", "2026-10-31", "2025-11-01")
        csv = pd.read_csv(out / "comments.csv")
        assert list(csv.columns) == ["place", "lang", "published_at", "text"]
        assert csv["published_at"].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()
        assert set(csv["place"]) == {"Gwangjang Market"}
        got = dict(zip(df["comment_id"], df["lang"]))
        assert got == {"c2": "en", "c5": "en", "c8": "en", "c9": "vi", "c10": "ko", "z1": "zh", "z2": "ja"}, got
        assert "@user" in df.loc[df["comment_id"] == "c10", "text"].item()
        periods = dict(zip(df["comment_id"], df["period"]))
        assert periods["c9"] == 1 and periods["c8"] == 2
        print(csv.to_string(index=False))
        print("\nall offline checks passed")


if __name__ == "__main__":
    main()
