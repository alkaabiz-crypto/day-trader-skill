"""B73 PRE-REGISTERED: weekly reversal on crypto. Weeks Mon 00:00 UTC - Sun close (Binance daily). If a week's return is the lowest of
the last 8 weeks AND close > 30-week SMA (uptrend), buy Monday open, sell Sunday close. Discovery BTC+ETH 2017-23; frozen on 25 unseen
coins (pool by week, equal weight). Gates: t>=2 pre-2024, t>=1 2024+, random-week >= 95%, BTC 0.01 lot drop >= -$300."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
def weeks(B):
    W = []; cur = None
    for d, O, H, L, C in B:
        wd = dt.date.fromisoformat(d).weekday()
        if wd == 0: cur = [d, O, C, 1]; W.append(cur)
        elif cur: cur[2] = C; cur[3] += 1
    return [w for w in W if w[3] == 7]
def sig(W, cost):
    out = []; allw = []
    for i in range(30, len(W) - 1):
        if (dt.date.fromisoformat(W[i+1][0]) - dt.date.fromisoformat(W[i][0])).days != 7: continue
        rets = [W[j][2] / W[j][1] - 1 for j in range(i - 7, i + 1)]
        nxt = W[i+1][2] / W[i+1][1] - 1 - cost; allw.append((W[i+1][0], nxt))
        if rets[-1] == min(rets) and W[i][2] > np.mean([w[2] for w in W[i-29:i+1]]): out.append((W[i+1][0], nxt))
    return out, allw
rng = np.random.default_rng(73)
def rep(lab, tr, allw, a, b):
    x = [r for d, r in tr if a <= d < b]; pool = [r for d, r in allw if a <= d < b]
    if len(x) < 3: print("  %s %s: n%d" % (lab, a, len(x))); return
    rb = np.mean([np.mean(x) > np.mean(rng.choice(pool, len(x), replace=False)) for _ in range(500)])
    print("  %-8s %s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%%" % (lab, a, b[2:], len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * rb))
for c in ("BTC", "ETH"):
    tr, aw = sig(weeks(binance(c)), 3e-4 if c == "BTC" else 5e-4)
    for a, b in (("2017", "2024"), ("2024", "2100")): rep(c, tr, aw, a, b)
    if c == "BTC":
        u = [r * 60566 * .01 for d, r in tr]; eq = pk = dd = 0
        for v in u: eq += v; pk = max(pk, eq); dd = min(dd, eq - pk)
        print("  BTC 0.01 lot drop $%.0f total $%.0f" % (dd, sum(u)))
coins = "XLM TRX ETC EOS AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
pool = {}; allp = {}
for c in coins:
    B = binance(c)
    if len(B) < 400: continue
    tr, aw = sig(weeks(B), 1e-3)
    for d, r in tr: pool.setdefault(d, []).append(r)
    for d, r in aw: allp.setdefault(d, []).append(r)
P = [(d, np.mean(v)) for d, v in sorted(pool.items())]; A = [(d, np.mean(v)) for d, v in sorted(allp.items())]
for a, b in (("2017", "2024"), ("2024", "2100")): rep("UNSEEN", P, A, a, b)
