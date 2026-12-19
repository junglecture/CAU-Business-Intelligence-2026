"""코드 확인용 가짜 데이터 생성 (평가 코드 v2 형식). 숫자에 의미 없음.

- data/sample/model_output_sample.csv : 4개 모델 × 12개국 × 6개 메뉴 (model/outputs/recommendations.csv 형식)
- data/sample/truth_DUMMY.csv         : 서비스 정답 형식의 가짜 값 (source=DUMMY).
                                        옛 메뉴 코드(HEADSPA 등)와 평가 밖 메뉴(PHOTO), 1위 동점(중국)을 일부러 섞음
- data/sample/country_mix_DUMMY.csv   : 국적 구성 비중 가짜 값 (가중 평균 확인용)

실행: python scripts/make_sample_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sample"
MENUS = ["hair", "makeup", "nail", "esth", "spa", "pc"]
LEGACY = {"spa": "HEADSPA", "pc": "PERSONAL_COLOR", "nail": "NAIL_LASH", "esth": "SKINCARE_SPA"}
COUNTRIES = {"JPN": "일본", "CHN": "중국", "TWN": "대만", "HKG": "홍콩", "USA": "미국", "GBR": "영국",
             "AUS": "호주", "SGP": "싱가포르", "THA": "태국", "VNM": "베트남", "IDN": "인도네시아", "MNG": "몽골"}
MODELS = ["Popularity", "Country-Evidence", "Cultural-Neighbor", "Social-Signal"]
NOISE = {"Country-Evidence": 1.0, "Cultural-Neighbor": 0.7, "Social-Signal": 0.8}


def rows_from_scores(model, iso3, name, scores, evidence):
    share = np.exp(scores) / np.exp(scores).sum()
    order = np.argsort(-scores, kind="stable")
    share_r = np.round(share, 4)
    share_r[order[0]] += round(1 - share_r.sum(), 4)  # 반올림 오차는 1위에
    return [(model, iso3, name, r + 1, MENUS[i], round(float(scores[i]), 4), float(share_r[i]), evidence[i])
            for r, i in enumerate(order)]


def main():
    rng = np.random.default_rng(7)
    pred, truth, mix = [], [], []
    base = np.log(np.array([0.40, 0.08, 0.05, 0.04, 0.18, 0.25]))  # 전체 인기순 (가짜)
    for iso3, name in COUNTRIES.items():
        true_share = rng.dirichlet([3, 2, 1, 0.7, 2, 1.5])
        if iso3 == "CHN":  # 1위 동점 (hit@k 동점 처리 확인용)
            true_share = np.array([0.35, 0.10, 0.05, 0.05, 0.35, 0.10])
        logt = np.log(true_share)
        n_obs = int(rng.integers(0, 4))
        ev = ["observed"] * n_obs + list(rng.choice(["borrowed", "popularity"], len(MENUS) - n_obs))
        rng.shuffle(ev)
        for model in MODELS:
            if model == "Popularity":
                pred += rows_from_scores(model, iso3, name, base, ["popularity"] * len(MENUS))
                continue
            s = 0.5 * base + 0.5 * logt + rng.normal(0, NOISE[model], len(MENUS))
            e = list(ev)
            if model == "Social-Signal":
                e = [x if x != "popularity" or i == 3 else "social" for i, x in enumerate(e)]
            pred += rows_from_scores(model, iso3, name, s, e)
        photo = round(float(rng.uniform(0, 6)), 1)  # 평가 대상 밖 메뉴가 섞여 오는 경우 확인용
        pct = np.round(true_share * (100 - photo), 1)
        for m, v in zip(MENUS, pct):
            code = LEGACY.get(m, m.upper()) if iso3 in ("JPN", "USA") else m  # 옛 코드로 오는 경우
            if v > 0:
                truth.append((iso3, code, float(v), "2025-11~2026-10", "DUMMY"))
        truth.append((iso3, "PHOTO", photo, "2025-11~2026-10", "DUMMY"))
        mix.append((iso3, float(rng.integers(1, 30))))

    cols = ["model", "iso3", "name_ko", "rank", "menu", "score", "exp_share", "evidence"]
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(pred, columns=cols).to_csv(OUT / "model_output_sample.csv", index=False, encoding="utf-8")
    pd.DataFrame(truth, columns=["iso3", "menu", "share_pct", "period", "source"]).to_csv(
        OUT / "truth_DUMMY.csv", index=False, encoding="utf-8")
    m = pd.DataFrame(mix, columns=["iso3", "weight_pct"])
    m["weight_pct"] = (m["weight_pct"] / m["weight_pct"].sum() * 100).round(1)
    m.to_csv(OUT / "country_mix_DUMMY.csv", index=False, encoding="utf-8")
    print("저장:", OUT)


if __name__ == "__main__":
    main()
