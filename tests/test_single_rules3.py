import unittest

import numpy as np

from _load import load

s3 = load("trader-lab", "single_rules3")


class Preregistered(unittest.TestCase):
    def test_rule_fixed(self):
        self.assertEqual(s3.RULES, {"backwardation": {"asset": "USO"}})
        self.assertEqual(s3.CURVE_END, "2024-04-05")

    def test_long_only_in_backwardation_with_carry_forward(self):
        dates = ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"]
        curve = {"2020-01-02": (51.0, 50.0), "2020-01-06": (49.0, 50.0)}
        pos = s3.curve_position(dates, curve)
        # no curve yet -> flat; backwardation -> long, carried over the missing day; contango -> flat
        self.assertEqual(pos.tolist(), [0.0, 1.0, 1.0, 0.0, 0.0])

    def test_cut_drops_days_after_end(self):
        A = {"d": ["2024-04-04", "2024-04-05", "2024-04-08"], "c": np.array([1.0, 2.0, 3.0])}
        B = s3.cut(A, "2024-04-05")
        self.assertEqual(B["d"], ["2024-04-04", "2024-04-05"])
        self.assertEqual(B["c"].tolist(), [1.0, 2.0])


if __name__ == "__main__":
    unittest.main()
