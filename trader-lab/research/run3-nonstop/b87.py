"""B87 PRE-REGISTERED: crash guard for USTEC IBS - take the IBS<0.2 signal only when NDX 20-day realized vol (annualized, close-to-close)
is below 25%. Same exit (first up close). USTEC 0.05 at 27,065, cost 2.12, worst point inside trades. Random check uses the same guard days.
Frozen: same guard on ^GSPC IBS (0.14) and ^DJI (t only)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
rng = np.random.default_rng(87)
def tr(Y, guard, idx=None):
    c = np.array([y[4] for y in Y]); r = np.r_[0, np.diff(np.log(c))]; vol = np.array([r[max(1, i-19):i+1].std() * np.sqrt(252) if i > 20 else 9 for i in range(len(c))])
    ok = lambda k: (not guard) or vol[k] < .25
    if idx is None: idx = [k for k in range(21, len(Y) - 1) if Y[k][2] > Y[k][3] and (Y[k][4] - Y[k][3]) / (Y[k][2] - Y[k][3]) < .2 and ok(k)]
    out = []; busy = -1
    for k in idx:
        if k <= busy: continue
        e = Y[k][4]; lo = e
        for j in range(k + 1, min(k + 30, len(Y))):
            lo = min(lo, Y[j][3])
            if Y[j][4] > Y[j-1][4]: break
        out.append((Y[k][0], Y[j][4] / e - 1, lo / e - 1)); busy = j
    return out, [k for k in range(21, len(Y) - 31) if ok(k)]
P = (("1990", "2000"), ("2000", "2003"), ("2003", "2012"), ("2012", "2024"), ("2024", "2100"))
for s, px, lot, cost in (("^NDX", 27065, .05, 2.12), ("^GSPC", 6850, .14, .6)):
    Y = yahoo(s)
    for g in (False, True):
        T, okd = tr(Y, g); line = []
        for a, b in P:
            t = [x for x in T if a <= x[0] < b]; eq = pk = dd = 0
            for x in t: dd = min(dd, eq + (x[2] * px - cost) * lot - pk); eq += (x[1] * px - cost) * lot; pk = max(pk, eq); dd = min(dd, eq - pk)
            pool = [k for k in okd if a <= Y[k][0] < b]
            rr = [np.mean([q[1] for q in tr(Y, g, sorted(rng.choice(pool, len(t), replace=False)))[0]]) for _ in range(60)] if len(t) > 3 else [0]
            yrs = (int(b) if b != "2100" else 2026.92) - int(a)
            line.append("%s n%d $%.0f/yr drop $%.0f rnd%.0f%%" % (a, len(t), eq / yrs, dd, 100 * np.mean(np.mean([x[1] for x in t]) > np.array(rr)) if t else 0))
        print("%-6s guard=%d %s" % (s, g, " | ".join(line)))
