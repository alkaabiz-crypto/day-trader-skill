#!/usr/bin/env python3
"""Check that US500_IBS_DCA_EA.mq5 trades like the paper book US500 in dca_ibs_paper.py.

MetaEditor runs only on Windows, so this file ports the EA's Step() logic line by line to Python
(state kept the way the EA keeps it: open positions + DEC/ATR/EDATE/KILL) and walks it over the
same 5-minute bars the paper script uses, bar by bar. It then compares baskets with the paper engine.

  python3 ea_mirror_check.py /path/to/dca_ibs_paper.py

Run A: EA sessions from SPY (as the paper) -> must match the paper basket for basket.
Run B: EA sessions from ES futures (closest to what the Exness US500 CFD itself shows) -> shows how
       much the signal source alone changes the days.
"""
import datetime as dt
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location("paper", sys.argv[1] if len(sys.argv) > 1 else "dca_ibs_paper.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
B = P.BOOKS["US500"]
LOTS = [0.38, 0.57, 0.85]           # EA inputs InpLot1..3 (paper: 0.38, round(x1.5) chained)
T = dt.time


def sessions(bars):
    """EA BuildSessions(): 9:30-16:00 NY, 70+ bars, TR with previous valid close, 14-mean ATR."""
    S = {}
    for t, o, h, l, c in bars:
        if T(9, 30) <= t.time() < T(16, 0):
            s = S.setdefault(t.date(), dict(h=h, l=l, n=0))
            s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1
    out, tr = [], []
    for d in sorted(S):
        s = S[d]
        if s["n"] < 70:
            continue
        pc = out[-1]["c"] if out else s["c"]
        tr.append(max(s["h"] - s["l"], abs(s["h"] - pc), abs(s["l"] - pc)))
        out.append(dict(d=d, h=s["h"], l=s["l"], c=s["c"], atr=sum(tr[-14:]) / 14 if len(tr) >= 14 else 0.0,
                        ibs=(s["c"] - s["l"]) / (s["h"] - s["l"]) if s["h"] > s["l"] else 0.5))
    return out


def ea_run(path, ses, start):
    """Step() at 5-minute granularity. Ask = mid + spread, fills + slip, exits - slip (paper cost model)."""
    sp, sl_ = B["spread"], B["slip"]
    idx = {s["d"]: i for i, s in enumerate(ses)}
    pos = []                         # (price, lot)
    st = dict(DEC=None, ATR=0.0, EDATE=None, KILL=False)
    eq = peak = 0.0
    worst = 0.0
    trades = []

    def done(now):                   # sessions the EA can see at time `now` (completed only)
        return lambda d: d < now.date() or (d == now.date() and now.time() >= T(16, 0))

    def close(px, why, t):
        nonlocal eq, peak, pos, worst
        tl = sum(q for _, q in pos); avg = sum(p * q for p, q in pos) / tl
        pnl = tl * (px - avg)
        if peak - (eq + worst) >= P.KILL: st["KILL"] = True
        eq += pnl; peak = max(peak, eq)
        if peak - eq >= P.KILL: st["KILL"] = True
        trades.append(dict(date=st["EDATE"].isoformat(), orders=len(pos), why=why, pnl=round(pnl, 2), exit=t.strftime("%m-%d %H:%M")))
        pos = []; worst = 0.0

    for t, o, h, l, c in path:
        today, hm = t.date(), t.time()
        if not (T(9, 30) <= hm < T(16, 0)):      # same bad-tick clip as the paper (Yahoo data only; the EA sees real ticks)
            A0 = st["ATR"] or 1.0
            h = min(h, max(o, c) + 0.25 * A0); l = max(l, min(o, c) - 0.25 * A0)
        vis = done(t)
        if pos:
            A = st["ATR"]; first = pos[0][0]
            ei = idx[st["EDATE"]]
            xd = None
            for j in range(ei + 1, min(ei + B.get("maxS", 10) + 1, len(ses))):
                if ses[j]["c"] > ses[j - 1]["c"] or j == ei + 10:
                    xd = ses[j]["d"]; break
            if xd and vis(xd):                   # 16:00 NY on the exit session: first bar at/after it
                close(o - sl_, "IBS exit", t)
            else:
                n0 = len(pos)
                while len(pos) < 3:
                    lvl = pos[-1][0] - B["step"] * A * B["g"] ** (len(pos) - 1)
                    if l + sp > lvl: break
                    pos.append((min(lvl, o + sp) + sl_, LOTS[len(pos)]))
                tl = sum(q for _, q in pos); avg = sum(p * q for p, q in pos) / tl
                stop = first - B["sl"] * A
                worst = min(worst, tl * (max(l, stop) - sl_ - avg))
                if l <= stop:
                    close(min(stop, o) - sl_, "basket stop", t)
                elif len(pos) == n0 and h >= avg + B["tp"] * A:
                    close(max(avg + B["tp"] * A, o) - sl_, "take profit", t)
        # entry decision (DEC once per NY day at/after 16:10)
        if hm >= T(16, 10) and st["DEC"] != today:
            st["DEC"] = today
            if pos or today not in idx or not vis(today):
                continue
            s = ses[idx[today]]
            if s["atr"] > 0 and s["ibs"] < 0.2 and today.isoformat() >= start and not st["KILL"]:
                st["ATR"], st["EDATE"] = s["atr"], today
                pos = [(o + sp + sl_, LOTS[0])]
                # same bar: paper checks adds/stop/TP on the entry bar too
                A = st["ATR"]; first = pos[0][0]; n0 = 1
                while len(pos) < 3:
                    lvl = pos[-1][0] - B["step"] * A * B["g"] ** (len(pos) - 1)
                    if l + sp > lvl: break
                    pos.append((min(lvl, o + sp) + sl_, LOTS[len(pos)]))
                tl = sum(q for _, q in pos); avg = sum(p * q for p, q in pos) / tl
                stop = first - B["sl"] * A
                worst = min(worst, tl * (max(l, stop) - sl_ - avg))
                if l <= stop: close(min(stop, o) - sl_, "basket stop", t)
                elif len(pos) == n0 and h >= avg + B["tp"] * A: close(max(avg + B["tp"] * A, o) - sl_, "take profit", t)
    return trades, pos


def main():
    start = "2000-01-01"
    P.START = start
    cache, raw = {}, P.scaled          # download once so both engines see the very same bars
    P.scaled = lambda sym, idx: cache.setdefault(sym, raw(sym, idx))
    paper = P.run_book("US500", B)["trades"]
    path = P.scaled(B["etf"], B["idx"])
    spy = P.scaled(B["sig"], B["idx"])
    A, _ = ea_run(path, sessions(spy), start)
    Bt, _ = ea_run(path, sessions(path), start)
    pk = {(t["date"], t["orders"], t["why"], round(t["pnl_usd"], 2)) for t in paper}
    ak = {(t["date"], t["orders"], t["why"], t["pnl"]) for t in A}
    print("Paper engine baskets: %d, net $%+.2f" % (len(paper), sum(t["pnl_usd"] for t in paper)))
    print("EA port, SPY sessions (run A): %d, net $%+.2f -> identical baskets: %d, only paper: %d, only EA: %d"
          % (len(A), sum(t["pnl"] for t in A), len(pk & ak), len(pk - ak), len(ak - pk)))
    for k in sorted(pk ^ ak):
        print("   differs:", k, "paper" if k in pk else "EA")
    pd = {t["date"] for t in paper}; bd = {t["date"] for t in Bt}
    print("EA port, futures sessions (run B, like the CFD): %d baskets, net $%+.2f, %d of the paper's %d signal days shared"
          % (len(Bt), sum(t["pnl"] for t in Bt), len(pd & bd), len(pd)))
    print("   only paper:", sorted(pd - bd), " only CFD-style:", sorted(bd - pd))
    for t in A:
        print("  ", t)


if __name__ == "__main__":
    main()
