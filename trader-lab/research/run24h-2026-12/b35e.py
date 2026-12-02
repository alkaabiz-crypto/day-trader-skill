# Frozen ETH London breakout on other coins (hourly Binance). Rule unchanged from eth_london_paper.py.
import sys, os, glob, csv, io, zipfile, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import *
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = [0]
def hourly(c):
    rows = {}
    files = [(f, None) for f in glob.glob(os.path.join(S, "b35d/bn1h", c + "USDT-*.csv"))] + [(f, 1) for f in glob.glob(os.path.join(S, "bnc", c + "USDT-1h-*.zip"))]
    for f, z in files:
        txt = zipfile.ZipFile(f).read(zipfile.ZipFile(f).namelist()[0]).decode() if z else open(f).read()
        for x in csv.reader(io.StringIO(txt)):
            if not x or not x[0].isdigit(): continue
            t = int(x[0]); t = t // 1000 if t > 1e14 else t
            if t % 3600000: BAD[0] += 1; continue
            rows[t // 1000] = tuple(float(v) for v in x[1:5])
    H = {}
    for t in sorted(rows):
        u = dt.datetime.fromtimestamp(t, dt.timezone.utc); H.setdefault(u.date().isoformat(), []).append((u.hour,) + rows[t])
    return H
def london(H, cost):
    days = sorted(d for d in H if len(H[d]) >= 23); closes = {d: H[d][-1][4] for d in days}; tr = []
    for i, d in enumerate(days):
        if i < 51: continue
        prior = days[i-50:i]; s = 1 if closes[days[i-1]] > sum(closes[x] for x in prior) / 50 else -1
        B = H[d]; rg = [b for b in B if b[0] < 8]
        if len(rg) < 8: continue
        hi, lo = max(b[2] for b in rg), min(b[3] for b in rg)
        for j, (hr, o, h, l, c) in enumerate(B):
            if not 8 <= hr < 20: continue
            if (s == 1 and h >= hi) or (s == -1 and l <= lo):
                e = max(hi, o) if s == 1 else min(lo, o); stop = lo if s == 1 else hi; x = None
                for (hr2, o2, h2, l2, c2) in B[j:]:
                    if (s == 1 and l2 <= stop) or (s == -1 and h2 >= stop):
                        x = stop if hr2 == hr else (min(o2, stop) if s == 1 else max(o2, stop)); break
                if x is None: x = B[-1][4]
                tr.append((d, s * (x / e - 1) - cost)); break
    return tr
if __name__ == '__main__':
    res = []
    for c in "ETH BTC XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split():
        H = hourly(c); tr = london(H, 0.0003 if c in ("ETH", "BTC") else 0.001)
        a = summ(tr); p = summ([x for x in tr if x[0] < "2024"]); q = summ([x for x in tr if x[0] >= "2024"])
        res.append((c, a)); print("%-5s %s n%d %+.0fbp t%.2f win%.0f | <2024 t%.2f | 2024+ t%.2f" % (c, "seen" if c == "ETH" else "UNSEEN", a["n"], a["mean_bp"], a["t"], a["win"], p["t"], q["t"]))
    un = [a for c, a in res if c != "ETH"]
    print("misaligned hourly rows skipped:", BAD[0]); print("FROZEN ETH London on %d unseen coins: positive %d, t>=2 %d" % (len(un), sum(a["mean_bp"] > 0 for a in un), sum(a["t"] >= 2 for a in un)))
