import unittest

from _load import load

je = load("trader-lab", "january_effect")


class Spreads(unittest.TestCase):
    def test_month_spread_open_to_close_after_costs(self):
        iwm = {"2020-01-02": (100.0, 101.0), "2020-01-31": (104.0, 105.0)}
        spy = {"2020-01-02": (200.0, 200.0), "2020-01-31": (202.0, 202.0)}
        s = je.month_spreads(iwm, spy, cost_bps=0.0)
        self.assertAlmostEqual(s[(2020, 1)], 0.05 - 0.01)

    def test_costs_four_sides(self):
        iwm = {"2020-01-02": (100.0, 100.0), "2020-01-31": (100.0, 100.0)}
        spy = dict(iwm)
        self.assertAlmostEqual(je.month_spreads(iwm, spy, cost_bps=2.0)[(2020, 1)], -8e-4)

    def test_preregistered(self):
        self.assertEqual((je.JUDGED, je.COST_BPS), ("2015", 2.0))


if __name__ == "__main__":
    unittest.main()
