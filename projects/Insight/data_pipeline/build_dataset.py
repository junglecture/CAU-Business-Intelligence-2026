#!/usr/bin/env python3
"""Step 2 of the Data role: clean the collected comments, detect language, export the CSV.

Output (in --out, default data/):
  comments.csv          place, lang, published_at, text   <- the file the Method role reads
  comments_full.csv     same rows plus comment_id, video_id, pseudonymous author, likes, period, title
  summary_place_lang.csv  comment counts per place x language x period
  cleaning_log.json     how many rows each cleaning step removed (for the report)

Language is detected per comment, from the language the person wrote in (proposal slide 4),
never from the video or the search language.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
MENTION = re.compile(r"@[\w.\-]+")
# "𝘈G𝐔S𝙏𝑂𝐓𝐎", "𝐃O𝘙А7𝟳": casino spam spells its site name in math-alphabet letters to dodge filters
STYLIZED = re.compile(r"[\U0001D400-\U0001D7FF]")
ZERO_WIDTH = re.compile(r"[​-‏⁠﻿]")
HANGUL = re.compile(r"[가-힣ᄀ-ᇿ㄰-㆏]")
KANA = re.compile(r"[぀-ヿㇰ-ㇿｦ-ﾟ]")
HAN = re.compile(r"[㐀-䶿一-鿿豈-﫿]")
THAI = re.compile(r"[฀-๿]")

LATIN_LANGS = [
    "ENGLISH", "VIETNAMESE", "INDONESIAN", "TAGALOG", "SPANISH", "PORTUGUESE", "FRENCH",
    "GERMAN", "ITALIAN", "DUTCH", "TURKISH", "POLISH", "RUSSIAN", "ARABIC", "HINDI",
]
# Statistical detectors mislabel short informal English ("omg so good" -> Tagalog, "wow" -> Polish).
# When at least half the words of a Latin-script comment are common English words, it is English.
ENGLISH_WORDS = set("""
i im i'm me my mine you your youre you're u ur he she it its it's we our they their them this that
these those there here what when where who why how which is am are was were be been being do does did
done have has had having will would can could should shall may might must not dont don't didnt didn't
doesnt doesn't isnt isn't wasnt wasn't cant can't wont won't and or but so if then than too very
really just also only even still already yet again ever never always the an of to in on at for from
with without about into over under after before during since until by up down out off all any some
every each much many more most less few lot lots one two three first last next week month year day
days today tomorrow yesterday night time times go going went gone come came coming visit visited
visiting visiting want wanted wanna gonna gotta need see saw seen look looks looking looked know think
thought love loved loves like liked likes enjoy enjoyed try tried eat ate food place places city trip
travel travelled traveled tour seoul korea korean market street video videos vlog channel thanks thank
thx please pls nice good great best better amazing awesome beautiful pretty cute cool wow omg lol
lmao haha hahaha yes yeah yep yup ok okay sure wish hope miss soon definitely totally so much such
open closed close cash card price expensive cheap worth queue line wait long crowded busy people
someone anyone everyone guys girl boy friend friends family recommend recommended where's what's
that's there's here's let's how's who's watching watched watch made make makes making get got getting
take took taken stay stayed staying back home hotel area near far way thing things stuff because
""".split())
_detector = None
# Team decisions for the analysis (same values as method_pipeline.py):
# period 2 starts 2026-01-01, which gives both periods about the same number of comments,
# and a place x language cell needs at least 20 period-1 comments.
SPLIT_DATE = "2026-01-01"
MIN_COMMENTS = 20
SUPPLEMENT_TAG = "vi-p1"  # found_by tag written by collect_vi_supplement.py
CATEGORIES = {"1": "Film & Animation", "2": "Autos", "10": "Music", "15": "Pets & Animals", "17": "Sports",
              "19": "Travel & Events", "20": "Gaming", "22": "People & Blogs", "23": "Comedy",
              "24": "Entertainment", "25": "News & Politics", "26": "Howto & Style", "27": "Education",
              "28": "Science & Technology", "29": "Nonprofits"}


def detector():
    global _detector
    if _detector is None:
        from lingua import Language, LanguageDetectorBuilder
        langs = [getattr(Language, name) for name in LATIN_LANGS]
        _detector = (LanguageDetectorBuilder.from_languages(*langs)
                     .with_minimum_relative_distance(0.1).with_preloaded_language_models().build())
    return _detector


def clean_text(text):
    text = html.unescape(str(text))
    text = ZERO_WIDTH.sub("", unicodedata.normalize("NFC", text))
    text = MENTION.sub("@user", text)  # handles identify people; keep the text pseudonymous
    return re.sub(r"\s+", " ", text).strip()


def detect_by_script(text):
    """Scripts that decide the language on their own. Returns None when the text is mostly Latin
    (or another script) and needs the statistical detector."""
    letters = [c for c in text if unicodedata.category(c).startswith("L")]
    if len(letters) < 3:
        return "und"
    kana = sum(bool(KANA.match(c)) for c in letters)
    han = sum(bool(HAN.match(c)) for c in letters)
    hangul = sum(bool(HANGUL.match(c)) for c in letters)
    thai = sum(bool(THAI.match(c)) for c in letters)
    # one CJK or Hangul character carries about as much as 2-3 Latin letters
    cjk = kana + han + hangul
    kana, han, hangul = kana * 2.5, han * 2.5, hangul * 2.5
    n = len(letters) - cjk + kana + han + hangul
    # 0.3 rather than 0.5: Korean or Chinese comments often carry an English place name
    if kana and (kana + han) / n >= 0.3:
        return "ja"
    if hangul / n >= 0.3:
        return "ko"
    if han / n >= 0.3:
        return "zh"
    if thai / n >= 0.3:
        return "th"
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", text.casefold())
    if words and sum(w in ENGLISH_WORDS for w in words) / len(words) >= 0.5:
        return "en"
    return None


def detect_languages(texts):
    out = [detect_by_script(t) for t in texts]
    rest = [i for i, v in enumerate(out) if v is None]
    if rest:
        found = detector().detect_languages_in_parallel_of([URL.sub(" ", texts[i]) for i in rest])
        for i, lang in zip(rest, found):
            out[i] = lang.iso_code_639_1.name.lower() if lang is not None else "und"
    return out


def load_raw(raw):
    videos = json.loads((raw / "videos.json").read_text(encoding="utf-8"))
    rows = []
    for path in sorted((raw / "comments").glob("*.jsonl")):
        with open(path, encoding="utf-8") as f:
            rows.extend(json.loads(line) for line in f if line.strip())
    comments = pd.DataFrame(rows, columns=["comment_id", "video_id", "author_channel_id", "published_at",
                                           "text", "like_count", "reply_count"])
    category = {}  # YouTube category of each video, read back from the cached videos.list answers
    for path in (raw / "cache" / "videos").glob("*.json"):
        for item in json.loads(path.read_text(encoding="utf-8")).get("items", []):
            category[item["id"]] = CATEGORIES.get(item.get("snippet", {}).get("categoryId"), "Other")
    vids = pd.DataFrame([
        {"video_id": k, "place": v.get("place"), "channel_id": v.get("channel_id", ""),
         "video_title": v.get("title", ""), "status": v.get("status"), "category": category.get(k, ""),
         # found only by collect_vi_supplement.py (every tag is "<place>|vi-p1")
         "vi_supplement_only": bool(v.get("found_by")) and all(
             t.endswith(f"|{SUPPLEMENT_TAG}") for t in v.get("found_by", []))}
        for k, v in videos.items()
    ], columns=["video_id", "place", "channel_id", "video_title", "status", "category", "vi_supplement_only"])
    return comments, vids


def load_exclusions(path):
    """Title rules for videos that name a place but are not about visiting it (a drama, a game, ...)."""
    if not path or not Path(path).exists():
        return []
    rules = pd.read_csv(path, encoding="utf-8-sig", dtype=str).fillna("")
    return [(r.place.strip(), re.compile(r.pattern, re.I), r.reason) for r in rules.itertuples()]


def excluded_reason(place, title, rules):
    for rule_place, rx, reason in rules:
        if rule_place in ("*", place) and rx.search(title or ""):
            return reason
    return ""


def build(raw, out, start, end, split, keep_links=False, salt="buzz-vs-intent", exclude=None,
          supplement_all_langs=False):
    raw, out = Path(raw), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    comments, vids = load_raw(raw)
    log = {"videos_seen": int(len(vids)),
           "videos_by_status": vids["status"].value_counts().to_dict() if len(vids) else {},
           "steps": []}

    def step(name, df):
        log["steps"].append({"step": name, "rows": int(len(df))})
        return df

    df = step("raw top-level comments", comments)
    df = step("duplicate comment ids removed", df.drop_duplicates("comment_id"))
    df = df.merge(vids[vids["status"] == "ok"][["video_id", "place", "channel_id", "video_title", "category"]],
                  on="video_id", how="inner")
    df = step("video has exactly one place in its title", df)
    rules = load_exclusions(exclude)
    if rules:
        reason = df[["place", "video_title"]].drop_duplicates().assign(
            why=lambda t: [excluded_reason(p, ti, rules) for p, ti in zip(t["place"], t["video_title"])])
        df = df.merge(reason, on=["place", "video_title"], how="left")
        dropped = df[df["why"] != ""]
        log["excluded_videos"] = (dropped.groupby(["why", "place", "video_title"]).size().rename("comments")
                                  .reset_index().sort_values("comments", ascending=False).to_dict("records"))
        df = step("off-topic videos removed (exclude_titles.csv: dramas, games, idol shows, disaster news)",
                  df[df["why"] == ""].drop(columns="why"))
    df = step("comments by the video's own channel removed",
              df[df["author_channel_id"].fillna("") != df["channel_id"].fillna("")])

    df = df.assign(text=df["text"].map(clean_text))
    df = step("empty comments removed", df[df["text"].str.len() > 0])
    if not keep_links:
        df = step("comments with links removed (spam, self-promotion)", df[~df["text"].str.contains(URL)])
    df = step("gambling spam written in stylized letters removed", df[~df["text"].str.contains(STYLIZED)])

    ts = pd.to_datetime(df["published_at"], utc=True, errors="coerce")
    df = df.assign(published_at=ts.dt.strftime("%Y-%m-%d"))
    df = step("inside the study window", df[(df["published_at"] >= start) & (df["published_at"] <= end)])

    df = df.assign(author=df["author_channel_id"].fillna("").map(
        lambda a: hashlib.sha256((salt + a).encode()).hexdigest()[:12] if a else ""))
    key = df["text"].str.casefold()
    df = df.assign(_k=key).sort_values("published_at")
    dup = df["author"].ne("") & df.duplicated(["author", "_k"])
    df = step("same author posting the same text again removed", df[~dup].drop(columns="_k"))

    df = df.assign(lang=detect_languages(df["text"].tolist()))
    log["undetermined_language"] = int((df["lang"] == "und").sum())
    df = step("language could be detected", df[df["lang"] != "und"])

    # The Vietnamese supplement exists to deepen the Vietnamese sample only. Its search returns many
    # videos that are not Vietnamese; keeping their other-language comments would give en/ko/... an
    # extra, differently drawn sample. So from videos only the supplement found, keep Vietnamese.
    supp_ids = set(vids.loc[vids["vi_supplement_only"], "video_id"])
    in_supp = df["video_id"].isin(supp_ids)
    if in_supp.any():
        if not supplement_all_langs:
            df = step("Vietnamese supplement videos: comments in other languages removed",
                      df[~in_supp | (df["lang"] == "vi")])
            in_supp = df["video_id"].isin(supp_ids)
        log["vi_supplement"] = {
            "videos_with_comments": int(df.loc[in_supp, "video_id"].nunique()),
            "comments_kept": int(in_supp.sum()),
            "vietnamese_comments_kept": int((in_supp & (df["lang"] == "vi")).sum()),
            "other_languages_kept": bool(supplement_all_langs),
        }

    df = df.assign(period=(df["published_at"] >= split).map({False: 1, True: 2}))
    df = df.sort_values(["place", "published_at", "comment_id"]).reset_index(drop=True)

    df[["place", "lang", "published_at", "text"]].to_csv(out / "comments.csv", index=False, encoding="utf-8-sig")
    df[["comment_id", "video_id", "place", "lang", "published_at", "period", "text", "author",
        "like_count", "reply_count", "video_title", "category"]].to_csv(out / "comments_full.csv", index=False,
                                                                       encoding="utf-8-sig")

    summary = (df.groupby(["place", "lang", "period"]).size().unstack("period", fill_value=0)
               .reindex(columns=[1, 2], fill_value=0).rename(columns={1: "n_period1", 2: "n_period2"})
               .reset_index())
    summary["total"] = summary["n_period1"] + summary["n_period2"]
    summary["usable_for_method"] = summary["n_period1"] >= MIN_COMMENTS
    per_video = df.groupby(["place", "lang", "video_id"]).size()
    top = (per_video.groupby(["place", "lang"]).max() / per_video.groupby(["place", "lang"]).sum())
    summary = summary.merge(top.rename("largest_video_share").round(3).reset_index(), on=["place", "lang"])
    summary.sort_values(["place", "total"], ascending=[True, False]).to_csv(
        out / "summary_place_lang.csv", index=False, encoding="utf-8-sig")

    log.update({
        "window": [start, end], "split_date": split, "final_rows": int(len(df)),
        "places": int(df["place"].nunique()), "videos_used": int(df["video_id"].nunique()),
        "comments_by_lang": df["lang"].value_counts().to_dict(),
        "comments_by_category": df["category"].value_counts().to_dict(),
        "place_lang_cells_usable": int(summary["usable_for_method"].sum()),
    })
    (out / "cleaning_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    return df, summary, log


def midpoint(start, end):
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    return (a + (b - a) / 2 + dt.timedelta(days=1)).isoformat()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--out", default="data")
    ap.add_argument("--start", default=None, help="default: the window collect.py used")
    ap.add_argument("--end", default=None)
    ap.add_argument("--split", default=SPLIT_DATE, help=f"first day of period 2 (default: {SPLIT_DATE})")
    ap.add_argument("--keep-links", action="store_true")
    ap.add_argument("--supplement-all-langs", action="store_true",
                    help="keep every language from videos found only by collect_vi_supplement.py "
                         "(default: Vietnamese only)")
    ap.add_argument("--exclude", default="exclude_titles.csv", help="title rules for off-topic videos ('' to skip)")
    args = ap.parse_args(argv)
    cfg_path = Path(args.raw) / "run_config.json"
    cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    start = args.start or cfg.get("start", "2024-11-01")
    end = args.end or cfg.get("end", "2026-10-31")
    split = args.split or midpoint(start, end)
    df, summary, log = build(args.raw, args.out, start, end, split, args.keep_links, exclude=args.exclude,
                             supplement_all_langs=args.supplement_all_langs)

    print("Cleaning steps:")
    for s in log["steps"]:
        print(f"  {s['rows']:>8,}  {s['step']}")
    print(f"\n{log['final_rows']:,} comments, {log['places']} places, {log['videos_used']} videos, "
          f"window {start} to {end}, period 2 starts {split}")
    print("By language:", ", ".join(f"{k} {v:,}" for k, v in log["comments_by_lang"].items()))
    print(f"Place x language cells with >= {MIN_COMMENTS} comments in period 1: {log['place_lang_cells_usable']}")
    if log.get("excluded_videos"):
        print(f"Off-topic videos removed: {len(log['excluded_videos'])} (list in cleaning_log.json)")
    if log.get("vi_supplement"):
        s = log["vi_supplement"]
        print(f"Vietnamese supplement: {s['vietnamese_comments_kept']:,} Vietnamese comments from "
              f"{s['videos_with_comments']} videos" + ("" if not s["other_languages_kept"]
                                                       else f" ({s['comments_kept']:,} comments in all languages)"))
    print(f"\nWrote {Path(args.out) / 'comments.csv'} (place, lang, published_at, text)")


if __name__ == "__main__":
    main()
