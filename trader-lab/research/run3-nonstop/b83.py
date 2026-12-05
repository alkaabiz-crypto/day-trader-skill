"""B83: portfolio check - live set (USTEC IBS 0.05, BTC Williams/NR4/weekly Williams 0.01) + Set C leg 1 (US500 DN3_UP 0.14),
all at min lots and today's prices (NDX 27,065, SPX 6,850, BTC 60,566), Exness costs. P&L booked on exit date; drop on closed P&L
(intra-trade dips not included -> real drops somewhat deeper). 2017-09..2026-11 (crypto era) and 2024+."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b35a import williams, nr4, wweek; from b35d import ibs_rule
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b80.py")).read().split('P = (("1990"')[0]; exec(src)
B = binance("BTC"); cb = 2.5e-4 + 6.4 / 60566
L = {}
L["IBS"] = [(d, (r * 27065) * .05) for d, r in ibs_rule(yahoo("^NDX"), 2.12 / 27065)]
L["DN3"] = [(x[0], (x[1] * 6850 - .6) * .14) for x in trades(yahoo("^GSPC"), "BASE")]
L["BTCW"] = [(d, r * 60566 * .01) for d, r in williams(B, cb)]
L["NR4"] = [(d, r * 60566 * .01) for d, r in nr4(B, cb)]
L["WWEEK"] = [(d, r * 60566 * .01) for d, r in wweek(B, cb)]
def stats(names, a, b):
    ev = sorted((d, v) for n in names for d, v in L[n] if a <= d < b); eq = pk = dd = 0; yr = {}
    for d, v in ev: eq += v; pk = max(pk, eq); dd = min(dd, eq - pk); yr[d[:4]] = yr.get(d[:4], 0) + v
    yrs = 9.25 if a == "2017-09" else 2.92
    return eq / yrs, dd, min(yr.values()) if yr else 0
for k in range(1, 6):
    for c in itertools.combinations(L, k):
        a1 = stats(c, "2017-09", "2100"); a2 = stats(c, "2024", "2100")
        if k == 1 or a1[1] > -400:
            print("%-26s 2017+: $%.0f/yr drop $%.0f worst yr $%.0f | 2024+: $%.0f/yr drop $%.0f" % ("+".join(c), a1[0], a1[1], a1[2], a2[0], a2[1]))
