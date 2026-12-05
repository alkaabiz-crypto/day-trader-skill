#!/usr/bin/env python3
"""Paper ledger for two overnight-research passes. Rules fixed 2026-11-27 (batches 6 and 17), not to be changed.

  DON  BTC Donchian 20/10 (0.01 lot): at the 00:00 UTC daily close, flat and close > the highest high of the previous
       20 UTC days -> BUY; long and close < the lowest low of the previous 10 days -> SELL. Filled at that close.
       Cost $6.40 spread + $5 slippage per BTC (0.01 lot: $0.11 a round trip). Swap-free.
  CALM USTEC calm-market hold (0.05 lot): after the 16:00 New York close, 20-day volatility of QQQ daily log returns
       (annualized) < 20% -> hold USTEC; >= 20% -> flat. Filled at the close (QQQ proxy x NDX/QQQ).
       Cost 1.12 pt spread + 1 pt slippage per round trip. Swap-free.
Kill rule per book: $300 below its peak (marked to market) -> STOPPED, no new trades. Paper only: nothing reaches any account.

  python3 trend_paper.py update   # idempotent: processes every finished day since START
  python3 trend_paper.py report
"""
import csv, json, os, sys, math, urllib.request, datetime as dt
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'ibs_paper')); _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import cryptofeed  # AUDIT FIX Nov 29 2026: crypto bars from Binance (see ibs_paper/cryptofeed.py)
HERE = os.path.dirname(os.path.abspath(__file__))
STATE, LEDGER = os.path.join(HERE, "trend_state.json"), os.path.join(HERE, "trend_ledger.csv")
START, KILL = "2026-11-27", 300.0
BTC_LOT, BTC_COST = 0.01, 11.4 * 0.01
NQ_LOT, NQ_COST = 0.05, 2.12 * 0.05
FIELDS = ["date", "book", "action", "price", "pnl_usd", "equity", "mark", "status", "note"]

def daily(sym, rng="2y"):
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=1d" % (sym, rng)
    r = cryptofeed.chart(u)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]; out = []
    for i, t in enumerate(r["timestamp"]):
        if None in (q["high"][i], q["low"][i], q["close"][i]): continue
        out.append((dt.datetime.utcfromtimestamp(t).date().isoformat(), q["high"][i], q["low"][i], q["close"][i]))
    return out

def load_state():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {b: {"last": "", "pos": 0, "entry": None, "equity": 0.0, "peak": 0.0, "stopped": False} for b in ("DON", "CALM")}

def step(bk, d, want, price, value_fn, cost, rows, name, note=""):
    action, pnl = "hold", 0.0
    if bk["pos"] and not want:
        pnl = value_fn(price - bk["entry"]) - cost; bk["equity"] += pnl; bk["pos"] = 0; bk["entry"] = None; action = "SELL"
    elif not bk["pos"] and want and not bk["stopped"]:
        bk["pos"] = 1; bk["entry"] = price; action = "BUY"
    mark = bk["equity"] + (value_fn(price - bk["entry"]) if bk["pos"] else 0.0)
    bk["peak"] = max(bk["peak"], mark)
    if bk["peak"] - mark >= KILL and not bk["stopped"]:
        bk["stopped"] = True; note = (note + " KILL hit").strip()
    rows.append(dict(date=d, book=name, action=action, price=round(price, 2), pnl_usd=round(pnl, 2), equity=round(bk["equity"], 2),
                     mark=round(mark, 2), status="STOPPED" if bk["stopped"] else "ACTIVE", note=note))
    bk["last"] = d

def update():
    st = load_state(); rows = []
    today_utc = dt.datetime.utcnow().date().isoformat()
    # DON: BTC UTC days; skip today's unfinished bar
    b = [x for x in daily("BTC-USD") if x[0] < today_utc]
    for i in range(20, len(b)):
        d, h, l, c = b[i]
        if d < START or d <= st["DON"]["last"]: continue
        hi20 = max(x[1] for x in b[i-20:i]); lo10 = min(x[2] for x in b[i-10:i])
        bk = st["DON"]
        want = (c > hi20) if not bk["pos"] else not (c < lo10)
        step(bk, d, want, c, lambda dp: dp * BTC_LOT, BTC_COST, rows, "DON", "hi20 %.0f lo10 %.0f" % (hi20, lo10))
    # CALM: QQQ daily closes, finished sessions only
    q = daily("QQQ"); ratio = daily("^NDX", "5d")[-1][3] / q[-1][3]
    from zoneinfo import ZoneInfo
    _ny = dt.datetime.now(ZoneInfo("America/New_York"))  # Dec 4 fix: NY wall clock, right in summer (20:00 UTC) and winter (21:00 UTC)
    now_ny_done = _ny.date().isoformat() == today_utc and _ny.hour >= 16 or _ny.date().isoformat() > today_utc
    q = [x for x in q if x[0] < today_utc or now_ny_done]
    for i in range(21, len(q)):
        d, h, l, c = q[i]
        if d < START or d <= st["CALM"]["last"]: continue
        lr = [math.log(q[j][3] / q[j-1][3]) for j in range(i-19, i+1)]; mu = sum(lr) / 20
        vol = math.sqrt(sum((x - mu) ** 2 for x in lr) / 19) * math.sqrt(252)
        step(st["CALM"], d, vol < 0.20, c, lambda dp: dp * ratio * NQ_LOT, NQ_COST, rows, "CALM", "vol20 %.1f%%" % (vol * 100))
    exists = os.path.exists(LEDGER)
    with open(LEDGER, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists: w.writeheader()
        w.writerows(rows)
    json.dump(st, open(STATE, "w"), indent=1)
    for k, bk in st.items():
        print("%s: through %s | %s | equity $%+.2f | %s" % (k, bk["last"] or "-", "LONG from %.2f" % bk["entry"] if bk["pos"] else "FLAT",
              bk["equity"], "STOPPED" if bk["stopped"] else "ACTIVE"))
    for r in rows:
        if r["action"] != "hold": print("  new:", r["date"], r["book"], r["action"], r["price"], "P&L", r["pnl_usd"])

def report():
    st = load_state(); rows = list(csv.DictReader(open(LEDGER))) if os.path.exists(LEDGER) else []
    print("Trend/calm paper ledger since %s (paper only; BTC 0.01 lot, USTEC 0.05 lot)" % START)
    for k in ("DON", "CALM"):
        sells = [float(r["pnl_usd"]) for r in rows if r["book"] == k and r["action"] == "SELL"]
        bk = st[k]; last = [r for r in rows if r["book"] == k][-1:]
        print("  %s: closed trades %d | won %d | net $%+.2f | marked $%s | %s | %s" % (k, len(sells), sum(x > 0 for x in sells), sum(sells),
              last[0]["mark"] if last else "0", "LONG" if bk["pos"] else "FLAT", "STOPPED" if bk["stopped"] else "ACTIVE"))
    print("  Review bar (fixed): these trade rarely (5-10 and 2-4 times a year), so judge after 12 months: net > $0 and never STOPPED.")

if __name__ == "__main__":
    {"update": update, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "report"]()
