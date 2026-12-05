#!/usr/bin/env python3
"""Daily signals for the 7 strategies that passed the judge.py WORTHY bar (batches 28-34). Writes signals/today.json.

Account: 10,000 AED (~$2,720), Exness Standard swap-free, minimum lots. Times are given in UTC and UAE (UTC+4).
Rules are exactly the tested ones; nothing here is tuned. A signal is a pending order to place by hand. Paper first:
none of these are guaranteed, each loses on many days (win rates 40-60%). Never places an order.

  python3 signals.py            # writes today.json next to this file and prints a short summary

Refresh times (scheduled): 00:05 UTC (04:05 UAE) after the crypto day opens; 08:05 UTC (12:05 UAE) when the ETH London range is set;
21:05 UTC (01:05 UAE, US winter) after the US cash close, for USTEC IBS (place by 16:10 New York).
"""
import json, os, sys, math, urllib.request, urllib.parse, datetime as dt
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'ibs_paper')); _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import cryptofeed  # AUDIT FIX Nov 29 2026: crypto bars from Binance (see ibs_paper/cryptofeed.py)
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "today.json")
AED = 3.6725
UAE = dt.timezone(dt.timedelta(hours=4)); UTC = dt.timezone.utc; NY = ZoneInfo("America/New_York")
BTC_COST = 11.4          # $ per BTC per round trip (spread $6.40 + $5 slippage)
ALTS = ["ETH", "LTC", "XRP", "BCH", "ADA", "SOL", "DOGE", "LINK", "DOT", "BNB"]

def chart(sym, rng, interval):
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s" % (urllib.parse.quote(sym), rng, interval)
    r = cryptofeed.chart(u)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return [(r["timestamp"][i], q["open"][i], q["high"][i], q["low"][i], q["close"][i]) for i in range(len(r["timestamp"]))
            if None not in (q["open"][i], q["high"][i], q["low"][i], q["close"][i])]

def utc_days(sym):
    """daily bars keyed by UTC date; the last one is today's bar so far (its open is the 00:00 UTC open)."""
    D = {dt.datetime.fromtimestamp(t, UTC).date().isoformat(): (o, h, l, c) for t, o, h, l, c in chart(sym, "1y", "1d")}
    # Yahoo sometimes leaves a recent daily bar empty: rebuild the last 6 UTC days from hourly bars (complete days only, plus today)
    try:
        Hh = {}
        for t, o, h, l, c in chart(sym, "7d", "60m"):
            x = dt.datetime.fromtimestamp(t, UTC)
            if x.minute == 0: Hh.setdefault(x.date().isoformat(), []).append((x.hour, o, h, l, c))
        today = dt.datetime.now(UTC).date().isoformat()
        for d, bs in Hh.items():
            bs.sort()
            if (len(bs) >= 20 or d == today) and bs[0][0] == 0:
                D[d] = (bs[0][1], max(b[2] for b in bs), min(b[3] for b in bs), bs[-1][4])
    except Exception:
        pass
    return [(d,) + D[d] for d in sorted(D)]

def t2(d_utc):
    return {"utc": d_utc.strftime("%Y-%m-%d %H:%M"), "uae": d_utc.astimezone(UAE).strftime("%Y-%m-%d %H:%M")}

def money(usd):
    return {"usd": round(usd, 2), "aed": round(usd * AED, 2)}

def sma(xs, n): return sum(xs[-n:]) / n

