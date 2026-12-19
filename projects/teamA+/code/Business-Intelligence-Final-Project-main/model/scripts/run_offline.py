"""Build Popularity / Country-Evidence / Cultural-Neighbor / Social-Signal, write
recommendations, run the public-data sanity check, and (when service ground truth
is given) the offline evaluation.

    python scripts/run_offline.py
    python scripts/run_offline.py --truth data/service/service_clicks_by_country_20261128.csv
    python scripts/run_offline.py --popularity config/popularity_public_fallback.csv
    python scripts/run_offline.py --no-social     # public evidence only (3 models)

With --truth the evaluation is the shared one (repository root `evaluation/`,
EVAL_SPEC v0.2): this script writes recommendations.csv and hands it to
evaluation.offline.run, tagged with the popularity prior it was built from.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

from kbrec.data import (CONFIG_DIR, default_popularity_path, load_countries,  # noqa: E402
                        load_evidence, load_features, load_popularity, scale_features)
from kbrec.evaluate import loo_public  # noqa: E402
from kbrec.models import build_models  # noqa: E402
from kbrec.social import (TABLE_DIR, add_sub_menu_columns, build_social_evidence,  # noqa: E402
                          load_language_map, load_tables)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--truth", help="service ground truth CSV (iso3, menu, share_pct)")
    ap.add_argument("--weights", help="optional nationality mix CSV (iso3, weight_pct) for weighted means")
    ap.add_argument("--popularity", default=default_popularity_path(),
                    help="popularity prior (default: the service prior when the file is there, "
                         "else config/popularity_public_fallback.csv)")
    ap.add_argument("--prior-tag", help="name of the popularity prior in the evaluation report "
                                        "(default: the file name without 'popularity_', see config/priors.csv)")
    ap.add_argument("--social-tables", default=TABLE_DIR,
                    help="folder with the YouTube count tables (default config/social)")
    ap.add_argument("--no-social", action="store_true",
                    help="skip the YouTube evidence, the Social-Signal model and sub-menus")
    ap.add_argument("--evidence", default=CONFIG_DIR / "nonmedical_evidence.csv")
    ap.add_argument("--out", default=AI_DIR / "outputs")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    countries = load_countries()
    features = scale_features(load_features(countries))
    evidence = load_evidence(args.evidence, countries)
    pop = load_popularity(args.popularity)
    social = sub_table = None
    if not args.no_social:
        menu_table, sub_table = load_tables(args.social_tables)
        print(f"YouTube evidence from the count tables in {args.social_tables} "
              f"({int(menu_table['n'].sum()):,} menu mentions)")
        lang_map = load_language_map()
        social = build_social_evidence(menu_table, lang_map, countries)
        social.to_csv(out / "social_evidence.csv", index=False, encoding="utf-8-sig")
    models = build_models(pop, evidence, features, social)

    # 1. Recommendations for every country and model
    recs = []
    for _, c in countries.iterrows():
        for name, m in models.items():
            r = m.recommend(c["iso3"])
            r.insert(0, "name_ko", c["name_ko"])
            r.insert(0, "iso3", c["iso3"])
            r.insert(0, "model", name)
            recs.append(r)
    recs = pd.concat(recs, ignore_index=True)
    if sub_table is not None:
        recs = add_sub_menu_columns(recs, sub_table, lang_map)
    recs.to_csv(out / "recommendations.csv", index=False, encoding="utf-8-sig")

    b2 = models["Cultural-Neighbor"]
    print(f"tau2 = {b2.tau2:.3f}, bandwidth h = {b2.h:.3f}")
    print("\nPopularity order for everyone:", " > ".join(models["Popularity"].ranking("JPN")))
    shown = [n for n in ("Cultural-Neighbor", "Social-Signal") if n in models]
    print("\nTop-3 by country  (o = observed, s = social, b = borrowed, p = popularity)")
    print(f"  {'':<14}" + "".join(f"{n:<34}" for n in shown) + "near")
    for _, c in countries.iterrows():
        cells = []
        for n in shown:
            g = recs[(recs["model"] == n) & (recs["iso3"] == c["iso3"]) & (recs["rank"] <= 3)]
            cells.append(" > ".join(f"{m}({e[0]})" for m, e in zip(g["menu"], g["evidence"])))
        near = ", ".join(b2.neighbors(c["iso3"]).index)
        print(f"  {c['iso3']} {c['name_ko']:<8}  " + "".join(f"{x:<34}" for x in cells) + near)

    # 2. Public-data sanity check (leave one country out)
    def make(ev):
        return build_models(pop, ev, features, social)
    loo_per, loo_sum = loo_public(make, evidence, features)
    loo_per.to_csv(out / "loo_public.csv", index=False, encoding="utf-8-sig")
    print("\nLeave-one-country-out on public evidence (log-lift):")
    print(loo_sum.round(3).to_string())
    print("  note: every public observation is an 'up' signal, so sign accuracy only")
    print("  shows whether a model moves in the right direction at all; Popularity/Country-Evidence predict 0.")
    if social is not None:
        print("  Social-Signal keeps the held-out country's YouTube evidence (an independent source),")
        print("  so its row shows how well comments alone anticipate the public numbers.")

    # 3. Offline evaluation on service data: the shared evaluation code (evaluation/)
    if args.truth:
        sys.path.insert(0, str(AI_DIR.parent))
        from evaluation.offline import run as run_eval  # noqa: E402

        tag = args.prior_tag or Path(args.popularity).stem.removeprefix("popularity_")
        res = run_eval(f"{tag}={out / 'recommendations.csv'}", args.truth, str(out / "offline_eval"),
                       weights_path=args.weights)
        s = res["summary"]
        s = s[(s["breakdown"] == "전체")].drop(columns=["breakdown", "group"])
        print(f"\nOffline evaluation (prior: {tag}) on {res['per']['iso3'].nunique()} countries:")
        print(s.round(3).to_string(index=False))
        print(f"report: {out / 'offline_eval' / 'report.md'}")
    else:
        print("\n(no --truth given: offline NDCG@3 runs once the service shares arrive)")

    print(f"\nWrote outputs to {out}")


if __name__ == "__main__":
    main()
