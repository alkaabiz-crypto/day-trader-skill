import urllib.request, os, sys, io, zipfile, csv, concurrent.futures as cf
OUT = sys.argv[1]
coins = "XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split()
def months():
    for y in range(2017, 2027):
        for m in range(1, 13):
            if (y, m) <= (2026, 10): yield "%d-%02d" % (y, m)
def get(a):
    c, ym = a; s = c + "USDT"; fn = os.path.join(OUT, "%s-%s.csv" % (s, ym))
    if os.path.exists(fn): return 1
    u = "https://data.binance.vision/data/spot/monthly/klines/%s/1h/%s-1h-%s.zip" % (s, s, ym)
    try:
        b = urllib.request.urlopen(u, timeout=30).read()
        z = zipfile.ZipFile(io.BytesIO(b)); open(fn, "wb").write(z.read(z.namelist()[0])); return 1
    except Exception as e:
        return 0
jobs = [(c, ym) for c in coins for ym in months()]
with cf.ThreadPoolExecutor(16) as ex: n = sum(ex.map(get, jobs))
print(n, "files")
