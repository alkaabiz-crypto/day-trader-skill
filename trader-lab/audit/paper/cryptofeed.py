"""Crypto price feed for the day-trader-skill paper scripts (AUDIT FIX, Nov 29 2026). day-trader-skill only; own copy, not shared with tradingagents-lab.

Why: Yahoo's BTC-USD / ETH-USD bars are an averaged multi-exchange price. Their daily ranges are ~7% narrower than a
real exchange and the wicks are smoothed. Breakout rules look better on Yahoo than on the prices you can trade. On 2018-Oct 2026 data the
WSHORT book falls from t 2.20 (Yahoo) to t 1.06 (Binance), and BTC Williams k0.6 from +$162/yr to +$100/yr at 0.01 lot.
The Exness BTCUSD feed has real-exchange wicks, so the paper scripts now use Binance spot klines (BTCUSDT, ETHUSDT, ...;
USDT is within ~0.1% of USD) from the public market-data mirror data-api.binance.vision. If Binance fails, they fall
back to Yahoo.

chart(url) takes the same Yahoo chart URL the scripts already build and returns the same JSON shape
({"chart": {"result": [{"timestamp": [...], "indicators": {"quote": [{open, high, low, close, volume}]}}]}}).
Non-crypto symbols go to Yahoo unchanged. As on Yahoo, the unfinished latest intraday bar is stamped with the current
time (minute != 0) and the live daily bar keeps its 00:00 UTC stamp, so the existing "skip the live bar" checks work.
"""
import json, time, urllib.parse, urllib.request

CRYPTO = {"BTC", "ETH", "LTC", "XRP", "BCH", "ADA", "SOL", "DOGE", "LINK", "DOT", "BNB", "XLM", "AVAX", "TRX", "MATIC", "ATOM", "ETC", "UNI"}
IV = {"1m": ("1m", 60), "2m": None, "5m": ("5m", 300), "15m": ("15m", 900), "30m": ("30m", 1800), "60m": ("1h", 3600), "1h": ("1h", 3600),
      "90m": None, "1d": ("1d", 86400), "5d": None, "1wk": ("1w", 604800)}
RNG = {"1d": 1, "5d": 5, "7d": 7, "30d": 30, "60d": 60, "1mo": 31, "3mo": 92, "6mo": 183, "1y": 366, "2y": 731, "5y": 1827, "730d": 730, "max": 4000}
API = "https://data-api.binance.vision/api/v3/klines?symbol=%s&interval=%s&startTime=%d&endTime=%d&limit=1000"

def _yahoo(u, timeout):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=timeout))

def _binance(pair, iv, t0, t1, timeout):
    biv, sec = IV[iv]; rows = []; start = t0 * 1000
    while start < t1 * 1000:
        r = json.load(urllib.request.urlopen(API % (pair, biv, start, t1 * 1000), timeout=timeout))
        if not r: break
        rows += r; start = int(r[-1][0]) + sec * 1000
        if len(r) < 1000: break
    if not rows: raise ValueError("no Binance rows")
    now = time.time(); ts = []
    for k in rows:
        o = int(k[0]) // 1000
        # unfinished intraday bar: stamp it with the current time like Yahoo does
        ts.append(int(now) if (sec < 86400 and int(k[6]) / 1000 > now) else o)
    q = {"open": [float(k[1]) for k in rows], "high": [float(k[2]) for k in rows], "low": [float(k[3]) for k in rows],
         "close": [float(k[4]) for k in rows], "volume": [float(k[5]) for k in rows]}
    return {"chart": {"result": [{"meta": {"source": "binance", "symbol": pair}, "timestamp": ts, "indicators": {"quote": [q]}}]}}

def chart(u, timeout=60):
    try:
        p = urllib.parse.urlparse(u); sym = urllib.parse.unquote(p.path.rsplit("/", 1)[-1]); qs = urllib.parse.parse_qs(p.query)
        base = sym[:-4] if sym.endswith("-USD") else None
        iv = qs.get("interval", ["1d"])[0]
        if base in CRYPTO and IV.get(iv):
            now = int(time.time())
            if "period1" in qs:
                t0 = max(int(qs["period1"][0]), 1500000000); t1 = int(qs.get("period2", [now])[0])
            else:
                t0 = now - RNG.get(qs.get("range", ["1y"])[0], 366) * 86400; t1 = now
            return _binance(base + "USDT", iv, t0, t1, 30)
    except Exception:
        pass
    return _yahoo(u, timeout)
