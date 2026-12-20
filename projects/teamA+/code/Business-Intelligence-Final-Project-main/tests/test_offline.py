import sys
from pathlib import Path

import pandas as pd
import pytest

from evaluation.data import DataError, eval_menus, load_prediction_files, load_predictions, load_truth
from evaluation.offline import evidence_level, main, paired_compare, run

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample"
SAMPLE_PRED = SAMPLE / "model_output_sample.csv"
SAMPLE_TRUTH = SAMPLE / "truth_DUMMY.csv"
SAMPLE_MIX = SAMPLE / "country_mix_DUMMY.csv"

# 준화 model/outputs/recommendations.csv 형식 (sub_menu 열 포함, 메뉴 6개 소문자)
JUNHWA = """model,iso3,name_ko,rank,menu,score,exp_share,evidence,sub_menu,sub_menu_ko,sub_basis
Country-Evidence,JPN,일본,1,hair,-0.58,0.40,popularity,hair_cut,컷,일본어
Country-Evidence,JPN,일본,2,pc,-0.90,0.25,observed,pc_diag,진단,일본어
Country-Evidence,JPN,일본,3,spa,-1.20,0.15,observed,spa_headspa,헤드스파,일본어
Country-Evidence,JPN,일본,4,makeup,-1.90,0.10,popularity,makeup_x,메이크업,일본어
Country-Evidence,JPN,일본,5,nail,-2.30,0.06,popularity,nail_gel_art,젤,일본어
Country-Evidence,JPN,일본,6,esth,-2.70,0.04,popularity,esth_x,관리,all languages
"""


def write(tmp_path, name, text, enc="utf-8"):
    p = tmp_path / name
    p.write_text(text, encoding=enc)
    return p


def test_menu_list_matches_model_code():
    sys.path.insert(0, str(ROOT / "model"))
    from kbrec.data import MENUS
    assert eval_menus() == MENUS


def test_kbrec_uses_the_shared_metrics():
    sys.path.insert(0, str(ROOT / "model"))
    from evaluation import metrics
    from kbrec import evaluate as kb
    assert kb.ndcg_at_k is metrics.ndcg_at_k and kb.hit_at_k is metrics.hit_at_k


def test_junhwa_format_passes_and_extra_columns_are_ignored(tmp_path):
    df = load_predictions(write(tmp_path, "p.csv", JUNHWA))
    assert len(df) == 6 and set(df["system"]) == {"Country-Evidence"}
    assert evidence_level(df).iloc[0]["evidence_level"] == "충분"


def test_old_names_and_codes_are_mapped(tmp_path):
    old = (JUNHWA.replace("Country-Evidence", "B1").replace(",pc,", ",PERSONAL_COLOR,")
           .replace(",spa,", ",HEADSPA,"))
    df = load_predictions(write(tmp_path, "p.csv", old, "utf-8-sig"))
    assert set(df["model"]) == {"Country-Evidence"} and set(df["menu"]) == set(eval_menus())


@pytest.mark.parametrize("bad, msg", [
    (JUNHWA.replace("6,esth", "5,esth"), "rank"),
    (JUNHWA.replace(",makeup,", ",plastic,"), "추천 대상이 아닌 메뉴"),
    (JUNHWA.replace(",makeup,", ",메이크업,"), "menus.csv에 없는"),
    (JUNHWA.replace("0.04", "0.30"), "exp_share 합"),
    (JUNHWA.replace("observed", "seen", 1), "evidence"),
    (JUNHWA.replace("-0.58", "-3.00"), "score"),
    (JUNHWA.replace("Country-Evidence,JPN,일본,1", "M1,JPN,일본,1"), "model"),
])
def test_prediction_errors(tmp_path, bad, msg):
    with pytest.raises(DataError, match=msg):
        load_predictions(write(tmp_path, "p.csv", bad))


def test_two_priors_by_tag_and_by_column(tmp_path):
    p = write(tmp_path, "p.csv", JUNHWA)
    df = load_prediction_files([f"public_fallback={p}", f"service_korea={p}"])
    assert set(df["system"]) == {"Country-Evidence@public_fallback", "Country-Evidence@service_korea"}
    with pytest.raises(DataError, match="두 파일"):
        load_prediction_files([str(p), str(p)])
    lines = JUNHWA.strip().split("\n")
    col = "\n".join([lines[0] + ",prior"] + [x + ",service_korea" for x in lines[1:]]) + "\n"
    df2 = load_predictions(write(tmp_path, "q.csv", col))
    assert set(df2["system"]) == {"Country-Evidence@service_korea"}


