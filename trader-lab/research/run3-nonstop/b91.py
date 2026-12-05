"""B91 PRE-REGISTERED (idea: Stockbee exhaustion/undercut-reclaim hammer, tradermonty skills; own code):
Day t: low < lowest low of prior 5 days (undercut), close >= prior day's low... (reclaim), lower wick >= 2 x body, close in top 40% of range,
and close <= 0.97 x highest close of prior 20 days (pullback). Buy t close; exit first up close, max 5 days (US index style exit).
Test ^GSPC (US500 0.14 lot), ^NDX, 47 ETFs pooled, 54 stocks pooled. Random same-count days, same exit."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
S = "AAPL ABBV ABT ADBE AMD AMGN AMZN AVGO BA BAC BMY C CAT CMCSA COST CRM CSCO CVX DIS F FDX GE GILD GM GOOGL GS HD HON IBM INTC JNJ JPM KO LLY LMT MA MCD META MMM MRK MS MSFT NFLX NKE NVDA ORCL PEP PFE PG QCOM RTX SBUX T TMO".split()
rng = np.random.default_rng(91)
def sig(Y):
    out = []
    for k in range(21, len(Y) - 6):
        d, O, H, L, C = Y[k]
        if H <= L: continue
        if L < min(y[3] for y in Y[k-5:k]) and C >= Y[k-1][3] and (min(O, C) - L) >= 2 * abs(C - O) and (C - L) / (H - L) >= .6 and C <= .97 * max(y[4] for y in Y[k-20:k]): out.append(k)
    return out
def ex(Y, k):
    e = Y[k][4]
    for j in range(k + 1, min(k + 6, len(Y))):
        if Y[j][4] > Y[j-1][4]: break
    return Y[j][4] / e - 1
P = (("1990", "2012"), ("2012", "2024"), ("2024", "2100"))
def test(lab, syms, cost):
    data = []
    for s in syms:
        Y = yahoo(s); data.append((Y, sig(Y)))
    for a, b in P:
        pool = {}; n = 0
        for Y, sg in data:
            busy = -1
            for k in sg:
                if a <= Y[k][0] < b and k > busy: pool.setdefault(Y[k][0], []).append(ex(Y, k) - cost); n += 1; busy = k + 1
        if n < 5: print(lab, a, "n", n); continue
        x = np.array([np.mean(v) for v in pool.values()]); sims = []
        for _ in range(100):
            rp = {}
            for Y, sg in data:
                m = sum(a <= Y[k][0] < b for k in sg); ks = [k for k in range(21, len(Y) - 6) if a <= Y[k][0] < b]
                if m and ks:
                    for k in rng.choice(ks, min(m, len(ks)), replace=False): rp.setdefault(Y[k][0], []).append(ex(Y, k) - cost)
            sims.append(np.mean([np.mean(v) for v in rp.values()]))
        print("%-8s %s-%s trades%d win%.0f%% %+.0fbp t%.2f rnd%.0f%%" % (lab, a, b[2:], n, 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(sims))))
test("SPX", ["^GSPC"], .6 / 6850); test("NDX", ["^NDX"], 2.12 / 27065); test("47ETF", list(ETF) + list(U), 5e-4); test("54STK", S, 1e-3)
