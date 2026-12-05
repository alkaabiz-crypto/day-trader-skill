"""day-trader-skill $1,000 combined paper ledgers (Dec 4 2026, research/exit_study_dec4/README.md "$1k mix" v2). PAPER ONLY.
Each mix only COMBINES the ledgers that run_all.py already replays for its legs (no new trade logic), from START, into one $1,000 account, kill at a $400 drop.
US500 SLOT: one US500 position at a time. Legs are listed in priority order; a leg's trade is taken only if it enters (signal day 16:10 NY) after the
previous slot trade exited; on the same day the earlier-listed leg wins.
DTS_MIX_1K   = US500 slot [US500_TRDN3 > US500_DN3_UP_OX] + BTC_WKND_BAND + MONTHEND_FIX
DTS_MIX_1K_B = US500 slot [US500_TRDN3 > US500_DN3_UP_OX > US500_R_BAND] + BTC_WKND_BAND + MONTHEND_FIX   (more profit, bigger drops)
DTS_DN3_SLOT = ONE slot [US500_DN3_UP > USTEC_DN3_UP], no other legs (Dec 5 run3 B123: 2000-11 $124/yr drop $232 | 2012-23 $57 drop $210 | 2024+ $103 drop $69). SHADOW
DTS_MIX_1K_C = ONE index slot [US500_TRDN3 > US500_DN3_UP_OX > USTEC_OOPS] + BTC_WKND_BAND + MONTHEND_FIX (v3, Dec 4 late: USTEC Oops! only when no
  US500 trade is open; Oops is intraday, keyed at 09:31 NY of its day, out 15:55). Shadow: Oops loses on other indices.
Backtest at Exness min lots (1-min CFD 2012-26, FX 1-min, Binance; SPY daily for 1994-2011, today's prices):
 MIX_1K   2012-19 +$77/yr drop $100 | 2020-23 +$198 drop $69 | 2024+ +$232 drop $63 | US slot SPY 1994-99 +$139 drop $73, 2000-11 +$87 drop $176
 MIX_1K_C 2012-19 +$106/yr drop $100 | 2020-23 +$229 drop $77 | 2024+ +$251 drop $62 | index slot SPY+QQQ 2000-05 drop $215-339
 MIX_1K_B 2012-19 +$112 drop $100 | 2020-23 +$268 drop $106 | 2024+ +$220 drop $138 | US slot SPY 1994-99 +$155 drop $170, 2000-11 +$98 drop $285"""
import os, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("BOTS_ROOT", HERE); GOUT = os.environ.get("GROUPS_OUT", os.path.join(os.path.dirname(HERE), "paper_groups"))
START = "2026-12-04"; KILL = 400.0; CAP = 1000.0
MIXES = {"DTS_MIX_1K": (["US500_TRDN3", "US500_DN3_UP_OX"], [("crypto", "BTC_WKND_BAND"), ("forex", "MONTHEND_FIX")]),
         "DTS_MIX_1K_B": (["US500_TRDN3", "US500_DN3_UP_OX", "US500_R_BAND"], [("crypto", "BTC_WKND_BAND"), ("forex", "MONTHEND_FIX")]),
         "DTS_MIX_1K_C": (["US500_TRDN3", "US500_DN3_UP_OX", "USTEC_OOPS"], [("crypto", "BTC_WKND_BAND"), ("forex", "MONTHEND_FIX")]),
         "DTS_DN3_SLOT": (["US500_DN3_UP", "USTEC_DN3_UP"], [])}  # Dec 5 run3 B123: one DN3 slot, US500 first, USTEC when free. SHADOW
INTRADAY = {"USTEC_OOPS"}  # same-day legs: enter after the 09:30 NY open, out 15:55 NY
def ekey(n, t): return t["entry_time"][:16] if t.get("entry_time") else t["date"] + (" 09:31" if n in INTRADAY else " 16:10")
def led(g, n):
    f = os.path.join(ROOT, g, n, "ledger.json")
    return json.load(open(f)) if os.path.exists(f) else None
