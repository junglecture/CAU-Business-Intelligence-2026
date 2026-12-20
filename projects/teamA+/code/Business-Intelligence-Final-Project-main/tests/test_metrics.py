import math
from itertools import permutations

import pytest

from evaluation import metrics as M

TRUTH = {"hair": 0.35, "pc": 0.25, "spa": 0.2, "makeup": 0.1, "nail": 0.06, "esth": 0.04}
BEST = ["hair", "pc", "spa", "makeup", "nail", "esth"]


def test_ndcg_perfect_is_one():
    assert M.ndcg_at_k(BEST, TRUTH, 3) == pytest.approx(1.0)


def test_ndcg_hand_computed():
    ranked = ["makeup", "spa", "pc", "hair", "nail", "esth"]
    dcg = 0.1 + 0.2 / math.log2(3) + 0.25 / 2
    idcg = 0.35 + 0.25 / math.log2(3) + 0.2 / 2
    assert M.ndcg_at_k(ranked, TRUTH, 3) == pytest.approx(dcg / idcg)


def test_ndcg_ignores_order_below_k():
    a = ["hair", "pc", "makeup", "spa", "nail", "esth"]
    b = ["hair", "pc", "esth", "nail", "spa", "makeup"]
    assert M.ndcg_at_k(a, TRUTH, 2) == M.ndcg_at_k(b, TRUTH, 2)


def test_ndcg_all_zero_truth_is_nan():
    assert math.isnan(M.ndcg_at_k(["hair"], {"hair": 0.0, "makeup": 0.0}, 3))


def test_hit_and_top1():
    assert M.hit_at_k(["makeup", "spa", "pc", "hair", "nail", "esth"], TRUTH, 3) == 0.0
    assert M.hit_at_k(["makeup", "spa", "hair", "pc", "nail", "esth"], TRUTH, 3) == 1.0
    assert M.top1_match(BEST, TRUTH) == 1.0
    assert M.top1_match(BEST[1:] + BEST[:1], TRUTH) == 0.0


def test_tied_true_top_counts_every_tied_menu():
    # v1의 kbrec 버그: 중국처럼 1위가 50:50이면 첫 메뉴만 정답으로 봤다
    tie = {"hair": 0.5, "spa": 0.5, "makeup": 0.0, "pc": 0.0, "nail": 0.0, "esth": 0.0}
    assert M.top1_match(["spa", "hair", "pc", "makeup", "nail", "esth"], tie) == 1.0
    assert M.top1_match(["hair", "spa", "pc", "makeup", "nail", "esth"], tie) == 1.0
    assert M.hit_at_k(["pc", "makeup", "spa", "hair", "nail", "esth"], tie, 3) == 1.0


def test_capture():
    assert M.capture_at_k(BEST, TRUTH, 3) == pytest.approx(0.8)
    assert M.capture_at_k(BEST[::-1], TRUTH, 3) == pytest.approx(0.2)


def test_cross_entropy_uniform_is_log6_and_perfect_is_entropy():
    uni = {m: 1 / 6 for m in TRUTH}
    assert M.cross_entropy(uni, TRUTH) == pytest.approx(math.log(6))
    ent = -sum(t * math.log(t) for t in TRUTH.values())
    assert M.cross_entropy(TRUTH, TRUTH) == pytest.approx(ent)
    assert 5 < M.cross_entropy({"hair": 1.0}, TRUTH) < 20  # 0 비중은 하한값으로 막아 무한대가 되지 않음


def test_spearman_extremes():
    assert M.spearman(BEST, TRUTH) == pytest.approx(1.0)
    assert M.spearman(BEST[::-1], TRUTH) == pytest.approx(-1.0)


def test_random_expectations_equal_bruteforce():
    perms = [list(p) for p in permutations(TRUTH)]
    assert len(perms) == 720
    nd = sum(M.ndcg_at_k(p, TRUTH, 3) for p in perms) / 720
    assert M.random_ndcg_at_k(TRUTH, 3) == pytest.approx(nd)
    assert M.random_hit_at_k(TRUTH, 3) == pytest.approx(0.5)   # 1위 1개, 6개 중 3칸
    assert M.random_hit_at_k(TRUTH, 1) == pytest.approx(1 / 6)
