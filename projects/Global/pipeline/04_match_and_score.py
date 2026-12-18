"""Match place mentions, score sentiment, build routes, export the website data.

Inputs : data/clean/comments_clean.csv, data/out/places.csv
Outputs: data/out/mentions.csv       one row per (comment, place)
         data/out/place_scores.csv   score per (language, place) + the general baseline
         data/out/label_sample.csv   100 random mentions per language to hand-check
         site/data.json              what the website reads

Score(place, language) = share of mentions x positive rate
   (with LAMBDA > 0 in config.py, the positive rate is blended with an
    experience-weighted positive rate: comments showing first-hand visits count more)
   share         = mentions of the place in that language / all place mentions in that language
   positive rate = (positive + 1) / (positive + negative + 2)
   lift          = share in this language / share in all languages  (badge if >= 1.5)

Run:
  python 04_match_and_score.py
  python 04_match_and_score.py --model      # use a multilingual transformer for sentiment
                                            # (pip install transformers torch) instead of the word lists
  python 04_match_and_score.py --no-quotes  # don't put comment snippets on the site
"""
import argparse
import csv
import json
import math
import random
import re
from collections import defaultdict
from datetime import datetime, timezone

import config as C

AREA_WORDS = {
    "Myeongdong": ["myeongdong", "明洞", "ミョンドン", "명동"],
    "Seongsu": ["seongsu", "聖水", "ソンス", "성수"],
    "Hongdae": ["hongdae", "弘大", "ホンデ", "홍대"],
    "Anguk": ["anguk", "安国", "アングク", "안국"],
    "Gangnam": ["gangnam", "江南", "カンナム", "강남"],
    "Apgujeong": ["apgujeong", "dosan", "狎鴎亭", "アックジョン", "압구정", "도산"],
}

# ---------------------------------------------------------------- sentiment
EN_POS = {"love", "loved", "loving", "amazing", "best", "great", "delicious", "beautiful", "cute",
          "recommend", "recommended", "worth", "favorite", "favourite", "awesome", "perfect", "nice",
          "good", "gorgeous", "cozy", "cosy", "lovely", "fantastic", "must", "obsessed", "cheap",
          "affordable", "aesthetic", "stunning", "wonderful", "enjoyed", "fav"}
EN_NEG = {"overrated", "expensive", "overpriced", "rude", "crowded", "disappointing", "disappointed",
          "worst", "bad", "waste", "meh", "closed", "dirty", "pricey", "boring", "avoid", "scam",
          "terrible", "awful", "mid", "packed"}
EN_NEGATORS = {"not", "never", "no", "isn't", "wasn't", "don't", "didn't", "aren't", "nothing"}
JA_NEG_FIRST = ["美味しくない", "おいしくない", "可愛くない", "かわいくない", "良くない", "よくない",
                "おすすめしない", "オススメしない", "安くない", "微妙", "残念", "がっかり", "最悪",
                "高すぎ", "高かった", "混んで", "混雑", "不味", "まずい", "失礼", "閉店", "ぼったくり"]
JA_POS = ["最高", "好き", "美味し", "おいし", "可愛", "かわい", "おすすめ", "オススメ", "素敵", "行きたい",
          "良かった", "よかった", "安い", "安かった", "綺麗", "きれい", "お洒落", "おしゃれ", "オシャレ",
          "楽しい", "楽しかった", "感動", "大好き", "神", "買いたい", "欲しい"]


def lexicon_sentiment(text, lang):
    if lang == "ja":
        neg = 0
        for w in JA_NEG_FIRST:
            if w in text:
                neg += text.count(w)
                text = text.replace(w, " ")
        pos = sum(text.count(w) for w in JA_POS)
    else:
        toks = re.findall(r"[a-z']+", text.lower())
        pos = neg = 0
        for i, t in enumerate(toks):
            flip = any(p in EN_NEGATORS for p in toks[max(0, i - 2):i])
            if t in EN_POS:
                neg, pos = (neg + 1, pos) if flip else (neg, pos + 1)
            elif t in EN_NEG:
                pos, neg = (pos + 1, neg) if flip else (pos, neg + 1)
        if "long line" in text.lower() or "not worth" in text.lower():
            neg += 1
    return 1 if pos > neg else -1 if neg > pos else 0


