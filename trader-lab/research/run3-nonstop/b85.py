"""B85 PRE-REGISTERED: one US500 bot taking EITHER signal (IBS < 0.2 at close OR 3 down closes), one position at a time,
buy the close, sell the first up close (max 10 days). ^GSPC at 0.14 lot / 6,850, cost 0.60, worst point inside trades.
Random check per era (same exit, same count); frozen on ^DJI, ^RUT and 47 US-listed ETFs."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(85)
def tr(Y, idx=None):
    n = len(Y); out = []; busy = -1
    if idx is None:
        idx = [k for k in range(3, n - 1) if (Y[k][2] > Y[k][3] and (Y[k][4] - Y[k][3]) / (Y[k][2] - Y[k][3]) < .2) or all(Y[k-j][4] < Y[k-j-1][4] for j in range(3))]
    for k in idx:
        if k <= busy: continue
        e = Y[k][4]; lo = e
        for j in range(k + 1, min(k + 11, n)):
            lo = min(lo, Y[j][3])
            if Y[j][4] > Y[j-1][4]: break
        out.append((Y[k][0], Y[j][4] / e - 1, lo / e - 1)); busy = j
    return out
P = (("1990", "2000"), ("2000", "2003"), ("2003", "2012"), ("2012", "2024"), ("2024", "2100"))
G = yahoo("^GSPC"); T = tr(G)
for a, b in P:
    t = [x for x in T if a <= x[0] < b]; eq = pk = dd = 0; w = []
    for x in t: dd = min(dd, eq + (x[2] * 6850 - .6) * .14 - pk); v = (x[1] * 6850 - .6) * .14; eq += v; pk = max(pk, eq); dd = min(dd, eq - pk); w.append(v)
    pool = [k for k in range(4, len(G) - 11) if a <= G[k][0] < b]
    rr = [np.mean([q[1] for q in tr(G, sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(100)]
    yrs = (int(b) if b != "2100" else 2026.92) - int(a)
    print("US500 %s-%s n%d win%.0f%% $%.0f/yr drop $%.0f t%.1f rnd%.0f%%" % (a, b[2:], len(t), 100 * np.mean(np.array(w) > 0), eq / yrs, dd, tstat([x[1] for x in t]), 100 * np.mean(np.mean([x[1] for x in t]) > np.array(rr))))
for s in ("^DJI", "^RUT", "^NDX"):
    T2 = tr(yahoo(s)); print(s, " ".join("%s t%.1f" % (a, tstat([x[1] - 2e-4 for x in T2 if a <= x[0] < b])) for a, b in P))
pool = {}
for s in list(ETF) + list(U):
    for d, r, lo in tr(yahoo(s)): pool.setdefault(d, []).append(r - 5e-4)
print("47ETF", " ".join("%s t%.1f" % (a, tstat([np.mean(x) for d, x in pool.items() if a <= d < b])) for a, b in P))
