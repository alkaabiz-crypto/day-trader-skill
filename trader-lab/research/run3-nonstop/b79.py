"""B79 PRE-REGISTERED: big gap-up continuation in large US stocks (long only, halal-friendlier than shorting).
Signal day: open >= prior close + 2 x ATR14 and close in top half of the day's range. Buy that close, sell next close (1 day).
Discovery = first 27 stocks alphabetically, frozen = other 27. Pool by day. Cost 10 bp. Placebo: random stock-days, same count/period.
Gates standard; money at $1,000 per trade."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
S = "AAPL ABBV ABT ADBE AMD AMGN AMZN AVGO BA BAC BMY C CAT CMCSA COST CRM CSCO CVX DIS F FDX GE GILD GM GOOGL GS HD HON IBM INTC JNJ JPM KO LLY LMT MA MCD META MMM MRK MS MSFT NFLX NKE NVDA ORCL PEP PFE PG QCOM RTX SBUX T TMO".split()
rng = np.random.default_rng(79)
def run(s):
    Y = yahoo(s); tr = []; al = []; atr = None
    for i in range(1, len(Y) - 1):
        d, O, H, L, C = Y[i]; pc = Y[i-1][4]; trng = max(H, pc) - min(L, pc)
        atr = trng if atr is None else atr + (trng - atr) / 14
        r = Y[i+1][4] / C - 1 - 1e-3; al.append((Y[i+1][0], r))
        if i > 20 and H > L and O >= pc + 2 * prev and (C - L) / (H - L) >= .5: tr.append((Y[i+1][0], r))
        prev = atr
    return tr, al
def pool(ss):
    P = {}; A = {}
    for s in ss:
        global prev; prev = 1e9
        tr, al = run(s)
        for d, r in tr: P.setdefault(d, []).append(r)
        for d, r in al: A.setdefault(d, []).append(r)
    return [(d, np.mean(v)) for d, v in sorted(P.items())], [(d, np.mean(v)) for d, v in sorted(A.items())]
prev = 1e9
for lab, ss in (("DISCOVER", S[:27]), ("FROZEN", S[27:])):
    P, A = pool(ss)
    for a, b in (("1990", "2012"), ("2012", "2024"), ("2024", "2100")):
        x = np.array([r for d, r in P if a <= d < b]); p = np.array([r for d, r in A if a <= d < b])
        rb = np.mean([x.mean() > rng.choice(p, len(x), replace=False).mean() for _ in range(500)])
        eq = np.cumsum(x * 1000); dd = (eq - np.maximum.accumulate(eq)).min()
        print("%-8s %s-%s days%d win%.0f%% %+.0fbp t%.2f rnd%.0f%% $1k drop $%.0f" % (lab, a, b[2:], len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * rb, dd))
