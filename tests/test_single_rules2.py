import unittest

import numpy as np

from _load import load

s2 = load("trader-lab", "single_rules2")
sr = load("trader-lab", "single_rules")


class Preregistered(unittest.TestCase):
    def test_rules_fixed(self):
        self.assertEqual(s2.N, 100)
        self.assertEqual({k: (v["asset"], v["sign"]) for k, v in s2.RULES.items()},
                         {"utilities": ("SPY", -1), "copper": ("SPY", +1)})

    def test_inverse_sign_is_long_below_average(self):
        x = np.array([np.nan] * 3 + list(np.arange(60.0, 0.0, -0.5)))
        _, _, sig = next(s2.us.ratio_signals("t", x, -1, ns=(20,)))
        self.assertEqual(max(np.maximum(sig, 0.0)[-1], 0.0), 1.0)
        self.assertEqual(sig[:5].tolist(), [0.0] * 5)

    def test_placebo_keeps_share_invested(self):
        pos = np.array([1.0] * 30 + [0.0] * 70)
        p = sr.placebo(pos, np.random.default_rng(0))
        self.assertEqual(p.sum(), 30.0)


if __name__ == "__main__":
    unittest.main()
