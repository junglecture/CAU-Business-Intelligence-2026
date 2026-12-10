"""Unit tests on small fixtures and optional committed v1.1 data."""
import os
import unittest
from pathlib import Path

import pandas as pd

from export_predictions import (METHODS, feature_table, fit_predict, ranks,
                                validate_predictions, verify_input_flags)


def fixture():
    points = []
    for i, q in enumerate(pd.period_range("2021Q1", "2025Q4", freq="Q")):
        for a in range(10):
            n = 5 + (a + i // 4) % 4
            s = 10_000 + 250 * i * ((a % 3) - 1) + 800 * a
            points.append([f"{a:02}", str(q), "CS100010", s, n])
    return pd.DataFrame(points, columns=["area", "quarter", "industry", "sales", "stores"])


class ModelTests(unittest.TestCase):
    def test_feature_candidates_do_not_require_latest_target(self):
        x = feature_table(fixture())
        latest = x.loc[x["prediction_quarter"].eq("2025Q4")]
        self.assertEqual(len(latest), 10)
        self.assertTrue(latest["actual_down"].isna().all())

    def test_future_actuals_do_not_change_frozen_rankings(self):
        h = fixture()
        q = pd.Period("2025Q1", freq="Q")
        before, _, cutoff = fit_predict(feature_table(h), q)
        self.assertLess(pd.Period(cutoff), q)
        h.loc[h["quarter"] > str(q), "sales"] *= 15
        after, _, _ = fit_predict(feature_table(h), q)
        pd.testing.assert_frame_equal(ranks(before), ranks(after))
        self.assertEqual(set(ranks(after)["model_name"]), set(METHODS))

    def test_exact_year_lag_is_required_and_area_stays_string(self):
        h = fixture()
        h = h.loc[~((h["area"] == "01") & (h["quarter"] == "2024Q1"))]
        x = feature_table(h)
        self.assertNotIn(("01", pd.Period("2025Q1")), set(zip(
            x["area"], x["prediction_quarter"])))
        self.assertIn("02", set(x["area"]))

    def test_score_ties_break_by_area_in_each_population(self):
        target, _, _ = fit_predict(feature_table(fixture()), pd.Period("2025Q1"))
        for method in METHODS:
            target[method] = 0.0
        predictions = ranks(target)
        validate_predictions(predictions, target)
        for _, g in predictions.groupby(["population", "model_name"]):
            self.assertEqual(g["area"].tolist(), sorted(g["area"]))

    @unittest.skipUnless(os.environ.get("NEXTBLOCK_TEST_HISTORY") and
                         os.environ.get("NEXTBLOCK_TEST_FLAGS"), "need v1.1 files")
    def test_v1_1_candidate_count_matches_repository(self):
        paths = [Path(os.environ[k]) for k in ("NEXTBLOCK_TEST_HISTORY", "NEXTBLOCK_TEST_FLAGS")]
        h, flags = [pd.read_csv(p, dtype={"area": str}, encoding="utf-8-sig")
                    for p in paths]
        x = feature_table(h)
        verify_input_flags(x, flags)
        self.assertEqual(len(x.loc[x["prediction_quarter"].eq("2025Q4")]), 776)


if __name__ == "__main__":
    unittest.main()
