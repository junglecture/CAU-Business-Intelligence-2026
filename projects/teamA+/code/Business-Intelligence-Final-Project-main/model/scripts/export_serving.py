"""Write serving/recommendations.json: the file the booking service reads.

    python scripts/export_serving.py

One small JSON with, for every country, the top menus from Cultural-Neighbor (the
model that matched real clicks best) and from Social-Signal (the same model plus
YouTube comments, which moves as new comments are collected). The service picks one.
The file holds menu orders and evidence labels only: no click data and no comments.
Nothing is written when a consistency check fails, so a bad run cannot replace a good file.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

from kbrec.collect import load_state  # noqa: E402
from kbrec.data import (MENUS, default_popularity_path, load_countries, load_evidence,  # noqa: E402
                        load_features, load_popularity, scale_features)
from kbrec.models import build_models  # noqa: E402
from kbrec.report import MENU_EN, run_checks  # noqa: E402
from kbrec.social import (BASELINE, build_social_evidence, load_language_map,  # noqa: E402
                          load_tables, load_video_table)

SERVED = ["Cultural-Neighbor", "Social-Signal"]


def code_version():
    sha = os.environ.get("GITHUB_SHA", "")
    if sha:
        return sha[:7]
    try:
        return subprocess.run(["git", "-C", str(AI_DIR), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True).stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def build(k=3):
    countries = load_countries()
    features = scale_features(load_features(countries))
    evidence = load_evidence(countries=countries)
    prior_path = default_popularity_path()
    popularity = load_popularity(prior_path)
    lang_map = load_language_map()
    menu_table, _ = load_tables()
    social = build_social_evidence(menu_table, lang_map, countries)
    models = build_models(popularity, evidence, features, social)

    recs = pd.concat([m.recommend(c).assign(model=name, iso3=c)
                      for c in countries["iso3"] for name, m in models.items()], ignore_index=True)
    checks = run_checks(recs, models, countries, evidence, social)
    failed = checks.loc[~checks["passed"], "check"].tolist()
    if failed:
        raise SystemExit(f"Not written: consistency checks failed: {failed}")

    video = load_video_table()
    periods = sorted(p for p in video["period"].unique() if p != BASELINE)
    lang_of = lang_map.drop_duplicates("iso3").set_index("iso3")["language_group"].to_dict()
    trend = social.set_index(["iso3", "menu"])["lift"]
    by_country = {}
    for _, c in countries.iterrows():
        iso3 = c["iso3"]
        entry = {"name": c["name_en"], "language_group": lang_of.get(iso3)}
        for name in SERVED:
            r = models[name].recommend(iso3)
            entry[name] = {"top": list(r["menu"][:k]), "evidence": list(r["evidence"][:k]),
                           "order": list(r["menu"])}
        if iso3 in set(social["iso3"]):
            entry["youtube_lift"] = {m: round(float(trend[(iso3, m)]), 2)
                                     for m in MENUS if (iso3, m) in trend.index}
        by_country[iso3] = entry

    state = load_state()
    return {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "code_version": code_version(),
        "top_k": k,
        "recommended_model": "Cultural-Neighbor",
        "models": SERVED,
        "prior": "service" if prior_path.name == "popularity_service_korea.csv" else "public_fallback",
        "menus": {m: MENU_EN[m] for m in MENUS},
        "evidence_labels": {
            "observed": "the country's own public figures",
            "social": "YouTube comments in its language only",
            "borrowed": "similar countries",
            "popularity": "no country-specific evidence",
        },
        "default": models["Popularity"].ranking(countries["iso3"].iloc[0])[:k],
        "youtube": {
            "collected_through": state.get("last_run_utc"),
            "daily_runs": state.get("runs", 0),
            "periods_after_baseline": len(periods),
            "menu_mentions_baseline": int(video.loc[video["period"] == BASELINE, "n"].sum()),
            "menu_mentions_added": int(video.loc[video["period"] != BASELINE, "n"].sum()),
        },
        "by_country": by_country,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=AI_DIR / "serving" / "recommendations.json")
    args = ap.parse_args()
    payload = build()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    y = payload["youtube"]
    print(f"Wrote {out} | {len(payload['by_country'])} countries | prior: {payload['prior']} | "
          f"YouTube mentions: {y['menu_mentions_baseline']:,} baseline + {y['menu_mentions_added']:,} added "
          f"over {y['periods_after_baseline']} daily periods")


if __name__ == "__main__":
    main()
