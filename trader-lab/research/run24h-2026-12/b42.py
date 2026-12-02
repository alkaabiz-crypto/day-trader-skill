"""B42 PRE-REGISTERED: futures positioning extremes (Binance USDT-M daily metrics, Dec 2021+) -> next-day spot trades.
Features at the end of UTC day d (known before day d+1 opens): TOP = top-trader position long/short ratio (day mean), ALL = all-account
long/short ratio, OI3 = 3-day % change of open-interest value, TK = taker buy/sell volume ratio (day mean). Each ranked in its trailing 180 days.
HIGH = rank >= 0.9, LOW = rank <= 0.1. Side: FADE (HIGH -> short, LOW -> long) or FOLLOW. Legs HIGH and LOW separately. Exits: 1 day, 3 days,
first close in profit (max 5). 4 x 2 x 2 x 3 = 48 variants.
Universe A (discovery) = BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS; B (unseen) = DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR.
Discovery: A, 2022-06..2023-12 (first 180 days warm up), trades grouped by day (sum): lead if t >= 2.5, >= 8/12 coins positive, placebo >= 95%.
Validation frozen: A 2024+ by day t >= 2 and >= 60% coins positive; B 2022-06+ by day t >= 2 and >= 60% coins positive. Cost 10 bp (BTC 2.5, ETH 5)."""
import sys, os, csv, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS".split(); Bu = "DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split()
def cost(c): return {"BTC": 2.5e-4, "ETH": 5e-4}.get(c, 1e-3)
def build(c):
    M = {r["date"]: r for r in csv.DictReader(open(os.path.join(S, "b35d/metrics", c + ".csv")))}
    B = [b for b in binance(c) if b[0] >= "2021-12-01"]; d = [b[0] for b in B]
    g = lambda k: np.array([float(M[x][k]) if x in M and M[x][k] not in ("", None) else np.nan for x in d])
    oi = g("oi_value_last"); f = dict(TOP=g("top_pos_ls"), ALL=g("all_ls"), TK=g("taker_ratio"))
    f["OI3"] = np.r_[np.full(3, np.nan), oi[3:] / oi[:-3] - 1]
    R = {}
    for k, v in f.items():
        r = np.full(len(d), np.nan)
        for i in range(len(d)):
            w = v[max(0, i - 179):i + 1]; w = w[~np.isnan(w)]
            if len(w) >= 150 and not np.isnan(v[i]): r[i] = (w < v[i]).mean()
        R[k] = r
    return dict(d=np.array(d), o=np.array([b[1] for b in B]), c=np.array([b[4] for b in B]), R=R)
def trades(X, idx, side, ex, cst):
    out = []; busy = -1; c = X["c"]; o = X["o"]
    for i in idx:
        j0 = i + 1
        if j0 <= busy or j0 + 5 >= len(c): continue
        e = o[j0]
        if ex == "1d": j = j0
        elif ex == "3d": j = j0 + 2
        else:
            j = j0
            while j < j0 + 4 and side * (c[j] / e - 1) <= 0: j += 1
        out.append((i, side * (c[j] / e - 1) - cst)); busy = j
    return out
GRID = list(itertools.product(["TOP", "ALL", "OI3", "TK"], ["FADE", "FOLLOW"], ["HIGH", "LOW"], ["1d", "3d", "up"]))
def run(X, c, feat, mode, leg, ex, lo, hi):
    r = X["R"][feat]; m = (r >= 0.9) if leg == "HIGH" else (r <= 0.1)
    side = (-1 if leg == "HIGH" else 1) * (1 if mode == "FADE" else -1)
    idx = np.where(m & (X["d"] >= lo) & (X["d"] < hi))[0]
    return trades(X, idx, side, ex, cost(c)), side, len(idx)
def stat(data, cs, args, lo, hi):
    byday = {}; pos = 0; n = 0
    for c in cs:
        tr, _, _ = run(data[c], c, *args, lo, hi)
        if len(tr) < 5: continue
        n += 1; pos += np.mean([v for _, v in tr]) > 0
        for i, v in tr: byday.setdefault(data[c]["d"][i], []).append(v)
    z = np.array([sum(v) for v in byday.values()])
    return z, pos, n
if __name__ == "__main__":
    data = {c: build(c) for c in A + Bu}; rng = np.random.default_rng(9); leads = []
    for args in GRID:
        z, pos, n = stat(data, A, args, "2022-06", "2024"); t = tstat(z)
        # placebo: same number of random signal days per coin, same side and exit
        P = []
        for p in range(100):
            bd = {}
            for c in A:
                X = data[c]; tr, side, k = run(X, c, *args, "2022-06", "2024")
                pool = np.where((X["d"] >= "2022-06") & (X["d"] < "2024"))[0]
                for i, v in trades(X, np.sort(rng.choice(pool, min(k, len(pool)), replace=False)), side, args[3], cost(c)): bd.setdefault(X["d"][i], []).append(v)
            P.append(sum(sum(v) for v in bd.values()))
        pct = (z.sum() > np.array(P)).mean()
        print("%-4s %-6s %-4s %-2s days %d sum %+.1f%% t%.2f coins+ %d/%d placebo %.0f%%" % (*args, len(z), 100 * z.sum(), t, pos, n, 100 * pct), flush=True)
        if t >= 2.5 and pos >= 8 and pct >= .95: leads.append(args)
    print("LEADS", leads)
    for args in leads:
        za, pa, na = stat(data, A, args, "2024", "2100"); zb, pb, nb = stat(data, Bu, args, "2022-06", "2100")
        ok = tstat(za) >= 2 and pa >= .6 * na and tstat(zb) >= 2 and pb >= .6 * nb
        print("VALIDATE %s: A 2024+ t%.2f coins+ %d/%d | B t%.2f coins+ %d/%d -> %s" % (args, tstat(za), pa, na, tstat(zb), pb, nb, "PASS" if ok else "FAIL"))
