"""Make a SYNTHETIC comment file for the mock demo and for testing the pipeline.

Nothing here is real data: comments are generated from templates, and the
language preferences below are invented so the demo shows how different
languages can lead to different routes. The website shows a "Demo data"
banner whenever data.json comes from this file.

Run (from the kit folder):
  TRIPSIGNAL_DATA=demo_data python tools/make_demo_comments.py
  TRIPSIGNAL_DATA=demo_data python 02_clean_comments.py
  TRIPSIGNAL_DATA=demo_data python 03_build_places.py
  TRIPSIGNAL_DATA=demo_data python 04_match_and_score.py --demo
(Windows PowerShell: $env:TRIPSIGNAL_DATA="demo_data" before the commands)
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

random.seed(42)

# Invented preferences, only to make the demo routes differ by language.
FAVOURITES = {
    "en": {"fritz_dohwa", "anthracite_hapjeong", "onion_anguk", "starbucks_gyeongdong", "yeonnamdong",
           "musinsa_hongdae", "hongdae_street", "thehyundai", "haus_dosan", "garosugil",
           "oy_myeongdong", "oy_seongsu", "sulwhasoo_flagship", "amore_seongsu"},
    "ja": {"onion_anguk", "layered_anguk", "onion_seongsu", "bluebottle_seongsu", "ikseondong",
           "dongdaemun_market", "doota", "goto_mall", "myeongdong_street", "ader_seongsu",
           "oy_myeongdong", "daiso_myeongdong", "innisfree_myeongdong", "lotte_dfs"},
}

T = {
    "en": {
        "pos": ["{p} was honestly the best part of our trip", "We loved {p}, totally worth it",
                "Went to {p} because of this video, so cute!", "{p} is a must if you're in Seoul",
                "Highly recommend {p}, great vibe", "{p} is my favorite spot in Seoul"],
        "neg": ["{p} was so overrated and crowded", "Went to {p}, honestly disappointing",
                "{p} is way too expensive now", "Long line at {p}, not worth it"],
        "neu": ["Where is {p} exactly?", "Is {p} open on Mondays?", "How do you get to {p} from the station?"],
        "filler": ["This video made me miss Seoul", "What camera do you use?", "Great editing as always",
                   "Going in March, any tips?", "The music in this video is so calming"],
    },
    "ja": {
        "pos": ["{p}最高でした！", "{p}本当におすすめです", "{p}行きたい！可愛すぎる",
                "この動画見て{p}行ってきました、良かった", "{p}おしゃれで大好き"],
        "neg": ["{p}は混んでて微妙でした", "{p}高すぎて残念", "{p}がっかりでした"],
        "neu": ["{p}ってどこですか？", "{p}は何時からですか？"],
        "filler": ["ソウル行きたくなりました", "編集上手ですね", "来月行きます！", "カメラ何使ってますか？"],
    },
}
JUNK = ["😍😍😍", "🔥🔥", "Subscribe to my channel for more vlogs!!", "와 너무 예쁘다 가고싶어요",
        "首尔真的很好玩", "first", "❤️"]


def main():
    with open(C.ROOT / "places_seed.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    out = C.RAW / "comments.jsonl"
    n = 0
    with open(out, "w", encoding="utf-8") as fo:
        for lang in C.LANGS:
            for i in range(1600):
                cat = random.choice(C.CATEGORIES)
                r = random.random()
                if r < 0.06:
                    text = random.choice(JUNK)
                elif r < 0.45:
                    text = random.choice(T[lang]["filler"])
                else:
                    pool = [p for p in places if p["category"] == cat]
                    w = [6 if p["place_id"] in FAVOURITES[lang] else 1 for p in pool]
                    p = random.choices(pool, weights=w)[0]
                    fav = p["place_id"] in FAVOURITES[lang]
                    mood = random.choices(["pos", "neg", "neu"], weights=[0.62 if fav else 0.4, 0.13 if fav else 0.3, 0.25])[0]
                    name = p["name_en"] if lang == "en" else p["name_ja"]
                    text = random.choice(T[lang][mood]).format(p=name)
                    if random.random() < 0.15:
                        text += " " + random.choice(["!!", "✨", "lol" if lang == "en" else "笑"])
                n += 1
                y, m = random.choice([2024, 2025, 2026]), random.randint(1, 11)
                fo.write(json.dumps({
                    "comment_id": f"demo_{lang}_{i:05d}", "text": text,
                    "like_count": int(random.paretovariate(1.5)) - 1,
                    "published_at": f"{y}-{m:02d}-{random.randint(1, 28):02d}T12:00:00Z",
                    "reply_count": 0, "platform": "synthetic", "video_id": f"demoVid_{lang}_{i % 60:02d}",
                    "query": f"demo {lang} {cat}", "query_lang": lang, "category_hint": cat,
                    "retrieved_at": "synthetic"}, ensure_ascii=False) + "\n")
    print(f"Wrote {n} synthetic comments to {out}")


if __name__ == "__main__":
    main()