# ---------------------------------------------------------------- experience (expert idea, Dec 1 lecture)
# We store no user identities, so "expertise" is judged per comment: does the comment show
# first-hand experience of the place (visited, bought, ate) and give specific detail?
# A comment that only says "I want to go" is curiosity, not experience.
EN_FIRST_HAND = re.compile(
    r"\b(i|we|my \w+) (went|visited|tried|bought|got|ate|had|drank|stopped by|spent)\b|\bbeen (to|there)\b|"
    r"\bwent (to|there)\b|\bvisited\b|"
    r"\bwhen (i|we) (was|were) (there|in seoul)\b|\bon (my|our) (trip|visit)\b", re.I)
JA_FIRST_HAND = re.compile(r"行ってきました|行ってきた|行きました|行った|買った|買いました|購入|食べた|食べました|"
                           r"飲んだ|飲みました|訪れ|リピ|滞在")
DETAIL = re.compile(r"\d[\d,]*\s?(won|₩|円|ウォン|k\b)|₩|price|menu|size|latte|toner|serum|sunscreen|"
                    r"ラテ|サイズ|値段|価格|化粧水|美容液|日焼け止め", re.I)


def experience_weight(text, lang, like_count):
    """Weight in [0.2, 1.0]: 0.2 base, +0.5 first-hand experience, +0.2 specific detail,
    +0.1 if other viewers found it useful (5+ likes; kept small because likes follow popularity)."""
    first = bool((JA_FIRST_HAND if lang == "ja" else EN_FIRST_HAND).search(text))
    w = 0.2 + (0.5 if first else 0) + (0.2 if DETAIL.search(text) else 0) + (0.1 if like_count >= 5 else 0)
    return round(min(w, 1.0), 2), first


def model_sentiment_fn():
    from transformers import pipeline  # optional dependency
    clf = pipeline("sentiment-analysis", model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                   truncation=True)
    labels = {"positive": 1, "negative": -1, "neutral": 0}

    def fn(text, lang):
        return labels.get(clf(text[:512])[0]["label"].lower(), 0)
    return fn


# ---------------------------------------------------------------- matching
def compile_alias(alias):
    alias = alias.strip()
    if not alias:
        return None
    if alias.isascii():
        pat = r"(?<![a-z0-9])" + re.escape(alias.lower()).replace(r"\ ", r"[\s\-]?") + r"(?![a-z0-9])"
        return ("re", re.compile(pat))
    return ("sub", alias)


def hit(matcher, text, low):
    kind, m = matcher
    return bool(m.search(low)) if kind == "re" else m in text


def load_places():
    with open(C.OUT / "places.csv", encoding="utf-8") as f:
        places = {r["place_id"]: r for r in csv.DictReader(f)}
    branch, brand = [], defaultdict(list)
    for pid, p in places.items():
        p["lat"], p["lon"] = float(p["lat"]), float(p["lon"])
        for a in p["aliases"].split("|"):
            m = compile_alias(a)
            if m:
                branch.append((pid, m))
        if p["brand"]:
            brand[p["brand"]].append(pid)
    brand_alias = []
    for pid, p in places.items():
        for a in p["brand_aliases"].split("|"):
            m = compile_alias(a)
            if m:
                brand_alias.append((p["brand"], m))
    area_matchers = {a: [compile_alias(w) for w in ws] for a, ws in AREA_WORDS.items()}
    return places, branch, brand, brand_alias, area_matchers


