"""B54 FROZEN (rule = USTEC IBS, unchanged): US-hours IBS on 17 UNSEEN US-listed foreign-equity ETFs (not in B45/B51/B53).
Gates: 2012-2023 and 2024+ each: by-day t >= 2, >= 60% ETFs positive, beats random entries >= 95%. Cost 5 bp."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
import b45; b45.COST = 5e-4
from b45 import prep, trades
U = "EWD EWK EWO EZA ECH EPOL TUR THD EIDO EPHE INDA FXI EWM EZU FEZ VGK IEV".split()
if __name__ == "__main__":
    rng = np.random.default_rng(43); D = {s: prep(s) for s in U}; ok = True; line = []
    for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
        byday = {}; pos = n = 0; allr = []; real = 0; P = np.zeros(100)
        for s, df in D.items():
            yr = (df.d >= a) & (df.d < b) & df.s200.notna(); idx = np.where((df.ibs < 0.2).fillna(False) & yr)[0]; tr = b45.trades(df, idx, "UP")
            if len(tr) < 5: continue
            r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; allr += list(r); real += r.sum()
            for i, v in tr: byday.setdefault(df.d.values[i], []).append(v)
            pool = np.where(yr)[0]
            for p in range(100): P[p] += sum(v for _, v in b45.trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), "UP"))
        z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr); pct = (real > P).mean()
        if a >= "2012": ok &= tstat(z) >= 2 and pos >= .6 * n and pct >= .95
        line.append("%s-%s n%d %+.0fbp win%.0f%% t%.1f pos %d/%d rnd %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * pct))
    print("IBS<0.2 on 17 unseen foreign ETFs -> %s\n  %s" % ("PASS" if ok else "FAIL", "\n  ".join(line)))
    for s, df in D.items():
        tr = [v for _, v in b45.trades(df, np.where((df.ibs < 0.2).fillna(False) & (df.d >= "2012").values & df.s200.notna().values)[0], "UP")]
        print("  %-5s 2012+ n%d %+.0fbp t%.1f" % (s, len(tr), 1e4 * np.mean(tr), tstat(tr)))
