"""B43 FROZEN FOLLOW-UP of the B42 near-miss (written before running): 'TK FADE LOW up' = when a coin's day had unusually heavy
aggressive SELLING (taker buy/sell ratio in the lowest 10% of its trailing 180 days), buy at the next 00:00 UTC open, sell at the first
daily close in profit (max 5 days). B42 used futures data from 2022-06. Here the same rule runs on SPOT taker volume (Binance spot klines,
taker-buy column), which gives UNSEEN years 2017-08..2022-05 on every coin. Rule unchanged.
Checks: (1) spot vs futures taker ratio agree on the overlap (rank corr); (2) unseen years 2018-01..2022-05, all 36 coins, by-day t >= 2,
>= 60% coins positive; (3) placebo: random days, same count/exit, per coin -> pooled percentile >= 95%; (4) BTC and ETH alone, all years."""
import sys, os, glob, csv, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COINS = "BTC ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
def cost(c): return {"BTC": 2.5e-4, "ETH": 5e-4}.get(c, 1e-3)
import datetime as dt
def spot(c):
    rows = {}
    for f in glob.glob(os.path.join(S, "b35d/bn1d", c + "USDT-*.csv")):
        for x in csv.reader(open(f)):
            if not x or not x[0].isdigit(): continue
            t = int(x[0]); t = t // 1000 if t > 1e14 else t
            v, tb = float(x[5]), float(x[9])
            rows[dt.datetime.utcfromtimestamp(t / 1000).date().isoformat()] = (float(x[1]), float(x[4]), tb / (v - tb) if v - tb > 0 else np.nan)
    d = sorted(rows); o = np.array([rows[k][0] for k in d]); c_ = np.array([rows[k][1] for k in d]); tk = np.array([rows[k][2] for k in d])
    r = np.full(len(d), np.nan)
    for i in range(len(d)):
        w = tk[max(0, i - 179):i + 1]; w = w[~np.isnan(w)]
        if len(w) >= 150 and not np.isnan(tk[i]): r[i] = (w < tk[i]).mean()
    return dict(d=np.array(d), o=o, c=c_, tk=tk, rank=r)
def trades(X, idx, cst):
    out = []; busy = -1; c = X["c"]; o = X["o"]
    for i in idx:
        j0 = i + 1
        if j0 <= busy or j0 + 5 >= len(c): continue
        e = o[j0]; j = j0
        while j < j0 + 4 and c[j] <= e: j += 1
        out.append((i, c[j] / e - 1 - cst, j - j0 + 1)); busy = j
    return out
if __name__ == "__main__":
    D = {c: spot(c) for c in COINS}
    # (1) spot vs futures taker ratio on the overlap
    for c in ("BTC", "ETH", "XRP"):
        M = {r["date"]: float(r["taker_ratio"]) for r in csv.DictReader(open(os.path.join(S, "b35d/metrics", c + ".csv"))) if r["taker_ratio"]}
        X = D[c]; k = [i for i, d in enumerate(X["d"]) if d in M and not np.isnan(X["tk"][i])]
        a = np.argsort(np.argsort(X["tk"][k])); b = np.argsort(np.argsort([M[X["d"][i]] for i in k]))
        print("CHECK %s spot vs futures daily taker ratio: rank corr %.2f over %d days" % (c, np.corrcoef(a, b)[0, 1], len(k)))
    rng = np.random.default_rng(13)
    for lab, lo, hi in (("UNSEEN 2018-01..2022-05", "2018-01-01", "2022-06-01"), ("B42 window 2022-06..2023", "2022-06-01", "2024-01-01"), ("2024+", "2024-01-01", "2100")):
        byday = {}; pos = 0; n = 0; allr = []; P = np.zeros(200); real = 0
        for c in COINS:
            X = D[c]; idx = np.where((X["rank"] <= 0.1) & (X["d"] >= lo) & (X["d"] < hi))[0]; tr = trades(X, idx, cost(c))
            if len(tr) < 5: continue
            n += 1; r = np.array([v for _, v, _ in tr]); pos += r.mean() > 0; allr += list(r); real += r.sum()
            for i, v, _ in tr: byday.setdefault(X["d"][i], []).append(v)
            pool = np.where(~np.isnan(X["rank"]) & (X["d"] >= lo) & (X["d"] < hi))[0]
            for p in range(200): P[p] += sum(v for _, v, _ in trades(X, np.sort(rng.choice(pool, len(idx), replace=False)), cost(c)))
        z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr)
        print("%-26s coins %d positive %d | trades %d mean %+.0fbp win %.0f%% | by-day t %.2f | placebo %.0f%%" % (lab, n, pos, len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), 100 * (real > P).mean()))
    for c in ("BTC", "ETH"):
        X = D[c]; tr = trades(X, np.where(X["rank"] <= 0.1)[0], cost(c))
        for a, b in (("2017", "2022-06"), ("2022-06", "2024"), ("2024", "2100")):
            r = np.array([v for i, v, _ in tr if a <= X["d"][i] < b])
            print("  %s %s..%s n%d mean %+.0fbp t%.2f win%.0f%% avg hold %.1fd" % (c, a, b, len(r), 1e4 * r.mean(), tstat(r), 100 * (r > 0).mean(), np.mean([h for i, _, h in tr if a <= X["d"][i] < b])))
