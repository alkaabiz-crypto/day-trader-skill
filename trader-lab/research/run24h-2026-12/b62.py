"""B62 PRE-REGISTERED: breadth filter for USTEC IBS. On a QQQ IBS<0.2 day, count how many of the 9 SPDR sector ETFs also close with IBS<0.2.
Split trades into BROAD (>= 7 of 9) and NARROW (<= 3 of 9). Hypothesis: broad close-at-low days revert better (higher win, bigger mean).
Judged on 1999-2011 first, then 2012-2023 and 2024+ unchanged. Cost 3 bp (QQQ as USTEC proxy)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import prep, trades
S = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
q = prep("QQQ"); low = {s: set(prep(s).pipe(lambda d: d.d[(d.ibs < 0.2)])) for s in S}
br = {d: sum(d in low[s] for s in S) for d in q.d}
idx = np.where((q.ibs < 0.2).fillna(False) & q.s200.notna())[0]; tr = trades(q, idx, "UP")
for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
    for lab, f in (("BROAD >=7", lambda k: k >= 7), ("MID 4-6", lambda k: 4 <= k <= 6), ("NARROW <=3", lambda k: k <= 3)):
        r = np.array([v for i, v in tr if a <= q.d.values[i] < b and f(br[q.d.values[i]])])
        print("%s-%s %-10s n%d %+.0fbp win%.0f%% t%.2f" % (a, b[2:], lab, len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r)))
