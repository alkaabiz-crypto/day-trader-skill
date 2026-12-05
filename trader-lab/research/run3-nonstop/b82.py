"""B82 PRE-REGISTERED: Set C leg 1 rule (DN3_UP: 3 down closes -> buy close, sell first up close, max 10 days) on non-US indices
(Yahoo daily, exchange dates). Gates per market: 1990-2011 t>=2, 2012-23 t>=2, 2024+ t>=1, random >= 95% in each era.
Money where Exness specs are known/assumed: GER40 0.1 lot (spread 1.5+2x0.3), UK100 0.1 (1.0+0.6), JP225 1.0 lot x $0.0067/pt (8+4)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b80.py")).read().split('P = (("1990"')[0]; exec(src)
rng = np.random.default_rng(82); P = (("1990", "2012"), ("2012", "2024"), ("2024", "2100"))
SPEC = {"^GDAXI": (.1, 2.1, 1.0), "^FTSE": (.1, 1.6, 1.0), "^N225": (1.0, 12, .0067)}
for s in ("^GDAXI", "^FTSE", "^N225", "^STOXX50E", "^FCHI", "^AXJO", "^HSI", "^IBEX", "^SSMI", "^AEX", "^GSPTSE", "^KS11", "^TWII", "^BSESN", "^BVSP", "^MXX"):
    try: Y = yahoo(s)
    except Exception as e: print(s, "no data"); continue
    tr = trades(Y, "BASE"); line = []; ok = True
    for a, b in P:
        t = [x for x in tr if a <= x[0] < b]
        if len(t) < 5: line.append("n%d" % len(t)); ok = False; continue
        x = [q[1] - 3e-4 for q in t]; pool = [k for k in range(4, len(Y) - 11) if a <= Y[k][0] < b]
        rr = [np.mean([q[1] - 3e-4 for q in trades(Y, "BASE", sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(100)]
        rp = np.mean(np.mean(x) > np.array(rr)); tt = tstat(x); ok &= rp >= .95 and tt >= (1 if a == "2024" else 2)
        m = ""
        if s in SPEC:
            lot, cost, usd = SPEC[s]; px = Y[-1][4]; u, dd = money(t, px, lot * usd, cost); m = " $%.0f/yr drop $%.0f" % (sum(u) / {"1990": 22, "2012": 12, "2024": 2.92}[a], dd)
        line.append("n%d win%.0f%% t%.1f rnd%.0f%%%s" % (len(t), 100 * np.mean(np.array(x) > 0), tt, 100 * rp, m))
    print("%-10s %s -> %s" % (s, " | ".join(line), "PASS" if ok else "fail"))
