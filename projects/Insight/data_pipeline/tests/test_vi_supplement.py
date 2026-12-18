"""Offline test of collect_vi_supplement.py against a fake YouTube API (no key, no network).

    python tests/test_vi_supplement.py
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import build_dataset  # noqa: E402
import collect  # noqa: E402
import collect_vi_supplement as sup  # noqa: E402

VIDEOS = {
    "v_old": ("Gwangjang Market street food tour", "ch1", "2025-03-01", 5),
    "v_new": ("Chợ Gwangjang ăn gì? Review đồ ăn", "ch2", "2025-04-01", 3),
    "v_none": ("Du lịch Seoul 5 ngày", "ch3", "2025-05-01", 9),
}
COMMENTS = {
    "v_old": [("o1", "2025-06-01", "great video")],
    "v_new": [("n1", "2026-01-10", "Mình đã đi rồi, rất đông"),
              ("n2", "2025-05-02", "Tháng sau mình sẽ đi, có cần tiền mặt không?"),
              ("n4", "2025-06-01", "so pretty, I want to go there next month"),
              ("n3", "2024-10-01", "before the window")],
}


class Resp:
    def __init__(self, status, body):
        self.status_code, self._body = status, body

    def json(self):
        return self._body


class FakeSession:
    def __init__(self):
        self.calls, self.searches = [], []

    def get(self, url, params, timeout):
        endpoint = url.rsplit("/", 1)[1]
        self.calls.append(endpoint)
        if endpoint == "search":
            self.searches.append(dict(params))
            p1_only = params["publishedBefore"].startswith("2025-10-31")
            ids = ["v_old", "v_new", "v_none"] if p1_only else ["v_old"]
            return Resp(200, {"items": [{"id": {"videoId": v}} for v in ids]})
        if endpoint == "videos":
            items = [{"id": v, "snippet": {"title": VIDEOS[v][0], "channelId": VIDEOS[v][1],
                                           "publishedAt": VIDEOS[v][2] + "T00:00:00Z"},
                      "statistics": {"commentCount": str(VIDEOS[v][3])}} for v in params["id"].split(",")]
            return Resp(200, {"items": items})
        if endpoint == "commentThreads":
            vid = params["videoId"]
            items = [{"snippet": {"totalReplyCount": 0, "topLevelComment": {"id": cid, "snippet": {
                "textOriginal": text, "publishedAt": day + "T09:00:00Z", "likeCount": 0,
                "authorChannelId": {"value": "UC" + cid}}}}} for cid, day, text in COMMENTS[vid]]
            return Resp(200, {"items": items})
        raise AssertionError(endpoint)


def main():
    collect.RETRY_BASE = 0
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw"
        places = str(HERE / "places.csv")
        session = FakeSession()
        # the main collection, as collect.py runs it
        assert collect.main(["--places", places, "--raw", str(raw), "--only", "Gwangjang Market",
                             "--langs", "vi"], session=session) is True
        before = json.loads((raw / "videos.json").read_text())
        assert set(before) == {"v_old"}

        # --plan makes no API calls
        n_calls = len(session.calls)
        sup.main(["--raw", str(raw), "--only", "Gwangjang Market", "--plan"])
        assert len(session.calls) == n_calls

        # search limit reached: stops cleanly, nothing lost
        assert sup.main(["--raw", str(raw), "--only", "Gwangjang Market", "--daily-searches", "1"],
                        session=session) is False

        assert sup.main(["--raw", str(raw), "--only", "Gwangjang Market"], session=session) is True
        s = session.searches[-1]
        assert s["publishedAfter"] == "2024-11-01T00:00:00Z", s
        assert s["publishedBefore"] == "2025-10-31T23:59:59Z", s
        assert s["relevanceLanguage"] == "vi" and s["q"] == "Chợ Gwangjang" and s["order"] == "relevance"

        videos = json.loads((raw / "videos.json").read_text())
        assert videos["v_new"]["status"] == "ok" and videos["v_new"]["place"] == "Gwangjang Market"
        assert videos["v_new"]["found_by"] == ["Gwangjang Market|vi-p1"]
        assert videos["v_none"]["status"] == "no_place_in_title"
        assert videos["v_old"]["found_by"] == ["Gwangjang Market|vi", "Gwangjang Market|vi-p1"]
        assert (raw / "videos.before_vi_supplement.json").exists()
        assert json.loads((raw / "videos.before_vi_supplement.json").read_text()) == before

        lines = (raw / "comments" / "v_new.jsonl").read_text(encoding="utf-8").splitlines()
        ids = [json.loads(x)["comment_id"] for x in lines]
        assert ids == ["n1", "n2", "n4"], ids  # same comment window as collect.py: n3 is before it
        assert session.calls.count("commentThreads") == 2  # v_old once (main run), v_new once

        # running again requests nothing new: everything is cached
        n_calls = len(session.calls)
        assert sup.main(["--raw", str(raw), "--only", "Gwangjang Market"], session=session) is True
        assert len(session.calls) == n_calls

        try:
            import lingua  # noqa: F401
        except ImportError:
            print("lingua not installed: build_dataset part skipped")
        else:
            out = Path(tmp) / "out"
            df, _, log = build_dataset.build(raw, out, "2024-11-01", "2026-10-31", "2025-11-01")
            got = dict(zip(df["comment_id"], df["lang"]))
            # v_old (main search) keeps every language; v_new (supplement only) keeps Vietnamese only
            assert got == {"o1": "en", "n1": "vi", "n2": "vi"}, got
            assert log["vi_supplement"]["vietnamese_comments_kept"] == 2
            df2, _, _ = build_dataset.build(raw, out, "2024-11-01", "2026-10-31", "2025-11-01",
                                            supplement_all_langs=True)
            assert set(df2["comment_id"]) == {"o1", "n1", "n2", "n4"}
        print("all vi supplement checks passed")


if __name__ == "__main__":
    main()
