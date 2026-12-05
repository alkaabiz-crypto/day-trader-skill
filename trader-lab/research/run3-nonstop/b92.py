"""B92 PRE-REGISTERED (idea: COT contrarian, Jason Shapiro / tradermonty cot-contrarian-detector; own code, CFTC TFF data from publicreporting.cftc.gov).
Leveraged-funds net = (lev long - lev short) / open interest. Crowded short = net at or below the 10th percentile of the prior 156 weekly reports.
Timing (no look-ahead): report is as of Tuesday, released Friday 15:30 ET (sometimes delayed by holidays) -> act at the CLOSE of the first
session on/after report date + 6 days (next Monday, safe even for delayed releases).
Trade: buy that close; exit A = first up close (max 10 days); exit B = close 5 sessions later. Markets: E-mini S&P -> ^GSPC (US500 0.14),
Nasdaq mini -> ^NDX (frozen), DJIA -> ^DJI (frozen), CME Bitcoin -> Binance BTC (frozen; UTC days).
Also the mirror: crowded LONG (>= 90th pct) -> skip (report only). Random check: random Mondays-or-next sessions, same exit, same count."""
import sys, os, json, numpy as np, datetime as dt, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
C = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cot")
rng = np.random.default_rng(92)
def cot(code):
    d = json.load(open(os.path.join(C, "tff_%s.json" % code))); out = []
    for r in d:
        oi = float(r["open_interest_all"])
        if oi > 0: out.append((r["report_date_as_yyyy_mm_dd"][:10], (float(r["lev_money_positions_long"]) - float(r["lev_money_positions_short"])) / oi))
    return out
def signals(code, lo=True):
    c = cot(code); out = []
    for i in range(156, len(c)):
        hist = sorted(v for _, v in c[i-156:i]); p = bisect.bisect_right(hist, c[i][1]) / 156
        if (p <= .10) if lo else (p >= .90): out.append((dt.date.fromisoformat(c[i][0]) + dt.timedelta(6)).isoformat())
    return out, [(dt.date.fromisoformat(x[0]) + dt.timedelta(6)).isoformat() for x in c[156:]]
def ex(Y, k, mode):
    e = Y[k][4]
    if mode == "B": j = min(k + 5, len(Y) - 1)
    else:
        for j in range(k + 1, min(k + 11, len(Y))):
            if Y[j][4] > Y[j-1][4]: break
    return Y[j][4] / e - 1, j
def run(Y, days, mode, cost):
    D = [y[0] for y in Y]; out = []; busy = -1
    for d in days:
        k = bisect.bisect_left(D, d)
        if k >= len(Y) - 1 or k <= busy: continue
        r, j = ex(Y, k, mode); out.append((Y[k][0], r - cost)); busy = j
    return out
P = (("2009", "2016"), ("2016", "2024"), ("2024", "2100"))
for code, lab, Y, cost, px, lot in (("13874A", "US500", yahoo("^GSPC"), .6 / 6850, 6850, .14), ("209742", "NDX", yahoo("^NDX"), 2.12 / 27065, 27065, .05),
                                    ("124603", "DJI", yahoo("^DJI"), 3e-4, None, None), ("133741", "BTC", binance("BTC"), 3.6e-4, 60566, .01)):
    for side in (True, False):
        sg, allw = signals(code, side)
        for mode in ("A", "B"):
            T = run(Y, sg, mode, cost); line = []
            for a, b in P:
                x = [r for d, r in T if a <= d < b]
                if len(x) < 4: line.append("%s n%d" % (a, len(x))); continue
                pool = [w for w in allw if a <= w < b]
                rr = [np.mean([r for d, r in run(Y, sorted(rng.choice(pool, len(x), replace=False)), mode, cost)]) for _ in range(200)]
                m = ""
                if px:
                    u = np.array(x) * px * lot; eq = np.cumsum(u); m = " $%.0f tot drop $%.0f" % (u.sum(), (eq - np.maximum.accumulate(eq)).min())
                line.append("%s n%d win%.0f%% %+.0fbp t%.1f rnd%.0f%%%s" % (a, len(x), 100 * np.mean(np.array(x) > 0), 1e4 * np.mean(x), tstat(x), 100 * np.mean(np.mean(x) > np.array(rr)), m))
            print("%-5s %s exit%s %s" % (lab, "crowdSHORT->buy" if side else "crowdLONG->buy ", mode, " | ".join(line)))
