"""B64 PRE-REGISTERED: weekly IBS. Weekly bar Mon-Fri; IBS_w = (Fri close - week low)/(week high - week low) < 0.2 -> buy the Friday close,
sell at the first later Friday close above the previous Friday close (max 4 weeks). Cost 3 bp. Markets: QQQ, SPY + 47 ETFs (B45/B54 sets).
Gates per period (1999-2011, 2012-23, 2024+): by-week t >= 2 across ETFs, >= 60% positive, beats random Fridays >= 95%."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat, yahoo
from b45 import ETF
from b54 import U
def wk(s):
    df = pd.DataFrame(yahoo(s), columns=["d", "o", "h", "l", "c"]); df["dt"] = pd.to_datetime(df.d); df = df[df.dt >= "1998-01-01"]
    g = df.groupby(df.dt.dt.to_period("W-FRI")); W = pd.DataFrame(dict(d=g.d.last(), h=g.h.max(), l=g.l.min(), c=g.c.last())).reset_index(drop=True)
    W["ibs"] = (W.c - W.l) / (W.h - W.l).replace(0, np.nan); return W
def trades(W, idx):
    c = W.c.values; out = []; busy = -1
    for i in idx:
        if i <= busy or i + 5 >= len(c): continue
        j = i + 1
        while j < i + 4 and c[j] <= c[j - 1]: j += 1
        out.append((W.d.values[i], c[j] / c[i] - 1 - 3e-4)); busy = j
    return out
rng = np.random.default_rng(67); D = {s: wk(s) for s in ["QQQ", "SPY"] + ETF + U}
for s in ("QQQ", "SPY"):
    W = D[s]; tr = trades(W, np.where(W.ibs < 0.2)[0])
    print(s, " | ".join("%s-%s n%d %+.0fbp win%.0f%% t%.2f" % (a, b[2:], len(x), 1e4 * np.mean(x), 100 * np.mean(np.array(x) > 0), tstat(x)) for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")) for x in [[v for d, v in tr if a <= d < b]]))
for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
    by = {}; pos = n = 0; real = 0; P = np.zeros(200); allr = []
    for s in ETF + U:
        W = D[s]; yr = ((W.d >= a) & (W.d < b)).values; idx = np.where((W.ibs < 0.2).values & yr)[0]; tr = trades(W, idx)
        if len(tr) < 5: continue
        r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; real += r.sum(); allr += list(r)
        for d, v in tr: by.setdefault(d, []).append(v)
        pool = np.where(yr)[0]
        for p in range(200): P[p] += sum(v for _, v in trades(W, np.sort(rng.choice(pool, len(idx), replace=False))))
    z = np.array([sum(v) for v in by.values()]); allr = np.array(allr)
    print("47 ETFs %s-%s n%d %+.0fbp win%.0f%% by-week t%.2f pos %d/%d random %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * (real > P).mean()))
