"""B69 PRE-REGISTERED SECOND PICK (written after B68's pick failed, before looking at this variant's later-period results; disclosed as a
second test): keep the live USTEC IBS entry exactly (IBS < 0.2 at the close, no filter) and change only the exit to PROFIT = sell at the
first close above the entry price, max 10 days (else sell at day 10's close). Hazza-style: more small wins.
Gates (same as B68): 30 ETFs 2012-23 and 2024+, 17 unseen ETFs all periods, QQQ 2012-23 and 2024+ (trade t >= 2, random >= 95%), win >= 77%.
Plus money: USTEC 0.05 lot at NDX 27,065 via ^NDX daily 1990-2026, worst drop must be >= -$300 for 2012+ (and shown for 1990-2011)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat, yahoo
from b68 import *
if __name__ == "__main__":
    rng = np.random.default_rng(73); v = (0.2, "none", 0, "PROFIT", 10)
    A = {s: add(prep(s)) for s in ETF}; Bx = {s: add(prep(s)) for s in U}; Q = {"QQQ": add(prep("QQQ"))}
    r0 = block(A, "1999", "2012", v, rng, 100); print("discovery 30 ETFs 1999-2011: n%d %+.0fbp win%.1f%% t%.2f rnd %.0f%%" % (r0["n"], r0["mean"], r0["win"], r0["t"], 100 * r0["rnd"]))
    ok = True
    for lab, D, a, b in (("30 ETFs 2012-23", A, "2012", "2024"), ("30 ETFs 2024+", A, "2024", "2100"), ("17 unseen 1999-11", Bx, "1999", "2012"),
                         ("17 unseen 2012-23", Bx, "2012", "2024"), ("17 unseen 2024+", Bx, "2024", "2100"), ("QQQ 2012-23", Q, "2012", "2024"), ("QQQ 2024+", Q, "2024", "2100")):
        r = block(D, a, b, v, rng, 200); t = r["tt"] if D is Q else r["t"]
        g = t >= 2 and r["rnd"] >= .95 and r["win"] >= 77; ok &= g
        print("  %-18s n%d %+.0fbp win%.1f%% t%.2f rnd %.0f%% -> %s" % (lab, r["n"], r["mean"], r["win"], t, 100 * r["rnd"], "ok" if g else "FAIL"))
    # money on USTEC (^NDX), cost 2.12 pts
    import pandas as pd
    nd = pd.DataFrame([b for b in yahoo("^NDX") if b[2] > b[3]], columns=["d", "o", "h", "l", "c"]); nd["ibs"] = (nd.c - nd.l) / (nd.h - nd.l)
    nd["s200"] = nd.c.rolling(200).mean(); nx = 27065
    for xr in ("UP", "PROFIT"):
        mx = 10
        tr = trades(nd, np.where((nd.ibs < 0.2).values & nd.s200.notna().values)[0], xr, mx)
        for a, b in (("1990", "2000"), ("2000", "2012"), ("2012", "2024"), ("2024", "2100")):
            u = [(x + 3e-4 - 2.12 / nx) * nx * .05 for d, x in tr if a <= d < b]; eq = pk = dd = 0
            for x in u: eq += x; pk = max(pk, eq); dd = min(dd, eq - pk)
            yrs = (min(int(b), 2027) - int(a)) if b != "2100" else 2.92
            print("  USTEC 0.05 %-6s %s-%s: n%d win%.0f%% $%.0f/yr worst drop $%.0f avg loss $%.0f avg win $%.0f" % (xr, a, b[2:], len(u), 100 * np.mean(np.array(u) > 0), sum(u) / yrs, dd, np.mean([x for x in u if x <= 0]), np.mean([x for x in u if x > 0])))
    print("B69 VERDICT (ETF/QQQ gates):", "PASS" if ok else "FAIL")
