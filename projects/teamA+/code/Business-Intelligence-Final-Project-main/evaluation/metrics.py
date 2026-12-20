"""순위 평가 지표 (평가 코드 v2: evaluation/ 와 model/kbrec/ 가 이 파일 하나를 같이 씀).

모든 함수는 한 나라(국가 1개) 단위로 계산한다.
- ranked: 모델이 매긴 순서대로 정렬된 메뉴 코드 리스트 (1위가 맨 앞)
- truth:  {메뉴 코드: 실제 비중(0~1)} 딕셔너리. 평가 대상 메뉴 안에서 합이 1.
- pred_share: {메뉴 코드: 모델 예상 비중(exp_share)} 딕셔너리.

v1 → v2 변경
- hit_at_k / top1_match: 실제 1위가 동점이면 동점 메뉴 모두를 정답으로 본다.
  (kbrec/evaluate.py v1은 첫 메뉴만 정답으로 봐서 중국처럼 50:50인 나라에서 결과가 순서에 따라 바뀌었다.)
- capture_at_k, cross_entropy, random_expectation 추가 (11/29 1차 평가 스크립트에 있던 지표를 흡수).
"""
from __future__ import annotations

import math
from functools import lru_cache
from itertools import permutations

# 예상 비중이 0일 때 log(0)을 피하기 위한 하한
SHARE_FLOOR = 1e-6


def dcg(gains: list[float]) -> float:
    """DCG = sum_i gain_i / log2(i + 1), i는 1부터 시작하는 순위."""
    return sum(g / math.log2(i + 2) for i, g in enumerate(gains))


def ndcg_at_k(ranked: list[str], truth: dict[str, float], k: int = 3) -> float:
    """NDCG@k. gain은 실제 비중을 그대로 쓴다(선형 gain).

    이상적인 순서(IDCG)는 실제 비중이 큰 순서. 비중이 모두 0이면 NaN.
    """
    gains = [truth.get(m, 0.0) for m in ranked[:k]]
    ideal = sorted(truth.values(), reverse=True)[:k]
    idcg = dcg(ideal)
    if idcg <= 0:
        return float("nan")
    return dcg(gains) / idcg


def truth_top_menus(truth: dict[str, float], tol: float = 1e-9) -> set[str]:
    """실제 비중 1위 메뉴 집합. 동률이면 여러 개."""
    best = max(truth.values())
    return {m for m, v in truth.items() if abs(v - best) <= tol}


def hit_at_k(ranked: list[str], truth: dict[str, float], k: int = 3) -> float:
    """실제 1위 메뉴(동률 포함) 중 하나라도 모델 상위 k개 안에 있으면 1, 아니면 0."""
    return float(bool(truth_top_menus(truth) & set(ranked[:k])))


def top1_match(ranked: list[str], truth: dict[str, float]) -> float:
    """모델 1위가 실제 1위(동률 포함)와 같으면 1. hit_at_k(k=1)과 같다."""
    return hit_at_k(ranked, truth, 1)


def capture_at_k(ranked: list[str], truth: dict[str, float], k: int = 3) -> float:
    """모델 상위 k개 메뉴가 실제 비중을 얼마나 차지하는지 (0~1).

    '첫 화면에 3개를 보여 주면 실제 수요의 몇 %를 덮는가'. 순서는 보지 않는다.
    """
    return float(sum(truth.get(m, 0.0) for m in ranked[:k]))


def cross_entropy(pred_share: dict[str, float], truth: dict[str, float]) -> float:
    """-Σ 실제비중 × log(예상비중). 낮을수록 예상 비중이 실제와 가깝다.

    순위가 아니라 exp_share(예상 비중)의 보정 상태를 본다. 메뉴 6개 균등 분포면 log 6 ≈ 1.792.
    """
    total = 0.0
    for m, t in truth.items():
        if t > 0:
            q = max(pred_share.get(m, 0.0), SHARE_FLOOR)
            total -= t * math.log(q)
    return total


def _average_ranks(values: list[float]) -> list[float]:
    """큰 값이 1위. 동률은 평균 순위."""
    order = sorted(range(len(values)), key=lambda i: -values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = avg
        i = j + 1
    return ranks


def spearman(ranked: list[str], truth: dict[str, float]) -> float:
    """모델 순위와 실제 비중 순위의 스피어만 상관 (전체 메뉴, 동률은 평균 순위)."""
    menus = list(ranked)
    model_rank = [float(i + 1) for i in range(len(menus))]
    truth_rank = _average_ranks([truth.get(m, 0.0) for m in menus])
    n = len(menus)
    mx, my = sum(model_rank) / n, sum(truth_rank) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(model_rank, truth_rank))
    vx = sum((a - mx) ** 2 for a in model_rank)
    vy = sum((b - my) ** 2 for b in truth_rank)
    if vx == 0 or vy == 0:
        return float("nan")
    return cov / math.sqrt(vx * vy)


@lru_cache(maxsize=4096)
def _random_cached(name: str, items: tuple[tuple[str, float], ...], k: int) -> float:
    truth = dict(items)
    fn = {"ndcg": lambda r: ndcg_at_k(r, truth, k),
          "hit": lambda r: hit_at_k(r, truth, k)}[name]
    perms = list(permutations(truth))
    return sum(fn(list(p)) for p in perms) / len(perms)


def random_expectation(metric: str, truth: dict[str, float], k: int = 3) -> float:
    """메뉴 순서를 무작위로 정했을 때의 기대값 (모든 순열 평균, 메뉴 6개면 720개).

    metric: 'ndcg' 또는 'hit'. capture@k의 무작위 기대값은 k/메뉴 수로 정확히 계산된다.
    """
    return _random_cached(metric, tuple(sorted(truth.items())), k)


def random_ndcg_at_k(truth: dict[str, float], k: int = 3) -> float:
    """무작위 순서의 기대 NDCG@k. 이 값이 '아무것도 안 했을 때'의 바닥이다."""
    return random_expectation("ndcg", truth, k)


def random_hit_at_k(truth: dict[str, float], k: int = 3) -> float:
    """무작위 순서의 기대 Hit@k (실제 1위 동률 반영)."""
    return random_expectation("hit", truth, k)
