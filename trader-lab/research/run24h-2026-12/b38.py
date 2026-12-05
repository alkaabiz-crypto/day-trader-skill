"""B38 PRE-REGISTERED: crypto DAILY mean-reversion, small quick wins. Signal at the UTC daily close, buy at that close
(next day open = same price on 24/7 markets), exit at the first close > prior close (X=up) or close > 5-day SMA (X=sma5), max 5 or 10 days.
Families: IBS < 0.1/0.2/0.3; N down closes 2/3/4; RSI2 < 5/10/20; close < lower 20d Bollinger 1.5/2/2.5 sd. Filter none / close > SMA200 / close > SMA50.
Discovery BTC+ETH 2017-2021 (Binance daily): lead if pooled t >= 3 and beats 95% of 200 random-day placebos.
Validation frozen: BTC & ETH 2022+ t >= 2 each, and 34 unseen coins: >= 60% positive after 10 bp, pooled t >= 2."""
import sys, os, numpy as np, itertools, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
COINS = "BTC ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
def cost(c): return {"BTC": 2.5e-4, "ETH": 5e-4}.get(c, 1e-3)
def prep(c):
    B = binance(c); df = pd.DataFrame(B, columns=["d", "o", "h", "l", "c"]); c_ = df.c
    df["ibs"] = (c_ - df.l) / (df.h - df.l).replace(0, np.nan)
    dn = (c_ < c_.shift()).astype(int); df["dn"] = dn.groupby((dn == 0).cumsum()).cumsum()
    d = c_.diff(); up = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); lo = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    df["rsi2"] = 100 - 100 / (1 + up / lo.replace(0, np.nan))
    m20 = c_.rolling(20).mean(); s20 = c_.rolling(20).std(); df["bz"] = (c_ - m20) / s20
    df["s200"] = c_.rolling(200).mean(); df["s50"] = c_.rolling(50).mean(); df["s5"] = c_.rolling(5).mean()
    df["year"] = df.d.str[:4].astype(int); return df
def entries(df, fam, th, filt):
    m = {"IBS": df.ibs < th, "DN": df.dn >= th, "RSI": df.rsi2 < th, "BB": df.bz < -th}[fam]
    if filt == 1: m &= df.c > df.s200
    if filt == 2: m &= df.c > df.s50
    return np.where(m.fillna(False).values & df.s200.notna().values)[0]
def trades(df, idx, X, mx, cst):
    c = df.c.values; s5 = df.s5.values; out = []; busy = -1
    for i in idx:
        if i <= busy: continue
        for j in range(i + 1, min(i + mx, len(c) - 1) + 1):
            if (X == "up" and c[j] > c[j-1]) or (X == "sma5" and c[j] > s5[j]) or j == i + mx: break
        else: continue
        out.append((i, c[j] / c[i] - 1 - cst)); busy = j
    return out
TH = dict(IBS=(0.1, 0.2, 0.3), DN=(2, 3, 4), RSI=(5, 10, 20), BB=(1.5, 2, 2.5))
GRID = [(f, th, fl, X, mx) for f in TH for th in TH[f] for fl in (0, 1, 2) for X in ("up", "sma5") for mx in (5, 10)]
def placebo(df, n, X, mx, cst, rng, years):
    pool = np.where(df.s200.notna().values & years)[0]
    return np.array([sum(r for _, r in trades(df, np.sort(rng.choice(pool, n, replace=False)), X, mx, cst)) for _ in range(200)])
if __name__ == "__main__":
    rng = np.random.default_rng(3); D = {c: prep(c) for c in COINS}; leads = []
    for f, th, fl, X, mx in GRID:
        R = []; P = 0
        for c in ("BTC", "ETH"):
            df = D[c]; yrs = (df.year <= 2021).values; idx = entries(df, f, th, fl); idx = idx[yrs[idx]]
            tr = trades(df, idx, X, mx, cost(c)); R += [r for _, r in tr]
            P = P + placebo(df, len(tr), X, mx, cost(c), rng, yrs) if tr else P
        R = np.array(R)
        if len(R) < 40: continue
        t = tstat(R); pct = (R.sum() > P).mean()
        if t >= 3 and pct >= .95:
            leads.append((f, th, fl, X, mx)); print("LEAD %s %s f%d %s max%d: n%d %+.0fbp t%.2f win%.0f%% placebo %.0f%%" % (f, th, fl, X, mx, len(R), 1e4 * R.mean(), t, 100 * (R > 0).mean(), 100 * pct), flush=True)
    print("leads %d of %d" % (len(leads), len(GRID)))
    for f, th, fl, X, mx in leads:
        res = {}
        for c in COINS:
            df = D[c]; tr = trades(df, entries(df, f, th, fl), X, mx, cost(c))
            R = np.array([r for i, r in tr if c not in ("BTC", "ETH") or df.year.values[i] > 2021]); res[c] = R
        seen = [tstat(res[c]) for c in ("BTC", "ETH")]; un = [c for c in COINS if c not in ("BTC", "ETH") and len(res[c]) > 5]
        pos = sum(res[c].mean() > 0 for c in un); pooled = np.concatenate([res[c] for c in un])
        ok = min(seen) >= 2 and pos >= .6 * len(un) and tstat(pooled) >= 2
        print("  VALIDATE %s %s f%d %s max%d: BTC/ETH 2022+ t %.2f/%.2f (win %.0f/%.0f%%) | unseen positive %d/%d pooled t %.2f win %.0f%% -> %s" % (
            f, th, fl, X, mx, seen[0], seen[1], 100 * (res["BTC"] > 0).mean(), 100 * (res["ETH"] > 0).mean(), pos, len(un), tstat(pooled), 100 * (pooled > 0).mean(), "PASS" if ok else "FAIL"))
