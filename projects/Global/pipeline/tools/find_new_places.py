"""List names people mention often that are NOT in places_seed.csv yet - to grow the place list.

Looks for:  English capitalised phrases  ("Gentle Monster", "Cafe Knotted", "Olive Young")
            Japanese katakana words      ("ロンドンベーグル", "ムシンサ")
            Korean words in any comment   ("성수", "노티드")
and skips anything already covered by an alias.

Run (after importing or cleaning comments):
  python tools/find_new_places.py
Output: data/out/new_place_candidates.csv  (name, script, mentions, en, ja, example)
Copy real places into places_seed.csv with their EN/JA/KO names and aliases.
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

EN_PHRASE = re.compile(r"\b(?:[A-Z][a-zA-Z'&]+(?:\s+(?:[A-Z][a-zA-Z'&]+|[0-9]+))*)\b")
KATAKANA = re.compile(r"[゠-ヿー]{3,}")
HANGUL = re.compile(r"[가-힣]{2,}")
STOP = {"I", "I'm", "I've", "It", "The", "This", "That", "We", "You", "My", "So", "And", "But", "If",
        "Thank", "Thanks", "Thank You", "Love", "Wow", "Omg", "OMG", "Lol", "Hi", "Hello", "Yes", "No",
        "Korea", "Korean", "Seoul", "Japan", "Japanese", "Tokyo", "Busan", "Jeju", "YouTube", "Vlog",
        "Please", "Great", "Nice", "Beautiful", "Amazing", "What", "Where", "When", "How", "Why", "Is",
        "Are", "Do", "Can", "Have", "Also", "Just", "Oh", "Hope", "Good", "Best", "Is It", "Me", "He",
        "She", "They", "Our", "Your", "Its", "In", "On", "At", "For", "To", "Of", "A", "An", "Us", "USA",
        "America", "English", "K", "KPOP", "Kpop", "BTS", "Day", "Today", "Video", "Videos", "Monday", "Mondays", "Tuesday", "Wednesday", "Thursday", "Friday",
        "Saturday", "Sunday", "January", "February", "March", "April", "May", "June", "July", "August",
        "September", "October", "November", "December"}
KATA_STOP = {"ソウル", "カフェ", "コスメ", "スキンケア", "ショッピング", "ファッション", "チャンネル", "コメント",
             "ブイログ", "ありがとうございます", "カメラ", "メニュー", "スタッフ", "ホテル", "タクシー", "スタバ", "メイク", "パック", "クリーム"}


def main():
    with open(C.ROOT / "places_seed.csv", encoding="utf-8") as f:
        aliases = set()
        for r in csv.DictReader(f):
            for col in ("aliases", "brand_aliases", "name_en", "name_ja", "name_ko"):
                aliases |= {a.strip().lower() for a in r[col].split("|") if a.strip()}

    counts, by_lang, example = Counter(), defaultdict(Counter), {}
    with open(C.CLEAN / "comments_clean.csv", encoding="utf-8") as f:
        for c in csv.DictReader(f):
            if c["category_hint"] not in C.CATEGORIES + ["general"]:
                continue
            t = c["text"]
            found = set()
            if c["lang"] == "en":
                for m in EN_PHRASE.finditer(t):
                    name = m.group().strip()
                    before = t[:m.start()].rstrip()
                    # a single capitalised word at the start of a sentence is usually just grammar
                    if " " not in name and (not before or before[-1] in ".!?\"'(:"):
                        continue
                    found.add(("en", name))
            found |= {("ja", m) for m in KATAKANA.findall(t)}
            found |= {("ko", m) for m in HANGUL.findall(t)}
            for script, name in found:
                if name in STOP or name in KATA_STOP or len(name) < 3:
                    continue
                low = name.lower()
                if any(low in a or a in low for a in aliases if len(a) >= 3):
                    continue
                counts[(script, name)] += 1
                by_lang[(script, name)][c["lang"]] += 1
                example.setdefault((script, name), t[:140])

    rows = [{"name": n, "script": s, "mentions": k, "en": by_lang[(s, n)]["en"], "ja": by_lang[(s, n)]["ja"],
             "example": example[(s, n)]} for (s, n), k in counts.most_common(150) if k >= 3]
    dst = C.OUT / "new_place_candidates.csv"
    with open(dst, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["name", "script", "mentions", "en", "ja", "example"])
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} frequent names not in the place list -> {dst}")
    for r in rows[:25]:
        print(f"  {r['mentions']:4d}  {r['name']}")


if __name__ == "__main__":
    main()
