"""B47 PRE-REGISTERED (after B45): does dip-buying only in HIGH-volatility regimes fix the 2012-23 dead spell?
Same 4 rules and 30 ETFs as B45; filter HV = 20-day realized vol > its trailing 250-day median; LV = the opposite. Compare by period.
Hypothesis is confirmed only if HV beats random in all 3 periods with by-day t >= 2 and LV is clearly worse."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b45 import *
if __name__ == "__main__":
    D = {s: prep(s) for s in ETF}; rng = np.random.default_rng(29)
    for s, df in D.items():
        rv = df.c.pct_change().rolling(20).std(); df["hv"] = rv > rv.rolling(250).median()
    for rn, (f, ex) in RULES.items():
        for reg in ("HV", "LV"):
            line = []; ok = True
            for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
                byday = {}; pos = n = 0; allr = []; real = 0; P = np.zeros(100)
                for s, df in D.items():
                    yr = (df.d >= a) & (df.d < b) & df.s200.notna(); m = df.hv if reg == "HV" else ~df.hv
                    idx = np.where(f(df).fillna(False) & yr & m)[0]; tr = trades(df, idx, ex)
                    if len(tr) < 5: continue
                    r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; allr += list(r); real += r.sum()
                    for i, v in tr: byday.setdefault(df.d.values[i], []).append(v)
                    pool = np.where(yr & m)[0]
                    for p in range(100): P[p] += sum(v for _, v in trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), ex))
                z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr); pct = (real > P).mean()
                ok &= tstat(z) >= 2 and pos >= .6 * n and pct >= .95
                line.append("%s-%s n%d %+.0fbp win%.0f%% t%.1f pos %d/%d rnd %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * pct))
            print("%-10s %s %s | %s" % (rn, reg, "PASS" if ok else "fail", " | ".join(line)), flush=True)
