"""입력 파일 읽기와 형식 검사 (평가 코드 v2, 형식은 docs/DATA_CONTRACT.md v0.2).

세 가지 입력을 받는다.
1) 모델 출력 (준화, model/outputs/recommendations.csv 그대로):
   model, iso3, rank, menu, score, exp_share, evidence (+ name_ko, prior, sub_menu 등 다른 열은 있어도 됨)
2) 정답 (인묵, 서비스 집계): iso3, menu, share_pct (또는 share). period, source는 있으면 씀
3) (선택) 국적 구성 가중치: iso3, weight_pct  ← '그룹별 국적 구성' 비율. 건수가 아님

v1과 다른 점
- 메뉴 4개(대문자) → 6개(hair makeup nail esth spa pc). 옛 코드(HEADSPA 등)는 자동 변환
- 모델 이름 B0/B1/B2 → Popularity / Country-Evidence / Cultural-Neighbor / Social-Signal.
  B0·B1·B2·B2S로 적어도 자동 변환
- 사전값(prior) 태그: 같은 모델을 사전값 두 가지로 돌린 결과를 한 번에 평가
- 정답에 count(건수) 열이 오면 나라 안 비율로만 바꿔 쓰고 건수는 어디에도 남기지 않는다 (확정 사항 7)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"

EVIDENCE_VALUES = ("observed", "social", "borrowed", "popularity")
TRUTH_SOURCES = ("service", "DUMMY")
NO_PRIOR = "-"


class DataError(ValueError):
    """형식이 약속과 다를 때. 메시지에 고칠 곳을 적는다."""


# ------------------------------------------------------------------ config
def load_menus() -> pd.DataFrame:
    return pd.read_csv(CONFIG / "menus.csv", encoding="utf-8")


def eval_menus() -> list[str]:
    m = load_menus()
    return m.loc[m["eval_target"] == "Y", "menu_code"].tolist()


def menu_alias_map() -> dict[str, str]:
    """대소문자 무시: 'HEADSPA' → 'spa', 'Hair' → 'hair' 등."""
    out: dict[str, str] = {}
    for _, r in load_menus().iterrows():
        out[r["menu_code"].lower()] = r["menu_code"]
        for a in str(r.get("aliases", "") or "").split("|"):
            if a.strip():
                out[a.strip().lower()] = r["menu_code"]
    return out


def load_models() -> pd.DataFrame:
    return pd.read_csv(CONFIG / "models.csv", encoding="utf-8")


def model_alias_map() -> dict[str, str]:
    out: dict[str, str] = {}
    for _, r in load_models().iterrows():
        out[r["model"].lower()] = r["model"]
        out[r["code"].lower()] = r["model"]
    return out


def baseline_model() -> str:
    m = load_models()
    return m.loc[m["role"] == "baseline", "model"].iloc[0]


def load_priors() -> pd.DataFrame:
    return pd.read_csv(CONFIG / "priors.csv", encoding="utf-8")


def prior_data_type(prior: str) -> str:
    """'public' / 'service' / 'unknown'."""
    p = load_priors().set_index("prior")["data_type"]
    return str(p.get(prior, "unknown")) if prior != NO_PRIOR else "unknown"


def load_regions() -> pd.DataFrame:
    return pd.read_csv(CONFIG / "regions.csv", encoding="utf-8")


# ------------------------------------------------------------------ helpers
def _read_csv(path: str | Path) -> pd.DataFrame:
    # 엑셀에서 저장한 BOM 포함 CSV도 읽는다
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"iso3": str})


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise DataError(f"[{name}] 필요한 열이 없습니다: {missing}. 현재 열: {list(df.columns)}")


def _map_menus(col: pd.Series) -> tuple[pd.Series, list[str]]:
    amap = menu_alias_map()
    raw = col.astype(str).str.strip()
    mapped = raw.str.lower().map(amap)
    unknown = sorted(raw[mapped.isna()].unique())
    return mapped, unknown


def system_label(model: str, prior: str) -> str:
    return model if prior == NO_PRIOR else f"{model}@{prior}"


# ------------------------------------------------------------------ predictions
def load_predictions(path: str | Path, warnings: list[str] | None = None,
                     prior: str | None = None) -> pd.DataFrame:
    """모델 출력 읽기 + 검사. 문제가 있으면 DataError.

    prior: 이 파일 전체에 붙일 사전값 태그. 파일에 prior 열이 있으면 그 값을 쓴다.
    반환 열: system, model, prior, iso3, name_ko, rank, menu, score, exp_share, evidence
    """
    warnings = warnings if warnings is not None else []
    df = _read_csv(path)
    _require_columns(df, ["model", "iso3", "rank", "menu", "score", "exp_share", "evidence"], "모델 출력")
    df["iso3"] = df["iso3"].astype(str).str.strip().str.upper()
    df["evidence"] = df["evidence"].astype(str).str.strip().str.lower()
    if "prior" in df.columns:
        if prior is not None:
            warnings.append(f"{Path(path).name}: 파일의 prior 열을 쓰고 태그 '{prior}'는 무시했습니다")
        df["prior"] = df["prior"].fillna(NO_PRIOR).astype(str).str.strip()
    else:
        df["prior"] = prior or NO_PRIOR

    targets = eval_menus()
    errors: list[str] = []

    mmap = model_alias_map()
    raw_model = df["model"].astype(str).str.strip()
    df["model"] = raw_model.str.lower().map(mmap)
    bad_model = sorted(raw_model[df["model"].isna()].unique())
    if bad_model:
        errors.append(f"model 값은 config/models.csv의 이름이나 코드여야 합니다 "
                      f"({sorted(set(mmap.values()))}): {bad_model}")

    df["menu"], bad_code = _map_menus(df["menu"])
    if bad_code:
        errors.append(f"config/menus.csv에 없는 메뉴 코드: {bad_code}")
    off = sorted(set(df["menu"].dropna()) - set(targets))
    if off:
        errors.append(f"추천 대상이 아닌 메뉴가 있습니다(대상: {targets}): {off}")

    bad_iso = sorted({v for v in df["iso3"] if not (len(v) == 3 and v.isalpha())})
    if bad_iso:
        errors.append(f"iso3는 영문 3글자여야 합니다: {bad_iso}")
    bad_ev = sorted(set(df["evidence"]) - set(EVIDENCE_VALUES))
    if bad_ev:
        errors.append(f"evidence 값은 {EVIDENCE_VALUES} 중 하나여야 합니다: {bad_ev}")
    if errors:
        raise DataError("모델 출력 형식 오류\n- " + "\n- ".join(errors))

    for (pr, model, iso3), g in df.groupby(["prior", "model", "iso3"]):
        key = f"{system_label(model, pr)}/{iso3}"
        if sorted(g["menu"]) != sorted(targets):
            errors.append(f"{key}: 메뉴 {len(targets)}개가 한 번씩 있어야 합니다. 현재 {sorted(g['menu'])}")
        if sorted(g["rank"].tolist()) != list(range(1, len(targets) + 1)):
            errors.append(f"{key}: rank는 1~{len(targets)}가 한 번씩이어야 합니다. 현재 {sorted(g['rank'].tolist())}")
        s = g["exp_share"].sum()
        if abs(s - 1) > 0.01:
            errors.append(f"{key}: exp_share 합이 1이 아닙니다 ({s:.3f})")
        by_rank = g.sort_values("rank")
        if not by_rank["score"].is_monotonic_decreasing:
            errors.append(f"{key}: score가 큰 순서와 rank 순서가 다릅니다")
        if not by_rank["exp_share"].is_monotonic_decreasing:
            warnings.append(f"{key}: exp_share 순서와 rank 순서가 다릅니다 (평가는 rank 기준)")
        sc = by_rank["score"].to_numpy()
        if len(sc) > 3 and abs(sc[2] - sc[3]) < 1e-9:
            warnings.append(f"{key}: 3위와 4위 score가 같습니다. 상위 3개가 입력 순서로 정해졌습니다")
        if len(errors) > 30:
            break
    if errors:
        raise DataError("모델 출력 형식 오류\n- " + "\n- ".join(errors[:30]))

    # 기준선(인기순)은 국적을 쓰지 않으므로 모든 나라에서 순위가 같아야 한다
    base = baseline_model()
    for pr, g in df[df["model"] == base].groupby("prior"):
        orders = g.sort_values("rank").groupby("iso3")["menu"].apply(tuple)
        if orders.nunique() > 1:
            warnings.append(f"{system_label(base, pr)}의 메뉴 순서가 나라마다 다릅니다. 국적 정보가 섞였는지 확인 필요")

    # 모델마다 같은 나라를 다루는지
    df["system"] = [system_label(m, p) for m, p in zip(df["model"], df["prior"])]
    sets = df.groupby("system")["iso3"].apply(frozenset)
    if sets.nunique() > 1:
        detail = {m: len(s) for m, s in sets.items()}
        warnings.append(f"모델마다 출력 국가 수가 다릅니다: {detail}")

    if "name_ko" not in df.columns:
        df["name_ko"] = pd.NA
    names = load_regions().set_index("iso3")["name_ko"]
    df["name_ko"] = df["name_ko"].fillna(df["iso3"].map(names)).fillna(df["iso3"])

    cols = ["system", "model", "prior", "iso3", "name_ko", "rank", "menu", "score", "exp_share", "evidence"]
    return df[cols].sort_values(["prior", "model", "iso3", "rank"]).reset_index(drop=True)


def load_prediction_files(specs: list[str], warnings: list[str] | None = None) -> pd.DataFrame:
    """'경로' 또는 '사전값태그=경로' 여러 개를 읽어 하나로 합친다."""
    warnings = warnings if warnings is not None else []
    parts = []
    for spec in specs:
        tag, path = (spec.split("=", 1) if "=" in spec and not Path(spec).exists() else (None, spec))
        parts.append(load_predictions(path, warnings, prior=tag))
    df = pd.concat(parts, ignore_index=True)
    dup = df[df.duplicated(["system", "iso3", "menu"], keep=False)]
    if not dup.empty:
        raise DataError(f"같은 모델·사전값이 두 파일에 있습니다: {sorted(dup['system'].unique())}. "
                        f"'태그=경로'로 사전값을 구분해 주세요")
    return df


# ------------------------------------------------------------------ truth
def load_truth(path: str | Path, warnings: list[str] | None = None) -> pd.DataFrame:
    """정답(국적별 메뉴 비중) 읽기 + 평가 대상 메뉴 안에서 합 1로 다시 맞춤.

    값 열은 share_pct(%) 또는 share(0~1). count(건수)가 오면 비율로만 바꿔 쓰고 경고한다.
    반환: iso3, menu, share (0~1, 나라 안 합 1), period, source
    """
    warnings = warnings if warnings is not None else []
    df = _read_csv(path)
    _require_columns(df, ["iso3", "menu"], "정답")
    val = next((c for c in ("share_pct", "share", "count") if c in df.columns), None)
    if val is None:
        raise DataError(f"[정답] 값 열이 없습니다. share_pct(%) 열을 넣어 주세요. 현재 열: {list(df.columns)}")
    if val == "count":
        warnings.append("[정답] 건수(count) 열을 받았습니다. 나라 안 비율로만 바꿔 썼고, 건수는 결과 파일에 "
                        "남기지 않았습니다. 확정 사항 7에 따라 다음부터는 share_pct로 받아 주세요")
    df["value"] = df[val].astype(float)
    df["iso3"] = df["iso3"].astype(str).str.strip().str.upper()
    df["period"] = df["period"].astype(str) if "period" in df.columns else "미기재"
    df["source"] = df["source"].astype(str).str.strip() if "source" in df.columns else "service"

    df["menu"], unknown = _map_menus(df["menu"])
    if unknown:
        raise DataError(f"[정답] 표준 메뉴 코드에 없는 값: {unknown}. config/menus.csv 코드나 aliases로 바꿔 주세요")
    bad_src = sorted(set(df["source"]) - set(TRUTH_SOURCES))
    if bad_src:
        raise DataError(f"[정답] source는 {TRUTH_SOURCES} 중 하나여야 합니다: {bad_src}")
    if (df["value"] < 0).any():
        raise DataError("[정답] 값에 음수가 있습니다")
    # 옛 코드 두 개가 같은 메뉴로 합쳐지는 경우(HEADSPA + SPA 등)는 더한다
    dup = df[df.duplicated(["iso3", "menu"], keep=False)]
    if not dup.empty:
        warnings.append(f"[정답] 같은 나라·메뉴가 두 줄 이상이라 더했습니다: "
                        f"{sorted(set(map(tuple, dup[['iso3', 'menu']].values.tolist())))[:8]}")
    if df["period"].nunique() > 1:
        warnings.append(f"[정답] 기간이 여러 개입니다: {sorted(df['period'].unique())}")
    if "KOR" in set(df["iso3"]):
        warnings.append("[정답] 한국(KOR) 행은 추천 대상이 아니라 뺐습니다. 사전값 출처와 정답이 겹치지 않는지 확인하세요")
        df = df[df["iso3"] != "KOR"]

    targets = eval_menus()
    dropped = df[~df["menu"].isin(targets)]
    if not dropped.empty:
        warnings.append(
            f"[정답] 평가 대상이 아닌 메뉴 {sorted(dropped['menu'].unique())}는 빼고, "
            f"남은 {len(targets)}개 메뉴 안에서 비중을 다시 100%로 맞췄습니다"
        )
    df = df[df["menu"].isin(targets)]
    meta = df.groupby("iso3")[["period", "source"]].first()
    df = df.groupby(["iso3", "menu"], as_index=False)["value"].sum()

    # 나라마다 메뉴를 모두 갖추게: 없는 메뉴는 0으로 본다
    full = pd.MultiIndex.from_product([sorted(df["iso3"].unique()), targets], names=["iso3", "menu"])
    filled = df.set_index(["iso3", "menu"]).reindex(full)
    n_missing = int(filled["value"].isna().sum())
    if n_missing:
        warnings.append(f"[정답] 값이 없는 칸 {n_missing}개를 0으로 채웠습니다")
    filled["value"] = filled["value"].fillna(0.0)
    df = filled.reset_index()

    totals = df.groupby("iso3")["value"].transform("sum")
    zero = sorted(df.loc[totals == 0, "iso3"].unique())
    if zero:
        warnings.append(f"[정답] 평가 대상 메뉴 값이 0인 나라는 평가에서 뺐습니다: {zero}")
    df = df[totals > 0].copy()
    df["share"] = df["value"] / df.groupby("iso3")["value"].transform("sum")
    df = df.join(meta, on="iso3")
    return df[["iso3", "menu", "share", "period", "source"]].reset_index(drop=True)


# ------------------------------------------------------------------ weights
def load_weights(path: str | Path, warnings: list[str] | None = None) -> pd.Series:
    """국적 구성 비중 (iso3, weight_pct). 평가 나라 안에서 합 1로 다시 맞추는 것은 집계 때 한다."""
    warnings = warnings if warnings is not None else []
    w = _read_csv(path)
    col = next((c for c in ("weight_pct", "share_pct", "weight") if c in w.columns), None)
    _require_columns(w, ["iso3"], "가중치")
    if col is None:
        raise DataError(f"[가중치] weight_pct 열이 필요합니다. 현재 열: {list(w.columns)}")
    w["iso3"] = w["iso3"].astype(str).str.strip().str.upper()
    s = w.set_index("iso3")[col].astype(float)
    if (s < 0).any():
        raise DataError("[가중치] 음수가 있습니다")
    if s.index.duplicated().any():
        raise DataError("[가중치] 같은 나라가 두 번 이상 있습니다")
    return s
