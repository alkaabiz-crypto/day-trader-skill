"""B88 PRE-REGISTERED: weekly 3-down on US indices. Weekly bars from daily (ISO week, last session = Friday or earlier).
3 down weekly closes -> buy that week's last close, sell at the first weekly up close (max 6 weeks). ^GSPC at 0.14 lot / 6,850, worst point
inside trades; random-week check; frozen ^DJI ^NDX ^RUT and 47 ETFs (t of pooled weekly returns)."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(88)
def weekly(Y):
    W = []
    for d, O, H, L, C in Y:
        k = dt.date.fromisoformat(d).isocalendar()[:2]
        if W and W[-1][5] == k: w = W[-1]; W[-1] = (d, w[1], max(w[2], H), min(w[3], L), C, k)
        else: W.append((d, O, H, L, C, k))
    return W
def tr(W, idx=None):
    n = len(W); out = []; busy = -1
    if idx is None: idx = [k for k in range(3, n - 1) if all(W[k-j][4] < W[k-j-1][4] for j in range(3))]
    for k in idx:
        if k <= busy: continue
        e = W[k][4]; lo = e
        for j in range(k + 1, min(k + 7, n)):
            lo = min(lo, W[j][3])
            if W[j][4] > W[j-1][4]: break
        out.append((W[k][0], W[j][4] / e - 1, lo / e - 1)); busy = j
    return out
P = (("1990", "2003"), ("2003", "2012"), ("2012", "2024"), ("2024", "2100"))
W = weekly(yahoo("^GSPC")); T = tr(W)
for a, b in P:
    t = [x for x in T if a <= x[0] < b]; eq = pk = dd = 0; w = []
    for x in t: dd = min(dd, eq + (x[2] * 6850 - .6) * .14 - pk); v = (x[1] * 6850 - .6) * .14; eq += v; pk = max(pk, eq); dd = min(dd, eq - pk); w.append(v)
    pool = [k for k in range(4, len(W) - 7) if a <= W[k][0] < b]
    rr = [np.mean([q[1] for q in tr(W, sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(200)]
    yrs = (int(b) if b != "2100" else 2026.92) - int(a)
    print("US500 %s-%s n%d win%.0f%% $%.0f/yr drop $%.0f t%.1f rnd%.0f%%" % (a, b[2:], len(t), 100 * np.mean(np.array(w) > 0), eq / yrs, dd, tstat([x[1] for x in t]), 100 * np.mean(np.mean([x[1] for x in t]) > np.array(rr))))
print("frozen:", " | ".join("%s %s" % (s, " ".join("%.1f" % tstat([x[1] - 2e-4 for x in tr(weekly(yahoo(s))) if a <= x[0] < b]) for a, b in P)) for s in ("^DJI", "^NDX", "^RUT")))
pool = {}
for s in list(ETF) + list(U):
    for d, r, lo in tr(weekly(yahoo(s))): pool.setdefault(d, []).append(r - 5e-4)
print("47ETF", " ".join("%.1f" % tstat([np.mean(x) for d, x in pool.items() if a <= d < b]) for a, b in P))
