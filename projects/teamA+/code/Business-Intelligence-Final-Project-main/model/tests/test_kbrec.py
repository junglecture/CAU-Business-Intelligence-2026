import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kbrec.data import (MENUS, load_countries, load_evidence, load_features,  # noqa: E402
                        load_popularity, scale_features)
from kbrec.evaluate import bootstrap_ndcg, evaluate, hit_at_k, ndcg_at_k  # noqa: E402
from kbrec.models import build_models  # noqa: E402
from kbrec.report import operator_summary, run_checks  # noqa: E402
from kbrec.sensitivity import run as run_sensitivity  # noqa: E402
from kbrec.sensitivity import vary_evidence  # noqa: E402
from kbrec.social import (SOCIAL_MENUS, add_sub_menu_columns, build_social_evidence,  # noqa: E402
                          build_tables, language_menu_table, load_comments, load_language_map,
                          load_sub_names, load_tables, load_video_table, top_sub_menus,
                          video_menu_table, BASELINE, LABELED_CSV)


def setup():
    countries = load_countries()
    features = scale_features(load_features(countries))
    evidence = load_evidence(countries=countries)
    pop = load_popularity()
    return countries, features, evidence, pop


def test_metrics():
    rel = {"hair": 0.4, "spa": 0.25, "makeup": 0.15, "pc": 0.1, "nail": 0.07, "esth": 0.03}
    perfect = ["hair", "spa", "makeup", "pc", "nail", "esth"]
    assert abs(ndcg_at_k(perfect, rel, 3) - 1.0) < 1e-12
    assert ndcg_at_k(perfect[::-1], rel, 3) < 0.4
    assert hit_at_k(["makeup", "hair"], rel, 1) == 0.0
    assert hit_at_k(["makeup", "hair"], rel, 3) == 1.0


def test_six_service_menus_everywhere():
    countries, features, evidence, pop = setup()
    assert MENUS == ["hair", "makeup", "nail", "esth", "spa", "pc"]
    assert abs(pop.sum() - 1) < 1e-12 and (pop > 0).all()
    assert set(evidence["menu"]) <= set(MENUS)
    r = build_models(pop, evidence, features)["Cultural-Neighbor"].recommend("JPN")
    assert sorted(r["menu"]) == sorted(MENUS) and list(r["rank"]) == [1, 2, 3, 4, 5, 6]
    assert abs(r["exp_share"].sum() - 1) < 1e-9


def test_old_menu_codes_are_mapped():
    from kbrec.data import normalize_menu
    old = pd.Series(["HAIR", "HEADSPA", "PERSONAL_COLOR", "NAIL_LASH", "SKINCARE_SPA", " Makeup "])
    assert list(normalize_menu(old)) == ["hair", "spa", "pc", "nail", "esth", "makeup"]


def test_features_cover_every_country():
    countries, features, _, _ = setup()
    assert len(features) == len(countries)
    assert features.notna().any(axis=1).all()


def test_missing_scores_do_not_pull_countries_together():
    from kbrec.data import country_distances
    _, features, _, _ = setup()
    d = country_distances(features)
    # A pair sharing fewer than 3 features is too thin to compare.
    have = features.notna().astype(int)
    shared = have @ have.T
    thin = (shared < 3).values.copy()
    np.fill_diagonal(thin, False)
    assert not np.isfinite(d.values[thin]).any()
    assert np.isfinite(d.values[~thin]).all()
    # Saudi Arabia lacks 4 of 6 culture scores; it must not become the US's nearest.
    assert d.loc["USA"].drop("USA").idxmin() != "SAU"


def test_b1_equals_b0_without_evidence():
    countries, features, evidence, pop = setup()
    m = build_models(pop, evidence, features)
    no_ev = set(countries["iso3"]) - set(evidence["iso3"])
    for c in no_ev:
        assert m["Country-Evidence"].ranking(c) == m["Popularity"].ranking(c)


def test_b1_moves_toward_evidence_but_less():
    _, features, evidence, pop = setup()
    m = build_models(pop, evidence, features)
    lift, src = m["Country-Evidence"].loglift("USA")
    assert src["hair"] == "observed"
    assert 0 < lift["hair"] < np.log(2.8)


def test_b2_borrows_for_similar_country():
    _, features, evidence, pop = setup()
    m = build_models(pop, evidence, features)
    # Canada has evidence, but drop it: its anglo neighbours should still lift spa.
    ev = evidence[evidence["iso3"] != "CAN"]
    b2 = build_models(pop, ev, features)["Cultural-Neighbor"]
    lift, src = b2.loglift("CAN")
    assert lift["spa"] > 0 and src["spa"] == "borrowed"


def test_evaluate_runs_on_synthetic_truth():
    _, features, evidence, pop = setup()
    m = build_models(pop, evidence, features)
    truth = pd.DataFrame([[0.5, 0.05, 0.05, 0.05, 0.3, 0.05], [0.1, 0.3, 0.1, 0.05, 0.05, 0.4]],
                         index=["USA", "JPN"], columns=MENUS)
    per, summary = evaluate(m, truth, n=pd.Series({"USA": 100, "JPN": 300}))
    assert set(summary.index) == {"Popularity", "Country-Evidence", "Cultural-Neighbor"}
    assert per["ndcg@3"].between(0, 1).all()


