"""B72 PRE-REGISTERED: BTC crash day -> next US session. If BTC (Binance UTC day D, closed 00:00 UTC D+1) falls more than 2 x its
20-day stdev, trade ^NDX on the next US session date > D: (a) buy open, sell close; (b) buy open, sell close 2 sessions later.
Also the mirror (BTC up > 2 sd -> sell open-close). Gates: 2017-23 t>=2, 2024+ t>=1, random same-count days >= 95%, then frozen on SPY/IWM/DIA."""
import sys, os, numpy as np, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
B = binance("BTC"); r = np.array([B[i][4] / B[i-1][4] - 1 for i in range(1, len(B))]); dd = [B[i][0] for i in range(1, len(B))]
sd = np.array([r[max(0, i-20):i].std() if i >= 20 else np.nan for i in range(len(r))])
dn = [dd[i] for i in range(len(r)) if i >= 20 and r[i] < -2 * sd[i]]; up = [dd[i] for i in range(len(r)) if i >= 20 and r[i] > 2 * sd[i]]
print("BTC signals: down %d up %d" % (len(dn), len(up)))
rng = np.random.default_rng(72)
for sym in ("^NDX", "SPY", "IWM", "DIA"):
    Y = yahoo(sym); D = [y[0] for y in Y]
    def ret(i, h, s): j = i + h - 1; return s * (Y[j][4] / Y[i][1] - 1) - 2e-4 if j < len(Y) else None
    for lab, sig, s in (("BTCdn->buy", dn, 1), ("BTCup->sell", up, -1)):
        for h in (1, 3):
            idx = sorted(set(bisect.bisect_right(D, d) for d in sig)); idx = [i for i in idx if i < len(Y) - h]
            out = []
            for a, b in (("2017", "2024"), ("2024", "2100")):
                ii = [i for i in idx if a <= D[i] < b]; x = [ret(i, h, s) for i in ii]
                pool = [i for i in range(len(Y) - h) if a <= D[i] < b and D[i] >= "2017-09"]
                rb = np.mean([np.mean(x) > np.mean([ret(i, h, s) for i in rng.choice(pool, len(ii), replace=False)]) for _ in range(300)])
                out.append("%s-%s n%d win%.0f%% %+.0fbp t%.2f rnd%.0f%%" % (a, b[2:], len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * rb))
            print("%-5s %-11s h%d :: %s" % (sym, lab, h, " | ".join(out)))
