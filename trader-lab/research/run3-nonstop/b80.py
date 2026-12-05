"""B80 PRE-REGISTERED: improve Set C leg 1 US500_DN3_UP (3 down closes -> buy close, sell first up close, max 10 days).
Variants (all pre-listed): BASE; ENTRY_OPEN (buy next open instead of close); EXIT_PROFIT (sell first close above entry, max 10);
EXIT_UP_OR_5 (first up close, max 5 days); DN2 (2 down closes); DN4.
Test ^GSPC 1990-2011 / 2012-23 / 2024+ at US500 0.14 lot, today's price 6,850 (cost 0.40 spread + 2x0.10 slip), drop on daily lows;
random-entry check (same exit, same count); frozen on ^DJI ^RUT ^NDX and 47 US-listed ETFs (pooled by day, % returns)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
rng = np.random.default_rng(80)
def trades(Y, v, idx=None):
    n = len(Y); out = []; i = 3; dn = lambda k: Y[k][4] < Y[k-1][4]
    k_dn = {"DN2": 2, "DN4": 4}.get(v, 3)
    sig = [k for k in range(k_dn, n - 1) if all(dn(k - j) for j in range(k_dn))] if idx is None else idx
    busy = -1
    for k in sig:
        if k <= busy: continue
        if v == "ENTRY_OPEN": e = Y[k+1][1]; s = k + 1
        else: e = Y[k][4]; s = k + 1
        mx = 5 if v == "EXIT_UP_OR_5" else 10; lo = e; j = s
        for j in range(s, min(s + mx, n)):
            lo = min(lo, Y[j][3])
            if v == "EXIT_PROFIT":
                if Y[j][4] > e: break
            elif Y[j][4] > Y[j-1][4]: break
        out.append((Y[k][0], Y[j][4] / e - 1, lo / e - 1, k)); busy = j
    return out
def money(tr, px, lot, cost):
    u = []; eq = 0; pk = 0; dd = 0
    for d, r, lo, k in tr:
        dd = min(dd, eq + (lo * px - cost) * lot - pk); eq += (r * px - cost) * lot; pk = max(pk, eq); dd = min(dd, eq - pk); u.append((r * px - cost) * lot)
    return u, dd
if __name__ != "__main__": pass
P = (("1990", "2012"), ("2012", "2024"), ("2024", "2100"))
G = yahoo("^GSPC"); px = 6850
for v in ("BASE", "ENTRY_OPEN", "EXIT_PROFIT", "EXIT_UP_OR_5", "DN2", "DN4"):
    tr = trades(G, v); line = []
    for a, b in P:
        t = [x for x in tr if a <= x[0] < b]; u, dd = money(t, px, .14, .6)
        pool = [k for k in range(4, len(G) - 11) if a <= G[k][0] < b]
        rr = [np.mean([x[1] for x in trades(G, v, sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(100)]
        yrs = {"1990": 22, "2012": 12, "2024": 2.92}[a]
        line.append("%s-%s n%d win%.0f%% $%.0f/yr drop $%.0f t%.1f rnd%.0f%%" % (a, b[2:], len(u), 100 * np.mean(np.array(u) > 0), sum(u) / yrs, dd, tstat([x[1] for x in t]), 100 * np.mean(np.mean([x[1] for x in t]) > np.array(rr))))
    print("%-12s %s" % (v, " | ".join(line)))
print("FROZEN (t of mean % return; per market):")
for v in ("BASE", "ENTRY_OPEN", "EXIT_PROFIT", "EXIT_UP_OR_5"):
    res = []
    for s in ("^DJI", "^RUT", "^NDX"):
        tr = trades(yahoo(s), v); res.append("%s %s" % (s, " ".join("%.1f" % tstat([x[1] - 2e-4 for x in tr if a <= x[0] < b]) for a, b in P)))
    pool = {}
    for s in list(ETF) + list(U):
        for d, r, lo, k in trades(yahoo(s), v): pool.setdefault(d, []).append(r - 5e-4)
    res.append("47ETF %s" % " ".join("%.1f" % tstat([np.mean(x) for d, x in pool.items() if a <= d < b]) for a, b in P))
    print("  %-12s %s" % (v, " | ".join(res)))
