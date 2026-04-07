from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest


MODULE_PATH = Path(__file__).resolve().parents[1] / 'data_analyzer.py'
SPEC = importlib.util.spec_from_file_location('data_analyzer', MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC) if SPEC and SPEC.loader else None
if MODULE is None:
    raise RuntimeError('Unable to load data_analyzer module')
SPEC.loader.exec_module(MODULE)

calculate_mean = MODULE.calculate_mean
calculate_median = MODULE.calculate_median
calculate_std = MODULE.calculate_std


class TestDataAnalyzer(unittest.TestCase):
    def test_calculate_mean(self):
        self.assertEqual(calculate_mean([1, 2, 3, 4, 5]), 3.0)

    def test_calculate_median_with_odd_count(self):
        self.assertEqual(calculate_median([1, 2, 3, 4, 5]), 3)

    def test_calculate_median_with_even_count(self):
        self.assertEqual(calculate_median([1, 2, 3, 4]), 2.5)

    def test_calculate_std(self):
        self.assertAlmostEqual(calculate_std([2, 4, 4, 4, 5, 5, 7, 9]), 2.0)

    def test_empty_values_return_none(self):
        self.assertIsNone(calculate_mean([]))
        self.assertIsNone(calculate_median([]))
        self.assertIsNone(calculate_std([]))

    def test_single_value_std_is_zero(self):
        self.assertEqual(calculate_std([5]), 0.0)


if __name__ == '__main__':
    unittest.main()
