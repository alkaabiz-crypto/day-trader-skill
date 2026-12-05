"""B51 FROZEN: USTEC IBS rule (IBS<0.2 at the close -> buy, sell at the first close above the previous close) on unseen equity ETFs,
split into US (sectors, size: 12) and non-US (country/region: 18). Cost 3 bp. Periods 1999-2011 / 2012-2023 / 2024+. Placebo 100 draws."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import prep, trades
US = "XLK XLF XLE XLV XLI XLY XLP XLU XLB IWM DIA MDY".split()
NONUS = "EFA EEM EWJ EWG EWU EWC EWA EWH EWZ EWT EWY EWQ EWL EWP EWI EWN EWS EWW".split()
if __name__ == "__main__":
    rng = np.random.default_rng(37)
    for lab, syms in (("US ETFs", US), ("non-US ETFs", NONUS)):
        D = {s: prep(s) for s in syms}; line = []
        for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
            byday = {}; pos = n = 0; allr = []; real = 0; P = np.zeros(100)
            for s, df in D.items():
                yr = (df.d >= a) & (df.d < b) & df.s200.notna(); idx = np.where((df.ibs < 0.2).fillna(False) & yr)[0]; tr = trades(df, idx, "UP")
                if len(tr) < 5: continue
                r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; allr += list(r); real += r.sum()
                for i, v in tr: byday.setdefault(df.d.values[i], []).append(v)
                pool = np.where(yr)[0]
                for p in range(100): P[p] += sum(v for _, v in trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), "UP"))
            z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr)
            line.append("%s-%s n%d %+.0fbp win%.0f%% t%.1f pos %d/%d rnd %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * (real > P).mean()))
        print("IBS<0.2 %-12s | %s" % (lab, " | ".join(line)))
