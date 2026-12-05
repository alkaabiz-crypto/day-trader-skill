"""B39 PRE-REGISTERED: Williams breakout (K=0.6 frozen) with a small take-profit, for a higher win rate (Hazza style).
Hourly Binance. Day d: level = 00:00 UTC open + 0.6 x yesterday's range R. First hour whose high >= level: buy at max(level, hour open).
Target entry + a*R (a 0.1/0.2/0.3/0.5/0.75/1.0/none), stop entry - b*R (b 0.25/0.5/1.0/none), else exit at 23:00-hour close.
Entry hour: stop counts if its low <= stop; target counts only if its close >= target (conservative).
Discovery: BTC 2017-2021. Pick: highest win rate among variants with discovery t >= 3 and mean >= the plain rule's mean x 0.5.
Validation frozen: BTC 2022+ (t >= 2), ETH all years, 22 other coins all years; basket grouped by day (t >= 2, >= 60% coins positive)."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load, tstat, cost_of
INF = 1e9
def days(c):
    D = load(c); t = D["t"]; day = (t // 86400).astype(int); hr = ((t // 3600) % 24).astype(int)
    out = {}
    for k in np.unique(day):
        s = np.where(day == k)[0]
        if len(s) >= 23 and hr[s[0]] == 0: out[k] = (D["o"][s], D["h"][s], D["l"][s], D["c"][s])
    return out
def trades(DD, a, b, cost, K=0.6):
    ks = sorted(DD); res = []
    for k in ks:
        if k - 1 not in DD: continue
        p = DD[k - 1]; R = p[1].max() - p[2].min(); o, h, l, c = DD[k]; lv = o[0] + K * R
        hit = np.where(h >= lv)[0]
        if R <= 0 or not len(hit): continue
        j = hit[0]; e = max(lv, o[j]); tg = e + a * R; sl = e - b * R; x = None
        if l[j] <= sl: x = sl
        elif c[j] >= tg: x = tg
        else:
            for m in range(j + 1, len(o)):
                if l[m] <= sl: x = min(sl, o[m]); break
                if h[m] >= tg: x = max(tg, o[m]) if o[m] > tg else tg; break
        if x is None: x = c[-1]
        res.append((k, x / e - 1 - cost))
    return res
def yr(k): return 1970 + int((k + 0.5) / 365.2425)
A = [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, INF]; Bs = [0.25, 0.5, 1.0, INF]
if __name__ == "__main__":
    BT = days("BTC"); rows = []
    for a, b in itertools.product(A, Bs):
        tr = [r for k, r in trades(BT, a, b, cost_of("BTC")) if yr(k) <= 2021]; x = np.array(tr)
        rows.append((a, b, len(x), 1e4 * x.mean(), tstat(x), 100 * (x > 0).mean()))
    plain = [r for r in rows if r[0] == INF and r[1] == INF][0]
    for r in rows: print("disc a%-5s b%-5s n%d %+.1fbp t%.2f win%.0f%%" % (("none" if r[0] == INF else r[0]), ("none" if r[1] == INF else r[1]), *r[2:]))
    ok = [r for r in rows if r[4] >= 3 and r[3] >= 0.5 * plain[3]]; pick = max(ok, key=lambda r: r[5]); a, b = pick[:2]
    print("PICK a=%s b=%s (discovery win %.0f%%, plain win %.0f%%)" % (a, b, pick[5], plain[5]))
    import pickle; pickle.dump((a, b), open("b39_pick.pkl", "wb"))
    coins = "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split()
    byday = {}; pos = 0
    for c in coins:
        DD = BT if c == "BTC" else days(c)
        for lab, aa, bb in (("pick", a, b), ("plain", INF, INF)):
            tr = trades(DD, aa, bb, cost_of(c))
            if c == "BTC": tr = [x for x in tr if yr(x[0]) > 2021]
            x = np.array([r for _, r in tr]); x24 = np.array([r for k, r in tr if yr(k) >= 2024])
            print("%-5s %-5s n%d %+.1fbp t%.2f win%.0f%% | 2024+ t%.2f win%.0f%%" % (c, lab, len(x), 1e4 * x.mean(), tstat(x), 100 * (x > 0).mean(), tstat(x24), 100 * (x24 > 0).mean()))
            if lab == "pick" and c not in ("BTC",):
                pos += x.mean() > 0
                for k, r in tr: byday.setdefault(k, []).append(r)
    z = np.array([np.sum(v) for v in byday.values()]); z24 = np.array([np.sum(v) for k, v in byday.items() if yr(k) >= 2024])
    print("VALIDATION basket (23 coins, by day): days %d t %.2f win %.0f%% | 2024+ t %.2f | coins positive %d/23" % (len(z), tstat(z), 100 * (z > 0).mean(), tstat(z24), pos))
