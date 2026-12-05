"""B67: frozen re-check of the DON paper book (BTC Donchian 20/10: buy at a close above the prior 20-day high, sell at a close below the
prior 10-day low) on Binance bars, 0.01 lot at $60,566, cost 2.5 bp; plus the same rule on 35 other coins (unseen) vs buy-and-hold days."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
def don(B, cst):
    c = [b[4] for b in B]; out = []; pos = None
    for t in range(21, len(B)):
        if pos is None and c[t] > max(c[t-20:t]): pos = (t, c[t])
        elif pos is not None and c[t] < min(c[t-10:t]): out.append((B[pos[0]][0], c[t] / pos[1] - 1 - cst, t - pos[0])); pos = None
    return out
B = binance("BTC"); tr = don(B, 2.5e-4); u = [r * 60566 * .01 for _, r, _ in tr]
eq = pk = dd = 0
for x in u: eq += x; pk = max(pk, eq); dd = min(dd, eq - pk)
pre = [r for d, r, _ in tr if d < "2024"]; post = [r for d, r, _ in tr if d >= "2024"]
print("BTC DON n%d win%.0f%% avg hold %.0fd net $%.0f worst $%.0f | t %.2f pre %.2f 2024+ %.2f (n%d, $%.0f)" % (len(tr), 100 * np.mean(np.array(u) > 0), np.mean([h for *_, h in tr]), sum(u), dd, tstat(u), tstat(pre), tstat(post), len(post), sum(post) * 605.66))
COINS = "ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
pos = 0; post_pos = 0
for c in COINS:
    t = don(binance(c), 1e-3); r = [x for _, x, _ in t]; p = [x for d, x, _ in t if d >= "2024"]
    pos += np.mean(r) > 0; post_pos += (np.mean(p) > 0) if p else 0
print("DON on 35 unseen coins: positive %d/35, positive since 2024 %d/35" % (pos, post_pos))
