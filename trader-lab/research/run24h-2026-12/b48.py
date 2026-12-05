"""B48: weekly Williams (WWEEK, rule frozen from BTC) as a coin basket. Weekly P&L grouped by week, $100 per coin, 10 bp cost (alts).
Universe = the 10 coins of the paper coin basket (ETH LTC XRP BCH ADA SOL DOGE LINK DOT BNB). Gates as judge.py: before 2024 t >= 2,
2024+ t >= 1 and net > 0, whole t >= 3, 2x cost net > 0, worst drop >= -$300, beats random weeks >= 95%. Also BTC-only and ETH-only."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
from b35a import wweek
BASK = "ETH LTC XRP BCH ADA SOL DOGE LINK DOT BNB".split()
def weekly(cs, cost, usd=100.0):
    W = {}
    for c in cs:
        for d, r in wweek(binance(c), cost): W[d] = W.get(d, 0) + usd * r
    return W
def drop(xs):
    eq = pk = dd = 0
    for x in xs: eq += x; pk = max(pk, eq); dd = min(dd, eq - pk)
    return dd
def rand_weeks(cs, cost, n_by_coin, rng, usd=100.0):
    tot = 0
    for c in cs:
        B = binance(c); mons = [i for i, b in enumerate(B) if dt.date.fromisoformat(b[0]).weekday() == 0 and i + 6 < len(B)]
        for i in rng.choice(mons, min(n_by_coin[c], len(mons)), replace=False): tot += usd * (B[i + 6][4] / B[i][1] - 1 - cost)
    return tot
if __name__ == "__main__":
    rng = np.random.default_rng(31)
    for lab, cs, cost, usd in (("basket 10 alts $100 each", BASK, 1e-3, 100), ("ETH alone $1000", ["ETH"], 5e-4, 1000), ("BTC alone $1000 (=0.01 lot at ~$100k)", ["BTC"], 2.5e-4, 1000)):
        W = weekly(cs, cost, usd); W2 = weekly(cs, 2 * cost, usd); ks = sorted(W); x = np.array([W[k] for k in ks])
        pre = np.array([W[k] for k in ks if k < "2024"]); post = np.array([W[k] for k in ks if k >= "2024"])
        nbc = {c: len(wweek(binance(c), cost)) for c in cs}; P = np.array([rand_weeks(cs, cost, nbc, rng, usd) for _ in range(200)])
        yr = {}
        for k in ks: yr[k[:4]] = yr.get(k[:4], 0) + W[k]
        ok = tstat(pre) >= 2 and tstat(post) >= 1 and post.sum() > 0 and tstat(x) >= 3 and sum(W2.values()) > 0 and drop(x) >= -300 and (x.sum() > P).mean() >= .95
        print("%s: weeks %d net $%.0f t%.2f | pre t%.2f | 2024+ t%.2f $%.0f | 2x cost $%.0f | worst $%.0f | random weeks %.0f%% | win %.0f%% -> %s" % (
            lab, len(x), x.sum(), tstat(x), tstat(pre), tstat(post), post.sum(), sum(W2.values()), drop(x), 100 * (x.sum() > P).mean(), 100 * (x > 0).mean(), "WORTHY" if ok else "no"))
        print("   per year: " + " ".join("%s:%+.0f" % (k[2:], v) for k, v in sorted(yr.items())))