def main():
    now = dt.datetime.now(UTC); sig = []; notes = []
    next_close = dt.datetime.combine(now.date() + dt.timedelta(days=1), dt.time(0, 0), UTC)
    # ---------------- BTC (UTC days) ----------------
    B = utc_days("BTC-USD"); today = B[-1]; done = B[:-1]
    if today[0] != now.date().isoformat(): notes.append("BTC today bar missing; using last bar %s" % today[0])
    O = today[1]; k = done[-1]; rng = k[2] - k[3]; closes = [b[4] for b in done]; s50 = sma(closes, 50); trend = 1 if k[4] > s50 else -1
    lot = 0.01; cost = BTC_COST * lot
    lv = O + 0.6 * rng
    sig.append(dict(strategy="1 BTC Williams breakout", market="BTCUSD", side="BUY", order="BUY STOP", entry=round(lv, 2),
                    stop=round(lv - 10000, 2), stop_note="tested rule has no real stop: exit at the day's close (the $100 stop is a disaster stop)",
                    exit="close at 00:00 UTC (04:00 UAE)", lot=lot, risk_to_stop=money(100 + cost), typical_day_move=money(rng * lot),
                    valid_until=t2(next_close), active=True, why="today's open %.2f + 0.6 x yesterday's range %.2f" % (O, rng)))
    # BTC NR4
    last4 = [b[2] - b[3] for b in done[-4:]]
    nr4 = rng <= min(last4)
    sig.append(dict(strategy="2 BTC NR4 breakout", market="BTCUSD", side="BUY" if trend == 1 else "SELL",
                    order=("BUY STOP" if trend == 1 else "SELL STOP") if nr4 else "none today",
                    entry=round(k[2] if trend == 1 else k[3], 2) if nr4 else None, stop=None,
                    stop_note="tested rule has no stop: exit at the day's close", exit="close at 00:00 UTC (04:00 UAE)", lot=lot,
                    typical_day_move=money(rng * lot), valid_until=t2(next_close), active=bool(nr4),
                    why=("yesterday's range %.0f is the narrowest of 4 days; trend %s (close %.0f vs 50-day %.0f)" % (rng, "up" if trend == 1 else "down", k[4], s50))
                        if nr4 else "yesterday was not the narrowest range of the last 4 days"))
    # BTC Williams short below SMA50
    lv_s = O - 0.6 * rng
    sig.append(dict(strategy="5 BTC Williams short", market="BTCUSD", side="SELL", order="SELL STOP" if trend == -1 else "none today",
                    entry=round(lv_s, 2) if trend == -1 else None, stop=None, stop_note="tested rule has no stop: exit at the day's close",
                    exit="close at 00:00 UTC (04:00 UAE)", lot=lot, typical_day_move=money(rng * lot), valid_until=t2(next_close), active=trend == -1,
                    why="only when yesterday's close %.0f is below its 50-day average %.0f" % (k[4], s50)))
    # BTC weekly Williams (Monday-Sunday UTC weeks)
    td = dt.date.fromisoformat(today[0]); monday = td - dt.timedelta(days=td.weekday())
    wk = [b for b in B if dt.date.fromisoformat(b[0]) >= monday]
    prev = [b for b in B if monday - dt.timedelta(days=7) <= dt.date.fromisoformat(b[0]) < monday]
    if len(prev) == 7 and wk:
        wl = wk[0][1] + 0.6 * (max(b[2] for b in prev) - min(b[3] for b in prev)); hit = [b for b in wk if b[2] >= wl]
        sunday_close = dt.datetime.combine(monday + dt.timedelta(days=7), dt.time(0, 0), UTC)
        sig.append(dict(strategy="4 BTC weekly Williams", market="BTCUSD", side="BUY", order="HOLD (filled %s)" % hit[0][0] if hit else "BUY STOP",
                        entry=round(max(wl, hit[0][1]) if hit else wl, 2), stop=None, stop_note="tested rule has no stop: exit at Sunday's close",
                        exit="close at Monday 00:00 UTC (04:00 UAE)", lot=lot, valid_until=t2(sunday_close), active=True,
                        why="Monday open %.2f + 0.6 x last week's range" % wk[0][1]))
    # ---------------- coin basket ----------------
    legs = []
    for c in ALTS:
        try:
            A = utc_days(c + "-USD"); a = A[-2]; lvc = A[-1][1] + 0.6 * (a[2] - a[3])
            legs.append(dict(coin=c + "USD", buy_stop=round(lvc, 6 if lvc < 1 else 4), usd=100, units=round(100 / lvc, 6), filled=A[-1][2] >= lvc))
        except Exception as e:
            legs.append(dict(coin=c + "USD", error=str(e)[:60]))
    sig.append(dict(strategy="6 Coin Williams basket", market="10 alt coins", side="BUY", order="BUY STOP each", legs=legs,
                    exit="close all at 00:00 UTC (04:00 UAE)", stop=None, stop_note="tested rule has no stop", size="$100 per coin (Exness alt lots unverified)",
                    valid_until=t2(next_close), active=True))
    # ---------------- ETH London breakout ----------------
    H = [(dt.datetime.fromtimestamp(t, UTC), o, h, l, c) for t, o, h, l, c in chart("ETH-USD", "5d", "60m")]
    todays = [x for x in H if x[0].date() == now.date() and x[0].minute == 0]
    rng_bars = [x for x in todays if x[0].hour < 8]
    E = utc_days("ETH-USD"); ec = [b[4] for b in E[:-1]]; etrend = 1 if ec[-1] > sma(ec, 50) else -1
    lot_e = 0.2; out23 = dt.datetime.combine(now.date(), dt.time(23, 0), UTC)
    if len(rng_bars) == 8:
        hi, lo = max(x[2] for x in rng_bars), min(x[3] for x in rng_bars)
        entry, stop = (hi, lo) if etrend == 1 else (lo, hi)
        sig.append(dict(strategy="7 ETH London breakout", market="ETHUSD", side="BUY" if etrend == 1 else "SELL",
                        order="BUY STOP" if etrend == 1 else "SELL STOP", entry=round(entry, 2), stop=round(stop, 2), exit="close at 23:00 UTC (03:00 UAE)",
                        lot=lot_e, risk_to_stop=money(abs(entry - stop) * lot_e + 0.0008 * entry * lot_e),
                        place_between={"from": t2(dt.datetime.combine(now.date(), dt.time(8, 0), UTC)), "to": t2(dt.datetime.combine(now.date(), dt.time(20, 0), UTC))},
                        valid_until=t2(dt.datetime.combine(now.date(), dt.time(20, 0), UTC)), active=now.hour < 20,
                        why="00:00-08:00 UTC range %.2f-%.2f; trend %s" % (lo, hi, "up" if etrend == 1 else "down")))
    else:
        sig.append(dict(strategy="7 ETH London breakout", market="ETHUSD", order="pending", active=False,
                        why="range forming (%d of 8 hours); levels at 08:05 UTC (12:05 UAE)" % len(rng_bars)))
    # ---------------- USTEC IBS (at the US cash close) ----------------
    Q = chart("QQQ", "3mo", "1d"); N = chart("^NDX", "5d", "1d"); ratio = N[-1][4] / Q[-1][4]
    qd = [(dt.datetime.fromtimestamp(t, NY).date().isoformat(), o, h, l, c) for t, o, h, l, c in Q]
    ny_now = now.astimezone(NY); closed = ny_now.time() >= dt.time(16, 0) or ny_now.weekday() >= 5
    hist = qd if (closed or qd[-1][0] != ny_now.date().isoformat()) else qd[:-1]
    pos = 0
    for i in range(1, len(hist)):
        d, o, h, l, c = hist[i]; ib = (c - l) / (h - l) if h > l else .5
        if pos and c > hist[i-1][4]: pos = 0
        elif not pos and ib < .2: pos = 1
    last = hist[-1]; ib = (last[4] - last[3]) / (last[2] - last[3]) if last[2] > last[3] else .5
    # Dec 4 fix: the paper ledger (ibs_paper/ledger.csv, 5-min bars at 16:10 NY) is the record. Where it has the same session, use its IBS and position,
    # so the signal page and the ledger never disagree on borderline days (Dec 4: daily-chart IBS 0.20 vs ledger 0.21).
    try:
        import csv as _csv
        _rows = list(_csv.DictReader(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ibs_paper", "ledger.csv"))))
        _r = [x for x in _rows if x["date"] == last[0]]
        if _r: ib = float(_r[-1]["ibs"]); pos = int(float(_r[-1]["pos_after"] or 0))
    except Exception:
        pass
    place_ny = dt.datetime.combine(ny_now.date() if not closed or ny_now.time() < dt.time(16, 10) else ny_now.date(), dt.time(16, 10), NY)
    nq = dict(strategy="3 USTEC IBS", market="USTEC", lot=0.05, exit="sell at the first US close above the previous close (at ~16:10 New York)",
              stop=None, stop_note="tested rule has no stop", one_point=money(0.05))
    if not closed and qd[-1][0] == ny_now.date().isoformat():
        d, o, h, l, c = qd[-1]
        nq.update(order="check at the close", active=False, place_at=t2(place_ny.astimezone(UTC)),
                  why="today so far: high %.0f, low %.0f (USTEC); BUY at the close only if it closes below %.0f (IBS < 0.2)" % (
                      h * ratio, l * ratio, (l + 0.2 * (h - l)) * ratio), holding=bool(pos))
    elif pos:
        prev_close = hist[-1][4] * ratio
        nq.update(order="HOLD", side="BUY", active=True, why="in a trade since IBS %.2f; sell at the first close above %.0f" % (ib, prev_close))
    elif ib < .2:
        nq.update(order="BUY at market now", side="BUY", entry=round(last[4] * ratio, 1), active=True, place_at=t2(place_ny.astimezone(UTC)),
                  why="today's IBS %.2f < 0.2: buy at ~16:10 New York (01:10 UAE in US winter)" % ib)
    else:
        nq.update(order="none today", active=False, why="today's IBS %.2f is not below 0.2" % ib)
    sig.append(nq)
    # Dec 1 2026 frozen re-check (research b35): these two failed and are shown for information only, not to trade.
    FAILED = {"5 BTC Williams short": "failed Dec 1 re-check: on real Binance bars t 1.4 (it only passed on Yahoo's smoothed bars)",
              "7 ETH London breakout": "failed Dec 1 re-check: same rule on 23 other coins is a coin flip (12 of 23 positive)",
              "6 Coin Williams basket": "failed Dec 1 re-check on Binance bars: since 2024 t 0.8, worst drop -$583 at $100 a coin"}
    for x in sig:
        if x["strategy"] in FAILED:
            x.update(order="WATCH ONLY (%s)" % x.get("order", ""), active=False, failed_recheck=FAILED[x["strategy"]])
        if x["strategy"] == "1 BTC Williams breakout":
            x["caution"] = "Dec 1 re-check on Binance bars: still passes (t 5.2); worst drop at 0.01 lot is -$274 at BTC $60.6k, it goes over $300 if BTC is above ~$66k"
    out = dict(generated=t2(now), account={"aed": 10000, "usd": round(10000 / AED)}, signals=sorted(sig, key=lambda s: s["strategy"]),
               notes=notes + ["Paper first. Nothing here is guaranteed: the 5 live rules win on 50-75% of trades and earn over months, not every day.",
                              "Exness ETH and alt-coin lot sizes and spreads are unverified; check them in MT5 before trading them."])
    json.dump(out, open(OUT, "w"), indent=1)
    for s in out["signals"]:
        print("%-26s %-12s %s %s" % (s["strategy"], s.get("order", ""), s.get("entry", ""), "ACTIVE" if s.get("active") else ""))

if __name__ == "__main__":
    main()