def one(name, slot, others):
    T = []; opens = []; errs = []; ev = []
    for pr, n in enumerate(slot):
        s = led("indices", n)
        if s is None: errs.append(n + " ledger missing"); continue
        if s.get("error"): errs.append(n + ": " + str(s["error"])[:60])
        for t in s.get("trades", []):
            if t["date"] >= START: ev.append((ekey(n, t), pr, "T", dict(t, leg=n)))
        if s.get("open") and s["open"]["date"] >= START: ev.append((ekey(n, s["open"]), pr, "O", dict(s["open"], leg=n)))
    last = ""; busy_open = False
    for ent, pr, kind, x in sorted(ev, key=lambda e: (e[0], e[1])):
        if busy_open or ent <= last: continue
        if kind == "T": T.append(x); last = x["exit_time"][:16]
        else: opens.append(x); busy_open = True
    for g, n in others:
        s = led(g, n)
        if s is None: errs.append(n + " ledger missing"); continue
        if s.get("error"): errs.append(n + ": " + str(s["error"])[:60])
        for t in s.get("trades", []):
            if t["date"] >= START and "pnl_usd" in t and t.get("action", "traded") == "traded":
                T.append(dict(t, leg=n, exit_time=t.get("exit_time", t["date"] + " 11:00 NY")))
        if s.get("open") and s["open"].get("date", "") >= START: opens.append(dict(s["open"], leg=n))
    T.sort(key=lambda t: t["exit_time"]); eq = peak = dd = 0.0
    for t in T: dd = max(dd, peak - (eq + min(t.get("worst_usd", t["pnl_usd"]), t["pnl_usd"]))); eq += t["pnl_usd"]; peak = max(peak, eq)
    if opens: dd = max(dd, peak - (eq + sum(min(o.get("worst_usd", 0), o.get("mark_usd", 0)) for o in opens)))
    mark = sum(o.get("mark_usd", 0) for o in opens); st = "STOPPED" if dd >= KILL else "ACTIVE"
    out = dict(bot=name, us500_slot=slot, other_legs=[n for _, n in others], start=START, updated=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
               trades=T, open=opens, pnl_usd=round(eq, 2), open_mark_usd=round(mark, 2), equity=round(CAP + eq + mark, 2), drawdown_usd=round(dd, 2), kill_usd=KILL,
               status=st, error="; ".join(errs) or None, rule=__doc__)
    p = os.path.join(ROOT, "mix1k", name); os.makedirs(p, exist_ok=True); json.dump(out, open(os.path.join(p, "ledger.json"), "w"), indent=1)
    return dict(name=f"{name} ({'index' if any(x.startswith('USTEC') for x in slot) else 'US500'} slot {' > '.join(slot)}{''.join(' + ' + n for _, n in others)})", market=("US500/USTEC" if any(x.startswith("USTEC") for x in slot) else "US500") + (" + BTCUSD + 7 FX" if others else ""), size=("min lots (US500 0.14 + adds, 0.01 BTC, 0.01 x 7 FX)" if others else "min lots (US500 0.14 or USTEC 0.05, one at a time)"),
                status="Stopped" if st == "STOPPED" else "Shadow (combined $1k mix)", today="; ".join(f"{o['leg']} open since {o.get('date')}" for o in opens) or "no trade",
                open="Open" if opens else "Flat", trades=len(T), won=sum(t["pnl_usd"] > 0 for t in T), pnl_usd=round(eq + mark, 2), drawdown_usd=round(dd, 2), kill_usd=KILL)
def main():
    rows = [one(n, *v) for n, v in MIXES.items()]
    os.makedirs(GOUT, exist_ok=True)
    json.dump(dict(group="$1k mix", updated_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), bots=rows), open(os.path.join(GOUT, "mix1k.json"), "w"), indent=1)
    for r in rows: print(r["name"][:12], json.dumps(dict(pnl=r["pnl_usd"], trades=r["trades"], drop=r["drawdown_usd"])))
if __name__ == "__main__": main()
