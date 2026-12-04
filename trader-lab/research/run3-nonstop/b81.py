"""B81 PRE-REGISTERED: Set C leg 2 BTC_WKND_RSI2 simplified to ONE order (for simple bot platforms), hourly Binance BTC, UTC.
Signal: hourly close on Sat/Sun with RSI2 < 5 (buy) / > 95 (sell). Entry at that close (E0) or next bar open + 1 bar late (E1 = next close).
Exit: TP 0.1 x daily ATR14 (prev UTC day) / stop 1.0 ATR (stop first if both in a bar) / first close with RSI2 crossing 50 / 24h.
Variants: E0, E1 (late), NOTP (rule exit + stop only). Same rule on weekdays as placebo-by-design; random weekend hours same count.
Frozen: ETH, and BTC 2014-16 n/a (hourly) -> ETH + 6 large coins. BTC 0.01 lot at $60,566, cost 2.5bp + $6.40 spread."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load; from b35lib import tstat
def rsi2(c):
    out = np.empty(len(c)); u = v = 0.0
    for i in range(len(c)):
        d = c[i] - c[i-1] if i else 0.0; u += .5 * (max(d, 0) - u); v += .5 * (max(-d, 0) - v); out[i] = 100 - 100 / (1 + u / v) if v > 0 else 50
    return out
def datr(D):
    day = (D["t"] // 86400).astype(int); ud = np.unique(day); H = {}; L = {}; C = {}
    for k in ud: m = day == k; H[k] = D["h"][m].max(); L[k] = D["l"][m].min(); C[k] = D["c"][m][-1]
    tr = {}; a = None; out = {}
    for j, k in enumerate(ud):
        if j: t = max(H[k], C[ud[j-1]]) - min(L[k], C[ud[j-1]]); a = t if a is None else a + (t - a) / 14
        out[k] = a
    prev = {ud[j]: out[ud[j-1]] for j in range(1, len(ud))}
    return np.array([prev.get(k, np.nan) or np.nan for k in day]), day
def run(D, var, wk=True, idx=None, cost=3.5e-4):
    c, h, l, o = D["c"], D["h"], D["l"], D["o"]; R = rsi2(c); A, day = datr(D); dow = (day + 3) % 7
    n = len(c); out = []; i = 1; sig = idx
    if sig is None: sig = [k for k in range(20, n - 26) if ((dow[k] >= 5) == wk) and (R[k] < 5 or R[k] > 95) and A[k] == A[k]]
    busy = -1
    for k in sig:
        if k <= busy: continue
        s = 1 if R[k] < 50 else -1
        if var == "E1": k0 = k + 1
        else: k0 = k
        e = c[k0]; a = A[k]; tp = e + s * .1 * a; sl = e - s * a; r = None
        for j in range(k0 + 1, min(k0 + 25, n)):
            if (s > 0 and l[j] <= sl) or (s < 0 and h[j] >= sl): r = -a / e; break
            if var != "NOTP" and ((s > 0 and h[j] >= tp) or (s < 0 and l[j] <= tp)): r = .1 * a / e; break
            if (s > 0 and R[j] > 50) or (s < 0 and R[j] < 50): r = s * (c[j] / e - 1); break
        if r is None: r = s * (c[j] / e - 1)
        out.append((D["t"][k], r - cost, k)); busy = j
    return out
T24 = 1704067200; rng = np.random.default_rng(81)
for coin, cost, px in (("BTC", 2.5e-4 + 6.4 / 60566, 60566), ("ETH", 5e-4, None), ("SOL", 1e-3, None), ("XRP", 1e-3, None), ("BNB", 1e-3, None), ("ADA", 1e-3, None), ("LTC", 1e-3, None)):
    D = load(coin); R = rsi2(D["c"]); A, day = datr(D); dow = (day + 3) % 7
    for var in (("E0", "E1", "NOTP") if coin == "BTC" else ("E0",)):
        tr = run(D, var, cost=cost); wd = run(D, var, wk=False, cost=cost); line = []
        for a, b in ((0, T24), (T24, 3e9)):
            x = np.array([r for t, r, k in tr if a <= t < b]); y = np.array([r for t, r, k in wd if a <= t < b])
            pool = [k for k in range(20, len(D["c"]) - 26) if dow[k] >= 5 and a <= D["t"][k] < b and A[k] == A[k]]
            rr = []
            for _ in range(60):
                s = sorted(rng.choice(pool, len(x), replace=False)); RR = R.copy()
                rr.append(np.mean([q[1] for q in run(D, var, idx=list(s), cost=cost)]))
            m = "win%.0f%% %+.1fbp t%.2f rnd%.0f%% | weekday t%.2f" % (100 * (x > 0).mean(), 1e4 * x.mean(), tstat(list(x)), 100 * np.mean(x.mean() > np.array(rr)), tstat(list(y)))
            if px:
                u = x * px * .01; eq = np.cumsum(u); m += " $%.0f/yr drop $%.0f" % (u.sum() / (6.4 if a == 0 else 2.92), (eq - np.maximum.accumulate(eq)).min())
            line.append("%s n%d %s" % ("<24" if a == 0 else "24+", len(x), m))
        print("%-4s %-5s %s" % (coin, var, " || ".join(line)))
