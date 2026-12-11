import unittest

from _load import load

ods = load("trader-lab", "oil_dca_stop")
oil = load("trader-lab", "oil")


def series(closes):
    n = len(closes)
    return {"d": ["2001-01-%02d" % (i + 1) if i < 31 else "2001-02-%02d" % (i - 30) for i in range(n)],
            "o": list(closes), "c": list(closes)}


P = {"drop": 20, "layers": 5, "step": 8, "tp": 3, "max_days": 120}


class Stop(unittest.TestCase):
    def test_stop_exits_next_open(self):
        # flat at 100 for 25 days, drop to 75 (trigger), keep falling to 60 (stop 15% below 75 avg ~ 63.75)
        closes = [100.0] * 25 + [75.0, 75.0, 74.0, 70.0, 62.0, 61.0, 61.0, 61.0]
        D = series(closes)
        _, camps = ods.dca_stop(D, P, 15.0, cost_bps=0.0, night_bps=0.0)
        self.assertTrue(camps)
        self.assertEqual(camps[0][4], "stop")
        self.assertEqual(camps[0][1], 30)          # stop seen at close of day 29 -> out at open of day 30

    def test_no_stop_when_take_profit(self):
        closes = [100.0] * 25 + [75.0, 76.0, 78.0, 80.0, 80.0]
        D = series(closes)
        _, camps = ods.dca_stop(D, P, 15.0, cost_bps=0.0, night_bps=0.0)
        self.assertEqual(camps[0][4], "tp")

    def test_matches_plain_dca_without_stop_hit(self):
        closes = [100.0] * 25 + [75.0, 76.0, 78.0, 80.0, 80.0]
        D = series(closes)
        a, _ = ods.dca_stop(D, P, 99.0, cost_bps=5.0, night_bps=1.0)
        b, _ = oil.dca(D, P, cost_bps=5.0, night_bps=1.0)
        self.assertEqual(sorted(a), sorted(b))
        for k in a:
            self.assertAlmostEqual(a[k], b[k])

    def test_preregistered(self):
        self.assertEqual(ods.STOP_PCT, 15.0)
        self.assertEqual(ods.NEIGHBOURS, (10.0, 20.0))


if __name__ == "__main__":
    unittest.main()
