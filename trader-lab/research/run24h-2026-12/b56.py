"""B56 PRE-REGISTERED: Hazza-style faster IBS exit. When IBS < 0.2 at the US close, buy at the close and sell at the NEXT OPEN (overnight only).
Compared with the normal exit. Markets: QQQ, SPY (seen family) and 30 unseen ETFs (B45/B51 set) + 17 (B54 set). Cost 3 bp.
Gates: unseen ETFs by-day t >= 2 in 2012-23 and 2024+, >= 60% positive, beats random overnight holds >= 95%."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import prep, ETF
from b54 import U
def on(df, idx): c = df.c.values; o = df.o.values; return [(df.d.values[i], o[i + 1] / c[i] - 1 - 3e-4) for i in idx if i + 1 < len(c)]
if __name__ == "__main__":
    rng = np.random.default_rng(53)
    for s in ("QQQ", "SPY"):
        df = prep(s)
        for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
            idx = np.where((df.ibs < 0.2).fillna(False) & (df.d >= a) & (df.d < b))[0]; r = np.array([v for _, v in on(df, idx)])
            allx = np.array([v for _, v in on(df, np.where((df.d >= a) & (df.d < b))[0])])
            print("%s %s-%s overnight after IBS<0.2: n%d %+.1fbp win%.0f%% t%.2f | all nights %+.1fbp" % (s, a, b[2:], len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r), 1e4 * allx.mean()))
    D = {s: prep(s) for s in ETF + U}
    for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
        byday = {}; pos = n = 0; real = 0; P = np.zeros(200); allr = []
        for s, df in D.items():
            yr = ((df.d >= a) & (df.d < b)).values; idx = np.where((df.ibs < 0.2).fillna(False).values & yr)[0]; tr = on(df, idx)
            if len(tr) < 5: continue
            r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; real += r.sum(); allr += list(r)
            for d, v in tr: byday.setdefault(d, []).append(v)
            pool = np.where(yr)[0][:-1]; ov = df.o.values[pool + 1] / df.c.values[pool] - 1 - 3e-4
            for p in range(200): P[p] += rng.choice(ov, len(idx), replace=False).sum()
        z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr)
        print("47 ETFs %s-%s: n%d %+.1fbp win%.0f%% by-day t%.2f pos %d/%d beats random %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * (real > P).mean()))
