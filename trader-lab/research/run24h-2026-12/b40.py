"""B40 PRE-REGISTERED: Binance perpetual funding-rate extremes -> next-day spot trades (daily, UTC).
F = sum of funding prints over the last 3 UTC days (known at the day's 00:00 UTC open). Rank of F within the trailing 365 days.
HIGH = rank >= 1-q, LOW = rank <= q, q 0.05/0.10/0.20. Side: FADE (HIGH -> short, LOW -> long) or FOLLOW (opposite). Legs: HIGH only, LOW only, both.
Enter at the 00:00 UTC open, exit after 1 or 3 days at the close, or first close in profit (max 5 days). 3 x 2 x 3 x 3 = 54 variants.
Discovery BTC+ETH 2019-09..2022-12: lead if pooled t >= 3 (trades) and 2 of 2 coins positive and placebo >= 95% (random days, same count/side/exit).
Validation frozen: BTC & ETH 2023+ (pooled t >= 2, both positive) and 26 unseen coins all years, grouped by day (sum): t >= 2 and >= 60% coins positive."""
import sys, os, glob, csv, numpy as np, itertools, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COINS = "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR XMR IOTA QTUM ONT".split()
def cost(c): return {"BTC": 2.5e-4, "ETH": 5e-4}.get(c, 1e-3)
def funding(c):
    f = {}
    for fn in glob.glob(os.path.join(S, "b35d/fund", c + "USDT-*.csv")):
        for r in csv.reader(open(fn)):
            if not r or not r[0].isdigit(): continue
            d = dt.datetime.utcfromtimestamp(int(r[0]) / 1000 - 60).date().isoformat()  # a print at 00:00 belongs to the day before
            f[d] = f.get(d, 0) + float(r[-1])
    return f
def build(c):
    B = binance(c); F = funding(c); d = [b[0] for b in B]; o = np.array([b[1] for b in B]); cl = np.array([b[4] for b in B])
    fd = np.array([F.get(x, np.nan) for x in d]); f3 = np.convolve(np.nan_to_num(fd, nan=np.nan), np.ones(3), "full")[:len(fd)]
    f3[:2] = np.nan; f3[np.isnan(fd)] = np.nan
    rank = np.full(len(d), np.nan)
    for i in range(len(d)):
        w = f3[max(0, i - 364):i + 1]; w = w[~np.isnan(w)]
        if len(w) >= 180 and not np.isnan(f3[i]): rank[i] = (w < f3[i]).mean()
    return dict(d=np.array(d), o=o, c=cl, rank=rank, year=np.array([int(x[:4]) for x in d]))
def trades(X, idx, side, ex, cst):
    out = []; busy = -1; c = X["c"]; o = X["o"]
    for i in idx:  # signal from day i's funding -> enter at day i+1 open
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
def sigs(X, q, leg, mode):
    r = X["rank"]; hi = np.where(r >= 1 - q)[0]; lo = np.where(r <= q)[0]; s = -1 if mode == "FADE" else 1
    L = []
    if leg in ("HIGH", "BOTH"): L.append((hi, s))
    if leg in ("LOW", "BOTH"): L.append((lo, -s))
    return L
GRID = list(itertools.product([0.05, 0.10, 0.20], ["FADE", "FOLLOW"], ["HIGH", "LOW", "BOTH"], ["1d", "3d", "up"]))
def run(X, q, mode, leg, ex, cst, keep):
    tr = []
    for idx, side in sigs(X, q, leg, mode):
        tr += [(i, r) for i, r in trades(X, idx[keep(idx)], side, ex, cst)]
    return tr
if __name__ == "__main__":
    data = {c: build(c) for c in COINS}; rng = np.random.default_rng(5); leads = []
    for q, mode, leg, ex in GRID:
        R = []; per = []; P = np.zeros(200)
        for c in ("BTC", "ETH"):
            X = data[c]; keep = lambda idx, X=X: X["year"][idx] <= 2022
            tr = run(X, q, mode, leg, ex, cost(c), keep); r = np.array([v for _, v in tr]); R.append(r); per.append(r.mean() if len(r) else 0)
            valid = np.where(~np.isnan(X["rank"]) & (X["year"] <= 2022))[0]
            nh = sum(1 for idx, s in sigs(X, q, leg, mode) for i in idx[keep(idx)])
            sides = [s for idx, s in sigs(X, q, leg, mode) for i in idx[keep(idx)]]
            for p in range(200):
                ri = np.sort(rng.choice(valid, len(sides), replace=False)); ss = rng.permutation(sides)
                P[p] += sum(r for (i, r) in trades(X, ri[ss == 1], 1, ex, cost(c))) + sum(r for (i, r) in trades(X, ri[ss == -1], -1, ex, cost(c)))
        R = np.concatenate(R); t = tstat(R); pct = (R.sum() > P).mean()
        print("q%.2f %-6s %-4s %-2s n%d %+.0fbp t%.2f win%.0f%% coins+ %d placebo %.0f%%" % (q, mode, leg, ex, len(R), 1e4 * R.mean(), t, 100 * (R > 0).mean(), sum(p > 0 for p in per), 100 * pct))
        if len(R) >= 40 and t >= 3 and min(per) > 0 and pct >= .95: leads.append((q, mode, leg, ex))
    print("LEADS", leads)
    for q, mode, leg, ex in leads:
        R = []
        for c in ("BTC", "ETH"):
            X = data[c]; R += [v for _, v in run(X, q, mode, leg, ex, cost(c), lambda idx, X=X: X["year"][idx] >= 2023)]
        byday = {}; pos = 0; n = 0
        for c in COINS[2:]:
            X = data[c]; tr = run(X, q, mode, leg, ex, cost(c), lambda idx: np.ones(len(idx), bool))
            if len(tr) < 10: continue
            n += 1; pos += np.mean([v for _, v in tr]) > 0
            for i, v in tr: byday.setdefault(X["d"][i], []).append(v)
        z = np.array([sum(v) for v in byday.values()]); z24 = np.array([sum(v) for k, v in byday.items() if k >= "2024"])
        R = np.array(R)
        print("VALIDATE q%.2f %s %s %s: BTC+ETH 2023+ n%d %+.0fbp t%.2f win%.0f%% | unseen coins positive %d/%d, by-day t %.2f (2024+ t %.2f)" % (
            q, mode, leg, ex, len(R), 1e4 * R.mean(), tstat(R), 100 * (R > 0).mean(), pos, n, tstat(z), tstat(z24)))
