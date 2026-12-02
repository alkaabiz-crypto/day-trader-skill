"""B37 PRE-REGISTERED: crypto time-of-day x day-type seasonality. Enter at the open of UTC hour h (0-23), hold n hours (1,2,4,8),
day type all / Mon-Fri / Sat-Sun, long or short. 576 variants. Discovery BTC+ETH <= 2021: lead if pooled t >= 3.5 (multiple-test guard)
and placebo n/a (the variant IS a timing rule; checked instead by unseen years and coins). Validation frozen like b36v."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import *; from b36v import validate
def sig(D, h, n, dtp):
    m = (D["hour"] == h)
    if dtp == 1: m &= D["dow"] < 5
    if dtp == 2: m &= D["dow"] >= 5
    idx = np.where(m)[0] - 1  # signal bar is the one before, entry at open of hour h
    return idx[(idx >= 200)]
def runh(D, idx, side, n, cost):
    idx = idx[idx + n + 1 < len(D["c"])]; e = D["o"][idx + 1]; x = D["c"][idx + n]
    return side * (x / e - 1) - cost, idx
if __name__ == "__main__":
    data = {c: feats(load(c)) for c in ["BTC", "ETH"]}; leads = []
    for h, n, dtp, side in itertools.product(range(24), [1, 2, 4, 8], [0, 1, 2], [1, -1]):
        R = []
        for c, D in data.items():
            idx = sig(D, h, n, dtp); idx = idx[D["year"][idx] <= 2021]; R.append(runh(D, idx, side, n, cost_of(c))[0])
        R = np.concatenate(R); t = tstat(R)
        if t >= 3.5: leads.append((h, n, dtp, side)); print("LEAD h%02d n%d dt%d side%+d: n%d %+.1fbp t%.2f win%.0f%%" % (h, n, dtp, side, len(R), 1e4 * R.mean(), t, 100 * (R > 0).mean()))
    print("leads", len(leads))
    for h, n, dtp, side in leads:
        validate(lambda D: (sig(D, h, n, dtp), side), lambda D, i, s, cst: runh(D, i, s, n, cst), "h%02d n%d dt%d side%+d" % (h, n, dtp, side))
