"""오프라인 평가 v2: 추천 모델(4종 × 사전값)의 국적별 추천 순위를 서비스 과거 비중과 비교.

평가 코드가 세 군데(evaluation/offline.py v1, model/kbrec/evaluate.py, 11/29 1차 평가 스크립트)에
흩어져 있던 것을 이 파일 하나로 합쳤다. 판정 기준은 v1과 같다 (docs/EVAL_SPEC.md v0.2).

실행 예:
    # 모델 출력 하나
    python -m evaluation.offline --pred model/outputs/recommendations.csv \
        --truth data/private/truth_service.csv --out outputs/offline_v2

    # 사전값 두 가지 결과를 같이 (태그=경로)
    python -m evaluation.offline \
        --pred public_fallback=data/private/recs_public.csv \
        --pred service_korea=data/private/recs_korea.csv \
        --truth data/private/truth_service.csv \
        --weights data/private/country_mix.csv \
        --compare "Cultural-Neighbor@service_korea - Popularity@public_fallback" \
        --out outputs/offline_v2

결과 파일 (out 폴더):
    per_country.csv  모델 × 나라별 점수
    summary.csv      모델별 / 근거 수준별 / 권역별 평균 (+ 가중 평균, 무작위 기대값)
    paired.csv       모델 간 짝 비교 (같은 나라끼리 차이, 나라 단위 부트스트랩 95% 구간, 판정 문장)
    report.md        사람이 읽는 요약
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
from pathlib import Path

import numpy as np
import pandas as pd

from . import metrics as M
from .data import (NO_PRIOR, DataError, baseline_model, eval_menus, load_prediction_files, load_regions,
                   load_truth, load_weights, prior_data_type, system_label)

EVAL_VERSION = "v2 (EVAL_SPEC v0.2)"
EVIDENCE_ORDER = ["충분", "보정", "추정"]
RANDOM = "RANDOM (기대값)"
N_BOOT = 10_000
SEED = 42

# (비교 모델, 기준 모델, 가설). 같은 사전값 안에서만 비교한다.
DEFAULT_PAIRS = [
    ("Country-Evidence", "Popularity", "H2: 국적 정보가 인기순보다 나은가"),
    ("Cultural-Neighbor", "Country-Evidence", "H3(전체): 문화 가설이 국적 정보만보다 나은가"),
    ("Cultural-Neighbor", "Popularity", "B2 vs 기준선"),
    ("Social-Signal", "Cultural-Neighbor", "확장: 유튜브 근거를 더하면 나은가"),
]
H3 = ("Cultural-Neighbor", "Country-Evidence")


def metric_cols(k: int = 3) -> list[str]:
    return [f"ndcg@{k}", f"hit@{k}", "top1", f"capture@{k}", "cross_entropy", "spearman"]


# ------------------------------------------------------------------ scoring
def evidence_level(pred: pd.DataFrame) -> pd.DataFrame:
    """나라별 근거 수준. Country-Evidence 출력에서 그 나라 공개 근거(observed)가 있는 메뉴 수.

    observed 2개 이상 → 충분, 1개 → 보정, 0개 → 추정. 유튜브(social)는 세지 않는다.
    공개 근거는 사전값과 무관하므로 첫 사전값의 출력을 쓴다.
    """
    for base in ("Country-Evidence", "Cultural-Neighbor"):
        sub = pred[pred["model"] == base]
        if not sub.empty:
            break
    else:
        return pd.DataFrame(columns=["iso3", "n_observed", "evidence_level"])
    sub = sub[sub["prior"] == sorted(sub["prior"].unique())[0]]
    n_obs = sub.assign(obs=sub["evidence"].eq("observed")).groupby("iso3")["obs"].sum().astype(int)

    def level(n: int) -> str:
        return "충분" if n >= 2 else ("보정" if n == 1 else "추정")

    return pd.DataFrame({"iso3": n_obs.index, "n_observed": n_obs.values,
                         "evidence_level": [level(n) for n in n_obs.values]})


def score_countries(pred: pd.DataFrame, truth: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    """시스템(모델@사전값) × 나라별 지표. 정답이 있는 나라만."""
    truth_map = {iso: dict(zip(g["menu"], g["share"])) for iso, g in truth.groupby("iso3")}
    rows = []
    for (system, iso3), g in pred.groupby(["system", "iso3"]):
        if iso3 not in truth_map:
            continue
        t = truth_map[iso3]
        g = g.sort_values("rank")
        ranked = g["menu"].tolist()
        share = dict(zip(g["menu"], g["exp_share"]))
        rows.append({
            "system": system, "model": g["model"].iloc[0], "prior": g["prior"].iloc[0],
            "iso3": iso3, "name_ko": g["name_ko"].iloc[0],
            "ranked": " > ".join(ranked),
            "truth_top": "/".join(sorted(M.truth_top_menus(t))),
            f"ndcg@{k}": M.ndcg_at_k(ranked, t, k),
            f"hit@{k}": M.hit_at_k(ranked, t, k),
            "top1": M.top1_match(ranked, t),
            f"capture@{k}": M.capture_at_k(ranked, t, k),
            "cross_entropy": M.cross_entropy(share, t),
            "spearman": M.spearman(ranked, t),
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    return _attach_country_info(out, pred).sort_values(["prior", "model", "iso3"]).reset_index(drop=True)


def random_reference(truth: pd.DataFrame, pred: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    """메뉴 순서·비중을 무작위(균등)로 정했을 때의 나라별 기대값. 바닥 기준."""
    n = len(eval_menus())
    rows = []
    for iso3, g in truth.groupby("iso3"):
        t = dict(zip(g["menu"], g["share"]))
        rows.append({
            "system": RANDOM, "model": RANDOM, "prior": NO_PRIOR, "iso3": iso3,
            f"ndcg@{k}": M.random_ndcg_at_k(t, k),
            f"hit@{k}": M.random_hit_at_k(t, k),
            "top1": M.random_hit_at_k(t, 1),
            f"capture@{k}": k / n,
            "cross_entropy": M.cross_entropy({m: 1 / n for m in t}, t),
            "spearman": 0.0,
        })
    out = pd.DataFrame(rows)
    out = out[out["iso3"].isin(pred["iso3"])]
    return _attach_country_info(out, pred).reset_index(drop=True)


def _attach_country_info(df: pd.DataFrame, pred: pd.DataFrame) -> pd.DataFrame:
    regions = load_regions()[["iso3", "region_ko"]]
    df = df.merge(regions, on="iso3", how="left")
    df["region_ko"] = df["region_ko"].fillna("미분류")
    return df.merge(evidence_level(pred), on="iso3", how="left")


# ------------------------------------------------------------------ aggregation
def summarize(per: pd.DataFrame, rand: pd.DataFrame, k: int = 3,
              weights: pd.Series | None = None) -> pd.DataFrame:
    """모델별·근거 수준별·권역별 평균. 기본은 나라마다 같은 무게(macro).

    weights(국적 구성 비중)를 주면 '전체' 행에 가중 평균을 따로 붙인다(보조).
    """
    cols = metric_cols(k)
    both = pd.concat([per, rand], ignore_index=True)
    parts = []
    for by, label in [(None, "전체"), ("evidence_level", "근거 수준"), ("region_ko", "권역")]:
        keys = ["system"] + ([by] if by else [])
        g = both.groupby(keys, sort=False)
        s = g[cols].mean()
        s["n_countries"] = g.size()
        s = s.reset_index()
        s.insert(0, "breakdown", label)
        s.insert(2, "group", s[by] if by else "전체")
        if by:
            s = s.drop(columns=[by])
        s.insert(3, "weighting", "macro")
        parts.append(s)
    if weights is not None:
        rows = []
        for system, g in both.groupby("system", sort=False):
            w = g["iso3"].map(weights).fillna(0.0).to_numpy()
            if w.sum() <= 0:
                continue
            w = w / w.sum()
            r = {"breakdown": "전체", "system": system, "group": "전체", "weighting": "국적 구성 가중"}
            for c in cols:
                v = g[c].to_numpy(dtype=float)
                ok = ~np.isnan(v)
                r[c] = float((v[ok] * w[ok]).sum() / w[ok].sum()) if ok.any() else float("nan")
            r["n_countries"] = int((g["iso3"].map(weights).fillna(0) > 0).sum())
            rows.append(r)
        parts.append(pd.DataFrame(rows))
    return pd.concat(parts, ignore_index=True)


def judge(r: dict, metric: str) -> str:
    """EVAL_SPEC 5절 판정 문장. 지표가 '낮을수록 좋음'이면 방향을 뒤집는다."""
    n = r.get("n_countries", 0)
    if n == 0:
        return ""
    a, b = r["compare"].split(" - ")
    if n < 5:
        return f"나라 {n}개: 수치만 적고 결론 내지 않음"
    lower_better = metric == "cross_entropy"
    lo, hi = r["ci95_low"], r["ci95_high"]
    if lo > 0:
        return f"{a}의 {metric} 값이 {b}보다 {'높다 (나쁨)' if lower_better else '높다'}"
    if hi < 0:
        return f"{a}의 {metric} 값이 {b}보다 {'낮다 (좋음)' if lower_better else '낮다'}"
    sign = "+" if r["mean_diff"] > 0 else ("-" if r["mean_diff"] < 0 else "0")
    return f"차이를 확인하지 못했다 (방향 {sign})"


def paired_compare(per: pd.DataFrame, a: str, b: str, metric: str, n_boot: int = N_BOOT,
                   seed: int = SEED, group: str | None = None, label: str = "") -> dict:
    """같은 나라끼리 (a - b) 차이. 나라 단위 부트스트랩으로 평균 차이의 95% 구간."""
    sub = per if group is None else per[per["evidence_level"] == group]
    wide = sub.pivot_table(index="iso3", columns="system", values=metric)
    if a not in wide or b not in wide:
        return {}
    d = (wide[a] - wide[b]).dropna().to_numpy()
    n = len(d)
    res = {"compare": f"{a} - {b}", "hypothesis": label, "metric": metric,
           "group": group or "전체", "n_countries": n}
    if n == 0:
        return res
    rng = np.random.default_rng(seed)
    boots = d[rng.integers(0, n, size=(n_boot, n))].mean(axis=1)
    eps = 1e-9
    res.update({
        "mean_diff": float(d.mean()),
        "ci95_low": float(np.percentile(boots, 2.5)),
        "ci95_high": float(np.percentile(boots, 97.5)),
        "wins": int((d > eps).sum()),
        "ties": int((np.abs(d) <= eps).sum()),
        "losses": int((d < -eps).sum()),
    })
    res["judgment"] = judge(res, metric)
    return res


def all_pairs(per: pd.DataFrame, k: int = 3, extra: list[tuple[str, str]] | None = None,
              n_boot: int = N_BOOT, seed: int = SEED) -> pd.DataFrame:
    rows = []
    systems = set(per["system"])
    for prior in sorted(per["prior"].unique()):
        for a, b, label in DEFAULT_PAIRS:
            sa, sb = system_label(a, prior), system_label(b, prior)
            if sa in systems and sb in systems:
                for metric in (f"ndcg@{k}", "spearman"):
                    rows.append(paired_compare(per, sa, sb, metric, n_boot, seed, label=label))
        # H3: 근거가 약한 나라에서 문화 가설이 특히 나은가
        sa, sb = system_label(H3[0], prior), system_label(H3[1], prior)
        if sa in systems and sb in systems:
            for lvl in EVIDENCE_ORDER:
                r = paired_compare(per, sa, sb, f"ndcg@{k}", n_boot, seed, group=lvl,
                                   label="H3: 근거 수준별")
                if r.get("n_countries", 0) > 0:
                    rows.append(r)
    for a, b in extra or []:
        missing = [s for s in (a, b) if s not in systems]
        if missing:
            raise DataError(f"--compare에 없는 모델 이름: {missing}. 사용 가능: {sorted(systems)}")
        rows.append(paired_compare(per, a, b, f"ndcg@{k}", n_boot, seed, label="지정 비교"))
    return pd.DataFrame([r for r in rows if r])


# ------------------------------------------------------------------ report
def _md_table(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else floatfmt.format(v)
        return "" if v is None or (isinstance(v, float) and math.isnan(v)) else str(v)
    head = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "|".join(["---"] * len(df.columns)) + "|"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, sep, *body])


def write_report(out: Path, per: pd.DataFrame, summ: pd.DataFrame, pairs: pd.DataFrame,
                 truth: pd.DataFrame, warnings: list[str], pred_specs: list[str], truth_path: str,
                 weights_path: str | None, k: int = 3) -> None:
    cols = ["system", "n_countries"] + metric_cols(k)
    lines = [f"# 오프라인 평가 결과 — 평가 코드 {EVAL_VERSION}", ""]
    if (truth["source"] == "DUMMY").any():
        lines += ["> ⚠️ **가짜(DUMMY) 정답으로 돌린 결과입니다. 숫자에 의미가 없습니다. 코드 확인용입니다.**", ""]
    service_priors = sorted(p for p in per["prior"].unique() if prior_data_type(p) == "service")
    if service_priors:
        lines += [f"> ⚠️ 사전값 `{', '.join(service_priors)}`는 **서비스 데이터**입니다. 확정 사항 2번"
                  "(사전값은 공개 데이터로만)을 바꾸는 값이라, 팀 결정 전에는 참고 결과로만 봅니다. "
                  "정답과 같은 화면 노출 편향을 공유하므로 점수가 낙관적일 수 있습니다.", ""]
    lines += [
        f"- 실행: {dt.datetime.now():%Y-%m-%d %H:%M}",
        f"- 모델 출력: {', '.join(f'`{p}`' for p in pred_specs)}",
        f"- 정답: `{truth_path}` (기간: {', '.join(sorted(truth['period'].astype(str).unique()))})",
        f"- 가중치(국적 구성 비중): {f'`{weights_path}`' if weights_path else '없음 (나라마다 같은 무게만 계산)'}",
        f"- 평가 나라 수: {per['iso3'].nunique()}개, 평가 메뉴 {len(eval_menus())}개: {', '.join(eval_menus())}",
        "- 정답은 서비스 과거 기록이라 **과거 화면 노출 순서의 영향이 섞여 있습니다. 참고 지표로만 봅니다.**",
        "",
        f"## 1. 모델별 평균 (나라마다 같은 무게) — 주 지표 NDCG@{k}",
        "",
    ]
    total = summ[(summ["breakdown"] == "전체") & (summ["weighting"] == "macro")]
    lines += [_md_table(total[cols]), ""]
    lines += [f"- `{RANDOM}`: 메뉴 순서를 무작위로 정했을 때(720개 순서 평균), 예상 비중은 균등일 때의 값입니다.",
              f"- capture@{k}: 상위 {k}개 메뉴가 덮는 실제 비중. cross_entropy: 예상 비중(exp_share)이 실제와 "
              "얼마나 먼지(**낮을수록 좋음**).", ""]
    wt = summ[summ["weighting"] != "macro"]
    if not wt.empty:
        lines += ["### 1-1. 국적 구성 가중 평균 (보조)", "", _md_table(wt[cols]), "",
                  "가중 평균은 표본이 큰 나라(예: 일본)의 결과가 크게 반영됩니다. 판정은 1번 표로 합니다.", ""]

    lines += ["## 2. 모델 간 짝 비교 (같은 나라끼리 차이)", ""]
    if not pairs.empty:
        pc = ["compare", "hypothesis", "metric", "group", "n_countries", "mean_diff", "ci95_low", "ci95_high",
              "wins", "ties", "losses", "judgment"]
        lines += [_md_table(pairs[[c for c in pc if c in pairs.columns]]), ""]
        lines += [f"나라 단위 부트스트랩 {N_BOOT:,}회(seed {SEED}). 95% 구간이 0을 포함하면 차이가 있다고 말하지 않습니다. "
                  "나라 5개 미만이면 결론을 내지 않습니다.", ""]
    else:
        lines += ["비교할 모델 쌍이 없습니다.", ""]

    lines += ["## 3. 근거 수준별 평균", ""]
    ev = summ[summ["breakdown"] == "근거 수준"].copy()
    ev["group"] = pd.Categorical(ev["group"], EVIDENCE_ORDER, ordered=True)
    lines += [_md_table(ev.sort_values(["group", "system"])[["group"] + cols]), ""]
    lines += ["근거 수준: Country-Evidence 출력에서 그 나라 공개 근거(observed)가 있는 메뉴 수. "
              "2개 이상 충분, 1개 보정, 0개 추정. 유튜브(social)는 세지 않음.", ""]

    lines += ["## 4. 권역별 평균", ""]
    rg = summ[summ["breakdown"] == "권역"]
    lines += [_md_table(rg.sort_values(["group", "system"])[["group"] + cols]), ""]

    lines += ["## 5. 나라별 결과", ""]
    pc = ["system", "iso3", "name_ko", "evidence_level", "ranked", "truth_top", f"ndcg@{k}", f"hit@{k}",
          f"capture@{k}"]
    lines += [_md_table(per[pc]), ""]

    base = baseline_model()
    lines += [f"## 6. 실패 사례 (기준선 밖 모델이 실제 1위 메뉴를 상위 {k}개에 못 넣은 나라)", ""]
    fail = per[(per["model"] != base) & (per[f"hit@{k}"] == 0)]
    lines += [_md_table(fail[pc]) if not fail.empty else "없음", ""]

    lines += ["## 7. 경고", ""]
    lines += [f"- {w}" for w in warnings] if warnings else ["없음"]
    lines += ["", "## 8. 이 결과로 말할 수 없는 것", "",
              "- 정답은 예약이 아니라 클릭일 수 있고, 과거 화면 노출 순서의 영향이 섞여 있습니다. 효과 판단은 A/B로 합니다.",
              "- 표본이 적은 나라는 비중이 크게 흔들립니다. 나라 수가 적어 부트스트랩 구간이 넓습니다.",
              "- 국적은 처음 온 손님을 위한 시작점입니다. 개인 취향을 국적으로 설명하는 근거로 쓰지 않습니다.", ""]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


# ------------------------------------------------------------------ main
def parse_compare(items: list[str] | None) -> list[tuple[str, str]]:
    out = []
    for s in items or []:
        if " - " not in s:
            raise DataError(f"--compare 형식은 'A - B' 입니다 (공백 포함): {s}")
        a, b = (x.strip() for x in s.split(" - ", 1))
        out.append((a, b))
    return out


def run(pred: str | list[str], truth_path: str, out_dir: str, k: int = 3,
        weights_path: str | None = None, compare: list[str] | None = None,
        n_boot: int = N_BOOT, seed: int = SEED) -> dict:
    pred_specs = [pred] if isinstance(pred, str) else list(pred)
    warnings: list[str] = []
    preds = load_prediction_files(pred_specs, warnings)
    truth = load_truth(truth_path, warnings)
    weights = load_weights(weights_path, warnings) if weights_path else None

    no_truth = sorted(set(preds["iso3"]) - set(truth["iso3"]))
    if no_truth:
        warnings.append(f"정답이 없어 평가에서 빠진 나라 {len(no_truth)}개: {no_truth}")
    no_pred = sorted(set(truth["iso3"]) - set(preds["iso3"]))
    if no_pred:
        warnings.append(f"정답은 있지만 모델 출력이 없는 나라: {no_pred}")

    per = score_countries(preds, truth, k)
    if per.empty:
        raise SystemExit("모델 출력과 정답에 공통 나라가 없습니다.")
    if weights is not None:
        miss = sorted(set(per["iso3"]) - set(weights.index))
        if miss:
            warnings.append(f"[가중치] 가중치가 없는 나라는 가중 평균에서 0으로 봤습니다: {miss}")
    rand = random_reference(truth[truth["iso3"].isin(per["iso3"])], preds, k)
    summ = summarize(per, rand, k, weights)
    pairs = all_pairs(per, k, parse_compare(compare), n_boot, seed)

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    per.to_csv(out / "per_country.csv", index=False, encoding="utf-8-sig")
    summ.to_csv(out / "summary.csv", index=False, encoding="utf-8-sig")
    pairs.to_csv(out / "paired.csv", index=False, encoding="utf-8-sig")
    write_report(out, per, summ, pairs, truth, warnings, pred_specs, truth_path, weights_path, k)
    return {"per": per, "random": rand, "summary": summ, "pairs": pairs, "warnings": warnings}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=f"오프라인 평가 {EVAL_VERSION} (주 지표 NDCG@3)")
    p.add_argument("--pred", required=True, action="append",
                   help="모델 출력 CSV. 사전값이 여러 개면 '태그=경로'로 여러 번 (예: service_korea=recs.csv)")
    p.add_argument("--truth", required=True, help="정답 CSV: 서비스 국적별 메뉴 비중 (iso3, menu, share_pct)")
    p.add_argument("--weights", help="(선택) 국적 구성 비중 CSV (iso3, weight_pct). 가중 평균(보조)용")
    p.add_argument("--compare", action="append", help="추가 짝 비교. 예: 'Cultural-Neighbor@service_korea - Popularity@public_fallback'")
    p.add_argument("--out", required=True, help="결과 폴더")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--boot", type=int, default=N_BOOT, help="부트스트랩 횟수 (기본 10000, 설계서 고정값)")
    p.add_argument("--seed", type=int, default=SEED)
    args = p.parse_args(argv)
    try:
        res = run(args.pred, args.truth, args.out, args.k, args.weights, args.compare, args.boot, args.seed)
    except DataError as e:
        raise SystemExit(f"입력 오류:\n{e}")
    s = res["summary"]
    show = s[(s["breakdown"] == "전체")].drop(columns=["breakdown", "group"])
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(show.round(3).to_string(index=False))
        if not res["pairs"].empty:
            print()
            print(res["pairs"][["compare", "metric", "group", "mean_diff", "ci95_low", "ci95_high", "judgment"]]
                  .round(3).to_string(index=False))
    if res["warnings"]:
        print("\n경고:")
        for w in res["warnings"]:
            print(" -", w)
    print(f"\n결과: {args.out}/report.md")


if __name__ == "__main__":
    main()
