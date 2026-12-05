"""B45 FROZEN: the robust index dip rules (ROBUST_DESIGN, unchanged) on 30 UNSEEN equity ETFs (US sectors, size, countries), 1999+.
DN3_UP (3 down closes -> buy the close, sell the first up close, max 10), DN3_S5 (exit close > 5-day SMA), RSI2<5_UP, QMD4_UP.
Cost 3 bp round trip (index-CFD-like). Gates: by-day t >= 2 and >= 60% ETFs positive in 1999-2011, 2012-2023 and 2024+; placebo >= 95% each."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import yahoo, tstat
from b44 import prep
ETF = "XLK XLF XLE XLV XLI XLY XLP XLU XLB IWM DIA MDY EFA EEM EWJ EWG EWU EWC EWA EWH EWZ EWT EWY EWQ EWL EWP EWI EWN EWS EWW".split()
COST = 0.0003
def trades(df, idx, ex):
    c = df.c.values; s5 = df.s5.values; out = []; busy = -1
    for i in idx:
        if i <= busy or i + 11 >= len(c): continue
        j = i + 1
        while j < i + 10 and not ((ex == "UP" and c[j] > c[j - 1]) or (ex == "S5" and c[j] > s5[j])): j += 1
        out.append((i, c[j] / c[i] - 1 - COST)); busy = j
    return out
RULES = {"DN3_UP": (lambda df: df.dn >= 3, "UP"), "DN3_S5": (lambda df: df.dn >= 3, "S5"), "RSI2<5_UP": (lambda df: df.rsi2 < 5, "UP"), "QMD4_UP": (lambda df: (df.dn5 >= 4) & (df.c < df.s5), "UP")}
if __name__ == "__main__":
    D = {s: prep(s) for s in ETF}; rng = np.random.default_rng(19)
    print("DATA CHECK flat-bar share > 2%%: %s" % ([s for s in D if (D[s][D[s].d >= "1999"].h == D[s][D[s].d >= "1999"].l).mean() > 0.02] or "none"))
    for rn, (f, ex) in RULES.items():
        line = []; ok = True
        for a, b in (("1999", "2012"), ("2012", "2024"), ("2024", "2100")):
            byday = {}; pos = n = 0; allr = []; real = 0; P = np.zeros(100)
            for s, df in D.items():
                yr = (df.d >= a) & (df.d < b) & df.s200.notna(); idx = np.where(f(df).fillna(False) & yr)[0]; tr = trades(df, idx, ex)
                if len(tr) < 5: continue
                r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; allr += list(r); real += r.sum()
                for i, v in tr: byday.setdefault(df.d.values[i], []).append(v)
                pool = np.where(yr)[0]
                for p in range(100): P[p] += sum(v for _, v in trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), ex))
            z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr); pct = (real > P).mean()
            ok &= tstat(z) >= 2 and pos >= .6 * n and pct >= .95
            line.append("%s-%s n%d %+.0fbp win%.0f%% t%.1f pos %d/%d placebo %.0f%%" % (a, b[2:], len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * pct))
        print("%-10s %s | %s" % (rn, "PASS" if ok else "FAIL", " | ".join(line)), flush=True)
