"""B41 PRE-REGISTERED: crypto cross-sectional daily rotation. Universe A (discovery) = BTC ETH XRP LTC BNB ADA LINK XLM TRX ETC EOS NEO;
universe B (unseen) = DOGE SOL DOT AVAX ATOM ZEC DASH ALGO FIL NEAR VET IOTA QTUM ONT XMR BCH. Each UTC day, rank coins by the last L-day return
(L 1/3/7/14, risk-adjusted by 30-day vol: yes/no); trade the top or bottom k (k 1/3): MOMO = long top, REV = long bottom, LS = long top & short bottom
(and the mirror). Hold H days (1/3/7, overlapping books scaled 1/H). Cost 10 bp per leg per trade (BTC/ETH legs too, conservative).
Discovery: universe A 2018-2021, lead if t >= 3 on the daily portfolio return. Validation frozen: universe A 2022+ t >= 2, universe B all years t >= 2
and 2024+ > 0."""
import sys, os, numpy as np, itertools, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
A = "BTC ETH XRP LTC BNB ADA LINK XLM TRX ETC EOS NEO".split()
Bu = "DOGE SOL DOT AVAX ATOM ZEC DASH ALGO FIL NEAR VET IOTA QTUM ONT XMR BCH".split()
def panel(cs):
    return pd.DataFrame({c: pd.Series({b[0]: b[4] for b in binance(c)}) for c in cs}).sort_index()
def port(P, L, adj, k, kind, H, cost=1e-3):
    r = P.pct_change(fill_method=None); score = P / P.shift(L) - 1
    if adj: score = score / r.rolling(30).std()
    score = score.where(P.notna() & P.shift(L).notna() & r.rolling(30).count().ge(30))
    rk = score.rank(axis=1, ascending=False); n = score.notna().sum(axis=1)
    top = rk.le(k); bot = rk.gt(n.values[:, None] - k) & score.notna()
    if kind == "MOMO": w = top.astype(float) / k
    elif kind == "REV": w = bot.astype(float) / k
    elif kind == "LS": w = top.astype(float) / k - bot.astype(float) / k
    else: w = -top.astype(float) / k + bot.astype(float) / k
    w = w.where(n.ge(2 * k + 2), 0.0)
    W = sum(w.shift(h) for h in range(H)) / H  # weights decided at close t-h-1... position held during day t
    W = W.shift(1).fillna(0)
    gross = (W * r.fillna(0)).sum(axis=1); turn = (W - W.shift(1).fillna(0)).abs().sum(axis=1)
    return (gross - cost * turn).dropna()
GRID = list(itertools.product([1, 3, 7, 14], [0, 1], [1, 3], ["MOMO", "REV", "LS", "SL"], [1, 3, 7]))
if __name__ == "__main__":
    PA = panel(A); PB = panel(Bu); leads = []
    for L, adj, k, kind, H in GRID:
        x = port(PA, L, adj, k, kind, H); d = x[(x.index >= "2018") & (x.index < "2022")]
        t = tstat(d.values)
        if t >= 3:
            v1 = x[x.index >= "2022"]; y = port(PB, L, adj, k, kind, H); y = y[y.index >= "2018"]; y24 = y[y.index >= "2024"]
            ok = tstat(v1.values) >= 2 and tstat(y.values) >= 2 and y24.sum() > 0
            leads.append((L, adj, k, kind, H, ok))
            print("LEAD L%d adj%d k%d %s H%d: disc t%.2f %+.1fbp/day | A 2022+ t%.2f | B all t%.2f, 2024+ sum %+.1f%% -> %s" % (L, adj, k, kind, H, t, 1e4 * d.mean(), tstat(v1.values), tstat(y.values), 100 * y24.sum(), "PASS" if ok else "FAIL"))
    print("leads %d of %d, pass %d" % (len(leads), len(GRID), sum(l[-1] for l in leads)))
