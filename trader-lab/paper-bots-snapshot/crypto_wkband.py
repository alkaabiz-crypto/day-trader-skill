"""Crypto weekend Bollinger dip bots (BTC_WKND_BAND, ETH_WKND_BAND), day-trader-skill, PAPER ONLY (never places real orders). Added Dec 1 2026.
Source: research/dca_ibs/ROBUST_crypto_cmd.md passer P1, code research/dca_ibs/code/robust_crypto_cmd/ (core.py features/entry, ccore.py prep/wkmask/trades2,
cexact.py go = eng.run single order), variant ('H', ('BB', 2.0), 'trend', ('D', 12, 0), 1, 'wk'). Definitions copied exactly:
- Bars: Binance hourly klines (UTC). Signal at hourly bar k's close: close < SMA20 - 2.0 x SD20 (20-bar mean and SAMPLE std, ddof 1, of hourly closes)
  AND close > SMA200 (200 hourly closes); bar close (bar open + 1 h) on Saturday/Sunday UTC.
- Enter LONG at the open of the first 1-min bar at/after bar k's close (= the bar close). Exit at the open of the first 1-min bar at/after the close of
  hourly bar k + 12 (12 bars later = 12 h when no bars are missing). No stop, no target, no adds.
- One trade at a time: signals before the exit bar are skipped; a signal ON the exit bar's close may re-enter (trades2 busy = j, eng.run e > X - 1).
- Costs (search.MK, $ fixed from the entry open): BTC spread 0.008% + slip 0.005%, ETH 0.015% + 0.01%. Long fill = open + spread + slip, exit = open - slip.
Backtest (Binance 1-min, eng.run, today's price): BTC 0.01 lot $97 / $54 / $61 per yr (2017-21 / 2022-23 / 2024+), win 65-72%, worst drop $100;
ETH 0.1 lot $16 / $23 / $12 per yr, drop $50 (losing 2017, 2020). BTC ACTIVE, ETH SHADOW (small $)."""
import datetime as dt, importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mp", os.path.join(os.path.dirname(HERE), "mix_paper", "mix_paper.py")); mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
UTC = dt.timezone.utc; HB = 3600
BOTS = {
    "BTC_WKND_BAND": dict(sym="BTCUSDT", kind="wkband", n=20, k=2.0, trend=200, hold=12, lot=0.01, spr=0.8e-4, slp=0.5e-4, dp=1),
    "ETH_WKND_BAND": dict(sym="ETHUSDT", kind="wkband", n=20, k=2.0, trend=200, hold=12, lot=0.1, spr=1.5e-4, slp=1.0e-4, dp=2),
    # SHADOW Dec 4 (research run3 B93): same entry as BTC_WKND_BAND, exit at the first hourly close back at/above SMA20 (max 12 h). Win 68%/79%, $39/$33 per yr, drop $37/$31
    "BTC_WKND_BAND_MEAN": dict(sym="BTCUSDT", kind="wkband", n=20, k=2.0, trend=200, hold=12, lot=0.01, spr=0.8e-4, slp=0.5e-4, dp=1, exit="mean"),
}
def m1(sym, a, b):
    """Binance 1-min bars [a, b) in seconds (mp.bget, same endpoint as the other crypto bots)"""
    out = []; t = a
    while t < b:
        k = mp.bget(sym, "1m", t * 1000, 1000)
        if not k: break
        out += [x for x in k if x[0] < b]
        if k[-1][0] + 60 >= b or len(k) < 1000: break
        t = k[-1][0] + 60
    return out
def run(start, name, end_s=None):
    P_ = BOTS[name]; sym = P_["sym"]; N, K, NT, HOLD, LOT_ = P_["n"], P_["k"], P_["trend"], P_["hold"], P_["lot"]
    now = end_s or int(dt.datetime.now(UTC).timestamp()); t0 = int(dt.datetime.fromisoformat(start).replace(tzinfo=UTC).timestamp())
    since = min(t0, now - 3 * 86400) - (NT + 30) * HB
    H = [x for x in mp.bget(sym, "1h", since * 1000, 10**7) if x[0] + HB <= now]  # completed hourly bars only
    C = [x[4] for x in H]; trades = []; openb = None; busy = None
    for r in range(NT - 1, len(H)):
        tc = H[r][0] + HB  # bar close = entry time
        if tc < t0 or dt.datetime.fromtimestamp(tc, UTC).weekday() < 5 or (busy is not None and tc < busy): continue
        w = C[r - N + 1:r + 1]; m = sum(w) / N; sd = (sum((x - m) ** 2 for x in w) / (N - 1)) ** 0.5
        if not (C[r] < m - K * sd and C[r] > sum(C[r - NT + 1:r + 1]) / NT): continue
        tx = H[r + HOLD][0] + HB if r + HOLD < len(H) else None  # close of the bar 12 bars later
        if P_.get("exit") == "mean":  # SHADOW variant (research B93): exit at the first later hourly close >= its SMA20, max HOLD bars
            for q in range(r + 1, min(r + HOLD, len(H) - 1) + 1):
                mq = sum(C[q - N + 1:q + 1]) / N
                if C[q] >= mq: tx = H[q][0] + HB; break
        M = m1(sym, tc, (tx + 60) if tx else now)
        M = [x for x in M if x[0] + 60 <= now]
        if not M: break
        o0 = M[0][1]; spr, slp = P_["spr"] * o0, P_["slp"] * o0; f = o0 + spr + slp; worst = 0.0; ex = tq = None
        for t, o, h, l, c in M:
            if tx is not None and t >= tx: ex = o - slp; tq = t; break
            worst = min(worst, LOT_ * (l - slp - f))
        te = dt.datetime.fromtimestamp(M[0][0], UTC).strftime("%Y-%m-%d %H:%M UTC")
        if ex is None:
            openb = dict(date=te, side="long", fills=[round(f, P_["dp"])], lots=[LOT_], exit_due=dt.datetime.fromtimestamp(tx or tc + HOLD * HB, UTC).strftime("%Y-%m-%d %H:%M UTC"),
                         mark_usd=round(LOT_ * (M[-1][4] - slp - f), 2), worst_usd=round(worst, 2))
            break
        pnl = LOT_ * (ex - f)
        trades.append(dict(book=name, date=te, side="long", exit_time=dt.datetime.fromtimestamp(tq, UTC).strftime("%Y-%m-%d %H:%M UTC"), why=("mean exit" if P_.get("exit") == "mean" else "12h time exit"), orders=1,
                           fill=round(f, P_["dp"]), exit=round(ex, P_["dp"]), pnl_usd=round(pnl, 2), worst_usd=round(min(worst, pnl), 2)))
        busy = tx  # next entry allowed from the exit bar's close (trades2: k >= j)
    return trades, openb
if __name__ == "__main__":
    import sys
    T, o = run(sys.argv[1] if len(sys.argv) > 1 else "2026-11-28", sys.argv[2] if len(sys.argv) > 2 else "BTC_WKND_BAND")
    for x in T: print(x)
    print("open:", o, "| total %.2f, %d trades, %d won" % (sum(x["pnl_usd"] for x in T), len(T), sum(x["pnl_usd"] > 0 for x in T)))
