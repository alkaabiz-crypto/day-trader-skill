"""B95 FROZEN re-test of the repo's daily-lab passer s_r3 (Connors R3, trader-lab/daily.py, unchanged): above SMA200, RSI2 down 3 days
in a row from below 60, today < 10 -> buy NEXT OPEN, sell at the first close with RSI2 > 70. On names the lab never used:
my 54-stock list minus its 40-symbol universe, and 47 US-listed ETFs minus its ETFs. 1996+ (lab's data start). Cost 10 bp stocks / 5 bp ETFs.
Pool by day; random-entry check (same exit, same count). $1,000 per trade."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b45 import ETF; from b54 import U
LAB = set("SPY QQQ IWM DIA MDY XLK XLF XLE XLV XLY XLP XLI XLU XLB SMH TLT GLD EEM EFA AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX JPM XOM LLY UNH WMT COST ORCL INTC BA NKE MU".split())
S = [s for s in "AAPL ABBV ABT ADBE AMD AMGN AMZN AVGO BA BAC BMY C CAT CMCSA COST CRM CSCO CVX DIS F FDX GE GILD GM GOOGL GS HD HON IBM INTC JNJ JPM KO LLY LMT MA MCD META MMM MRK MS MSFT NFLX NKE NVDA ORCL PEP PFE PG QCOM RTX SBUX T TMO".split() if s not in LAB]
E = [s for s in list(ETF) + list(U) if s not in LAB]
rng = np.random.default_rng(95)
def rsi2(c):
    out = [None] * len(c); u = v = 0.0
    for i in range(1, len(c)):
        d = c[i] - c[i-1]; u += .5 * (max(d, 0) - u); v += .5 * (max(-d, 0) - v); out[i] = 100 - 100 / (1 + u / v) if v > 0 else 50
    return out
def sig(Y):
    c = [y[4] for y in Y]; R = rsi2(c); out = []
    for j in range(205, len(Y) - 2):
        m = sum(c[j-199:j+1]) / 200
        if c[j] > m and R[j-3] < 60 and R[j-3] > R[j-2] > R[j-1] > R[j] and R[j] < 10: out.append(j)
    return out, R
def ex(Y, R, j):
    e = Y[j+1][1]
    for k in range(j + 1, min(j + 30, len(Y))):
        if R[k] > 70: break
    return Y[k][4] / e - 1, k
P = (("1996", "2012"), ("2012", "2024"), ("2024", "2100"))
for lab, syms, cost in (("STOCKS(%d unseen)" % len(S), S, 1e-3), ("ETFs(%d unseen)" % len(E), E, 5e-4)):
    data = []
    for s in syms:
        Y = [y for y in yahoo(s) if y[0] >= "1995"]
        if len(Y) < 300: continue
        sg, R = sig(Y); data.append((Y, sg, R))
    for a, b in P:
        pool = {}; n = 0
        for Y, sg, R in data:
            busy = -1
            for j in sg:
                if a <= Y[j][0] < b and j > busy: r, k = ex(Y, R, j); pool.setdefault(Y[j][0], []).append(r - cost); n += 1; busy = k
        x = np.array([np.mean(v) for d, v in sorted(pool.items())]); sims = []
        for _ in range(100):
            rp = {}
            for Y, sg, R in data:
                m = sum(a <= Y[j][0] < b for j in sg); ks = [j for j in range(205, len(Y) - 31) if a <= Y[j][0] < b]
                if m and ks:
                    for j in rng.choice(ks, min(m, len(ks)), replace=False): rp.setdefault(Y[j][0], []).append(ex(Y, R, j)[0] - cost)
            sims.append(np.mean([np.mean(v) for v in rp.values()]))
        eq = np.cumsum(x * 1000); dd = (eq - np.maximum.accumulate(eq)).min()
        print("%-18s %s-%s trades%d days%d win%.0f%% %+.0fbp t%.2f rnd%.0f%% $1k drop $%.0f $/yr %.0f" % (lab, a, b[2:], n, len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(sims)), dd, x.sum() * 1000 / {"1996": 16, "2012": 12, "2024": 2.92}[a]))
