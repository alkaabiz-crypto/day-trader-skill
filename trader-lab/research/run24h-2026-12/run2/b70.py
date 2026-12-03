"""B70 PRE-REGISTERED: crash guard for USTEC IBS. Same entry/exit (IBS < 0.2, first up close / or first close in profit, max 10) but only
when the close is above its 200-day average (trend filter, chosen on economic grounds: avoid buying dips in a bear market like 2000-02).
Gates: ETF blocks as B68/B69 (t >= 2, random >= 95%), and on USTEC money: worst drop 1990-2011 must improve to >= -$300 while 2012+ $/yr
stays >= 70% of the unfiltered rule."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat, yahoo
from b68 import *
if __name__ == "__main__":
    rng = np.random.default_rng(79)
    A = {s: add(prep(s)) for s in ETF}; Bx = {s: add(prep(s)) for s in U}; Q = {"QQQ": add(prep("QQQ"))}
    nd = pd.DataFrame([b for b in yahoo("^NDX") if b[2] > b[3]], columns=["d", "o", "h", "l", "c"]); nd["ibs"] = (nd.c - nd.l) / (nd.h - nd.l)
    nd["s200"] = nd.c.rolling(200).mean(); nx = 27065
    for xr in ("UP", "PROFIT"):
        v = (0.2, "none", 1, xr, 10); ok = True; line = []
        for lab, D, a, b in (("30 ETFs 2012-23", A, "2012", "2024"), ("30 ETFs 2024+", A, "2024", "2100"), ("17 unseen 2012-23", Bx, "2012", "2024"),
                             ("17 unseen 2024+", Bx, "2024", "2100"), ("QQQ 2012-23", Q, "2012", "2024"), ("QQQ 2024+", Q, "2024", "2100")):
            r = block(D, a, b, v, rng, 200); t = r["tt"] if D is Q else r["t"]; g = t >= 2 and r["rnd"] >= .95; ok &= g
            line.append("%s n%d %+.0fbp win%.0f%% t%.1f rnd%.0f%%%s" % (lab, r["n"], r["mean"], r["win"], t, 100 * r["rnd"], "" if g else " FAIL"))
        print("%s + SMA200: %s\n   %s" % (xr, "ETF gates PASS" if ok else "ETF gates FAIL", "\n   ".join(line)))
        for fl in (0, 1):
            m = (nd.ibs < 0.2).values & nd.s200.notna().values
            if fl: m &= (nd.c > nd.s200).values
            tr = trades(nd, np.where(m)[0], xr, 10); out = []
            for a, b in (("1990", "2012"), ("2012", "2100")):
                u = [(x + 3e-4 - 2.12 / nx) * nx * .05 for d, x in tr if a <= d < b]; eq = pk = dd = 0
                for x in u: eq += x; pk = max(pk, eq); dd = min(dd, eq - pk)
                out.append("%s-%s n%d win%.0f%% $%.0f/yr drop $%.0f" % (a, b[2:], len(u), 100 * np.mean(np.array(u) > 0), sum(u) / (22 if a == "1990" else 14.9), dd))
            print("   USTEC 0.05 %s filter=%d: %s" % (xr, fl, " | ".join(out)))