def _toy_comments():
    """Language A talks about nail, language B about hair; 20 videos each."""
    rows = []
    for v in range(20):
        rows += [{"comment_id": f"a{v}{i}", "video_id": f"va{v}", "language_group": "A",
                  "label": "nail" if i < 8 else "hair", "sub": "nail_gel_art" if i < 8 else "hair_cut"}
                 for i in range(10)]
        rows += [{"comment_id": f"b{v}{i}", "video_id": f"vb{v}", "language_group": "B",
                  "label": "hair|makeup" if i < 8 else "nail", "sub": "hair_perm|makeup_기타"}
                 for i in range(10)]
    lang_map = pd.DataFrame({"language_group": ["A", "B", "B"], "iso3": ["JPN", "USA", "CAN"],
                             "se_floor": [0.7, 1.0, 1.0]})
    return pd.DataFrame(rows), lang_map


def test_social_evidence_from_toy_comments():
    comments, lang_map = _toy_comments()
    soc = build_social_evidence(language_menu_table(video_menu_table(comments)), lang_map).set_index(["iso3", "menu"])
    assert soc.loc[("JPN", "nail"), "y"] > 0 > soc.loc[("JPN", "hair"), "y"]
    assert soc.loc[("USA", "hair"), "y"] > 0 > soc.loc[("USA", "nail"), "y"]
    # a group-level number copied to two countries is the same number, and less certain
    assert soc.loc[("USA", "hair"), "y"] == soc.loc[("CAN", "hair"), "y"]
    assert soc.loc[("USA", "hair"), "se"] > soc.loc[("JPN", "nail"), "se"] > 0.7
    assert "esth" not in soc.index.get_level_values("menu")


def test_one_viral_video_counts_as_little_evidence():
    comments, lang_map = _toy_comments()
    spread = build_social_evidence(language_menu_table(video_menu_table(comments)), lang_map).set_index(["iso3", "menu"])
    viral = comments.assign(video_id=comments["language_group"])  # all comments under one video
    one = build_social_evidence(language_menu_table(video_menu_table(viral)), lang_map).set_index(["iso3", "menu"])
    assert one.loc[("JPN", "nail"), "n"] == spread.loc[("JPN", "nail"), "n"]
    assert one.loc[("JPN", "nail"), "n_eff"] == 1.0
    assert one.loc[("JPN", "nail"), "se"] > spread.loc[("JPN", "nail"), "se"]


def test_social_signal_model_on_real_comments():
    countries, features, evidence, pop = setup()
    soc = build_social_evidence(load_tables()[0], load_language_map(), countries)
    assert set(soc["menu"]) <= set(SOCIAL_MENUS) and set(soc["iso3"]) <= set(countries["iso3"])
    assert (soc["se"] >= 0.7).all()
    m = build_models(pop, evidence, features, soc)
    assert list(m) == ["Popularity", "Country-Evidence", "Cultural-Neighbor", "Social-Signal"]
    ss, cn = m["Social-Signal"], m["Cultural-Neighbor"]
    assert ss.tau2 == cn.tau2
    # Thailand has no public evidence: its own cells can only come from comments
    _, src = ss.loglift("THA")
    assert src["nail"] == "social" and src["esth"] == "popularity"
    # a country without a mapped language is left exactly as Cultural-Neighbor had it
    assert ss.loglift("KAZ")[0].equals(cn.loglift("KAZ")[0])
    # the three public-only models do not change when social evidence is passed
    base = build_models(pop, evidence, features)
    for name in base:
        assert m[name].ranking("JPN") == base[name].ranking("JPN")


def test_sub_menu_columns_are_descriptive_only():
    countries, features, evidence, pop = setup()
    (menu_table, sub_table), lang_map = load_tables(), load_language_map()
    m = build_models(pop, evidence, features, build_social_evidence(menu_table, lang_map, countries))
    recs = pd.concat([m["Social-Signal"].recommend(c).assign(iso3=c) for c in ["JPN", "NLD"]])
    out = add_sub_menu_columns(recs, sub_table, lang_map)
    assert list(out.columns[:len(recs.columns)]) == list(recs.columns)
    assert out[["rank", "menu", "score"]].equals(recs[["rank", "menu", "score"]])
    assert not out["sub_menu"].str.endswith("_기타").any()
    assert (out["sub_menu"].str.split("_").str[0] == out["menu"]).all()
    assert set(out.loc[out["iso3"] == "NLD", "sub_basis"]) == {"all languages"}
    assert "일본어" in set(out.loc[out["iso3"] == "JPN", "sub_basis"])


