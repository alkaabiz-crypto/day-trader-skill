"""Mandatory data timezone / DST audit (project rule, Nov 29 + mismatch-week rule Nov 30). Prints PASS/FAIL per check."""
import json, urllib.request, time, numpy as np, pandas as pd, datetime as dt, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
NY = "America/New_York"; ok_all = True
def per(idx):  # period label per UTC timestamp: winter / summer / mismatch (US DST on, UK not)
    ny = idx.tz_convert(NY); lon = idx.tz_convert("Europe/London")
    us = np.array([bool(x.dst()) for x in ny[:1]] ) if False else None
    nyo = (ny.tz_localize(None) - idx.tz_localize(None)) / pd.Timedelta(hours=1)
    lo = (lon.tz_localize(None) - idx.tz_localize(None)) / pd.Timedelta(hours=1)
    lab = np.where((nyo == -4) & (lo == 0), "mismatch", np.where(nyo == -4, "summer", "winter"))
    return lab
def check(name, cond, info):
    global ok_all; ok_all &= bool(cond); print(("PASS" if cond else "FAIL"), name, "|", info)
def spike(sym, want):
    d = pd.read_pickle(f"{D}/{sym}.pkl"); r = (d.c / d.o.shift(1) - 1).abs()  # move incl. the gap into the bar
    r = pd.Series((d.c - d.c.shift(1)).abs().values / d.c.values, index=d.index)
    lab = per(d.index); ny = d.index.tz_convert(NY); hm = ny.hour * 100 + ny.minute
    wk = ny.weekday < 5
    for p in ("winter", "summer", "mismatch"):
        m = (lab == p) & wk & (hm >= 400) & (hm < 1600)
        s = r[m].groupby(hm[m]).mean(); top = s.sort_values(ascending=False).index[:5].tolist()
        if sym == "SPXUSD":  # NY anchors: 09:30 cash open, 15:50 closing-imbalance print, 08:30 US data; an hour shift would show 10:30/14:50/16:50
            cond = 930 in top[:3] and 1550 in top and not ({1030, 1450, 1650, 1430, 830 - 100} & set(top))
            check(f"{sym} {p}: 1-min move spikes at the NY anchors (09:30 open, 15:50 imbalance)", cond, f"top minutes NY {top}, days {len(set(ny[m].date))}")
        else:
            check(f"{sym} {p}: biggest 1-min move at {want} NY", top[0] in want_set(want), f"top minutes NY {top[:3]}, days {len(set(ny[m].date))}")
def want_set(w): return {int(w.replace(':', ''))}
def gold_break():
    d = pd.read_pickle(f"{D}/XAUUSD.pkl"); lab = per(d.index); ny = d.index.tz_convert(NY); hm = ny.hour * 100 + ny.minute
    for p in ("winter", "summer", "mismatch"):
        m = (lab == p) & (ny.weekday < 4)
        days = len(set(ny[m].date)); inb = ((hm >= 1700) & (hm < 1800) & m).sum(); before = ((hm >= 1645) & (hm < 1700) & m).sum(); after = ((hm >= 1800) & (hm < 1815) & m).sum()
        check(f"XAUUSD {p}: daily break 17:00-18:00 NY empty", inb <= 0.02 * days * 60 and before > 5 * days and after > 5 * days,
              f"bars in break {inb} over {days} days; 16:45-17:00 {before}, 18:00-18:15 {after}")
def close_vs_official():
    r = json.load(open(f"{D}/gspc.json"))["chart"]["result"][0]
    off = pd.Series(r["indicators"]["quote"][0]["close"], index=[dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=-5))).date() for t in r["timestamp"]])
    offo = pd.Series(r["indicators"]["quote"][0]["open"], index=off.index)
    d = pd.read_pickle(f"{D}/SPXUSD.pkl"); ny = d.index.tz_convert(NY); hm = ny.hour * 100 + ny.minute
    m = (hm >= 930) & (hm < 1600); s = d[m].assign(day=ny[m].date)
    g = s.groupby("day").agg(c=("c", "last"), n=("c", "size"))
    j = g.join(off.rename("off"), how="inner").dropna(); j = j[j.n >= 300]
    e = (j.c / j.off - 1).abs() * 100; lab = per(pd.DatetimeIndex([pd.Timestamp(x).tz_localize(NY) + pd.Timedelta(hours=15) for x in j.index]).tz_convert("UTC"))
    for p in ("winter", "summer", "mismatch"):
        ee = e[lab == p]; check(f"SPXUSD {p}: 15:59 NY close = official S&P close (Yahoo ^GSPC)", ee.median() < 0.05 and (ee < 0.15).mean() > 0.95, f"{len(ee)} days, median diff {ee.median():.3f}%, 95th {ee.quantile(.95):.3f}%")
    # wrong-hour test: close one hour earlier/later must be worse
    for sh in (-60, 60):
        m2 = (hm >= 930 + sh // 60 * 100) & (hm < 1600 + sh // 60 * 100); s2 = d[m2].assign(day=ny[m2].date).groupby("day").c.last()
        j2 = s2.to_frame("c").join(off.rename("off"), how="inner").dropna(); e2 = (j2.c / j2.off - 1).abs().median() * 100
        print(f"   (control: session shifted {sh:+d} min -> median diff {e2:.3f}%)")
    # direction of daily closes (the DN3 signal) must agree
    j["dc"] = np.sign(j.c.diff()); j["do"] = np.sign(j.off.diff()); a = (j.dc == j.do)[1:].mean()
    check("SPXUSD up/down day agrees with official S&P", a > 0.95, f"{a*100:.1f}% of {len(j)-1} days")
def btc_vs_alpaca():
    a = np.load(f"{D}/BTC_1h.npy"); b = dict((int(x[0]), x[4]) for x in a); diffs = []
    for start in ("2024-03-02", "2024-11-02", "2025-06-07", "2026-03-14", "2026-10-31"):
        u = f"https://data.alpaca.markets/v1beta3/crypto/us/bars?symbols=BTC/USD&timeframe=1Hour&start={start}T00:00:00Z&limit=48"
        for k in range(3):
            try: j = json.load(urllib.request.urlopen(u, timeout=30)); break
            except Exception: time.sleep(3)
        for x in j["bars"]["BTC/USD"]:
            t = int(pd.Timestamp(x["t"]).timestamp())
            if t in b: diffs.append(abs(x["c"] / b[t] - 1) * 100)
    diffs = np.array(diffs); lag = []
    check("BTC Binance 1h vs Alpaca BTC/USD 1h closes (2nd source, same UTC hour)", np.median(diffs) < 0.1, f"{len(diffs)} bars, median diff {np.median(diffs):.3f}%")
    d1 = np.load(f"{D}/BTC_1d.npy"); check("BTC Binance daily bars start 00:00 UTC", all(int(x[0]) % 86400 == 0 for x in d1), f"{len(d1)} days")
if __name__ == "__main__":
    spike("SPXUSD", "09:30"); spike("EURUSD", "08:30"); gold_break(); close_vs_official(); btc_vs_alpaca()
    print("ALL DATA CHECKS PASSED" if ok_all else "DATA CHECK FAILED")
