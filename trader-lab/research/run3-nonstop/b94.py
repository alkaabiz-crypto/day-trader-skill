"""B94 PRE-REGISTERED (weekday mirror of B93; placebo for the weekend effect): BTC_WKND_BAND exit variants (hourly Binance, UTC). Entry as paper: weekend hourly close < SMA20 - 2 SD20 and > SMA200, buy that close.
Exits: BASE = close 12 h later; MEAN = first hourly close >= SMA20 (max 12 h); MID = first close >= entry (first profit, max 12 h).
Random: random weekend hours (above SMA200), same exit, same count. Frozen: ETH SOL XRP BNB ADA LTC DOGE LINK."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load; from b35lib import tstat
T24 = 1704067200; rng = np.random.default_rng(93)
def prep(D):
    c = pd.Series(D["c"]); D["m"] = c.rolling(20).mean().values; D["s"] = c.rolling(20).std().values; D["t200"] = c.rolling(200).mean().values
    ct = D["t"] + 3600; D["wk"] = (((ct // 86400) + 3) % 7) < 5; return D
def run(D, ex, cost, idx=None):
    c = D["c"]; n = len(c)
    if idx is None: idx = np.where(D["wk"] & (c < D["m"] - 2 * D["s"]) & (c > D["t200"]))[0]
    out = []; busy = -1
    for k in idx:
        if k <= busy or k + 12 >= n: continue
        e = c[k]; j = k + 12
        if ex != "BASE":
            for q in range(k + 1, k + 13):
                if (ex == "MEAN" and c[q] >= D["m"][q]) or (ex == "MID" and c[q] > e): j = q; break
        out.append((D["t"][k], c[j] / e - 1 - cost)); busy = j
    return out
for coin, cost, px in (("BTC", 1.8e-4 + 6.4 / 60566, 60566), ("ETH", 3.5e-4, None), ("SOL", 1e-3, None), ("XRP", 1e-3, None), ("BNB", 1e-3, None), ("ADA", 1e-3, None), ("LTC", 1e-3, None), ("DOGE", 1e-3, None), ("LINK", 1e-3, None)):
    try: D = prep(load(coin))
    except Exception as e: print(coin, "no data"); continue
    pool_all = np.where(D["wk"] & (D["c"] > D["t200"]))[0]
    for ex in (("BASE", "MEAN") if coin in ("BTC", "ETH") else ("MEAN",)):
        T = run(D, ex, cost); line = []
        for a, b in ((0, T24), (T24, 3e9)):
            x = np.array([r for t, r in T if a <= t < b]); pool = [k for k in pool_all if a <= D["t"][k] < b]
            rr = [np.mean([r for t, r in run(D, ex, cost, sorted(rng.choice(pool, len(x), replace=False)))]) for _ in range(100)]
            m = "n%d win%.0f%% %+.1fbp t%.2f rnd%.0f%%" % (len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(rr)))
            if px: u = x * px * .01; eq = np.cumsum(u); m += " $%.0f/yr drop $%.0f" % (u.sum() / (6.4 if a == 0 else 2.92), (eq - np.maximum.accumulate(eq)).min())
            line.append(("<24 " if a == 0 else "24+ ") + m)
        print("%-4s %-4s %s" % (coin, ex, " || ".join(line)))
