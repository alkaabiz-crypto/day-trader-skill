import json, os, glob, csv, math, datetime as dt
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "b35d")
def yahoo(sym, ohlc_ok=True):
    r = json.load(open(os.path.join(D, "y_" + sym.replace("^", "I_").replace("=", "_") + ".json")))
    tz = r["meta"].get("exchangeTimezoneName"); from zoneinfo import ZoneInfo; Z = ZoneInfo(tz)
    q = r["indicators"]["quote"][0]; out = {}
    for i, t in enumerate(r["timestamp"]):
        v = [q[k][i] for k in ("open", "high", "low", "close")]
        if None in v or v[3] <= 0: continue
        d = dt.datetime.fromtimestamp(t, Z).date().isoformat()
        out[d] = tuple(v)
    return [(d,) + out[d] for d in sorted(out)]
def binance(coin):
    rows = {}
    for f in glob.glob(os.path.join(D, "bn1d", coin + "USDT-*.csv")):
        for x in csv.reader(open(f)):
            if not x or not x[0].isdigit(): continue
            t = int(x[0]); t = t // 1000 if t > 1e14 else t
            assert t % 86400000 == 0, (coin, t)
            rows[dt.datetime.utcfromtimestamp(t / 1000).date().isoformat()] = tuple(float(v) for v in x[1:5])
    return [(d,) + rows[d] for d in sorted(rows)]
def tstat(x):
    n = len(x)
    if n < 3: return float("nan")
    m = sum(x) / n; s = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return m / (s / math.sqrt(n)) if s > 0 else float("nan")
def summ(tr):  # tr: list of (date, ret)
    x = [r for _, r in tr]; n = len(x)
    if not n: return dict(n=0, mean_bp=0, t=float("nan"), win=float("nan"))
    return dict(n=n, mean_bp=round(1e4 * sum(x) / n, 1), t=round(tstat(x), 2), win=round(100 * sum(v > 0 for v in x) / n, 1))
