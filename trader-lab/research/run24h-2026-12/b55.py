"""B55 FROZEN (rule = USTEC IBS, unchanged, moved to crypto): build a 'US session' bar for each coin from Binance hourly bars,
10:00-16:00 New York time (DST handled with zoneinfo; hourly bars only, so 9:30-10:00 is left out). IBS < 0.2 -> buy at the 16:00 NY open of
the next hour, sell at the first later 16:00 NY close above the previous 16:00 close (max 10 sessions). Weekdays only (US trading days).
Markets: BTC, ETH and 22 other coins, all years (never tested before -> all unseen). Gates: BTC alone t >= 2 pre-2024 and > 0 since 2024; coins
by-day t >= 2 with >= 60% positive; beats random weekday entries >= 95%."""
import sys, os, numpy as np, datetime as dt
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load, tstat, cost_of
NY = ZoneInfo("America/New_York")
def sessions(c):
    D = load(c); S = {}
    for t, o, h, l, cl in zip(D["t"], D["o"], D["h"], D["l"], D["c"]):
        x = dt.datetime.fromtimestamp(t, NY)
        if x.weekday() >= 5 or not 10 <= x.hour <= 15: continue
        S.setdefault(x.date().isoformat(), []).append((x.hour, o, h, l, cl))
    out = []
    for d in sorted(S):
        b = sorted(S[d])
        if len(b) == 6: out.append((d, b[0][1], max(x[2] for x in b), min(x[3] for x in b), b[-1][4]))
    return out
def trades(S, idx, cst):
    out = []; busy = -1
    for i in idx:
        if i <= busy or i + 11 >= len(S): continue
        j = i + 1
        while j < i + 10 and S[j][4] <= S[j - 1][4]: j += 1
        out.append((S[i][0], S[j][4] / S[i][4] - 1 - cst)); busy = j
    return out
def sig(S): return [i for i, s in enumerate(S) if s[2] > s[3] and (s[4] - s[3]) / (s[2] - s[3]) < 0.2]
if __name__ == "__main__":
    rng = np.random.default_rng(47); byday = {}; pos = n = 0; real = 0; P = np.zeros(100)
    for c in "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split():
        S = sessions(c); idx = sig(S); tr = trades(S, idx, cost_of(c)); r = np.array([v for _, v in tr])
        pre = np.array([v for d, v in tr if d < "2024"]); post = np.array([v for d, v in tr if d >= "2024"])
        print("%-5s n%d %+.0fbp win%.0f%% t%.2f | pre t%.2f | 2024+ n%d %+.0fbp t%.2f" % (c, len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r), tstat(pre), len(post), 1e4 * post.mean(), tstat(post)), flush=True)
        if c != "BTC":
            n += 1; pos += r.mean() > 0; real += r.sum()
            for d, v in tr: byday.setdefault(d, []).append(v)
            for p in range(100): P[p] += sum(v for _, v in trades(S, np.sort(rng.choice(len(S) - 12, len(idx), replace=False)), cost_of(c)))
    z = np.array([sum(v) for v in byday.values()])
    print("23 other coins: positive %d/%d, by-day t %.2f, beats random %.0f%%" % (pos, n, tstat(z), 100 * (real > P).mean()))
