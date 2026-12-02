"""B49 PRE-REGISTERED: gold clock-time drift on PAXG hourly (Binance, UTC, 2020-09+), Mon-Fri only (spot gold closed at weekends).
Enter at the open of UTC hour h, hold n hours (1/2/4/8/12), long or short: 24 x 5 x 2 = 240 variants. Cost 1 bp (Exness XAU spread $0.20 + slip $0.20
on ~$4,000 = 1 bp). Discovery 2020-09..2023: lead if t >= 3.5. Validation 2024+: t >= 2 same sign. Then check on Yahoo GC=F daily if applicable."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load, feats, tstat
D = feats(load("PAXG"))
def run(h, n, side, lo, hi):
    idx = np.where((D["hour"] == h) & (D["dow"] < 5) & (D["year"] >= lo) & (D["year"] <= hi))[0]
    idx = idx[idx + n < len(D["c"])]
    ok = (D["t"][idx + n - 1] - D["t"][idx]) == 3600 * (n - 1)
    idx = idx[ok]; return side * (D["c"][idx + n - 1] / D["o"][idx] - 1) - 1e-4
leads = []
for h, n, side in itertools.product(range(24), [1, 2, 4, 8, 12], [1, -1]):
    r = run(h, n, side, 2020, 2023); t = tstat(r)
    if t >= 3.5:
        v = run(h, n, side, 2024, 2026)
        print("LEAD h%02d n%d side%+d: disc n%d %+.1fbp t%.2f win%.0f%% | 2024+ n%d %+.1fbp t%.2f win%.0f%% -> %s" % (h, n, side, len(r), 1e4 * r.mean(), t, 100 * (r > 0).mean(), len(v), 1e4 * v.mean(), tstat(v), 100 * (v > 0).mean(), "PASS" if tstat(v) >= 2 else "FAIL"))
        leads.append((h, n, side))
print("leads", len(leads), "of 240")
