# Frozen re-test of the 7 passers (rules unchanged) on unseen markets and unseen years.
import sys, os, datetime as dt, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b35lib import *
def williams(B, cost, k=0.6):
    tr = []
    for t in range(1, len(B)):
        d, O, H, L, C = B[t]; r = B[t-1][2] - B[t-1][3]; lv = O + k * r
        if r > 0 and H >= lv: e = max(lv, O); tr.append((d, C / e - 1 - cost))
    return tr
def sma_up(B, t): return B[t-1][4] > sum(b[4] for b in B[t-50:t]) / 50
def nr4(B, cost):
    tr = []
    for t in range(51, len(B)):
        d, O, H, L, C = B[t]; k = t - 1; rg = [B[j][2] - B[j][3] for j in range(k-3, k+1)]
        if rg[-1] > min(rg): continue
        if sma_up(B, t):
            if H >= B[k][2]: tr.append((d, C / max(B[k][2], O) - 1 - cost))
        elif L <= B[k][3]: tr.append((d, 1 - C / min(B[k][3], O) - cost))
    return tr
def wshort(B, cost):
    tr = []
    for t in range(51, len(B)):
        d, O, H, L, C = B[t]
        if sma_up(B, t): continue
        lv = O - 0.6 * (B[t-1][2] - B[t-1][3])
        if L <= lv: tr.append((d, 1 - C / min(lv, O) - cost))
    return tr
def wweek(B, cost):
    tr = []; idx = {b[0]: i for i, b in enumerate(B)}
    for i, b in enumerate(B):
        day = dt.date.fromisoformat(b[0])
        if day.weekday() != 0 or i < 7: continue
        prev = B[i-7:i]
        if (day - dt.date.fromisoformat(prev[0][0])).days != 7: continue
        lv = b[1] + 0.6 * (max(x[2] for x in prev) - min(x[3] for x in prev)); e = None
        for j in range(i, min(i + 7, len(B))):
            if (dt.date.fromisoformat(B[j][0]) - day).days > 6: break
            if e is None and B[j][2] >= lv: e = max(lv, B[j][1])
            if dt.date.fromisoformat(B[j][0]).weekday() == 6:
                if e: tr.append((B[j][0], B[j][4] / e - 1 - cost))
                break
    return tr
def oc_base(B, cost): return [(b[0], b[4] / b[1] - 1 - cost) for b in B]
RULES = dict(W=williams, NR4=nr4, WSHORT=wshort, WWEEK=wweek)
def period(tr, a, b): return [x for x in tr if a <= x[0] < b]
if __name__ == "__main__":
    # Data check: Binance BTC vs Yahoo BTC daily closes (same UTC date)
    bb = {b[0]: b[4] for b in binance("BTC")}; yb = {b[0]: b[4] for b in yahoo("BTC-USD")}
    common = sorted(set(bb) & set(yb)); diff = sorted(abs(bb[d] / yb[d] - 1) for d in common)
    print("DATA CHECK BTC Binance vs Yahoo closes: %d days, median diff %.3f%%, 99th pct %.2f%%" % (len(common), 100 * diff[len(diff)//2], 100 * diff[int(.99 * len(diff))]))
    COST = 0.0010  # 10 bp round trip on alts (Exness alt spreads unverified; BTC real cost ~2 bp)
    used = {"BTC", "ETH", "LTC", "XRP", "BCH", "ADA", "SOL", "DOGE", "LINK", "DOT", "BNB"}
    coins = "BTC ETH BNB XRP ADA LTC LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM XMR DASH ZEC NEO IOTA QTUM VET ONT ICX ALGO FIL UNI AAVE MATIC NEAR FTM SAND MANA AXS".split()
    res = {}
    for c in coins:
        B = binance(c)
        if len(B) < 400: continue
        base = summ(oc_base(B, COST))
        line = []
        for nm, f in RULES.items():
            tr = f(B, COST); s = summ(tr); s1 = summ(period(tr, "2000", "2024")); s2 = summ(period(tr, "2024", "2100"))
            res[(c, nm)] = (s, s1, s2); line.append("%s n%d %+.0fbp t%.1f win%.0f | <24 t%.1f | 24+ t%.1f" % (nm, s["n"], s["mean_bp"], s["t"], s["win"], s1["t"], s2["t"]))
        print("%-5s %s days %d base %+.1fbp :: %s" % (c, "seen" if c in used else "UNSEEN", len(B), base["mean_bp"], " || ".join(line)))
    for nm in RULES:
        un = [res[(c, nm)] for c in coins if (c, nm) in res and c not in used]
        pos = sum(s[0]["mean_bp"] > 0 for s in un); sig = sum(s[0]["t"] >= 2 for s in un)
        pos24 = sum(s[2]["mean_bp"] > 0 for s in un if s[2]["n"])
        print("FROZEN %-6s unseen coins %d: positive %d, t>=2 %d, positive since 2024 %d" % (nm, len(un), pos, sig, pos24))
    # BTC unseen years 2014-09..2015-12 (Yahoo; Binance starts 2017-08)
    Y = yahoo("BTC-USD")
    for nm, f in RULES.items():
        tr = f(Y, 0.0002); s = summ(period(tr, "2014", "2016")); s2 = summ(period(tr, "2016", "2100"))
        print("BTC Yahoo %-6s 2014-15 (unseen) n%d %+.0fbp t%.2f win%.0f | 2016+ t%.2f" % (nm, s["n"], s["mean_bp"], s["t"], s["win"], s2["t"]))
