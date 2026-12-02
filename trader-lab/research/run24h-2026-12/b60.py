"""B60 PRE-REGISTERED: BTC around the monthly crypto options expiry (last Friday of the month, 08:00 UTC; Deribit/CME-style).
Windows (long and short): W1 Thu 08:00 -> Fri 08:00 (into expiry), W2 Fri 08:00 -> Fri 20:00 (after), W3 Fri 08:00 -> Mon 00:00.
Compared with the same windows in non-expiry weeks (placebo). Discovery 2017-2021; validation 2022+ and ETH (all years). Lead: t >= 2.5, beats
non-expiry weeks by > 2 sd. Cost 2.5 bp (ETH 5 bp)."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import load, tstat
def win(c, w):
    D = load(c); T = {int(t): i for i, t in enumerate(D["t"])}; E = []; N = []
    d = dt.date(2017, 9, 1)
    while d < dt.date(2026, 10, 25):
        if d.weekday() == 4:
            last = (d + dt.timedelta(days=7)).month != d.month
            f8 = dt.datetime(d.year, d.month, d.day, 8, tzinfo=dt.timezone.utc).timestamp()
            a, b = {"W1": (f8 - 86400, f8), "W2": (f8, f8 + 12 * 3600), "W3": (f8, f8 + 64 * 3600)}[w]
            if int(a) in T and int(b) in T:
                r = D["o"][T[int(b)]] / D["o"][T[int(a)]] - 1
                (E if last else N).append((d.isoformat(), r))
        d += dt.timedelta(days=1)
    return E, N
for w in ("W1", "W2", "W3"):
    for c in ("BTC", "ETH"):
        E, N = win(c, w); cst = 2.5e-4 if c == "BTC" else 5e-4
        for lab, a, b in (("2017-21", "2017", "2022"), ("2022+", "2022", "2100")):
            e = np.array([r for d, r in E if a <= d < b]); n = np.array([r for d, r in N if a <= d < b])
            z = (e.mean() - n.mean()) / (n.std() / np.sqrt(len(e)))
            print("%s %s %s expiry n%d %+.0fbp (t%.2f) | other Fridays %+.0fbp | diff z %.2f" % (w, c, lab, len(e), 1e4 * e.mean(), tstat(e), 1e4 * n.mean(), z))