def match(text, cat_hint, places, branch, brand, brand_alias, area_matchers):
    low = text.lower()
    found = {pid for pid, m in branch if hit(m, text, low)}
    shops = {pid for pid in found if places[pid]["kind"] == "shop"}
    hit_brands = {b for b, m in brand_alias if hit(m, text, low)}
    for b in hit_brands:
        if any(places[pid]["brand"] == b for pid in shops):
            continue
        areas = {a for a, ms in area_matchers.items() if any(hit(m, text, low) for m in ms)}
        cands = brand[b]
        pick = next((pid for pid in cands if places[pid]["area"] in areas), None)
        pick = pick or next((pid for pid in cands if places[pid]["flagship"] == "yes"), cands[0])
        shops.add(pick)
    shop_areas = {places[pid]["area"] for pid in shops}
    areas_kept = {pid for pid in found if places[pid]["kind"] == "area"
                  and places[pid]["category"] == cat_hint and places[pid]["area"] not in shop_areas}
    return shops | areas_kept


# ---------------------------------------------------------------- routes
def km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def order_route(ids, places):
    if not ids:
        return []
    route, left = [ids[0]], ids[1:]
    while left:
        nxt = min(left, key=lambda p: km(places[route[-1]], places[p]))
        route.append(nxt); left.remove(nxt)
    return route


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="store_true")
    ap.add_argument("--no-quotes", action="store_true")
    ap.add_argument("--min-mentions", type=int, default=C.MIN_MENTIONS)
    ap.add_argument("--demo", action="store_true", help="mark site data as demo/synthetic")
    args = ap.parse_args()

    sentiment = model_sentiment_fn() if args.model else lexicon_sentiment
    places, branch, brand, brand_alias, area_matchers = load_places()

    with open(C.CLEAN / "comments_clean.csv", encoding="utf-8") as f:
        comments = list(csv.DictReader(f))

    mentions, n_comments = [], defaultdict(int)
    for c in comments:
        n_comments[c["lang"]] += 1
        pids = match(c["text"], c["category_hint"], places, branch, brand, brand_alias, area_matchers)
        if not pids:
            continue
        s = sentiment(c["text"], c["lang"])
        likes = int(c["like_count"] or 0)
        ew, first = experience_weight(c["text"], c["lang"], likes)
        for pid in pids:
            mentions.append({"comment_id": c["comment_id"], "video_id": c["video_id"], "lang": c["lang"],
                             "place_id": pid, "category": places[pid]["category"], "sentiment": s,
                             "like_count": likes, "published_at": c["published_at"],
                             "experience_weight": ew, "first_hand": first, "text": c["text"]})

    with open(C.OUT / "mentions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(mentions[0].keys()))
        w.writeheader(); w.writerows(mentions)

    # hand-check sample (for the 200-comment quality check)
    random.seed(7)
    sample = []
    for lang in C.LANGS:
        pool = [m for m in mentions if m["lang"] == lang]
        for m in random.sample(pool, min(100, len(pool))):
            sample.append({"lang": lang, "comment_id": m["comment_id"], "text": m["text"],
                           "matched_place": places[m["place_id"]]["name_en"], "model_sentiment": m["sentiment"],
                           "place_correct (y/n)": "", "true_sentiment (1/0/-1)": ""})
    with open(C.OUT / "label_sample.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(sample[0].keys()))
        w.writeheader(); w.writerows(sample)

    # ---- scores
    agg = defaultdict(lambda: {"m": 0, "pos": 0, "neg": 0, "wpos": 0.0, "wneg": 0.0})
    for m in mentions:
        for key in (m["lang"], "general"):
            a = agg[(key, m["place_id"])]
            a["m"] += 1
            a["pos"] += m["sentiment"] > 0
            a["neg"] += m["sentiment"] < 0
            a["wpos"] += m["experience_weight"] if m["sentiment"] > 0 else 0
            a["wneg"] += m["experience_weight"] if m["sentiment"] < 0 else 0
    totals = defaultdict(int)
    for (key, _), a in agg.items():
        totals[key] += a["m"]

    rows = []
    for (key, pid), a in agg.items():
        share = a["m"] / totals[key]
        gen_share = agg[("general", pid)]["m"] / totals["general"]
        pos_rate = (a["pos"] + 1) / (a["pos"] + a["neg"] + 2)
        exp_rate = (a["wpos"] + 1) / (a["wpos"] + a["wneg"] + 2)
        # blend (slide 33): lambda = 0 -> plain positive rate, 1 -> experience-weighted only
        rate = (1 - C.LAMBDA) * pos_rate + C.LAMBDA * exp_rate
        rows.append({"lang": key, "place_id": pid, "category": places[pid]["category"],
                     "mentions": a["m"], "positive": a["pos"], "negative": a["neg"],
                     "share": round(share, 5), "positive_rate": round(pos_rate, 3),
                     "experience_positive_rate": round(exp_rate, 3),
                     "score": round(share * rate, 5), "lift": round(share / gen_share, 2),
                     "eligible": a["m"] >= args.min_mentions})
    rows.sort(key=lambda r: (r["lang"], r["category"], -r["score"]))
    with open(C.OUT / "place_scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    # ---- best quote per (lang, place)
    quotes = {}
    if not args.no_quotes:
        for m in sorted(mentions, key=lambda m: -m["like_count"]):
            k = (m["lang"], m["place_id"])
            if k in quotes or m["sentiment"] <= 0 or "@" in m["text"] or len(m["text"]) > 160:
                continue
            quotes[k] = m["text"]

    # ---- routes and rankings for the site
    routes, ranking = {}, {}
    for key in C.LANGS + ["general"]:
        routes[key], ranking[key] = {}, {}
        for cat in C.CATEGORIES:
            cand = [r for r in rows if r["lang"] == key and r["category"] == cat and r["eligible"]]
            ranking[key][cat] = [{"id": r["place_id"], "score": r["score"]} for r in cand[:10]]
            # half-day route: start from the best place, prefer the next best within NEAR_KM of it
            top = []
            if cand:
                anchor = places[cand[0]["place_id"]]
                near = [r["place_id"] for r in cand if km(anchor, places[r["place_id"]]) <= C.NEAR_KM]
                far = [r["place_id"] for r in cand if r["place_id"] not in near]
                top = (near + far)[:C.ROUTE_STOPS]
            stops, prev = [], None
            for pid in order_route(top, places):
                r = next(x for x in cand if x["place_id"] == pid)
                dist = None if prev is None else km(places[prev], places[pid])
                stops.append({"id": pid, "score": r["score"], "mentions": r["mentions"],
                              "positive_rate": r["positive_rate"], "lift": r["lift"],
                              "km": None if dist is None else round(dist * C.DETOUR, 1),
                              "walk_min": None if dist is None else round(dist * C.DETOUR / C.WALK_KMH * 60),
                              "quote": quotes.get((key, pid)) if key != "general" else None})
                prev = pid
            routes[key][cat] = stops

    used = {s["id"] for k in routes for c in routes[k] for s in routes[k][c]}
    used |= {x["id"] for k in ranking for c in ranking[k] for x in ranking[k][c]}
    site = {
        "meta": {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "demo": args.demo,
                 "comments": dict(n_comments),
                 "mentions": {l: totals[l] for l in C.LANGS}, "min_mentions": args.min_mentions,
                 "lift_badge": C.LIFT_BADGE},
        "places": {pid: {k: places[pid][k] for k in ("name_en", "name_ja", "name_ko", "area", "category", "kind", "lat", "lon")}
                   for pid in used},
        "routes": routes,
        "ranking": ranking,
    }
    C.SITE.mkdir(exist_ok=True)
    with open(C.SITE / "data.json", "w", encoding="utf-8") as f:
        json.dump(site, f, ensure_ascii=False, indent=1)

    print(f"Comments: {dict(n_comments)}  place mentions: {dict((l, totals[l]) for l in C.LANGS)}")
    for key in C.LANGS + ["general"]:
        for cat in C.CATEGORIES:
            names = [places[s["id"]]["name_en"] for s in routes[key][cat]]
            print(f"  {key:8s} {cat:9s} -> {' > '.join(names) or '(not enough mentions)'}")
    print("Wrote data/out/mentions.csv, place_scores.csv, label_sample.csv and site/data.json")


if __name__ == "__main__":
    main()
