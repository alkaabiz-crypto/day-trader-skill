"""B89 PRE-REGISTERED: DN3_UP on commodities/FX ETFs (GLD, SLV, USO, GC=F, CL=F, FXE, FXY, UUP, TLT, IEF, HYG, LQD).
Gates: each era t>=2 (2024+ t>=1), random >= 95%. Money for gold: XAU 0.01 lot (1 oz) at $4,000 assumed... using GC=F price, spread $0.20+2x0.10."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b80.py")).read().split('P = (("1990"')[0]; exec(src)
rng = np.random.default_rng(89); P = (("1990", "2012"), ("2012", "2024"), ("2024", "2100"))
for s in ("GLD", "GC_F", "SLV", "USO", "CL_F", "FXE", "FXY", "UUP", "TLT", "IEF", "HYG", "LQD"):
    try: Y = yahoo(s.replace("_F", "=F"))
    except Exception:
        try: Y = yahoo(s)
        except Exception: print(s, "no data"); continue
    T = trades(Y, "BASE"); line = []; ok = True
    for a, b in P:
        t = [x for x in T if a <= x[0] < b]
        if len(t) < 5: line.append("n%d" % len(t)); continue
        x = [q[1] - 3e-4 for q in t]; pool = [k for k in range(4, len(Y) - 11) if a <= Y[k][0] < b]
        rr = [np.mean([q[1] - 3e-4 for q in trades(Y, "BASE", sorted(rng.choice(pool, len(t), replace=False)))]) for _ in range(100)]
        rp = np.mean(np.mean(x) > np.array(rr)); tt = tstat(x); ok &= rp >= .95 and tt >= (1 if a == "2024" else 2)
        m = ""
        if s == "GC_F": u, dd = money(t, Y[-1][4], 1.0, .4); m = " $%.0f/yr drop $%.0f" % (sum(u) / {"1990": 22, "2012": 12, "2024": 2.92}[a], dd)
        line.append("%s n%d win%.0f%% t%.1f rnd%.0f%%%s" % (a, len(t), 100 * np.mean(np.array(x) > 0), tt, 100 * rp, m))
    print("%-5s %s -> %s" % (s, " | ".join(line), "PASS" if ok else "fail"))
