"""B74 PRE-REGISTERED: pre-holiday effect. A US market holiday = a weekday with no session between two sessions (from the Yahoo
calendar of SPY, exchange dates). Trade: buy the close 2 sessions before the holiday, sell the close of the last session before it
(one-day hold, 'pre-holiday day'). Discovery SPY 1993-2011; then SPY 2012-23 and 2024+, QQQ, and the 47 other ETFs pooled by day.
Gates: t>=2 pre-2024, t>=1 2024+, random-day >= 95%, USTEC 0.05 lot drop >= -$300."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
S = yahoo("SPY"); sd = [b[0] for b in S]; hol = set()
for i in range(1, len(sd)):
    a = dt.date.fromisoformat(sd[i-1]); b = dt.date.fromisoformat(sd[i]); d = a + dt.timedelta(1)
    while d < b:
        if d.weekday() < 5: hol.add(sd[i-1])
        d += dt.timedelta(1)
print("pre-holiday sessions:", len(hol))
rng = np.random.default_rng(74)
def run(sym):
    Y = yahoo(sym); return [(Y[i][0], Y[i][4] / Y[i-1][4] - 1 - 2e-4) for i in range(1, len(Y)) if Y[i][0] in hol], [(Y[i][0], Y[i][4] / Y[i-1][4] - 1 - 2e-4) for i in range(1, len(Y))]
def rep(lab, tr, al, a, b):
    x = [r for d, r in tr if a <= d < b]; p = [r for d, r in al if a <= d < b]
    if len(x) < 5: return
    rb = np.mean([np.mean(x) > np.mean(rng.choice(p, len(x), replace=False)) for _ in range(500)])
    print("  %-8s %s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%%" % (lab, a, b[2:], len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * rb))
for s in ("SPY", "QQQ", "^NDX"):
    tr, al = run(s)
    for a, b in (("1985", "2012"), ("2012", "2024"), ("2024", "2100")): rep(s, tr, al, a, b)
pool = {}; allp = {}
for s in list(ETF) + list(U):
    try: tr, al = run(s)
    except Exception: continue
    for d, r in tr: pool.setdefault(d, []).append(r)
    for d, r in al: allp.setdefault(d, []).append(r)
P = [(d, np.mean(v)) for d, v in sorted(pool.items())]; A = [(d, np.mean(v)) for d, v in sorted(allp.items())]
for a, b in (("1985", "2012"), ("2012", "2024"), ("2024", "2100")): rep("47ETF", P, A, a, b)
Y = yahoo("^NDX"); u = [(Y[i][4] / Y[i-1][4] - 1 - 2.12 / 27065) * 27065 * .05 for i in range(1, len(Y)) if Y[i][0] in hol and Y[i][0] >= "2012"]
eq = pk = dd = 0
for v in u: eq += v; pk = max(pk, eq); dd = min(dd, eq - pk)
print("USTEC 0.05 2012+: n%d $%.0f/yr drop $%.0f" % (len(u), sum(u) / 14.9, dd))
