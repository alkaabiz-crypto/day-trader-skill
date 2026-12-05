"""B44 FROZEN: the day-trader-skill stock-CFD dip rules (WIDE_stk / ROBUST_DESIGN definitions, unchanged) on UNSEEN years and UNSEEN stocks.
Rules (long, entry at the signal-day close, exit at the first close above the previous close, max 10 days): DN3 (3 down closes), RSI2<10,
IBS<0.2, QMD4 (>=4 down closes in the last 5 and close < 5-day SMA), TRDN3 (DN3 and close > 200-day SMA).
Seen = 12 WIDE_stk symbols 2010+. Unseen: (a) the same 12 in 1995-2009, (b) 54 other large US stocks 1995-2009 and 2010+.
Cost 0.14% round trip (WIDE_stk assumption). Gates per rule: by-day t >= 2 in each unseen block, >= 60% stocks positive, and the rule beats
random entries (same count per stock, same exit) in >= 95% of 100 draws in each block. Also shown: next-day-open entry (fill robustness)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import yahoo, tstat
SEEN = "AAPL MSFT NVDA AMZN META GOOGL TSLA AMD NFLX JPM SPY QQQ".split()
OTHER = "KO PEP WMT JNJ PG XOM CVX BAC C WFC GS MS INTC CSCO ORCL IBM HD MCD NKE DIS BA CAT MMM GE F GM PFE MRK ABBV UNH V MA PYPL ADBE CRM QCOM TXN AVGO COST SBUX T VZ CMCSA BABA UBER LLY TMO ABT BMY AMGN GILD LMT RTX HON UPS FDX".split()
COST = 0.0014
def prep(s):
    df = pd.DataFrame(yahoo(s), columns=["d", "o", "h", "l", "c"]); df = df[df.d >= "1994-01-01"].reset_index(drop=True); c = df.c
    dn = (c < c.shift()).astype(int); df["dn"] = dn.groupby((dn == 0).cumsum()).cumsum(); df["dn5"] = dn.rolling(5).sum()
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); lo = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    df["rsi2"] = 100 - 100 / (1 + up / lo.replace(0, np.nan)); df["ibs"] = (c - df.l) / (df.h - df.l).replace(0, np.nan)
    df["s5"] = c.rolling(5).mean(); df["s200"] = c.rolling(200).mean(); return df
RULES = {"DN3": lambda df: df.dn >= 3, "RSI2<10": lambda df: df.rsi2 < 10, "IBS<0.2": lambda df: df.ibs < 0.2,
         "QMD4": lambda df: (df.dn5 >= 4) & (df.c < df.s5), "TRDN3": lambda df: (df.dn >= 3) & (df.c > df.s200)}
def trades(df, idx, nextopen=False):
    c = df.c.values; o = df.o.values; out = []; busy = -1
    for i in idx:
        if i <= busy or i + 11 >= len(c): continue
        e = o[i + 1] if nextopen else c[i]; j = i + 1
        while j < i + 10 and c[j] <= c[j - 1]: j += 1
        out.append((i, c[j] / e - 1 - COST)); busy = j
    return out
if __name__ == "__main__":
    D = {s: prep(s) for s in SEEN + OTHER}
    spy = D["SPY"].set_index("d").c.pct_change()
    bad = [s for s in D if (D[s].h == D[s].l).mean() > 0.02]
    print("DATA CHECK: stocks with > 2%% flat bars (fake high/low) after 1994: %s" % (bad or "none"))
    cs = [np.corrcoef(*pd.concat([D[s].set_index("d").c.pct_change(), spy], axis=1).dropna().values.T)[0, 1] for s in ("KO", "IBM", "AAPL")]
    print("DATA CHECK: same-day return corr with SPY (KO, IBM, AAPL): %s" % ", ".join("%.2f" % x for x in cs))
    blocks = [("12 seen, 1995-2009", SEEN, "1995", "2010"), ("54 unseen, 1995-2009", OTHER, "1995", "2010"), ("54 unseen, 2010-2023", OTHER, "2010", "2024"), ("54 unseen, 2024+", OTHER, "2024", "2100")]
    rng = np.random.default_rng(17)
    for rn, f in RULES.items():
        line = []; ok = True
        for lab, syms, a, b in blocks:
            byday = {}; pos = 0; n = 0; allr = []; real = 0; P = np.zeros(100); bo = []
            for s in syms:
                df = D[s]; yr = (df.d >= a) & (df.d < b) & df.s200.notna()
                idx = np.where(f(df).fillna(False) & yr)[0]; tr = trades(df, idx)
                if len(tr) < 5: continue
                r = np.array([v for _, v in tr]); n += 1; pos += r.mean() > 0; allr += list(r); real += r.sum()
                bo += [v for _, v in trades(df, idx, True)]
                for i, v in tr: byday.setdefault(df.d.values[i], []).append(v)
                pool = np.where(yr)[0]
                for p in range(100): P[p] += sum(v for _, v in trades(df, np.sort(rng.choice(pool, len(idx), replace=False))))
            z = np.array([sum(v) for v in byday.values()]); allr = np.array(allr); pct = (real > P).mean()
            good = tstat(z) >= 2 and pos >= .6 * n and pct >= .95
            if lab != blocks[0][0] or True: ok &= good
            line.append("%s: n%d %+.0fbp win%.0f%% t%.1f pos %d/%d placebo %.0f%% nextopen %+.0fbp" % (lab, len(allr), 1e4 * allr.mean(), 100 * (allr > 0).mean(), tstat(z), pos, n, 100 * pct, 1e4 * np.mean(bo)))
        print("%-8s %s\n         %s" % (rn, "PASS" if ok else "FAIL", "\n         ".join(line)), flush=True)
