"""B84: crash-risk swap - USTEC IBS (0.05) vs US500 IBS (0.14) vs US500 DN3, by era, with intra-trade lows (worst point inside trades).
IBS rule: IBS < 0.2 at close -> buy close, sell first up close (live rule). Today's prices NDX 27,065, SPX 6,850. Costs: USTEC 2.12 pts, US500 0.60."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
def ibs_tr(Y):
    out = []; pos = None; lo = None
    for t in range(1, len(Y)):
        d, O, H, L, C = Y[t]
        if pos is not None:
            lo = min(lo, L)
            if C > Y[t-1][4]: out.append((Y[k][0], C / pos - 1, lo / pos - 1)); pos = None
            continue
        if H > L and (C - L) / (H - L) < .2: pos = C; lo = C; k = t
    return out
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b80.py")).read().split('P = (("1990"')[0]; exec(src)
def mon(tr, px, lot, cost):
    eq = pk = dd = 0; s = 0; w = []
    for x in tr:
        dd = min(dd, eq + (x[2] * px - cost) * lot - pk); v = (x[1] * px - cost) * lot; eq += v; pk = max(pk, eq); dd = min(dd, eq - pk); w.append(v)
    return eq, dd, w
N = yahoo("^NDX"); G = yahoo("^GSPC")
legs = {"USTEC_IBS": (ibs_tr(N), 27065, .05, 2.12), "US500_IBS": (ibs_tr(G), 6850, .14, .6), "US500_DN3": ([(x[0], x[1], x[2]) for x in trades(G, "BASE")], 6850, .14, .6)}
for a, b in (("1990", "2000"), ("2000", "2003"), ("2003", "2007"), ("2007", "2010"), ("2010", "2020"), ("2020", "2024"), ("2024", "2100")):
    yrs = (int(b) if b != "2100" else 2026.92) - int(a)
    print(a, b[2:], " | ".join("%s $%.0f/yr drop $%.0f win%.0f%%" % (n, mon([x for x in t if a <= x[0] < b], px, lot, c)[0] / yrs, mon([x for x in t if a <= x[0] < b], px, lot, c)[1], 100 * np.mean(np.array(mon([x for x in t if a <= x[0] < b], px, lot, c)[2]) > 0)) for n, (t, px, lot, c) in legs.items()))
