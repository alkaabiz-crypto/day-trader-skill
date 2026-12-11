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


class Lunar(unittest.TestCase):
    def test_moon_age_and_signal(self):
        age = us.moon_age(["2000-01-06", "2000-01-21"])
        self.assertLess(min(age[0], us.SYNODIC - age[0]), 1.0)      # new moon
        self.assertLess(abs(age[1] - us.SYNODIC / 2), 1.5)          # full moon 2000-01-21
        A = {"d": ["2000-01-06", "2000-01-21", "2000-01-13"]}
        _, _, sig = next(us.g_lunar(A))
        self.assertEqual(sig.tolist(), [1.0, -1.0, 0.0])

    def test_families_registered(self):
        names = {g.__name__ for g in us.GENERATORS}
        self.assertTrue({"g_lunar", "g_xle", "g_goldoil"} <= names)


class Dec06(unittest.TestCase):
    def test_ratio_momentum(self):
        x = np.array([1.0, 2.0, 3.0, 2.0, 1.0, np.nan, 5.0])
        _, p, sig = next(us.ratio_momentum("t", x, +1, ks=(2,)))
        self.assertEqual(p, {"k": 2})
        self.assertEqual(sig.tolist(), [0.0, 0.0, 1.0, 0.0, -1.0, 0.0, 1.0])
        _, _, inv = next(us.ratio_momentum("t", x, -1, ks=(2,)))
        self.assertEqual(inv[2], -1.0)
        self.assertEqual(inv[4], 1.0)

    def test_families_registered(self):
        names = {g.__name__ for g in us.GENERATORS}
        self.assertTrue({"g_utilities", "g_copper", "g_crack", "g_ovx"} <= names)


if __name__ == "__main__":
    unittest.main()
