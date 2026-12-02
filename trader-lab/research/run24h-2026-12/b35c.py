# WWEEK vs plain weekly hold baseline on all coins; frozen USTEC IBS on unseen years/indices.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b35lib import *; from b35a import *
import datetime as dt
coins = "BTC ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
ex = []
for c in coins:
    B = binance(c); tr = dict(wweek(B, 0.001)); wk = {}
    for i, b in enumerate(B):
        day = dt.date.fromisoformat(b[0])
        if day.weekday() == 0 and i + 6 < len(B) and (dt.date.fromisoformat(B[i+6][0]) - day).days == 6: wk[B[i+6][0]] = B[i+6][4] / b[1] - 1 - 0.001
    hold = sum(wk.values()) / len(wk); m = sum(tr.values()) / len(tr)
    # placebo: same number of random weeks, 200 draws
    import random; R = random.Random(1); ks = list(wk); pl = [sum(wk[k] for k in R.sample(ks, len(tr))) / len(tr) for _ in range(500)]
    pct = sum(m > p for p in pl) / 500; ex.append((c, m, hold, pct))
    print("%-5s WWEEK mean %+.2f%% vs random weeks %+.2f%%  beats %.0f%% of placebos" % (c, 100 * m, 100 * hold, 100 * pct))
print("coins where WWEEK beats 95%% of random weeks: %d / %d; beats median: %d" % (sum(p >= .95 for *_, p in ex), len(ex), sum(p > .5 for *_, p in ex)))