def test_truth_maps_codes_drops_non_target_and_renormalizes(tmp_path):
    t = write(tmp_path, "t.csv",
              "iso3,menu,share_pct,period,source\n"
              "JPN,HAIR,40,2025,service\nJPN,makeup,20,2025,service\n"
              "JPN,PHOTO,30,2025,service\nJPN,PERSONAL_COLOR,10,2025,service\n"
              "KOR,HAIR,50,2025,service\n")
    w = []
    df = load_truth(t, w)
    jp = df.set_index("menu")["share"]
    assert set(df["iso3"]) == {"JPN"}
    assert jp["hair"] == pytest.approx(40 / 70) and jp["pc"] == pytest.approx(10 / 70)
    assert jp["spa"] == 0.0 and jp.sum() == pytest.approx(1.0)
    assert any("photo" in x for x in w) and any("KOR" in x for x in w)


def test_truth_counts_become_shares_with_warning(tmp_path):
    t = write(tmp_path, "t.csv", "iso3,menu,count\nJPN,hair,3\nJPN,spa,1\n")
    w = []
    df = load_truth(t, w)
    assert df.set_index("menu")["share"]["hair"] == pytest.approx(0.75)
    assert "count" not in df.columns and any("건수" in x for x in w)


def test_truth_rejects_unknown_menu(tmp_path):
    t = write(tmp_path, "t.csv", "iso3,menu,share_pct,period,source\nJPN,헤어,40,2025,service\n")
    with pytest.raises(DataError, match="표준 메뉴 코드"):
        load_truth(t)


def test_paired_small_group_note_and_judgment():
    per = pd.DataFrame({"iso3": ["A", "A", "B", "B"], "system": ["X", "Y"] * 2,
                        "ndcg@3": [0.9, 0.8, 0.7, 0.75], "evidence_level": ["충분"] * 4})
    r = paired_compare(per, "X", "Y", "ndcg@3")
    assert r["mean_diff"] == pytest.approx(0.025)
    assert (r["wins"], r["losses"]) == (1, 1)
    assert "결론 내지 않음" in r["judgment"]
    per5 = pd.DataFrame({"iso3": list("ABCDE") * 2, "system": ["X"] * 5 + ["Y"] * 5,
                         "ndcg@3": [0.9] * 5 + [0.5] * 5, "evidence_level": ["충분"] * 10})
    assert "높다" in paired_compare(per5, "X", "Y", "ndcg@3")["judgment"]


def test_end_to_end_sample(tmp_path):
    res = run([f"public_fallback={SAMPLE_PRED}", f"service_korea={SAMPLE_PRED}"], str(SAMPLE_TRUTH),
              str(tmp_path), weights_path=str(SAMPLE_MIX), n_boot=500,
              compare=["Cultural-Neighbor@service_korea - Popularity@public_fallback"])
    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "DUMMY" in report and "서비스 데이터" in report   # service_korea 사전값 경고
    per = res["per"]
    assert len(set(per["system"])) == 8 and per["ndcg@3"].between(0, 1).all()
    s = res["summary"]
    assert {"macro", "국적 구성 가중"} <= set(s["weighting"])
    rnd = s[(s["system"] == "RANDOM (기대값)") & (s["breakdown"] == "전체") & (s["weighting"] == "macro")]
    assert rnd["capture@3"].iloc[0] == pytest.approx(0.5)
    # 중국은 hair/spa 50:50 → 둘 중 하나를 1위에 둔 모델은 top1 = 1
    chn = per[(per["iso3"] == "CHN")]
    assert set(chn["truth_top"]) == {"hair/spa"}
    pairs = res["pairs"]
    assert "지정 비교" in set(pairs["hypothesis"])
    assert {"public_fallback", "service_korea"} <= set(per["prior"])
    for f in ("per_country.csv", "summary.csv", "paired.csv"):
        assert (tmp_path / f).exists()


def test_cli_rejects_unknown_compare(tmp_path):
    with pytest.raises(SystemExit, match="--compare"):
        main(["--pred", str(SAMPLE_PRED), "--truth", str(SAMPLE_TRUTH), "--out", str(tmp_path),
              "--boot", "100", "--compare", "Nope - Popularity"])
