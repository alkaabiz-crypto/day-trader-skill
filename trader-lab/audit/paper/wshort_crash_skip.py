"""day-trader-skill only. Shadow paper book (added 2026-11-29, rule fixed): WSHORT exactly as ibs_paper/btc_more_paper.py,
but SKIP the trade when BTC's previous UTC day closed 5% or more below the day before (close-to-close, Yahoo BTC-USD daily).
Why: news/market-filter study (research/news_filters/README.md): 2017-23 p 0.013, 2024-26 p 0.013 vs random skips.
Reads ibs_paper/btc_more_ledger.csv (filled by the existing scheduled run), never writes there. Writes ledger.json here.
python3 wshort_crash_skip.py"""
import csv, json, os, urllib.request, datetime as dt
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'ibs_paper')); _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import cryptofeed  # AUDIT FIX Nov 29 2026: crypto bars from Binance (see ibs_paper/cryptofeed.py)
HERE = os.path.dirname(os.path.abspath(__file__)); LED = os.path.join(os.path.dirname(HERE), "ibs_paper", "btc_more_ledger.csv")
u = "https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD?range=1y&interval=1d"
r = cryptofeed.chart(u)["chart"]["result"][0]
C = {dt.datetime.fromtimestamp(t, dt.timezone.utc).date(): c for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c}
days = sorted(C)
def crash_before(d):
    prev = [x for x in days if x < d][-2:]
    return len(prev) == 2 and C[prev[1]] / C[prev[0]] - 1 <= -0.05
rows = [x for x in csv.DictReader(open(LED))] if os.path.exists(LED) else []
eq = 0.0; n = w = sk = 0; out = []
for x in rows:
    if x["book"] != "WSHORT": continue
    s = crash_before(dt.date.fromisoformat(x["date"])); x["skipped"] = s
    if s: sk += 1
    else: p = float(x["pnl_usd"]); eq += p; n += 1; w += p > 0
    out.append(x)
tod = dt.datetime.now(dt.timezone.utc).date()
res = dict(rule="WSHORT, skip day after BTC -5% close", trades=n, won=w, net=round(eq, 2), skipped=sk, status="STOPPED" if eq <= -300 else "ACTIVE",
           today="SKIP (BTC fell 5%+ yesterday)" if crash_before(tod) else "normal WSHORT rule", rows=out)
json.dump(res, open(os.path.join(HERE, "ledger.json"), "w"), indent=1)
print(f"WSHORT crash-skip paper: {n} trades, {w} won, net ${eq:+.2f}, {sk} skipped, {res['status']} | today: {res['today']}")
