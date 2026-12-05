"""B86 PRE-REGISTERED: US500 DN3 with a take-profit limit: buy close after 3 down closes; sell at entry + 0.25 x ATR14 if any later
day's high reaches it (limit fill), else first up close, max 10 days. Compare with BASE. ^GSPC 0.14 lot at 6,850, cost 0.60,
worst point inside trades. Random check per era (same exit), frozen ^DJI ^NDX ^RUT + 47 ETFs."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(86)
def tr(Y, tpk, idx=None):
    n = len(Y); atr = [0.0] * n; a = None
    for i in range(1, n):
        t = max(Y[i][2], Y[i-1][4]) - min(Y[i][3], Y[i-1][4]); a = t if a is None else a + (t - a) / 14; atr[i] = a
    if idx is None: idx = [k for k in range(20, n - 1) if all(Y[k-j][4] < Y[k-j-1][4] for j in range(3))]
    out = []; busy = -1
    for k in idx:
        if k <= busy or k < 20: continue
        e = Y[k][4]; tp = e + tpk * atr[k]; lo = e; r = None
        for j in range(k + 1, min(k + 11, n)):
            if tpk and Y[j][1] >= tp: r = Y[j][1] / e - 1; break
            lo = min(lo, Y[j][3])
            if tpk and Y[j][2] >= tp: r = tp / e - 1; break
            if Y[j][4] > Y[j-1][4]: break
        if r is None: r = Y[j][4] / e - 1
        out.append((Y[k][0], r, lo / e - 1)); busy = j
    return out
P = (("1990", "2000"), ("2000", "2012"), ("2012", "2024"), ("2024", "2100"))
G = yahoo("^GSPC")
for tpk in (0, .25):
    T = tr(G, tpk)
    for a, b in P:
        t = [x for x in T if a <= x[0] < b]; eq = pk = dd = 0; w = []
        for x in t: dd = min(dd, eq + (x[2] * 6850 - .6) * .14 - pk); v = (x[1] * 6850 - .6) * .14; eq += v; pk = max(pk, eq); dd = min(dd, eq - pk); w.append(v)
        pool = [k for k in range(21, len(G) - 11) if a <= G[k][0] < b]
        rr = [np.mean([q[1] for q in tr(G, tpk, sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(100)]
        yrs = (int(b) if b != "2100" else 2026.92) - int(a)
        print("TP%.2f %s-%s n%d win%.0f%% $%.0f/yr drop $%.0f t%.1f rnd%.0f%%" % (tpk, a, b[2:], len(t), 100 * np.mean(np.array(w) > 0), eq / yrs, dd, tstat([x[1] for x in t]), 100 * np.mean(np.mean([x[1] for x in t]) > np.array(rr))))
    print(" frozen:", " | ".join("%s %s" % (s, " ".join("%.1f" % tstat([x[1] - 2e-4 for x in tr(yahoo(s), tpk) if a <= x[0] < b]) for a, b in P)) for s in ("^DJI", "^NDX", "^RUT")), end=" | ")
    pool = {}
    for s in list(ETF) + list(U):
        for d, r, lo in tr(yahoo(s), tpk): pool.setdefault(d, []).append(r - 5e-4)
    print("47ETF", " ".join("%.1f" % tstat([np.mean(x) for d, x in pool.items() if a <= d < b]) for a, b in P))
