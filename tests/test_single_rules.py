import unittest

import numpy as np

from _load import load

sr = load("trader-lab", "single_rules")


class Placebo(unittest.TestCase):
    def test_block_shuffle_keeps_share_invested(self):
        pos = np.array([1.0] * 60 + [0.0] * 40)
        p = sr.placebo(pos, np.random.default_rng(1), block=20)
        self.assertEqual(len(p), 100)
        self.assertAlmostEqual(p.mean(), pos.mean())

    def test_rules_preregistered(self):
        self.assertEqual(set(sr.RULES), {"credit", "xle"})
        self.assertEqual(sr.N, 50)


if __name__ == "__main__":
    unittest.main()
