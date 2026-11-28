import unittest

import numpy as np

from _load import load

us = load("trader-lab", "universe_search")


class Kama(unittest.TestCase):
    def test_efficiency_ratio_and_tracking(self):
        c = np.arange(100.0, 200.0)
        k, er = us.kama(c, 10)
        self.assertAlmostEqual(er[50], 1.0)
        self.assertTrue(abs(k[-1] - c[-1]) < 5)
        zig = np.array([100.0, 101.0] * 30)
        _, er2 = us.kama(zig, 10)
        self.assertLess(er2[40], 0.2)


class Ratio(unittest.TestCase):
    def test_long_above_sma_flat_without_data(self):
        x = np.array([np.nan] * 5 + list(np.arange(1.0, 61.0)))
        name, p, sig = next(us.ratio_signals("t", x, +1, ns=(20,)))
        self.assertEqual(sig[:25].tolist(), [0.0] * 25)
        self.assertEqual(sig[-1], 1.0)
        _, _, inv = next(us.ratio_signals("t", x, -1, ns=(20,)))
        self.assertEqual(inv[-1], -1.0)

    def test_new_families_registered(self):
        names = {g.__name__ for g in us.GENERATORS}
        self.assertTrue({"g_kama", "g_credit", "g_dollar"} <= names)


if __name__ == "__main__":
    unittest.main()
