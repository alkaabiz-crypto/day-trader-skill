import urllib.request, json, os, sys, concurrent.futures as cf, datetime as dt
OUT = sys.argv[1]
H = {"User-Agent": "Mozilla/5.0"}
def yahoo(sym):
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=9999999999&interval=1d" % sym
    for k in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))["chart"]["result"][0]
            json.dump(r, open(os.path.join(OUT, "y_" + sym.replace("^", "I_").replace("=", "_") + ".json"), "w")); return sym, len(r["timestamp"]), r["meta"].get("exchangeTimezoneName")
        except Exception as e: err = e
    return sym, 0, str(err)
syms = ["^NDX", "^GSPC", "^DJI", "^RUT", "^GDAXI", "^FTSE", "^N225", "^HSI", "^AXJO", "^FCHI", "^STOXX50E", "^IXIC", "^SSMI", "^AEX", "^IBEX", "^KS11", "^TWII", "^BSESN", "^GSPTSE", "^MXX", "^BVSP",
        "BTC-USD", "ETH-USD", "QQQ", "SPY", "GC=F", "CL=F"]
with cf.ThreadPoolExecutor(6) as ex:
    for s in ex.map(yahoo, syms): print(s)
