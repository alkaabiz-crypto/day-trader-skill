import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b35lib import *; from b35a import *
import datetime as dt
for src, B in (("Binance", binance("BTC")), ("Yahoo", [b for b in yahoo("BTC-USD") if b[0] >= "2017-08-17"])):
    for nm, f in RULES.items():
        tr = f(B, 0.0002)
        px = {b[0]: b[4] for b in B}
        usd = [(d, r * px[d] * 0.01) for d, r in tr]  # 0.01 BTC
        eq = 0; pk = 0; dd = 0
        for _, u in usd: eq += u; pk = max(pk, eq); dd = min(dd, eq - pk)
        s = summ(tr); a = summ(period(tr, "2000", "2024")); b = summ(period(tr, "2024", "2100"))
        yr = {}
        for d, u in usd: yr[d[:4]] = yr.get(d[:4], 0) + u
        print("%-7s %-6s n%d t%.2f win%.0f | <2024 t%.2f | 2024+ t%.2f n%d | net $%.0f worst $%.0f | %s" % (src, nm, s["n"], s["t"], s["win"], a["t"], b["t"], b["n"], eq, dd, " ".join("%s:%+.0f" % (k[2:], v) for k, v in sorted(yr.items()))))
# weekly baseline for WWEEK on all coins: Monday open -> Sunday close every week
