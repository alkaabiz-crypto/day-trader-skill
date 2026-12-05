"""B68 PRE-REGISTERED (Dec 2 2026): higher-win versions of daily IBS on US-traded equity ETFs.
Entry at the close: IBS < 0.05/0.1/0.2; extra: none / close below the prior 5-day low (L5) / day return < -1 x 20-day sd (BIG);
filter none / close > 200-day SMA. Exit: UP = first close above the previous close, PROFIT = first close above the entry; max 5 or 10 days.
3 x 3 x 2 x 2 x 2 = 72 variants. Cost 3 bp.
DISCOVERY: 30 ETFs (B45 set) 1999-2011, trades grouped by day. Eligible: by-day t >= 3, mean >= 15 bp, beats random entries (same exit) >= 95%.
PICK = highest win rate among eligible. VALIDATION frozen: same 30 ETFs 2012-23 and 2024+, 17 unseen ETFs (B54 set) 1999-2011 / 2012-23 / 2024+,
QQQ 2012+ (USTEC proxy). Each block: by-day t >= 2 (QQQ: trade t >= 2), beats random >= 95%, win >= pick's discovery win - 10 points."""
import sys, os, numpy as np, itertools, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import tstat
from b44 import prep
from b45 import ETF
from b54 import U
def add(df):
    df["l5"] = df.l.rolling(5).min().shift(); r = df.c.pct_change(); df["r"] = r; df["sd"] = r.rolling(20).std(); return df
def entries(df, th, ex, fl):
    m = df.ibs < th
    if ex == "L5": m &= df.c < df.l5
    if ex == "BIG": m &= df.r < -df.sd
    if fl: m &= df.c > df.s200
    return m.fillna(False).values
def trades(df, idx, xr, mx):
    c = df.c.values; out = []; busy = -1
    for i in idx:
        if i <= busy or i + mx + 1 >= len(c): continue
        j = i + 1
        while j < i + mx and not ((xr == "UP" and c[j] > c[j-1]) or (xr == "PROFIT" and c[j] > c[i])): j += 1
        out.append((df.d.values[i], c[j] / c[i] - 1 - 3e-4)); busy = j
    return out
def block(D, a, b, v, rng, nrand=100):
    th, ex, fl, xr, mx = v; by = {}; real = 0; P = np.zeros(nrand); allr = []
    for s, df in D.items():
        yr = ((df.d >= a) & (df.d < b) & df.s200.notna()).values; idx = np.where(entries(df, th, ex, fl) & yr)[0]; tr = trades(df, idx, xr, mx)
        if not tr: continue
        allr += [x for _, x in tr]; real += sum(x for _, x in tr)
        for d, x in tr: by.setdefault(d, []).append(x)
        pool = np.where(yr)[0]
        for p in range(nrand): P[p] += sum(x for _, x in trades(df, np.sort(rng.choice(pool, len(idx), replace=False)), xr, mx))
    z = np.array([sum(x) for x in by.values()]); allr = np.array(allr)
    return dict(n=len(allr), mean=1e4 * allr.mean() if len(allr) else 0, win=100 * (allr > 0).mean() if len(allr) else 0, t=tstat(z), rnd=(real > P).mean(), tt=tstat(allr))
GRID = list(itertools.product([0.05, 0.1, 0.2], ["none", "L5", "BIG"], [0, 1], ["UP", "PROFIT"], [5, 10]))
if __name__ == "__main__":
    rng = np.random.default_rng(71)
    A = {s: add(prep(s)) for s in ETF}; Bx = {s: add(prep(s)) for s in U}; Q = {"QQQ": add(prep("QQQ"))}
    # data check
    bad = [s for s, df in {**A, **Bx}.items() if (pd.to_datetime(df.d).dt.weekday >= 5).any()]
    print("DATA CHECK weekend-dated bars:", bad or "none")
    el = []
    for v in GRID:
        r = block(A, "1999", "2012", v, rng, 50)
        if r["t"] >= 3 and r["mean"] >= 15 and r["rnd"] >= .95: el.append((v, r)); print("eligible", v, "n%d %+.0fbp win%.1f%% t%.2f rnd %.0f%%" % (r["n"], r["mean"], r["win"], r["t"], 100 * r["rnd"]), flush=True)
    v, r0 = max(el, key=lambda x: x[1]["win"]); print("PICK", v, "discovery win %.1f%%" % r0["win"])
    ok = True
    for lab, D, a, b in (("30 ETFs 2012-23", A, "2012", "2024"), ("30 ETFs 2024+", A, "2024", "2100"), ("17 unseen 1999-11", Bx, "1999", "2012"),
                         ("17 unseen 2012-23", Bx, "2012", "2024"), ("17 unseen 2024+", Bx, "2024", "2100"), ("QQQ 2012-23", Q, "2012", "2024"), ("QQQ 2024+", Q, "2024", "2100")):
        r = block(D, a, b, v, rng, 200); t = r["tt"] if D is Q else r["t"]
        g = t >= 2 and r["rnd"] >= .95 and r["win"] >= r0["win"] - 10; ok &= g
        print("  %-18s n%d %+.0fbp win%.1f%% t%.2f rnd %.0f%% -> %s" % (lab, r["n"], r["mean"], r["win"], t, 100 * r["rnd"], "ok" if g else "FAIL"))
    print("B68 VERDICT:", "PASS" if ok else "FAIL")
