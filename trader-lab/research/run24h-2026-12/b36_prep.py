import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b35e  # defines hourly(); importing runs nothing heavy? (guarded below)
for c in "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR PAXG".split():
    H = b35e.hourly(c); rows = []
    for d in sorted(H):
        for hr, o, h, l, cl in H[d]:
            rows.append((dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp() + 3600 * hr, o, h, l, cl))
    a = np.array(rows); a = a[np.argsort(a[:, 0])]
    gaps = np.sum(np.diff(a[:, 0]) != 3600)
    np.save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "b35d/npz", c + ".npy"), a)
    print(c, len(a), dt.datetime.utcfromtimestamp(a[0, 0]).date(), "gaps", gaps)
