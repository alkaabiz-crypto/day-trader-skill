import unittest

import numpy as np

from _load import load

lv = load("trader-lab", "sector_reversal")


def fake(n_days=200, m=4):
    dates = []
    for mo in range(1, 13):
        for d in range(1, 22):
            dates.append("2001-%02d-%02d" % (mo, d))
    dates = dates[:n_days]
    rng = np.random.default_rng(0)
    vols = np.array([0.005, 0.01, 0.02, 0.03])[:m]
    R = rng.normal(0, 1, (len(dates), m)) * vols
    return dates, R


class Weights(unittest.TestCase):
    def test_picks_worst_and_trades_next_close(self):
        dates = ["2001-01-%02d" % d for d in range(1, 31)]
        R = np.zeros((30, 4))
        R[:, 0] = 0.01
        R[:, 1] = -0.01
        R[:, 2] = 0.005
        R[:, 3] = -0.02
        W = lv.weights(R, dates, lookback=5, hold=2)
        ends = [k for k in lv.month_end_idx(dates) if k >= 5]
        k = ends[0]
        self.assertTrue(np.all(W[:k + 2] == 0))           # nothing earned until the day after the trade
        self.assertEqual(list(np.nonzero(W[k + 2])[0]), [1, 3])
        self.assertAlmostEqual(W[k + 2].sum(), 1.0)

    def test_week_ends(self):
        # 2001-01-05 is a Friday, 2001-01-08 a Monday
        self.assertEqual(lv.month_end_idx(["2001-01-04", "2001-01-05", "2001-01-08"]), [1])

    def test_random_placebo_holds_same_count(self):
        dates, R = fake()
        W = lv.weights(R, dates, lookback=40, hold=2, rng=np.random.default_rng(3))
        live = W.sum(axis=1) > 0
        self.assertTrue(np.all((W[live] > 0).sum(axis=1) == 2))

    def test_costs_charged_on_turnover(self):
        R = np.zeros((4, 2))
        W = np.array([[0, 0], [0, 0], [1, 0], [1, 0]], float)
        r = lv.port(R, W, cost_bps=2.0)
        self.assertAlmostEqual(r[1], -2e-4)
        self.assertAlmostEqual(r[2], 0.0)

    def test_preregistered(self):
        self.assertEqual((lv.LOOKBACK, lv.HOLD), (5, 3))
        self.assertEqual(len(lv.SECTORS), 9)


if __name__ == "__main__":
    unittest.main()
