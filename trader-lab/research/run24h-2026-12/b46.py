"""B46 PRE-REGISTERED: coin-vs-BTC relative-value reversion (two legs: long coin + short BTC of equal $, or the mirror).
Signal at the UTC close: z = L-day log return of coin/BTC divided by its 60-day daily std x sqrt(L); L 1/3/5; |z| > 1.5/2/2.5.
Reversion (buy the laggard leg) or momentum. Exit first close in profit for the pair, or 1 day / 3 days (max 5). 3x3x2x3 = 54 variants.
Discovery: ETH/BTC only, 2017-08..2021. Lead if t >= 3 and placebo >= 95%. Validation frozen: ETH/BTC 2022+ t >= 2; 22 other coins/BTC all years
by-day t >= 2 and >= 60% positive. Cost: BTC leg 2.5 bp + coin leg 5 bp (ETH) / 10 bp (alts)."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
COINS = "ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO VET ALGO FIL".split()
BT = {b[0]: b[4] for b in binance("BTC")}
def pair(c):
    X = {b[0]: b[4] for b in binance(c)}; d = sorted(set(X) & set(BT)); a = np.array([X[k] for k in d]); b = np.array([BT[k] for k in d])
    return np.array(d), a, b
def trades(P, L, th, mode, ex, cst):
    d, a, b = P; lr = np.log(a / b); r1 = np.r_[np.nan, np.diff(lr)]; out = []; busy = -1
    for i in range(61, len(d) - 6):
        if i <= busy: continue
        sd = np.nanstd(r1[i - 59:i + 1]) * np.sqrt(L); z = (lr[i] - lr[i - L]) / sd if sd > 0 else 0
        if abs(z) < th: continue
        side = -np.sign(z) if mode == "REV" else np.sign(z)  # +1 = long coin / short BTC
        pr = lambda j: side * ((a[j] / a[i] - 1) - (b[j] / b[i] - 1))
        if ex == "1d": j = i + 1
        elif ex == "3d": j = i + 3
        else:
            j = i + 1
            while j < i + 5 and pr(j) <= 0: j += 1
        out.append((d[i], pr(j) - cst)); busy = j
    return out
GRID = list(itertools.product([1, 3, 5], [1.5, 2, 2.5], ["REV", "MOM"], ["1d", "3d", "up"]))
if __name__ == "__main__":
    E = pair("ETH"); leads = []; rng = np.random.default_rng(23)
    for L, th, mode, ex in GRID:
        tr = [x for x in trades(E, L, th, mode, ex, 7.5e-4) if x[0] < "2022"]; r = np.array([v for _, v in tr])
        if len(r) < 30: continue
        # placebo: random side on random days, same exit
        P = []
        for p in range(100):
            dd, a, b = E; idx = rng.choice(np.where(dd < "2022")[0][61:-6], len(r), replace=False); s = 0
            for i in idx:
                sd = rng.choice([-1, 1]); pr = lambda j: sd * ((a[j] / a[i] - 1) - (b[j] / b[i] - 1))
                j = i + (1 if ex == "1d" else 3 if ex == "3d" else 1)
                if ex == "up":
                    while j < i + 5 and pr(j) <= 0: j += 1
                s += pr(j) - 7.5e-4
            P.append(s)
        pct = (r.sum() > np.array(P)).mean(); t = tstat(r)
        print("L%d z%.1f %s %s n%d %+.0fbp t%.2f win%.0f%% placebo %.0f%%" % (L, th, mode, ex, len(r), 1e4 * r.mean(), t, 100 * (r > 0).mean(), 100 * pct))
        if t >= 3 and pct >= .95: leads.append((L, th, mode, ex))
    print("LEADS", leads)
    for L, th, mode, ex in leads:
        r = np.array([v for d, v in trades(E, L, th, mode, ex, 7.5e-4) if d >= "2022"]); byday = {}; pos = n = 0
        for c in COINS[1:]:
            tr = trades(pair(c), L, th, mode, ex, 1.25e-3)
            if len(tr) < 10: continue
            n += 1; pos += np.mean([v for _, v in tr]) > 0
            for d, v in tr: byday.setdefault(d, []).append(v)
        z = np.array([sum(v) for v in byday.values()])
        print("VALIDATE", (L, th, mode, ex), "ETH/BTC 2022+ n%d t%.2f win%.0f%% | other coins by-day t%.2f pos %d/%d" % (len(r), tstat(r), 100 * (r > 0).mean(), tstat(z), pos, n))
