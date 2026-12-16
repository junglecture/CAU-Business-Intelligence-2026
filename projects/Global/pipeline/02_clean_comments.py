"""clean the raw comments and detect their language.

Input : data/raw/comments.jsonl
Output: data/clean/comments_clean.csv   (only English and Japanese comments)
        data/clean/cleaning_report.txt  (counts for the slides / report)

Language rule (no extra packages needed, and reliable for EN vs JA):
  * any hiragana or katakana                -> ja
  * mostly Hangul                           -> ko   (dropped)
  * only hanzi, no katakana/hiragana        -> ch?  (dropped)
  * mostly Latin letters                    -> en
  * anything else                           -> other (dropped)
"""
import csv
import json
import re
import unicodedata
from collections import Counter

import config as C

KANA = re.compile(r"[぀-ヿ]")
HANGUL = re.compile(r"[가-힯]")
HAN = re.compile(r"[一-鿿]")
LATIN = re.compile(r"[A-Za-z]")
URL = re.compile(r"https?://\S+|www\.\S+")
TIMESTAMP = re.compile(r"\b\d{1,2}:\d{2}(:\d{2})?\b")
SPAM = re.compile(
    r"(subscribe to my|check (out )?my channel|sub4sub|whatsapp|telegram|t\.me/|"
    r"チャンネル登録お願いします|crypto|bitcoin|investment)", re.I)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = URL.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def detect_lang(text):
    kana, hangul = len(KANA.findall(text)), len(HANGUL.findall(text))
    han, latin = len(HAN.findall(text)), len(LATIN.findall(text))
    letters = kana + hangul + han + latin
    if letters == 0:
        return "other"
    if kana > 0 and kana + han >= hangul:
        return "ja"
    if hangul / letters > 0.4:
        return "ko"
    if han / letters > 0.4:
        return "zh?"
    if latin / letters > 0.7:
        return "en"
    return "other"


def main():
    src = C.RAW / "comments.jsonl"
    stats, by_lang, by_lang_cat = Counter(), Counter(), Counter()
    seen_ids, seen_text = set(), set()
    out_rows = []

    with open(src, encoding="utf-8") as f:
        for line in f:
            stats["raw"] += 1
            c = json.loads(line)
            if c["comment_id"] in seen_ids:
                stats["dup_id"] += 1; continue
            seen_ids.add(c["comment_id"])

            text = normalize(c.get("text", ""))
            core = TIMESTAMP.sub("", text)
            letters = len(re.findall(r"\w", core))
            if letters < 4:
                stats["too_short_or_emoji"] += 1; continue
            if SPAM.search(text):
                stats["spam"] += 1; continue
            key = text.lower()
            if key in seen_text:
                stats["dup_text"] += 1; continue
            seen_text.add(key)

            lang = detect_lang(text)
            if lang not in C.LANGS:
                stats[f"lang_{lang}"] += 1; continue

            by_lang[lang] += 1
            by_lang_cat[(lang, c["category_hint"])] += 1
            out_rows.append({
                "comment_id": c["comment_id"], "video_id": c["video_id"], "lang": lang,
                "query_lang": c["query_lang"], "category_hint": c["category_hint"],
                "query": c["query"], "text": text, "like_count": c.get("like_count", 0),
                "published_at": c.get("published_at", ""), "retrieved_at": c.get("retrieved_at", ""),
                "platform": c.get("platform", "youtube"),
            })

    dst = C.CLEAN / "comments_clean.csv"
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()) if out_rows else ["comment_id"])
        w.writeheader(); w.writerows(out_rows)

    lines = [f"Raw comments: {stats['raw']}", f"Kept: {len(out_rows)}", "", "Removed:"]
    lines += [f"  {k}: {v}" for k, v in sorted(stats.items()) if k != "raw"]
    lines += ["", "Kept by language:"] + [f"  {k}: {v}" for k, v in sorted(by_lang.items())]
    lines += ["", "Kept by language x category (from search query):"]
    lines += [f"  {l}/{c}: {v}" for (l, c), v in sorted(by_lang_cat.items())]
    report = "\n".join(lines)
    (C.CLEAN / "cleaning_report.txt").write_text(report, encoding="utf-8")
    print(report)
    print(f"\nWrote {dst}")


if __name__ == "__main__":
    main()
