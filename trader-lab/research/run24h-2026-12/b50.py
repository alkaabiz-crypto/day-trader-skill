"""B50: the 5 surviving day-trader-skill rules together, on corrected data (crypto = Binance, USTEC = ^NDX daily closes),
at Exness minimum lots and at today's prices. BTC rules 0.01 lot (P&L = return x today's BTC price x 0.01), coin basket $100/coin,
USTEC IBS 0.05 lot (P&L = return x today's NDX x 0.05). Yearly $, worst drop, correlations."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, yahoo, tstat
from b35a import williams, nr4, wweek
from b35d import ibs_rule
BASK = "ETH LTC XRP BCH ADA SOL DOGE LINK DOT BNB".split()
BTC = binance("BTC"); px = float(os.environ.get("BTCPX", BTC[-1][4])); ndx = yahoo("^NDX"); nx = ndx[-1][4]
books = {"BTC Williams": {d: r * px * .01 for d, r in williams(BTC, 2.5e-4)},
         "BTC NR4": {d: r * px * .01 for d, r in nr4(BTC, 2.5e-4)},
         "BTC weekly Williams": {d: r * px * .01 for d, r in wweek(BTC, 2.5e-4)},
         "USTEC IBS": {d: r * nx * .05 for d, r in ibs_rule([b for b in ndx if b[2] > b[3]], 2.12 / nx)}}
cb = {}
for c in BASK:
    for d, r in williams(binance(c), 1e-3): cb[d] = cb.get(d, 0) + 100 * r
books["Coin basket"] = cb
start = "2017-09-01"
for k in books: books[k] = {d: v for d, v in books[k].items() if d >= start}
def drop(s):
    eq = pk = dd = 0; at = ""
    for d in sorted(s):
        eq += s[d]; pk = max(pk, eq)
        if eq - pk < dd: dd = eq - pk; at = d
    return dd, at
print("prices used: BTC %.0f, NDX %.0f" % (px, nx))
yrs = [str(y) for y in range(2017, 2027)]
print("%-20s %s  total   worst drop" % ("book", " ".join("%6s" % y for y in yrs)))
tot = {}
for k, s in books.items():
    for d, v in s.items(): tot[d] = tot.get(d, 0) + v
    y = {Y: sum(v for d, v in s.items() if d[:4] == Y) for Y in yrs}; dd, at = drop(s)
    print("%-20s %s %6.0f  %5.0f (%s)" % (k, " ".join("%+6.0f" % y[Y] for Y in yrs), sum(s.values()), dd, at))
y = {Y: sum(v for d, v in tot.items() if d[:4] == Y) for Y in yrs}; dd, at = drop(tot)
print("%-20s %s %6.0f  %5.0f (%s)" % ("ALL 5 together", " ".join("%+6.0f" % y[Y] for Y in yrs), sum(tot.values()), dd, at))
ks = list(books); 
def wk(d): x = dt.date.fromisoformat(d); return (x - dt.timedelta(days=x.weekday())).isoformat()
W = {k: {} for k in ks}
for k in ks:
    for d, v in books[k].items(): W[k][wk(d)] = W[k].get(wk(d), 0) + v
allw = sorted(set().union(*[set(W[k]) for k in ks]))
M = np.array([[W[k].get(w, 0) for w in allw] for k in ks]); C = np.corrcoef(M)
print("weekly corr:"); [print("  %-20s %s" % (k, " ".join("%5.2f" % x for x in C[i]))) for i, k in enumerate(ks)]
