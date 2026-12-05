"""B75 PRE-REGISTERED: round-number support on BTC (hourly Binance, UTC). Level grid = multiples of G (G=1000 for BTC; ETH G=100).
Signal: previous hourly close >= level*1.005 and this hour's low <= level -> buy limit at level. Exit: +0.4% TP, -1.2% stop
(stop checked first in the same bar = conservative), or 24h close. Placebo: same rule on levels shifted by G/2 (non-round).
Gates: round beats shifted in both 2017-23 and 2024+, t>=2 pre / >=1 post, win >= 75%, BTC 0.01 lot drop >= -$300; frozen on ETH."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load
from b35lib import tstat
def run(D, G, off, cost):
    o, h, l, c, t = D["o"], D["h"], D["l"], D["c"], D["t"]; out = []; i = 1; n = len(c)
    while i < n - 1:
        lv = (np.floor((c[i-1] - off) / G)) * G + off
        if c[i-1] >= lv * 1.005 and l[i] <= lv and o[i] > lv:
            e = lv; tp = e * 1.004; sl = e * 0.988; r = None
            if l[i] <= sl: r = sl / e - 1; j = i
            else:
                for j in range(i + 1, min(i + 25, n)):
                    if l[j] <= sl: r = sl / e - 1; break
                    if h[j] >= tp: r = .004; break
                if r is None: r = c[j] / e - 1
            out.append((t[i], r - cost)); i = j + 1
        else: i += 1
    return out
def rep(lab, tr, a, b, px):
    x = np.array([r for tt, r in tr if a <= tt < b])
    if len(x) < 5: print("  %s n%d" % (lab, len(x))); return
    u = x * px * .01; eq = np.cumsum(u); dd = (eq - np.maximum.accumulate(eq)).min()
    print("  %-16s n%d win%.0f%% %+.1fbp t%.2f drop $%.0f" % (lab, len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), dd))
T24 = 1704067200
for c, G, cost, px in (("BTC", 1000, 2.5e-4 + 6.4 / 60566, 60566), ("ETH", 100, 5e-4, 2000)):
    D = load(c)
    for off, lab in ((0, "round"), (G / 2, "shifted")):
        tr = run(D, G, off, cost)
        rep("%s %s <24" % (c, lab), tr, 0, T24, px); rep("%s %s 24+" % (c, lab), tr, T24, 2e9, px)
