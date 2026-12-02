"""B63 PRE-REGISTERED: confirmation filter for BTC Williams. Split BTC Williams days by whether ETH also hit its own Williams level the same
UTC day (CONF) or not (SOLO). Hypothesis: CONF days are better. Discovery 2017-2021, check 2022-23 and 2024+. Daily bars (Binance)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
from b35a import williams
b = dict(williams(binance("BTC"), 2.5e-4)); e = dict(williams(binance("ETH"), 5e-4))
for a, z in (("2017", "2022"), ("2022", "2024"), ("2024", "2100")):
    for lab, f in (("CONF", lambda d: d in e), ("SOLO", lambda d: d not in e)):
        r = np.array([v for d, v in b.items() if a <= d < z and f(d)])
        print("%s-%s %s n%d %+.0fbp win%.0f%% t%.2f" % (a, z[2:], lab, len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r)))
