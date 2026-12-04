"""B96 PRE-REGISTERED: DN3 overnight-only - buy the close after 3 down closes, sell the NEXT OPEN (one night). Versus BASE (first up close).
^GSPC (US500 0.14, cost 0.60), ^NDX (USTEC 0.05, cost 2.12), 47 ETFs pooled. Yahoo opens before ~1996 unreliable -> from 1996. Random check."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(96)
def tr(Y, idx=None):
    if idx is None: idx = [k for k in range(3, len(Y) - 1) if all(Y[k-j][4] < Y[k-j-1][4] for j in range(3))]
    return [(Y[k][0], Y[k+1][1] / Y[k][4] - 1) for k in idx if k + 1 < len(Y)]
P = (("1996", "2012"), ("2012", "2024"), ("2024", "2100"))
for s, px, lot, cost in (("^GSPC", 6850, .14, .6), ("^NDX", 27065, .05, 2.12)):
    Y = [y for y in yahoo(s) if y[0] >= "1996"]; T = tr(Y)
    for a, b in P:
        x = np.array([r for d, r in T if a <= d < b]); pool = [k for k in range(3, len(Y) - 1) if a <= Y[k][0] < b]
        rr = [np.mean([r for d, r in tr(Y, sorted(rng.choice(pool, len(x), replace=False)))]) for _ in range(300)]
        u = (x * px - cost) * lot; eq = np.cumsum(u)
        print("%s %s-%s n%d win%.0f%% %+.1fbp t%.2f rnd%.0f%% $%.0f/yr drop $%.0f" % (s, a, b[2:], len(x), 100 * (u > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(rr)), u.sum() / {"1996": 16, "2012": 12, "2024": 2.92}[a], (eq - np.maximum.accumulate(eq)).min()))
pool = {}
for s in list(ETF) + list(U):
    for d, r in tr([y for y in yahoo(s) if y[0] >= "1996"]): pool.setdefault(d, []).append(r - 5e-4)
print("47ETF", " ".join("%s t%.1f" % (a, tstat([np.mean(v) for d, v in pool.items() if a <= d < b])) for a, b in P))