def test_count_tables_hold_no_comment_text_or_ids():
    video = load_video_table()
    menu_table, sub_table = load_tables()
    assert list(video.columns) == ["period", "language_group", "menu", "video_id", "n"]
    assert list(sub_table.columns) == ["language_group", "menu", "sub", "n", "sub_ko"]
    assert video["video_id"].str.len().eq(11).all()            # public video ids, not comment ids
    assert (menu_table["n_eff"] <= menu_table["n"] + 1e-9).all()


def test_baseline_tables_match_raw_comments_when_available():
    if not Path(LABELED_CSV).exists():
        return  # raw comments are not in the repository; nothing to compare against
    video, sub = build_tables(load_comments(), load_sub_names())
    saved = load_video_table()
    saved = saved[saved["period"] == BASELINE].drop(columns="period")
    key = ["language_group", "menu", "video_id"]
    assert video.sort_values(key).reset_index(drop=True).equals(saved.sort_values(key).reset_index(drop=True))
    assert top_sub_menus(sub) == top_sub_menus(load_tables()[1])


def test_sub_menu_ties_do_not_depend_on_row_order():
    sub = pd.DataFrame({"language_group": ["A", "A", "B", "B"], "menu": ["hair"] * 4,
                        "sub": ["hair_perm", "hair_cut", "hair_cut", "hair_perm"],
                        "n": [7, 7, 9, 9], "sub_ko": ["펌", "컷", "컷", "펌"]})
    expected = ({("A", "hair"): "hair_cut", ("B", "hair"): "hair_cut"}, {"hair": "hair_cut"})
    assert top_sub_menus(sub) == top_sub_menus(sub.iloc[::-1]) == expected
    comments, _ = _toy_comments()
    names = pd.Series({"nail_gel_art": "손 네일", "hair_cut": "컷", "hair_perm": "펌"})
    _, real = build_tables(comments, names)
    assert top_sub_menus(real)[1] == {"hair": "hair_perm", "nail": "nail_gel_art"}  # 200 perm vs 40 cut


def _toy_truth():
    shares = pd.DataFrame([[0.5, 0.05, 0.05, 0.05, 0.3, 0.05], [0.1, 0.3, 0.1, 0.05, 0.4, 0.05]],
                          index=["USA", "JPN"], columns=MENUS)
    return shares, pd.Series({"USA": 100, "JPN": 300})


def test_bootstrap_interval_contains_the_point_estimate():
    _, features, evidence, pop = setup()
    m = build_models(pop, evidence, features)
    shares, n = _toy_truth()
    _, summary = evaluate(m, shares, n)
    b = bootstrap_ndcg(m, shares, n, reps=500)
    assert np.allclose(b["ndcg@3_weighted"], summary["ndcg@3_weighted"])
    assert ((b["ci_low"] <= b["ndcg@3_weighted"]) & (b["ndcg@3_weighted"] <= b["ci_high"])).all()
    assert b.loc["Popularity", "diff_vs_Popularity"] == 0 and b.loc["Popularity", "share_of_draws_ahead"] == 0
    assert bootstrap_ndcg(m, shares, n, reps=500).equals(b)            # seeded
    wide = bootstrap_ndcg(m, shares, n / 10, reps=500)                 # fewer clicks, wider interval
    assert (wide["ci_high"] - wide["ci_low"]).mean() > (b["ci_high"] - b["ci_low"]).mean()


def test_sensitivity_changes_only_what_it_says():
    _, features, evidence, pop = setup()
    ev = vary_evidence(evidence, assumed_lift=2.0)
    changed = ev["lift"].astype(float) != evidence["lift"].astype(float)
    assert changed.sum() == 15 and (evidence.loc[changed, "grade"] == "D").all()
    assert np.allclose(ev.loc[changed, "y"], np.log(2.0)) and ev["se"].equals(evidence["se"])
    shares, n = _toy_truth()
    t = run_sensitivity(pop, evidence, features, None, shares, n)
    _, summary = evaluate(build_models(pop, evidence, features), shares, n)
    assert np.isclose(t.loc["default", "Cultural-Neighbor"], summary.loc["Cultural-Neighbor", "ndcg@3_weighted"])
    assert (t["Popularity"] == t.loc["default", "Popularity"]).all()   # the baseline has no settings


def test_checks_pass_and_every_country_gets_a_line():
    countries, features, evidence, pop = setup()
    soc = build_social_evidence(load_tables()[0], load_language_map(), countries)
    m = build_models(pop, evidence, features, soc)
    recs = pd.concat([mod.recommend(c).assign(model=name, iso3=c)
                      for c in countries["iso3"] for name, mod in m.items()], ignore_index=True)
    checks = run_checks(recs, m, countries, evidence, soc)
    assert checks["passed"].all(), checks[~checks["passed"]]
    broken = recs.copy()
    broken.loc[0, "exp_share"] += 0.1
    assert not run_checks(broken, m, countries, evidence, soc)["passed"].all()
    lines = operator_summary(m["Cultural-Neighbor"], countries, baseline=m["Popularity"])
    assert len(lines) == len(countries)
    assert all(line.startswith(f"{name}: show ") for name, line in zip(lines["country"], lines["line"]))
    assert "Makeup" in lines.set_index("iso3").loc["JPN", "line"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
