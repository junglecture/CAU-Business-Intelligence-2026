"""Integration checks for local validation artifacts. Run after evaluate_budgets.py."""
import unittest
import json
import hashlib
import zipfile
from pathlib import Path
import joblib
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class DeliveryTests(unittest.TestCase):
    def test_validation_alignment_and_no_outcome_features(self):
        source = pd.read_parquet(ROOT / 'data/processed/dataset.parquet')
        valid = source.loc[source.split.eq('valid')].set_index('unique_key')
        predictions = pd.read_parquet(ROOT / 'outputs/validation_experiments.parquet').set_index('unique_key')
        self.assertTrue(predictions.index.is_unique)
        self.assertEqual(set(valid.index), set(predictions.index))
        pd.testing.assert_series_equal(valid.long_delay.sort_index(), predictions.long_delay.sort_index())
        forbidden = {'long_delay', 'closed_date', 'resolution_hours', 'is_open', 'case_id', 'unique_key', 'split'}
        for name in ['decision_tree', 'random_forest', 'lightgbm_without_history']:
            pipeline = joblib.load(ROOT / 'outputs' / (name + '_pipeline.joblib'))
            # remainder='drop' lists unused columns; only active transformers count.
            features = {column for _, transformer, columns in pipeline.named_steps['preprocess'].transformers_ if not isinstance(transformer, str) for column in columns}
            self.assertFalse(features & forbidden)
            if name.endswith('without_history'):
                self.assertFalse(features & {'recent_same_type_zip', 'recent_same_type_nearby', 'open_same_type_zip'})

    def test_budget_invariants_and_original_lightgbm_result(self):
        weekly = pd.read_csv(ROOT / 'outputs/budget_weekly_metrics.csv')
        self.assertTrue((weekly.hits <= weekly.selected).all())
        self.assertTrue((weekly.hits <= weekly.positives).all())
        np.testing.assert_allclose(weekly.precision, weekly.hits / weekly.selected)
        for _, group in weekly.groupby(['scope', 'week_start', 'budget']):
            self.assertEqual(group.selected.nunique(), 1)
            self.assertEqual(group.candidates.nunique(), 1)
        pct = weekly.loc[weekly.budget.eq('top10pct')]
        np.testing.assert_array_equal(pct.selected, np.ceil(pct.candidates * .1))
        old = weekly.loc[weekly.scope.eq('all') & weekly.budget.eq('top50') & weekly.method.eq('lightgbm')]
        self.assertEqual(int(old.hits.sum()), 671)
        self.assertEqual(int(old.selected.sum()), 1300)

    def test_archive_integrity(self):
        with zipfile.ZipFile(ROOT / 'outputs/evaluation_handoff.zip') as bundle:
            self.assertIsNone(bundle.testzip())
            manifest = json.loads(bundle.read('evaluation_handoff/manifest.json'))
            self.assertIn('pending', manifest['test_evaluation'])
            for name, checksum in manifest['delivery_sha256'].items():
                self.assertEqual(hashlib.sha256(bundle.read('evaluation_handoff/' + name)).hexdigest(), checksum)


if __name__ == '__main__':
    unittest.main()
