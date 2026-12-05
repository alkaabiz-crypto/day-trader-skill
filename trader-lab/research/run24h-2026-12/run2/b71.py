"""B71 PRE-REGISTERED: Hazza-style exit on the surviving BTC daily entries (Williams long k=0.6, NR4 long side only).
Entry exactly as live. Exit = first daily close above entry (PROFIT), max 5 days, else close of day 5. No stop.
Gates: BTC (Binance) 2017-23 t>=2, 2024+ t>=1 net>0, random-entry (same exit, same count, same period) >= 95%,
win >= 75%, worst drop at 0.01 lot BTC $60,566 >= -$300, 2x cost still > 0; frozen 25 unseen coins: >= 60% positive."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
from b35a import sma_up
MX = 5
def exitp(B, t, e, cost):
    for j in range(t, min(t + MX, len(B))):
        if B[j][4] > e or j == t + MX - 1 or j == len(B) - 1: return B[j][4] / e - 1 - cost, j
def entries(B, rule):
    out = []
    for t in range(51, len(B)):
        d, O, H, L, C = B[t]; k = t - 1
        if rule == "W":
            r = B[k][2] - B[k][3]; lv = O + .6 * r
            if r > 0 and H >= lv: out.append((t, max(lv, O)))
        else:
            rg = [B[j][2] - B[j][3] for j in range(k-3, k+1)]
            if rg[-1] <= min(rg) and sma_up(B, t) and H >= B[k][2]: out.append((t, max(B[k][2], O)))
    return out
def run(B, rule, cost, nonoverlap=True):
    tr = []; busy = -1
    for t, e in entries(B, rule):
        if nonoverlap and t <= busy: continue
        r, j = exitp(B, t, e, cost); busy = j; tr.append((B[t][0], r))
    return tr
def rand(B, tr, cost, rng, a, b, n=300):
    idx = [i for i in range(51, len(B) - MX) if a <= B[i][0] < b]; m = np.mean([x for d, x in tr if a <= d < b]); k = sum(a <= d < b for d, _ in tr)
    beat = 0
    for _ in range(n):
        s = rng.choice(idx, k, replace=False); rr = [exitp(B, t, B[t][1], cost)[0] for t in s]; beat += m > np.mean(rr)
    return beat / n
if __name__ == "__main__":
    rng = np.random.default_rng(71); B = binance("BTC"); PX = 60566; cb = 2.5e-4 + 6.4 / PX
    for rule in ("W", "NR4"):
        tr = run(B, rule, cb); print("== %s PROFIT max%d" % (rule, MX))
        for a, b in (("2017", "2024"), ("2024", "2100")):
            x = [r for d, r in tr if a <= d < b]; rp = rand(B, tr, cb, rng, a, b)
            x2 = [r - cb for r in x]
            u = [r * PX * .01 for r in x]; eq = pk = dd = 0
            for v in u: eq += v; pk = max(pk, eq); dd = min(dd, eq - pk)
            yrs = 7.4 if a == "2017" else 2.92
            print("  BTC %s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%% 2xcost %+.0fbp $%.0f/yr drop $%.0f avgL $%.0f avgW $%.0f" % (a, b[2:], len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * rp, 1e4 * np.mean(x2), sum(u) / yrs, dd, np.mean([v for v in u if v <= 0]), np.mean([v for v in u if v > 0])))
        used = {"BTC", "ETH", "LTC", "XRP", "BCH", "ADA", "SOL", "DOGE", "LINK", "DOT", "BNB"}
        coins = "XLM TRX ETC EOS AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
        pos = pos24 = n = rb = 0
        for c in coins:
            Bc = binance(c)
            if len(Bc) < 400: continue
            t2 = run(Bc, rule, 1e-3); x = [r for d, r in t2]; n += 1; pos += np.mean(x) > 0
            x24 = [r for d, r in t2 if d >= "2024"]; pos24 += len(x24) > 0 and np.mean(x24) > 0
            rb += rand(Bc, t2, 1e-3, rng, "2000", "2100", 100) >= .9
        print("  FROZEN unseen coins %d: positive %d, positive 2024+ %d, beat random>=90%% %d" % (n, pos, pos24, rb))
