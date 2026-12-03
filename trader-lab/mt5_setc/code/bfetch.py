import json, urllib.request, time, sys, numpy as np
def get(sym, iv, start_ms, end_ms):
    out = []; t = start_ms
    while t < end_ms:
        u = f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={iv}&startTime={t}&limit=1000"
        for k in range(4):
            try: r = json.load(urllib.request.urlopen(u, timeout=30)); break
            except Exception as e: time.sleep(2 + 3 * k)
        if not r: break
        out += [(x[0] // 1000, float(x[1]), float(x[2]), float(x[3]), float(x[4])) for x in r]
        t = r[-1][0] + 1
    return np.array([x for x in out if x[0] * 1000 < end_ms])
import datetime as dt
s = int(dt.datetime(2023, 10, 1, tzinfo=dt.timezone.utc).timestamp() * 1000); e = int(dt.datetime(2026, 12, 3, tzinfo=dt.timezone.utc).timestamp() * 1000)
for iv in ("1d", "1h", "5m"):
    a = get("BTCUSDT", iv, s, e); np.save(f"data/BTC_{iv}.npy", a); print(iv, len(a), flush=True)
