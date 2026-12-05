"""B90 PRE-REGISTERED (idea: Stockbee 'momentum burst', from tradermonty/claude-trading-skills; own code):
Day t: close/prev close >= 1.04, volume > previous day's volume, close in top 30% of the day's range, prior 3-day run-up < 10%.
Buy at t close, exit at close of day t+3 (3-day hold); stop = day t low (exit at stop if a later low breaks it; gap -> open).
54 large US stocks: discovery first 27, frozen other 27, pooled by day. Cost 10 bp. Random stock-days with the same exit.
Exness stock CFDs: $1,000 notional per trade."""
import sys, os, json, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat, D as DD
from zoneinfo import ZoneInfo
S = "AAPL ABBV ABT ADBE AMD AMGN AMZN AVGO BA BAC BMY C CAT CMCSA COST CRM CSCO CVX DIS F FDX GE GILD GM GOOGL GS HD HON IBM INTC JNJ JPM KO LLY LMT MA MCD META MMM MRK MS MSFT NFLX NKE NVDA ORCL PEP PFE PG QCOM RTX SBUX T TMO".split()
rng = np.random.default_rng(90)
def load(s):
    r = json.load(open(os.path.join(DD, "y_%s.json" % s))); q = r["indicators"]["quote"][0]; Z = ZoneInfo(r["meta"]["exchangeTimezoneName"]); out = []
    for i, t in enumerate(r["timestamp"]):
        v = [q[k][i] for k in ("open", "high", "low", "close", "volume")]
        if None in v or v[3] <= 0: continue
        out.append((dt.datetime.fromtimestamp(t, Z).date().isoformat(),) + tuple(v))
    return out
def ex(Y, k):
    e = Y[k][4]; stop = Y[k][3]
    for j in range(k + 1, min(k + 4, len(Y))):
        if Y[j][3] <= stop: return min(Y[j][1], stop) / e - 1 - 1e-3
    return Y[min(k + 3, len(Y) - 1)][4] / e - 1 - 1e-3
def run(s):
    Y = load(s); sig = []; allk = []
    for k in range(5, len(Y) - 4):
        d, O, H, L, C, V = Y[k]; allk.append(k)
        if C / Y[k-1][4] >= 1.04 and V > Y[k-1][5] and H > L and (C - L) / (H - L) >= .7 and Y[k-1][4] / Y[k-4][4] < 1.10: sig.append(k)
    return Y, sig, allk
P = (("1990", "2012"), ("2012", "2024"), ("2024", "2100"))
for lab, ss in (("DISCOVER", S[:27]), ("FROZEN", S[27:])):
    data = [run(s) for s in ss]
    for a, b in P:
        pool = {}; cnt = 0
        for Y, sig, allk in data:
            for k in sig:
                if a <= Y[k][0] < b: pool.setdefault(Y[k][0], []).append(ex(Y, k)); cnt += 1
        x = np.array([np.mean(v) for v in pool.values()])
        sims = []
        for _ in range(100):
            rp = {}
            for Y, sig, allk in data:
                ks = [k for k in allk if a <= Y[k][0] < b]; m = sum(a <= Y[k][0] < b for k in sig)
                for k in rng.choice(ks, min(m, len(ks)), replace=False) if m else []: rp.setdefault(Y[k][0], []).append(ex(Y, k))
            sims.append(np.mean([np.mean(v) for v in rp.values()]))
        eq = np.cumsum(x * 1000); dd = (eq - np.maximum.accumulate(eq)).min()
        print("%-8s %s-%s trades%d days%d win%.0f%% %+.0fbp t%.2f rnd%.0f%% $1k/trade drop $%.0f" % (lab, a, b[2:], cnt, len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(sims)), dd))
