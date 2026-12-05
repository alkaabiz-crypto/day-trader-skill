"""B63 done right (no look-ahead): hourly bars. Each UTC day, BTC level and ETH level = open + 0.6 x yesterday's range.
CONF rule: enter BTC only once BOTH have reached their levels: at the first hour by whose end both have hit, buy BTC at the NEXT hour's open
(conservative: we only know after the hour closes). Exit at the day's last close. Compare with plain BTC Williams (hourly fill at the level).
Also the mirror for ETH (enter ETH when both hit). Discovery 2017-2021; 2022-23 and 2024+ unchanged. Unseen-market check: pairs BTC+X for 22 coins."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import tstat, cost_of
from b39 import days, yr
def hits(DD):
    out = {}
    for k in DD:
        if k - 1 not in DD: continue
        p = DD[k - 1]; R = p[1].max() - p[2].min(); o, h, l, c = DD[k]; lv = o[0] + 0.6 * R; w = np.where(h >= lv)[0]
        out[k] = (w[0] if len(w) else None, lv)
    return out
def conf(DA, DB, cst):
    ha, hb = hits(DA), hits(DB); res = []; plain = []
    for k in ha:
        if k not in hb: continue
        ia, lv = ha[k]; ib, _ = hb[k]; o, h, l, c = DA[k]
        if ia is not None: plain.append((k, c[-1] / max(lv, o[ia]) - 1 - cst))
        if ia is None or ib is None: continue
        j = max(ia, ib) + 1
        if j >= len(o): continue
        res.append((k, c[-1] / o[j] - 1 - cst))
    return res, plain
B, E = days("BTC"), days("ETH")
for name, (DA, DB, cst) in (("BTC (ETH confirms)", (B, E, cost_of("BTC"))), ("ETH (BTC confirms)", (E, B, cost_of("ETH")))):
    r, p = conf(DA, DB, cst)
    for a, z in ((2017, 2021), (2022, 2023), (2024, 2026)):
        x = np.array([v for k, v in r if a <= yr(k) <= z]); y = np.array([v for k, v in p if a <= yr(k) <= z])
        print("%s %d-%d: CONF n%d %+.0fbp win%.0f%% t%.2f | plain n%d %+.0fbp win%.0f%% t%.2f" % (name, a, z, len(x), 1e4 * x.mean(), 100 * (x > 0).mean(), tstat(x), len(y), 1e4 * y.mean(), 100 * (y > 0).mean(), tstat(y)))
