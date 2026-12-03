#!/usr/bin/env python3
"""Set C mirror check (day-trader-skill). Two independent replays on the same audited data, then a trade-by-trade comparison.

REFERENCE = the day-trader-skill rule code:
  US500_DN3_UP : mix_paper/robust_rules.py plan('DN3_UP') on research-style daily bars (1-min 09:30-16:00 NY, < 60% bars dropped),
                 entry = open of the first 1-min bar at/after 16:10 NY, exit = open of the first bar at/after 16:00 NY (robust_rules docstring).
  BTC_WKND_RSI2: paper_bots/crypto_weekend.run() itself, with its Binance download swapped for the local Binance files.
  MONTHEND_FIX : fixflow_paper.py rule (r from the month's 09:30 opens, 15:00 -> 16:00 London, 7 pairs) on histdata 1-min opens.
EA PORT = a line-by-line Python port of SetC_EA.mq5 (its own DST functions, holiday list, M5 session builder, H1 RSI2/ATR, global-variable
  state machine), stepped bar by bar as the EA would see ticks (server time = GMT+0 = Exness).
Data: histdata 1-min (Athens-7h -> UTC, audited by audit.py), Binance BTCUSDT 1d/1h/5m (UTC). Costs = the research's Exness costs.
"""
import os, sys, math, bisect, importlib.util, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); D = DATA = os.path.join(HERE, "..", "data")
DTS = os.environ.get("DTS", "/mnt/project-files/day-trader-skill-research")
UTC = dt.timezone.utc; NYZ = ZoneInfo("America/New_York"); LONZ = ZoneInfo("Europe/London")
def imp(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
OUT = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.append(s)

# ======================= EA port: time functions (literal port of the MQL5) =======================
def Day(t): return t - t % 86400
def HHMM(t): g = time_struct(t); return g.tm_hour * 100 + g.tm_min
def time_struct(t): import time; return time.gmtime(t)
def MakeDate(y, mo, d): return int(dt.datetime(y, mo, d, tzinfo=UTC).timestamp())
def dow(t): return (time_struct(t).tm_wday + 1) % 7          # MQL: Sunday = 0
def NthSunday(y, mon, nth): t = MakeDate(y, mon, 1); return t + ((7 - dow(t)) % 7 + 7 * (nth - 1)) * 86400
def LastSunday(y, mon):
    e = (MakeDate(y + 1, 1, 1) if mon == 12 else MakeDate(y, mon + 1, 1)) - 86400; return e - dow(e) * 86400
def NYOffset(u): y = time_struct(u).tm_year; return -4 if NthSunday(y, 3, 2) + 7 * 3600 <= u < NthSunday(y, 11, 1) + 6 * 3600 else -5
def LonOffset(u): y = time_struct(u).tm_year; return 1 if LastSunday(y, 3) + 3600 <= u < LastSunday(y, 10) + 3600 else 0
SRV = 0
def ToUTC(s): return s - SRV * 3600
def ToNY(s): u = ToUTC(s); return u + NYOffset(u) * 3600
def ToLon(s): u = ToUTC(s); return u + LonOffset(u) * 3600
HOL = set()
src = open(os.path.join(HERE, "..", "SetC_EA.mq5")).read()
blk = src[src.index("int HOL[] = {") + 13: src.index("};", src.index("int HOL[] = {"))]
HOL = {int(x) for x in blk.replace("\n", "").replace(" ", "").split(",") if x}
def USTradingDay(d):
    if dow(d) in (0, 6): return False
    g = time_struct(d); return g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday not in HOL
def LastUSTradingDayOfMonth(d):
    if not USTradingDay(d): return False
    m = time_struct(d).tm_mon; x = d + 86400
    while True:
        if time_struct(x).tm_mon != m: return True
        if USTradingDay(x): return False
        x += 86400

def check_time_functions():
    bad = 0
    for h in range(0, 7 * 366 * 24):
        u = MakeDate(2024, 1, 1) + h * 3600
        a = dt.datetime.fromtimestamp(u, UTC)
        if NYOffset(u) * 3600 != a.astimezone(NYZ).utcoffset().total_seconds(): bad += 1
        if LonOffset(u) * 3600 != a.astimezone(LONZ).utcoffset().total_seconds(): bad += 1
    say(f"EA time functions vs official tz database, every hour 2024-2030: {bad} differences (New York and London)")
    return bad == 0

# ======================= data =======================
def m1(sym): return pd.read_pickle(os.path.join(D, f"{sym}.pkl"))
def to_m5(df):
    g = df.resample("5min", label="left", closed="left").agg({"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
    return g

# ======================= 1) US500_DN3_UP =======================
SPR_US, SLP_US, LOT_US = 0.40, 0.10, 0.14
def us_reference(spx):
    rr = imp("robust_rules", os.path.join(DTS, "mix_paper", "robust_rules.py"))
    ny = spx.index.tz_convert(NYZ); hm = ny.hour * 100 + ny.minute; m = (hm >= 930) & (hm < 1600)
    g = spx[m].assign(day=ny[m].date).groupby("day").agg(c=("c", "last"), n=("c", "size"))
    g = g[g.n >= 0.6 * 390]
    days = list(g.index); c = list(g.c)
    plan, F = rr.plan("DN3_UP", c, 200)
    ts = spx.index.as_unit("s").asi8; o = spx.o.values; trades = []
    def first_at(d, hhmm):
        t = int(dt.datetime.combine(d, dt.time(hhmm // 100, hhmm % 100), NYZ).timestamp()); i = bisect.bisect_left(ts, t); return i
    for k, j in plan:
        if j is None: continue
        i = first_at(days[k], 1610); x = first_at(days[j], 1600)
        if x >= len(ts): continue
        px = o[i] + SPR_US + SLP_US; ex = o[x] - SLP_US
        trades.append(dict(entry=int(ts[i]), exit=int(ts[x]), side=1, pnl=round((ex - px) * LOT_US, 2)))
    return trades, days[200]

def us_ea_port(spx, start_day):
    m5 = to_m5(spx); T = m5.index.as_unit("s").asi8; O = m5.o.values; C = m5.c.values
    # per NY day: number of 09:30-16:00 M5 bars, last close, first open (BuildSessions)
    NYt = np.array([ToNY(t) for t in T]); dd = NYt - NYt % 86400; hm = np.array([HHMM(t) for t in NYt])
    inses = (hm >= 930) & (hm < 1600)
    days = {}
    for t, d, ins, o, c in zip(T, dd, inses, O, C):
        if not ins: continue
        e = days.setdefault(d, [0, 0.0, o, t]); e[0] += 1; e[1] = c; e[3] = t
    dkeys = sorted(days)
    st = dict(EDATE=0, DEC=0); pos = None; trades = []
    for i, now in enumerate(T):
        ny = ToNY(now); today = Day(ny); h = HHMM(ny)
        # BuildSessions: full sessions completed before now (today only once its 15:55 bar has closed, i.e. NY >= 16:00)
        k = bisect.bisect_right(dkeys, today)
        sD = [d for d in dkeys[max(0, k - 40):k] if days[d][0] >= 47 and not (d == today and (h < 1600 or days[d][3] + 300 > now))]
        sC = [days[d][1] for d in sD]
        def SI(d):
            for q in range(len(sD) - 1, -1, -1):
                if sD[q] == d: return q
            return -1
        if pos:
            ei = SI(st["EDATE"])
            if ei >= 0:
                for j in range(ei + 1, min(len(sD), ei + 10 + 1)):
                    if sC[j] > sC[j - 1] or j == ei + 10:
                        ex = O[i] - SLP_US; trades.append(dict(entry=pos[0], exit=int(now), side=1, pnl=round((ex - pos[1]) * LOT_US, 2))); pos = None; st["EDATE"] = 0; break
        if h >= 1610 and st["DEC"] != today:
            if pos: st["DEC"] = today; continue
            si = SI(today)
            if h > 1655: st["DEC"] = today; continue
            if si < 0:
                if h >= 1615: st["DEC"] = today
                continue
            sig = si >= 3 and all(sC[si - q] < sC[si - q - 1] for q in range(3))
            if not sig or today < start_day: st["DEC"] = today; continue
            pos = (int(now), O[i] + SPR_US + SLP_US); st["EDATE"] = today; st["DEC"] = today
    return trades

# ======================= 2) BTC_WKND_RSI2 =======================
def btc_reference(start):
    A = {iv: np.load(os.path.join(D, f"BTC_{iv}.npy")) for iv in ("1d", "1h", "5m")}
    cw = imp("crypto_weekend", os.path.join(DTS, "paper_bots", "crypto_weekend.py"))
    def bget(sym, iv, start_ms, n):
        a = A[iv]; return [tuple([int(x[0])] + [float(v) for v in x[1:]]) for x in a if x[0] * 1000 >= start_ms]
    cw.mp.bget = bget
    T, op = cw.run(start, "BTC_WKND_RSI2")
    out = []
    for t in T:
        e = int(dt.datetime.strptime(t["date"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=UTC).timestamp())
        x = int(dt.datetime.strptime(t["exit_time"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=UTC).timestamp())
        out.append(dict(entry=e, exit=x, side=1 if t["side"] == "long" else -1, pnl=t["pnl_usd"], why=t["why"], orders=t["orders"]))
    return out

def btc_ea_port(start):
    H = np.load(os.path.join(DATA, "BTC_1h.npy")); P = np.load(os.path.join(DATA, "BTC_5m.npy"))
    SPR, SLP, LOT, STEP, TP, SL, MAXB = 0.8e-4, 0.5e-4, 0.01, 0.75, 0.1, 1.0, 24
    Ht = H[:, 0].astype(np.int64); Hc = H[:, 4]
    # RSI2 exactly as the EA (same recursion; the EA recomputes over 700 bars, which converges to the same numbers)
    R = np.empty(len(Hc)); u = v = 0.0
    for i in range(len(Hc)):
        d = Hc[i] - Hc[i - 1] if i else 0.0; u += 0.5 * (max(d, 0) - u); v += 0.5 * (max(-d, 0) - v); R[i] = 100 - 100 / (1 + u / v) if v > 0 else 50
    def DailyATR(n, dUTC):   # days from the H1 bars [0, n), 14-day ATR ending yesterday
        lo = max(0, n - 700); dd = [];
        for i in range(lo, n):
            d = Day(ToUTC(int(Ht[i])))
            if d >= dUTC: break
            if not dd or dd[-1][0] != d: dd.append([d, H[i, 2], H[i, 3], H[i, 4]])
            else: dd[-1][1] = max(dd[-1][1], H[i, 2]); dd[-1][2] = min(dd[-1][2], H[i, 3]); dd[-1][3] = H[i, 4]
        k = len(dd) - 1
        if k < 15 or dd[k][0] != dUTC - 86400: return 0
        return sum(max(dd[j][1] - dd[j][2], abs(dd[j][1] - dd[j - 1][3]), abs(dd[j][2] - dd[j - 1][3])) for j in range(k - 13, k + 1)) / 14
    t0 = int(dt.datetime.fromisoformat(start).replace(tzinfo=UTC).timestamp())
    g = dict(LAST=0, FREE=0, TE=0, D=0, A=0); fills = []; trades = []; nH = 0; worst = 0
    def close(now, px, why):
        nonlocal fills
        D = g["D"]; tl = LOT * len(fills); avg = sum(fills) / len(fills)
        trades.append(dict(entry=g["TE"], exit=int(now), side=D, pnl=round(tl * D * (px - avg), 2), why=why, orders=len(fills))); fills = []; g["FREE"] = int(now)
    for b in range(len(P)):
        now, o, h, l, c = int(P[b, 0]), P[b, 1], P[b, 2], P[b, 3], P[b, 4]
        if now < t0 - 86400 * 30: continue
        while nH < len(Ht) and Ht[nH] + 3600 <= now: nH += 1          # completed H1 bars
        if nH < 400: continue
        te = int(Ht[nH - 1]) + 3600
        if te != g["LAST"]:
            g["LAST"] = te
            if fills:
                for q in range(max(0, nH - 30), nH):
                    cq = int(Ht[q]) + 3600
                    if cq <= g["TE"]: continue
                    nb = (cq - g["TE"]) // 3600
                    if (g["D"] > 0 and R[q] > 50) or (g["D"] < 0 and R[q] < 50) or nb >= MAXB:
                        close(now, (o - SLP * o) if g["D"] > 0 else (o + SPR * o + SLP * o), "rule exit"); g["FREE"] = cq; break
            wk = dow(ToUTC(te)) in (6, 0); Dd = 1 if R[nH - 1] < 5 else (-1 if R[nH - 1] > 95 else 0)
            if not fills and wk and Dd and te >= t0 and te >= g["FREE"]:
                A = DailyATR(nH, Day(ToUTC(te)))
                if A > 0:  # entry on the first tick after the bar close (this bar's open)
                    g.update(TE=te, D=Dd, A=A); fills = [o + SPR * o + SLP * o if Dd > 0 else o - SLP * o]
        if fills:  # intrabar: adds, stop, take profit (same thresholds as the EA's tick checks)
            D, A = g["D"], g["A"]; n0 = len(fills)
            while len(fills) < 3:
                lvl = fills[-1] - D * STEP * A
                if D > 0 and l + SPR * l > lvl: break
                if D < 0 and h < lvl: break
                fills.append((min(lvl, o + SPR * o) + SLP * o) if D > 0 else (max(lvl, o) - SLP * o))
            avg = sum(fills) / len(fills); first = fills[0]
            if (D > 0 and l <= first - SL * A) or (D < 0 and h + SPR * h >= first + SL * A):
                close(now, (min(first - SL * A, o) - SLP * o) if D > 0 else (max(first + SL * A, o + SPR * o) + SLP * o), "basket stop"); continue
            if len(fills) == n0 and ((D > 0 and h >= avg + TP * A) or (D < 0 and l + SPR * l <= avg - TP * A)):
                close(now, (max(avg + TP * A, o) - SLP * o) if D > 0 else (min(avg - TP * A, o + SPR * o) + SLP * o), "take profit")
    return trades

# ======================= 3) MONTHEND_FIX =======================
PAIRS = {"EURUSD": (1, 100000, 0.00012, 0.00002), "GBPUSD": (1, 100000, 0.00015, 0.00002), "AUDUSD": (1, 100000, 0.00018, 0.00002),
         "NZDUSD": (1, 100000, 0.00022, 0.00002), "USDJPY": (-1, None, 0.013, 0.002), "USDCAD": (-1, None, 0.00022, 0.00002), "USDCHF": (-1, None, 0.00020, 0.00002)}
def fx_leg(df, t0, t1):
    ts = df.index.as_unit("s").asi8; i0 = bisect.bisect_left(ts, t0); i1 = bisect.bisect_left(ts, t1)
    if i1 >= len(ts) or ts[i0] - t0 > 120 or ts[i1] - t1 > 120: return None
    return df.o.values[i0], df.o.values[i1]
def fx_pnl(FX, d, r):
    t0 = int(dt.datetime.combine(d, dt.time(15, 0), LONZ).timestamp()); t1 = t0 + 3600; tot = 0.0; n = 0
    for p, (sgn, V, sp, sl) in PAIRS.items():
        lg = fx_leg(FX[p], t0, t1)
        if lg is None: continue
        o0, o1 = lg; v = (V or 100000 / o1) * 0.01; dr = (1 if r > 0 else -1) * sgn
        tot += (dr * (o1 - o0) - sp - 2 * sl) * v; n += 1
    return t0, t1, round(tot, 2), n
def fx_reference(spx, FX, start):
    ny = spx.index.tz_convert(NYZ); hm = ny.hour * 100 + ny.minute; m = (hm >= 930) & (hm < 1600)
    g = spx[m].assign(day=ny[m].date).groupby("day").agg(o=("o", "first"))
    days = list(g.index); out = []; ev = []
    for i in range(len(days) - 1):
        d = days[i]
        if days[i + 1].month != d.month and d >= start:
            first = next(g.o[x] for x in days if x.year == d.year and x.month == d.month)
            r = g.o[d] / first - 1; ev.append((d, r))
            if abs(r) > 0.03:
                t0, t1, p, n = fx_pnl(FX, d, r); out.append(dict(entry=t0, exit=t1, side=1 if r > 0 else -1, pnl=p, legs=n, r=round(r * 100, 2)))
    return out, ev
def fx_ea_port(spx, FX, start):
    m5 = to_m5(spx); T = m5.index.as_unit("s").asi8; O = m5.o.values
    aO = {}
    for t, o in zip(T, O):
        ny = ToNY(int(t)); h = HHMM(ny)
        if 930 <= h < 1600: aO.setdefault(Day(ny), o)          # first 09:30-16:00 bar open of each NY day
    out = []; ev = []
    d0 = MakeDate(start.year, start.month, start.day); last = int(T[-1])
    for d in range(d0, last, 86400):
        now = d + 15 * 3600; now -= LonOffset(now) * 3600         # 15:00 London of that date (server = UTC)
        today = Day(ToNY(now))
        if not LastUSTradingDayOfMonth(today): continue
        g = time_struct(today); ks = [x for x in sorted(aO) if time_struct(x).tm_year == g.tm_year and time_struct(x).tm_mon == g.tm_mon and x <= today]
        if not ks or today not in aO: continue
        r = aO[today] / aO[ks[0]] - 1; ev.append((dt.datetime.fromtimestamp(today, UTC).date(), r))
        if abs(r) * 100 <= 3.0: continue
        dd = dt.datetime.fromtimestamp(today, UTC).date(); t0, t1, p, n = fx_pnl(FX, dd, r)
        assert t0 == now, (t0, now)
        out.append(dict(entry=now, exit=now + 3600, side=1 if r > 0 else -1, pnl=p, legs=n, r=round(r * 100, 2)))
    return out, ev

# ======================= compare =======================
def fmt(t): return dt.datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d %H:%M")
def compare(name, A, B, tol=0.011):
    ka = {(a["entry"], a["side"]): a for a in A}; kb = {(b["entry"], b["side"]): b for b in B}
    both = set(ka) & set(kb); same = [k for k in both if ka[k]["exit"] == kb[k]["exit"] and abs(ka[k]["pnl"] - kb[k]["pnl"]) <= tol]
    say(f"{name}: reference {len(A)} trades, EA port {len(B)} trades, identical entry+exit+P&L {len(same)}")
    quirk = set()
    for k in sorted(set(ka) - set(kb)):
        prev = [a for a in A if a["exit"] == k[0] and a["entry"] < k[0] and a.get("why") in ("take profit", "basket stop")]
        note = ""
        if prev:
            quirk.add(k); note = " <- paper-code quirk: opened while the previous basket was still open (it closed later inside that same 5-min bar); the EA keeps one basket at a time, as the rule says"
        say(f"   only in reference: entry {fmt(k[0])} UTC side {k[1]} exit {fmt(ka[k]['exit'])} pnl {ka[k]['pnl']}{note}")
    for k in sorted(set(kb) - set(ka))[:8]: say(f"   only in EA port  : entry {fmt(k[0])} UTC side {k[1]} exit {fmt(kb[k]['exit'])} pnl {kb[k]['pnl']}")
    for k in sorted(both - set(same))[:8]: say(f"   differs: entry {fmt(k[0])} exit ref {fmt(ka[k]['exit'])} / EA {fmt(kb[k]['exit'])} pnl {ka[k]['pnl']} / {kb[k]['pnl']}")
    if quirk: say(f"   -> {len(same)} of {len(A) - len(quirk)} rule-valid reference trades identical; {len(quirk)} reference-only trades are the paper overlap quirk")
    return len(same) == len(A) - len(quirk) == len(B)
def stats(name, T, t_from, t_to):
    T = [t for t in T if t_from <= t["entry"] < t_to]
    if not T: say(f"   {name}: no trades"); return
    yrs = (t_to - t_from) / (365.25 * 86400); p = np.array([t["pnl"] for t in sorted(T, key=lambda x: x["exit"])]); eq = np.cumsum(p)
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    say(f"   {name}: {len(T)} trades, ${p.sum():+.0f} total, ${p.sum() / yrs:+.0f}/yr, won {np.mean(p > 0) * 100:.0f}%, worst closed-trade drop ${dd:.0f}")

if __name__ == "__main__":
    ok = check_time_functions()
    say("Data check: see audit.txt (must say ALL DATA CHECKS PASSED)")
    spx = m1("SPXUSD")
    ref, d200 = us_reference(spx)
    start_day = MakeDate(d200.year, d200.month, d200.day)
    ea = us_ea_port(spx, start_day)
    say(f"\nUS500_DN3_UP from {d200} (first day with 200 sessions of history, as the research requires) to 2026-11-13")
    ok &= compare("US500_DN3_UP", ref, ea)
    bstart = "2024-02-01"
    try:
        rb = btc_reference(bstart); eb = btc_ea_port(bstart)
        say(f"\nBTC_WKND_RSI2 {bstart} to 2026-12-02"); ok &= compare("BTC_WKND_RSI2", rb, eb)
    except FileNotFoundError as e:
        rb = eb = []; say("BTC 5m data missing:", e); ok = False
    FX = {p: m1(p) for p in PAIRS}
    fs = dt.date(2024, 1, 2)
    rf, evr = fx_reference(spx, FX, fs); ef, eve = fx_ea_port(spx, FX, fs)
    say(f"\nMONTHEND_FIX {fs} to 2026-10-30 (month-end days checked: reference {len(evr)}, EA port {len(eve)})")
    say("   month-end days agree:", [str(a[0]) for a in evr] == [str(b[0]) for b in eve], "| r agrees:", all(abs(a[1] - b[1]) < 1e-12 for a, b in zip(evr, eve)))
    ok &= compare("MONTHEND_FIX", rf, ef)
    for t in ef: say(f"   {fmt(t['entry'])} UTC  S&P month {t['r']:+.2f}%  USD {'weaker' if t['side'] > 0 else 'stronger'}  {t['legs']} legs  ${t['pnl']:+.2f}")
    a = int(dt.datetime(2024, 1, 1, tzinfo=UTC).timestamp()); b = int(dt.datetime(2026, 11, 14, tzinfo=UTC).timestamp())
    say("\nResults of the EA port on 2024-01 to 2026-11 (Exness costs, min lots; same data as above):")
    stats("US500_DN3_UP (from " + str(d200) + ")", ea, start_day, b); stats("BTC_WKND_RSI2 (from 2024-02)", eb, int(dt.datetime(2024, 2, 1, tzinfo=UTC).timestamp()), b + 19 * 86400)
    stats("MONTHEND_FIX", ef, a, b)
    say("\nMIRROR CHECK PASSED: the EA logic gives the same trades as the reference rules" if ok else "\nMIRROR CHECK: DIFFERENCES FOUND (see above)")
    open(os.path.join(HERE, "..", "mirror_check_result.txt"), "w").write("\n".join(OUT) + "\n")
