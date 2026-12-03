"""B76 PRE-REGISTERED: Turnaround Tuesday. Monday closes down >= 1% (vs Friday close) -> buy Monday close, sell Tuesday close.
Discovery QQQ/NDX; frozen on 47 other US-listed ETFs pooled by day. Gates as standard; USTEC 0.05 lot drop."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(76)
def run(s):
    Y = yahoo(s); tr = []; al = []
    for i in range(2, len(Y) - 1):
        r = Y[i+1][4] / Y[i][4] - 1 - 2e-4; al.append((Y[i+1][0], r))
        if dt.date.fromisoformat(Y[i][0]).weekday() == 0 and dt.date.fromisoformat(Y[i+1][0]).weekday() == 1 and Y[i][4] / Y[i-1][4] - 1 <= -.01: tr.append((Y[i+1][0], r))
    return tr, al
def rep(lab, tr, al, a, b):
    x = [r for d, r in tr if a <= d < b]; p = [r for d, r in al if a <= d < b]
    if len(x) < 5: return
    rb = np.mean([np.mean(x) > np.mean(rng.choice(p, len(x), replace=False)) for _ in range(500)])
    print("  %-6s %s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%%" % (lab, a, b[2:], len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * rb))
P = (("1985", "2012"), ("2012", "2024"), ("2024", "2100"))
for s in ("QQQ", "^NDX", "SPY"):
    tr, al = run(s)
    for a, b in P: rep(s, tr, al, a, b)
pool = {}; allp = {}
for s in list(ETF) + list(U):
    tr, al = run(s)
    for d, r in tr: pool.setdefault(d, []).append(r)
    for d, r in al: allp.setdefault(d, []).append(r)
for a, b in P: rep("47ETF", [(d, np.mean(v)) for d, v in sorted(pool.items())], [(d, np.mean(v)) for d, v in sorted(allp.items())], a, b)
tr, _ = run("^NDX")
for a, b in P:
    u = [(r + 2e-4 - 2.12 / 27065) * 27065 * .05 for d, r in tr if a <= d < b]; eq = np.cumsum(u)
    print("  USTEC 0.05 %s-%s n%d $%.0f total drop $%.0f" % (a, b[2:], len(u), sum(u), (eq - np.maximum.accumulate(eq)).min()))
