import urllib.request, os, sys, io, zipfile, concurrent.futures as cf
OUT = sys.argv[1]
coins = "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR XMR IOTA QTUM ONT".split()
def get(a):
    c, ym = a; s = c + "USDT"; fn = os.path.join(OUT, "%s-%s.csv" % (s, ym))
    if os.path.exists(fn): return 1
    u = "https://data.binance.vision/data/futures/um/monthly/fundingRate/%s/%s-fundingRate-%s.zip" % (s, s, ym)
    try:
        z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())); open(fn, "wb").write(z.read(z.namelist()[0])); return 1
    except Exception: return 0
jobs = [(c, "%d-%02d" % (y, m)) for c in coins for y in range(2019, 2027) for m in range(1, 13) if (y, m) <= (2026, 10)]
with cf.ThreadPoolExecutor(16) as ex: print(sum(ex.map(get, jobs)), "files")
