"""B52 FROZEN: USTEC IBS rule on non-equity US-listed ETFs (gold, silver, oil, bonds, dollar, euro, yen, credit). Cost 3 bp. Same periods."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import prep, trades
if __name__ == "__main__":
    rng = np.random.default_rng(41)
    for s in "GLD SLV USO TLT IEF UUP FXE FXY HYG LQD".split():
        df = prep(s); line = []
        for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
            yr = (df.d >= a) & (df.d < b) & df.s200.notna(); idx = np.where((df.ibs < 0.2).fillna(False) & yr)[0]; tr = trades(df, idx, "UP")
            if len(tr) < 10: line.append("%s -" % a); continue
            r = np.array([v for _, v in tr]); pool = np.where(yr)[0]
            P = np.array([sum(v for _, v in trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), "UP")) for _ in range(200)])
            line.append("%s-%s n%d %+.0fbp win%.0f%% t%.1f rnd %.0f%%" % (a, b[2:], len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r), 100 * (r.sum() > P).mean()))
        print("%-4s from %s | %s" % (s, df.d.iloc[0], " | ".join(line)))
