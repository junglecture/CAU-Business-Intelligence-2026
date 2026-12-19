import json
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kbrec.collect import KeywordLabeler, collect_new, keep_comment  # noqa: E402
from kbrec.data import MENUS  # noqa: E402
from kbrec.social import (BASELINE, LABELED_CSV, VIDEO_TABLE, append_period,  # noqa: E402
                          language_menu_table, load_video_table)


def test_keyword_labels():
    lab = KeywordLabeler()
    assert lab.labels("I want to try a head spa in Seoul") == ["spa"]
    assert lab.labels("so much space in this salon lobby") == []        # "spa" inside "space" is not a match
    assert lab.labels("Loved the HAIRCUT, and the head spa after") == ["hair", "spa"]
    assert lab.labels("彼女かわいい") == []
    assert set(lab.patterns) == set(MENUS) | {"medical"}


def test_keyword_rules_reproduce_the_first_collection():
    if not Path(LABELED_CSV).exists():
        return  # raw comments are not in the repository
    d = pd.read_csv(LABELED_CSV, encoding="utf-8-sig", usecols=["댓글", "label_v2"], low_memory=False)
    lab = KeywordLabeler()
    pred = d["댓글"].map(lambda t: "|".join(lab.labels(t)) or "none")
    same = pred.map(lambda x: set(x.split("|"))) == d["label_v2"].fillna("none").map(lambda x: set(x.split("|")))
    assert same.mean() > 0.995, same.mean()


def _fake_fetch(pages):
    calls = []

    def fetch(video_id, key, token=None):
        calls.append((video_id, token))
        rows = pages.get(video_id, [[]])
        i = int(token or 0)
        return rows[i], (str(i + 1) if i + 1 < len(rows) else None)
    return fetch, calls


def test_collect_counts_only_new_comments_and_keeps_no_text():
    since = "2026-12-01T00:00:00Z"
    pages = {
        "v1": [[("2026-12-03T10:00:00Z", "I want to try a head spa in Seoul"),       # new, spa
                ("2026-12-02T10:00:00Z", "this haircut is amazing, head spa too"),   # new, hair + spa
                ("2026-11-30T10:00:00Z", "head spa was great")],                      # older than `since`
               [("2026-11-01T00:00:00Z", "head spa again")]],                         # never requested
        "v2": [[("2026-12-05T00:00:00Z", "네일 너무 예뻐요 nail art"),                    # Korean: dropped
                ("2026-12-05T01:00:00Z", "ok"),                                       # too short
                ("2026-12-05T02:00:00Z", "love the gel nail art here")]],
        "v3": [[]],                                                                   # comments disabled
    }
    fetch, calls = _fake_fetch(pages)
    detect = lambda t: "ko" if "예뻐요" in t else "en"
    counts, stats = collect_new(["v1", "v2", "v3"], since, "KEY", KeywordLabeler(), fetch=fetch, detect=detect)
    assert list(counts.columns) == ["language_group", "menu", "video_id", "n"]      # counts only, no text
    got = {(r.menu, r.video_id): r.n for r in counts.itertuples()}
    assert got == {("hair", "v1"): 1, ("spa", "v1"): 2, ("nail", "v2"): 1}
    assert set(counts["language_group"]) == {"영어"}
    assert calls == [("v1", None), ("v2", None), ("v3", None)]                     # stopped at the old comment
    assert stats == {"videos": 3, "api_calls": 3, "new_comments": 5, "kept": 3, "about_a_menu": 3}


def test_collect_pages_until_old_comments_or_the_page_limit():
    new = [("2026-12-0%dT00:00:00Z" % d, "nice haircut") for d in (9, 8, 7)]
    fetch, calls = _fake_fetch({"v": [new, new, new, new]})
    counts, stats = collect_new(["v"], "2026-12-01T00:00:00Z", "KEY", KeywordLabeler(), fetch=fetch,
                                detect=lambda t: "en", max_pages=3)
    assert stats["api_calls"] == 3 and int(counts["n"].sum()) == 9


def test_cleaning_rules():
    assert keep_comment("love this salon", "영어")
    assert not keep_comment("😍😍😍", "기타·판별불가")
    assert not keep_comment("nice", "영어")
    assert not keep_comment("머리 예쁘다 진짜", "한국어")


def test_periods_accumulate_and_a_rerun_does_not_double_count():
    with tempfile.TemporaryDirectory() as d:
        base = pd.DataFrame({"period": BASELINE, "language_group": "영어", "menu": ["spa", "spa"],
                             "video_id": ["a", "b"], "n": [10, 10]})
        base.to_csv(Path(d) / VIDEO_TABLE, index=False, encoding="utf-8-sig")
        day = pd.DataFrame({"language_group": ["영어"], "menu": ["spa"], "video_id": ["a"], "n": [5]})
        append_period(day, "2026-12-11", d)
        append_period(day, "2026-12-11", d)                       # same day again
        t = language_menu_table(load_video_table(d)).iloc[0]
        assert t["n"] == 25 and abs(t["n_eff"] - 25 ** 2 / (15 ** 2 + 10 ** 2)) < 1e-9
        append_period(day, "2026-12-12", d)
        assert language_menu_table(load_video_table(d)).iloc[0]["n"] == 30
        assert set(load_video_table(d)["period"]) == {BASELINE, "2026-12-11", "2026-12-12"}


def test_serving_file_has_orders_but_no_service_numbers():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import export_serving
    payload = export_serving.build()
    text = json.dumps(payload, ensure_ascii=False)
    assert "exp_share" not in text and "score" not in text and "click" not in text
    assert len(payload["by_country"]) == 26 and payload["default"] == payload["default"][:3]
    jp = payload["by_country"]["JPN"]
    for model in payload["models"]:
        assert len(jp[model]["top"]) == 3 and sorted(jp[model]["order"]) == sorted(MENUS)
        assert jp[model]["top"] == jp[model]["order"][:3]
    assert "youtube_lift" in jp and "youtube_lift" not in payload["by_country"]["KAZ"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
