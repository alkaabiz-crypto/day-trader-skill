"""B53: are the US-hours IBS trades on foreign-equity ETFs distinct from USTEC IBS (QQQ IBS)? Daily P&L correlation (each $1, 3 bp),
and per-ETF stats 2012+ (unseen period for this question)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import prep, trades
def daily(df):
    s = {}
    idx = np.where((df.ibs < 0.2).fillna(False) & df.s200.notna())[0]
    c = df.c.values; d = df.d.values; busy = -1
    for i in idx:  # spread each trade's P&L over its holding days (mark to market) for a fair daily correlation
        if i <= busy or i + 11 >= len(c): continue
        j = i + 1
        while j < i + 10 and c[j] <= c[j - 1]: j += 1
        for k in range(i + 1, j + 1): s[d[k]] = s.get(d[k], 0) + c[k] / c[k - 1] - 1
        s[d[j]] -= 3e-4; busy = j
    return pd.Series(s)
q = daily(prep("QQQ"))
for e in "EWG EWJ EWU EWQ EWA EWH EWL EWN EWP EWI EFA DIA IWM".split():
    x = daily(prep(e)); J = pd.concat([q, x], axis=1).fillna(0); J = J[J.index >= "2012"]
    tr = [v for d, v in trades(prep(e), np.where((prep(e).ibs < 0.2).fillna(False) & (prep(e).d >= "2012").values)[0], "UP")]
    print("%-4s corr with QQQ IBS (daily, 2012+) %.2f | own 2012+ n%d %+.0fbp win%.0f%% t%.1f" % (e, J.corr().iloc[0, 1], len(tr), 1e4 * np.mean(tr), 100 * np.mean(np.array(tr) > 0), tstat(tr)))
