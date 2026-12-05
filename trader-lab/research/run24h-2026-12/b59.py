"""B59 PRE-REGISTERED: monthly Williams (K = 0.6 frozen from the daily/weekly rules). Level = month's first open + 0.6 x previous month's range;
first day whose high reaches it -> buy at max(level, that day's open); exit at the month's last close. All 36 coins, Binance daily, cost 10 bp
(BTC 2.5). Compare with buying every month at the open (drift baseline) per coin; random-month placebo per coin.
Gate (robust effect): >= 70% of coins beat their own random months' median, BTC net > 0 before and since 2024."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
COINS = "BTC ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
def months(B):
    M = {}
    for b in B: M.setdefault(b[0][:7], []).append(b)
    ks = sorted(M); return [(k, M[k]) for k in ks if len(M[k]) >= 28]
def mw(B, cost):
    ms = months(B); out = []; hold = []
    for (pk, pb), (k, b) in zip(ms, ms[1:]):
        lv = b[0][1] + 0.6 * (max(x[2] for x in pb) - min(x[3] for x in pb)); hold.append((k, b[-1][4] / b[0][1] - 1 - cost))
        for x in b:
            if x[2] >= lv: out.append((k, b[-1][4] / max(lv, x[1]) - 1 - cost)); break
    return out, hold
rng = np.random.default_rng(61); beat = 0; n = 0
for c in COINS:
    tr, hold = mw(binance(c), 2.5e-4 if c == "BTC" else 1e-3)
    if len(tr) < 8: continue
    r = np.array([v for _, v in tr]); h = np.array([v for _, v in hold])
    P = np.array([rng.choice(h, len(r), replace=False).mean() for _ in range(500)]); pct = (r.mean() > P).mean(); n += 1; beat += pct > .5
    pre = [v for k, v in tr if k < "2024"]; post = [v for k, v in tr if k >= "2024"]
    if c in ("BTC", "ETH", "XRP", "SOL"): print("%-4s n%d mean %+.1f%% win%.0f%% | random months %+.1f%% -> beats %.0f%% | pre %+.1f%% (n%d) | 2024+ %+.1f%% (n%d)" % (c, len(r), 100 * r.mean(), 100 * (r > 0).mean(), 100 * h.mean(), 100 * pct, 100 * np.mean(pre), len(pre), 100 * np.mean(post) if post else 0, len(post)))
print("coins beating their random-month median: %d / %d" % (beat, n))
