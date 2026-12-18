"""Build the place list.

Two sources go into data/out/places.csv:
  1. places_seed.csv  - hand-made list of cafes, clothing and skincare shops with
                        English / Japanese / Korean names and aliases. Skincare and
                        clothing shops are mostly NOT in TourAPI, so this file is the core.
  2. TourAPI 4.0      - official English and Japanese listings for Seoul (areaCode=1):
                        restaurant/cafe (contentTypeId 82) and shopping (79).
                        Written to data/out/tourapi_candidates.csv for you to review;
                        copy useful rows into places_seed.csv by hand.

Run:
  python 03_build_places.py            # merge seed only (works offline)
  python 03_build_places.py --tourapi  # also download TourAPI candidates (needs TOUR_API_KEY)
"""
import argparse
import csv
import json
import math
import sys
import urllib.parse
import urllib.request

import config as C

BASE = "https://apis.data.go.kr/B551011/{service}/areaBasedList2"
SERVICES = {"en": "EngService2", "ja": "JpnService2"}
TYPES = {"82": "restaurant_or_cafe", "79": "shopping"}
CAFE_CAT3 = "A05020900"   # old classification code for cafes, when present


def fetch_all(service, content_type):
    rows, page = [], 1
    while True:
        params = {"serviceKey": C.TOUR_API_KEY, "MobileOS": "ETC", "MobileApp": "TripSignal",
                  "_type": "json", "areaCode": 1, "contentTypeId": content_type,
                  "numOfRows": 100, "pageNo": page, "arrange": "C"}
        url = BASE.format(service=service) + "?" + urllib.parse.urlencode(params, safe="%")
        with urllib.request.urlopen(url, timeout=30) as r:
            body = json.load(r)
        items = body["response"]["body"].get("items") or {}
        batch = items.get("item", []) if isinstance(items, dict) else []
        rows += batch
        total = int(body["response"]["body"].get("totalCount", 0))
        if page * 100 >= total or not batch:
            return rows
        page += 1


def dist_m(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(h))


def tourapi_candidates():
    if not C.TOUR_API_KEY:
        sys.exit("Set TOUR_API_KEY first (see config.py).")
    lists = {}
    for lang, svc in SERVICES.items():
        lists[lang] = []
        for ct in TYPES:
            for it in fetch_all(svc, ct):
                try:
                    lat, lon = float(it["mapy"]), float(it["mapx"])
                except (KeyError, ValueError):
                    continue
                lists[lang].append({"title": it.get("title", ""), "contentid": it.get("contentid"),
                                    "type": TYPES[ct], "cat3": it.get("cat3", ""),
                                    "addr": it.get("addr1", ""), "lat": lat, "lon": lon})
        print(f"{svc}: {len(lists[lang])} Seoul listings")

    # English and Japanese services use separate IDs, so pair them by location (< 60 m).
    out = []
    for e in lists["en"]:
        best, best_d = None, 60.0
        for j in lists["ja"]:
            if j["type"] != e["type"]:
                continue
            d = dist_m((e["lat"], e["lon"]), (j["lat"], j["lon"]))
            if d < best_d:
                best, best_d = j, d
        out.append({"name_en": e["title"], "name_ja": best["title"] if best else "",
                    "type": e["type"], "is_cafe": "yes" if e["cat3"] == CAFE_CAT3 else "",
                    "address_en": e["addr"], "lat": e["lat"], "lon": e["lon"],
                    "contentid_en": e["contentid"], "contentid_ja": best["contentid"] if best else ""})
    path = C.OUT / "tourapi_candidates.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    print(f"Wrote {len(out)} candidates to {path} - review and copy useful ones into places_seed.csv")


def merge_seed():
    with open(C.ROOT / "places_seed.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ids = [r["place_id"] for r in rows]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        sys.exit(f"Duplicate place_id in places_seed.csv: {dupes}")
    bad = [r["place_id"] for r in rows if r["category"] not in C.CATEGORIES]
    if bad:
        sys.exit(f"Unknown category for: {bad}")
    with open(C.OUT / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    unchecked = sum(1 for r in rows if r.get("coords_checked", "").lower() != "yes")
    by_cat = {c: sum(1 for r in rows if r["category"] == c) for c in C.CATEGORIES}
    print(f"places.csv: {len(rows)} places {by_cat}; {unchecked} still need coordinates checked")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tourapi", action="store_true")
    args = ap.parse_args()
    if args.tourapi:
        tourapi_candidates()
    merge_seed()
