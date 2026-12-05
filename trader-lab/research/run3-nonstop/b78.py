"""B78 MIRROR of B77 (disclosed as a second test): buy yesterday BEST coin. B77: daily cross-sectional reversal in crypto. Universe (Exness-tradable large coins): BTC ETH LTC XRP BCH ADA SOL DOGE LINK DOT BNB.
Each UTC day, buy the coin with the WORST return yesterday (needs >= 6 coins with data), hold one day (open->close of the next UTC day = close->close).
Also variant: only if its return < -2 x basket stdev. Placebo: random coin each day (500 draws). Frozen: 25 other coins as a separate universe.
Cost 10 bp alts (5 ETH, 2.5 BTC). Gates: 2017-23 t>=2, 2024+ t>=1, random >= 95%, $1k notional drop >= -$300."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
rng = np.random.default_rng(77)
def univ(coins):
    R = {}
    for c in coins:
        B = binance(c)
        for i in range(1, len(B)): R.setdefault(B[i][0], {})[c] = B[i][4] / B[i-1][4] - 1
    return R
def test(lab, coins):
    R = univ(coins); days = sorted(R); cost = lambda c: 2.5e-4 if c == "BTC" else 5e-4 if c == "ETH" else 1e-3
    tr = []; trx = []; rnd = []
    for k in range(1, len(days)):
        y = R[days[k-1]]; t = R[days[k]]; cs = [c for c in y if c in t]
        if len(cs) < 6: continue
        w = max(cs, key=lambda c: y[c]); r = t[w] - cost(w); tr.append((days[k], r)); rnd.append((days[k], [t[c] - cost(c) for c in cs]))
        v = np.array([y[c] for c in cs]); 
        if y[w] > v.mean() + 2 * v.std(): trx.append((days[k], r))
    for nm, T in (("worst", tr), ("worst<2sd", trx)):
        for a, b in (("2017", "2024"), ("2024", "2100")):
            x = np.array([r for d, r in T if a <= d < b]); rr = [p for d, p in rnd if a <= d < b]
            if len(x) < 5: continue
            # placebo: random coin each signal day (same days for 'worst'; for 2sd use random days)
            sims = [np.mean([p[rng.integers(len(p))] for p in (rr if nm == "worst" else [rr[i] for i in rng.choice(len(rr), len(x), replace=False)])]) for _ in range(300)]
            eq = np.cumsum(x * 1000); dd = (eq - np.maximum.accumulate(eq)).min()
            print("%-7s %-9s %s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%% $1k drop $%.0f" % (lab, nm, a, b[2:], len(x), 100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(sims)), dd))
test("EXNESS", "BTC ETH LTC XRP BCH ADA SOL DOGE LINK DOT BNB".split())
test("UNSEEN", "XLM TRX ETC EOS AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split())
