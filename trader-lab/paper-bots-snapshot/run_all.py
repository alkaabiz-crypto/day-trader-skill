"""day-trader-skill separate paper bots (PAPER ONLY, no real orders).
Each bot has its own folder, own ledger.json, own $1,000 paper account and own -$300 kill.
Groups by market: indices / forex / gold / crypto / stocks / oil.  Usage: python3 run_all.py [update|report]
Env: BOTS_ROOT (default this folder), GROUPS_OUT (default ../paper_groups), MIX_START (start date)."""
import os, sys, json, subprocess, importlib.util, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(HERE)
ROOT = os.environ.get("BOTS_ROOT", HERE); GOUT = os.environ.get("GROUPS_OUT", os.path.join(RES, "paper_groups"))
spec = importlib.util.spec_from_file_location("mp", os.path.join(RES, "mix_paper", "mix_paper.py")); mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
GROUPS = {"indices": ("Indices", ["US500_TRDN3", "USTEC_BO20", "US500_QMD", "USTEC_L10", "USTEC_OOPS", "US500_PLH3", "AUS200_HI5S_CALM", "HK50_CRSI", "USTEC_PLH3", "US500_RSI2", "JP225_TRDN3", "UK100_TRDN3", "UK100_VIX_RSI", "JP225_VIX_BB",
                                  "US500_MF_IBS", "JP225_MT_LOW5", "HK50_MF_LOW5", "FRA40_ME_S", "USTEC_WRD_FADE", "USTEC_WRD_BUY", "US500_ICT_OB",
                                  "US500_R_QMD4", "US500_R_BAND", "US500_R_3DN", "USTEC_R_RSI2", "US500_DN3_UP", "US500_DN3_UP_OX", "US500_R_3DN_OX", "USTEC_DN3_UP"]),
          "forex": ("Forex", ["EURUSD_IBS", "USDJPY_DN3", "USDCAD_RSI2", "MONTHEND_FIX", "EURJPY_RSI2S_CALM", "USDJPY_SESS_DIP", "EURJPY_QMD", "AUDNZD_L10", "EURAUD_TRDN3", "EURJPY_PLH3", "USDCHF_VIX_RSI", "USDCHF_VIX_SPIKE",
                              "EURUSD_JPHOL_S", "EURCHF_JPHOL_S", "USDCAD_USHOL_L", "EURGBP_USHOL_S", "USDCAD_RANK5_L", "AUDUSD_RANK1_S", "GBPAUD_BOE_S", "USDCAD_2LOW_L", "FX_STRONG_CLOSE"]),
          "gold": ("Gold", ["XAU_L10"]),
          "crypto": ("Crypto", ["ETH_IBSS", "BTC_WKND_RSI2", "ETH_WKND_SHORT", "ETH_WKND_LONG", "LTC_WKND_SHORT", "BTC_WKND_L10", "BTC_WKND_LH3", "ETH_WKND_LH3", "ETH_WKND_QMDS", "ETH_ASIA80_S", "BTC_ASIA80", "CRYPTO_STRONG_DAY", "BTC_WKND_BAND", "ETH_WKND_BAND", "BTC_WKND_BAND_MEAN"]),
          "stocks": ("Stocks", ["MSFT_QMD", "NVDA_TRDN3", "NVDA_DN3", "SPY_RSI2", "QQQ_QMD", "STK_EARN_GAPDN_S"]),
          "oil": ("Oil", ["UKOIL_L10", "OIL_STRONG_CLOSE"])}
MARKET = {"USTEC_L10": "USTEC", "US500_QMD": "US500", "USTEC_OOPS": "USTEC", "US500_TRDN3": "US500", "USTEC_BO20": "USTEC", "EURUSD_IBS": "EURUSD", "USDJPY_DN3": "USDJPY", "USDCAD_RSI2": "USDCAD", "MONTHEND_FIX": "7 FX pairs", "ETH_IBSS": "ETHUSD", "BTC_WKND_RSI2": "BTCUSD",
          "US500_PLH3": "US500", "AUS200_HI5S_CALM": "AUS200", "HK50_CRSI": "HK50", "EURJPY_RSI2S_CALM": "EURJPY", "USDJPY_SESS_DIP": "USDJPY", "ETH_WKND_SHORT": "ETHUSD", "ETH_WKND_LONG": "ETHUSD", "LTC_WKND_SHORT": "LTCUSD",
          "MSFT_QMD": "MSFT", "NVDA_TRDN3": "NVDA", "NVDA_DN3": "NVDA", "SPY_RSI2": "SPY", "QQQ_QMD": "QQQ",
          "USTEC_PLH3": "USTEC", "US500_RSI2": "US500", "JP225_TRDN3": "JP225", "UK100_TRDN3": "UK100", "EURJPY_QMD": "EURJPY", "AUDNZD_L10": "AUDNZD",
          "EURAUD_TRDN3": "EURAUD", "EURJPY_PLH3": "EURJPY", "XAU_L10": "XAUUSD",
          "USDCHF_VIX_RSI": "USDCHF", "USDCHF_VIX_SPIKE": "USDCHF", "UK100_VIX_RSI": "UK100", "JP225_VIX_BB": "JP225", "UKOIL_L10": "UKOIL",
          "BTC_WKND_L10": "BTCUSD", "BTC_WKND_LH3": "BTCUSD", "ETH_WKND_LH3": "ETHUSD", "ETH_WKND_QMDS": "ETHUSD", "ETH_ASIA80_S": "ETHUSD", "BTC_ASIA80": "BTCUSD",
          "US500_MF_IBS": "US500", "JP225_MT_LOW5": "JP225", "HK50_MF_LOW5": "HK50", "FRA40_ME_S": "FRA40",
          "EURUSD_JPHOL_S": "EURUSD", "EURCHF_JPHOL_S": "EURCHF", "USDCAD_USHOL_L": "USDCAD", "EURGBP_USHOL_S": "EURGBP",
          "USDCAD_RANK5_L": "USDCAD", "AUDUSD_RANK1_S": "AUDUSD", "GBPAUD_BOE_S": "GBPAUD", "USTEC_WRD_FADE": "USTEC", "USTEC_WRD_BUY": "USTEC", "USDCAD_2LOW_L": "USDCAD",
          "FX_STRONG_CLOSE": "13 FX pairs", "CRYPTO_STRONG_DAY": "BTCUSD + ETHUSD", "OIL_STRONG_CLOSE": "USOIL + UKOIL",
          "US500_ICT_OB": "US500", "US500_R_QMD4": "US500", "US500_R_BAND": "US500", "US500_R_3DN": "US500", "USTEC_R_RSI2": "USTEC", "US500_DN3_UP": "US500", "USTEC_DN3_UP": "USTEC", "US500_DN3_UP_OX": "US500", "US500_R_3DN_OX": "US500", "BTC_WKND_BAND": "BTCUSD", "BTC_WKND_BAND_MEAN": "BTCUSD", "ETH_WKND_BAND": "ETHUSD", "STK_EARN_GAPDN_S": "10 US stocks (AAPL MSFT NVDA AMZN META GOOGL TSLA AMD NFLX JPM)"}
SIZE = {"MONTHEND_FIX": "0.01 lot x 7 pairs", "MSFT_QMD": "2 shares first order", "NVDA_TRDN3": "3 shares first order", "NVDA_DN3": "1 share first order",
        "SPY_RSI2": "1 share first order", "QQQ_QMD": "1 share first order",
        "JP225_TRDN3": "1 lot first order", "EURJPY_QMD": "0.01 lot first order (adds 0.02, 0.02, 0.03)", "EURJPY_PLH3": "0.01 lot first order (adds 0.02, 0.02)", "JP225_VIX_BB": "1 lot first order", "JP225_MT_LOW5": "1 lot first order",
        "GBPAUD_BOE_S": "0.01 lot first order (adds 0.02, 0.02)", "USTEC_WRD_FADE": "0.05 lot first order (2 adds 0.05)", "USTEC_WRD_BUY": "0.05 lot first order (2 adds 0.05)",
        "USDCAD_2LOW_L": "0.01 lot first order (adds 0.02, 0.04)", "ETH_ASIA80_S": "0.1 ETH (0.10 lot), one order, no adds", "BTC_ASIA80": "0.01 BTC (0.01 lot), one order, no adds",
        "STK_EARN_GAPDN_S": "14 shares, one order, no adds", "US500_ICT_OB": "0.14 lot, one limit order, no adds",
        "FX_STRONG_CLOSE": "0.01 lot per signal (each pair), no adds", "CRYPTO_STRONG_DAY": "0.01 BTC / 0.1 ETH per signal, no adds",
        "OIL_STRONG_CLOSE": "0.01 lot per signal (each oil), no adds",
        "US500_R_QMD4": "0.14 lot, one order, no adds", "US500_R_BAND": "0.14 lot, one order, no adds", "US500_R_3DN": "0.14 lot, one order, no adds",
        "USTEC_R_RSI2": "0.05 lot, one order, no adds", "US500_DN3_UP": "0.14 lot, one order, no adds", "USTEC_DN3_UP": "0.05 lot, one order, no adds", "US500_DN3_UP_OX": "0.14 lot, one order, no adds (sells at a 09:30 open in profit)", "US500_R_3DN_OX": "0.14 lot, one order, no adds (sells at a 09:30 open in profit)",
        "BTC_WKND_BAND": "0.01 BTC (0.01 lot), one order, no adds", "BTC_WKND_BAND_MEAN": "0.01 BTC (0.01 lot), one order, no adds", "ETH_WKND_BAND": "0.1 ETH (0.10 lot), one order, no adds"}
START0, KILL, CAP = 1000.0, 300.0, 1000.0
SHADOW = {"USTEC_OOPS"}  # passes all its own checks, but the same rule LOSES on US500/UK100/JP225/AUS200/HK50 -> may be luck; tracked as shadow
# Nov 30 PM round 2: passed the checks but weaker (assumed costs, or picked from many variants) -> shadow only (see INDEX.md)
SHADOW |= {"US500_PLH3", "AUS200_HI5S_CALM", "HK50_CRSI", "EURJPY_RSI2S_CALM", "USDJPY_SESS_DIP", "ETH_WKND_SHORT", "ETH_WKND_LONG", "LTC_WKND_SHORT"}
# Nov 30 PM stocks (WIDE_stk.md exact passers): Exness stock CFD costs/contract ASSUMED (1 lot = 1 share, spread 0.05% + slip 0.02%, swap-free,
# dividends ignored), backtest on a synthetic 4-point day path, survivorship bias (today's winners) -> shadow only
SHADOW |= {"MSFT_QMD", "NVDA_TRDN3", "NVDA_DN3", "SPY_RSI2", "QQQ_QMD"}
# Nov 30 PM WIDE_mtx passers (every rule on every market). ACTIVE: USTEC_PLH3, US500_RSI2, EURJPY_QMD, XAU_L10.
# SHADOW: crosses with synthetic backtest data + assumed spreads (AUDNZD, EURAUD), assumed-cost cash indices (JP225, UK100), weak holdout (EURJPY_PLH3 3/5)
SHADOW |= {"AUDNZD_L10", "JP225_TRDN3", "UK100_TRDN3", "EURAUD_TRDN3", "EURJPY_PLH3"}
# Nov 30 evening WIDE_vix.md VIX-signal passers. ACTIVE: USDCHF_VIX_RSI, USDCHF_VIX_SPIKE (tiny $). SHADOW: UK100 (costs assumed), JP225 (fragile, costs assumed)
SHADOW |= {"UK100_VIX_RSI", "JP225_VIX_BB"}
# Nov 30 evening WIDE_cmd.md commodity search: UKOIL GLN10HF -> SHADOW (oil costs ASSUMED, same settings fail on USOIL, ~1,450 signals tried)
SHADOW |= {"UKOIL_L10"}
# Nov 30 evening WIDE_exit.md part C weekend-only crypto bar rules (clean passers) -> SHADOW: weekend idea came from BTC_WKND_RSI2, 40 variants tried (9 passed), may be luck
SHADOW |= {"BTC_WKND_L10", "BTC_WKND_LH3", "ETH_WKND_LH3", "ETH_WKND_QMDS"}
# Nov 30 late WIDE_cal.md calendar passers (mix_paper XB cal=..., cal_rules.py). ACTIVE: US500_MF_IBS (overlaps US500_TRDN3/QMD/PLH3 on 23% of its days).
# SHADOW: tiny $, single-market, 5 of 1,358 calendar signals passed (luck likely); JP225/HK50 costs and EURCHF spread ASSUMED; HK50 overlaps HK50_CRSI
SHADOW |= {"JP225_MT_LOW5", "HK50_MF_LOW5", "EURUSD_JPHOL_S", "EURCHF_JPHOL_S", "FRA40_ME_S", "USDCAD_USHOL_L", "EURGBP_USHOL_S"}
# Nov 30 late WIDE_rv.md FX cross-section passers (mix_paper XB rv=..., rv_rules.py) -> SHADOW: FX ranking; random-date signals pass as often, likely luck;
# both are one long-USD bet
SHADOW |= {"USDCAD_RANK5_L", "AUDUSD_RANK1_S"}
# Nov 30 night WIDE_preevent.md (mix_paper XB ev=..., ev_rules.py) -> SHADOW: sell before BoE; passes all gates but fake event dates pass as often, likely luck;
# synthetic cross, spread assumed
SHADOW |= {"GBPAUD_BOE_S"}
# Nov 30 night WIDE_rc.md passers (mix_paper XB rc=..., rc_rules.py) -> SHADOW. USTEC_WRD_FADE: drop near the $300 limit, losing years 2014/2019/2022/2023,
# overlaps the USTEC dip bots 14-21%. USTEC_WRD_BUY: overlaps USTEC_L10 40%. USDCAD_2LOW_L: same dip bet as USDCAD_RSI2 (60% overlap)
SHADOW |= {"USTEC_WRD_FADE", "USTEC_WRD_BUY", "USDCAD_2LOW_L"}
# Nov 30 night BIGRR_crypto.md passers #1/#2 (crypto_asia80.py) -> SHADOW: 80% rule Asia session; small edge, many variants tried
SHADOW |= {"ETH_ASIA80_S", "BTC_ASIA80"}
# Dec 1 BIGRR_stocks.md rule B6-EGDS (mix_paper XB earn=..., earn_rules.py) -> SHADOW: earnings gap-down short; only ~56 trades in history; margin for
# 14 shares of large caps on $1k unchecked; short selling may not fit a halal rule
# Dec 1 later: FAILED on 55 unseen stocks (BIGRR_stocks2.md: 55% win, drop $884 at 14 shares); watch only, never for real money
SHADOW |= {"STK_EARN_GAPDN_S"}
# Dec 1 BIGRR_ict.md passer 1 (mix_paper XB ict=..., ict_rules.py) -> SHADOW: ICT daily order block; passes gates and holdout but random families pass as
# often; fill-time sensitive
SHADOW |= {"US500_ICT_OB"}
# Dec 1 BIGRR_shock.md passers A/B/C (mix_paper XB shock=..., shock_rules.py) -> SHADOW. FX_STRONG_CLOSE: big-target trend continuation; holdout
# 68%->66%; new. CRYPTO_STRONG_DAY: only 17 trades since 2024; 60% of nearby settings profitable. OIL_STRONG_CLOSE: weak; 2024+ only 13 trades
SHADOW |= {"FX_STRONG_CLOSE", "CRYPTO_STRONG_DAY", "OIL_STRONG_CLOSE"}
# Dec 1 ROBUST_DESIGN.md (mix_paper XB rob=..., robust_rules.py): US500_R_QMD4, US500_R_BAND, US500_R_3DN, USTEC_R_RSI2 -> ACTIVE (not in SHADOW):
# robust-by-design: holds on 9 indices 1990-2026, single order
# Dec 1 PORTFOLIO_ROBUST.md: US500_DN3_UP (robust_rules.py rob="DN3_UP") -> ACTIVE (not in SHADOW): robust real-money pick set C: S&P leg
# Dec 1 ROBUST_crypto_cmd.md passer P1 (crypto_wkband.py): weekend hourly close < 20-bar 2-sd lower Bollinger band and > 200-hour SMA -> buy, out 12 h later.
# BTC_WKND_BAND -> ACTIVE (not in SHADOW): passes every gate incl. 28 other coins and random-entry null. ETH_WKND_BAND -> SHADOW: small $ (~$12-23/yr), losing 2017/2020
SHADOW |= {"ETH_WKND_BAND"}
# Dec 4 research run3 B93: BTC_WKND_BAND with the exit at the first hourly close back at/above SMA20 (max 12 h) -> SHADOW (higher win 68-79%, ~25% less $ than the 12 h exit)
SHADOW |= {"BTC_WKND_BAND_MEAN"}
# Dec 4 2026 exit study: US500_DN3_UP + 09:30 open-in-profit exit (research/exit_study_dec4/README.md) -> SHADOW next to the original
SHADOW |= {"US500_DN3_UP_OX", "US500_R_3DN_OX"}
# Dec 5 2026 run3 B120: USTEC_DN3_UP (3 down closes on USTEC -> buy 16:10 NY 0.05 lot, sell first up close, max 10 days) -> SHADOW
SHADOW |= {"USTEC_DN3_UP"}
# Dec 1 later: FX_STRONG_CLOSE FAILED out-of-sample (2003-2011 and unseen pairs, BIGRR_fxstrong2.md); watch only, never for real money; one position per day
spec2 = importlib.util.spec_from_file_location("cw", os.path.join(HERE, "crypto_weekend.py")); cw = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(cw)
def path(g, n): p = os.path.join(ROOT, g, n); os.makedirs(p, exist_ok=True); return os.path.join(p, "ledger.json")
def run_dca(g, n):
    f = path(g, n); b = {**mp.B, **mp.XB}.get(n) or cw.BOTS[n]; old = json.load(open(f)) if os.path.exists(f) else {"trades": []}
    try: T, o = (cw.run(mp.START, n) if n in cw.BOTS else mp.run_book(n, b)); err = b.get("_data_error")  # set only by earn books (EDGAR poll failed, cache used)
    except Exception as e: T, o, err = [], old.get("open"), str(e)[:150]
    first = min([t["date"] for t in T] or ["9"]); seen = {t["date"] for t in T}
    T = sorted([t for t in old["trades"] if t["date"] not in seen and t["date"] < first] + T, key=lambda t: t["exit_time"])
    eq = peak = dd = 0.0; stopped = old.get("status") == "STOPPED"
    for t in T:
        dd = max(dd, peak - (eq + t["worst_usd"]));
        if dd >= KILL: stopped = True
        eq += t["pnl_usd"]; peak = max(peak, eq)
    if o: dd = max(dd, peak - (eq + min(o["worst_usd"], o["mark_usd"])))
    s = dict(bot=n, group=g, market=MARKET[n], size=SIZE.get(n, "%.2f lot first order" % b["lot"]), updated=dt.datetime.now(mp.NY).strftime("%Y-%m-%d %H:%M NY"), start=mp.START,
             trades=T, open=o, error=err, pnl_usd=round(eq, 2), equity=round(CAP + eq, 2), drawdown_usd=round(dd, 2), kill_usd=KILL, status="STOPPED" if stopped else "ACTIVE")
    json.dump(s, open(f, "w"), indent=1); return s
def run_fix(g, n):
    f = path(g, n); env = dict(os.environ, FX_STATE=f, FX_START=os.environ.get("MIX_START", mp.START))
    r = subprocess.run([sys.executable, os.path.join(RES, "fixflow_paper", "fixflow_paper.py"), "update"], env=env, capture_output=True, text=True)
    s = json.load(open(f)) if os.path.exists(f) else {"trades": [], "equity": 0.0, "status": "ACTIVE"}
    eq = peak = dd = 0.0
    for t in s["trades"]: eq += t["pnl_usd"]; peak = max(peak, eq); dd = max(dd, peak - eq)
    s.update(bot=n, group=g, market=MARKET[n], size=SIZE[n], pnl_usd=round(eq, 2), equity=round(CAP + eq, 2), drawdown_usd=round(dd, 2), kill_usd=100.0, open=None,
             error=(r.stderr[-150:] if r.returncode else None))
    json.dump(s, open(f, "w"), indent=1); return s
def row(s):
    T = s["trades"] if s["bot"] != "MONTHEND_FIX" else [t for t in s["trades"] if t.get("action") == "traded"]
    o = s.get("open")
    if o: today = "basket open since %s, %d orders" % (o["date"], len(o["fills"])); op = "%d orders, total %s, marked $%+.2f" % (len(o["fills"]), ("%g shares" % sum(o["lots"])) if s.get("group") == "stocks" else ("%.2f lot" % sum(o["lots"])), o["mark_usd"])
    else: today = "no trade"; op = "Flat"
    if s["bot"] == "MONTHEND_FIX" and s["trades"]:
        last = s["trades"][-1]; today = "%s: %s" % (last["date"], last["action"])
    if s.get("error"): today += " (data error: %s)" % s["error"][:60]
    return dict(name=s["bot"], market=s["market"], size=s["size"], status="Stopped" if s["status"] == "STOPPED" else ("Shadow" if s["bot"] in SHADOW else "Active"), today=today, open=op,
                trades=len(T), won=sum(t["pnl_usd"] > 0 for t in T), pnl_usd=s["pnl_usd"], drawdown_usd=s["drawdown_usd"], kill_usd=s["kill_usd"])
def update():
    os.makedirs(GOUT, exist_ok=True); now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    for g, (label, names) in GROUPS.items():
        rows = [row(run_fix(g, n) if n == "MONTHEND_FIX" else run_dca(g, n)) for n in names]
        json.dump(dict(group=label, updated_utc=now, bots=rows), open(os.path.join(GOUT, g + ".json"), "w"), indent=1)
    try:  # Dec 4 2026: combined $1k mix ledger (sums US500_DN3_UP_OX + BTC_WKND_BAND ledgers), see mix1k.py
        import importlib.util as _iu; _sp = _iu.spec_from_file_location("mix1k", os.path.join(HERE, "mix1k.py")); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m); _m.main()
    except Exception as e: print("DTS_MIX_1K error", e)
    report()
def report():
    print("day-trader-skill paper bots (each its own $1,000 paper account, paper only)")
    for g, (label, names) in GROUPS.items():
        f = os.path.join(GOUT, g + ".json")
        if not os.path.exists(f): continue
        print(label.upper())
        for r in json.load(open(f))["bots"]:
            print("  %-13s %-9s %s, %d trades %d won, net $%+.2f, drop $%.0f/%.0f | %s" % (r["name"], r["status"], r["size"], r["trades"], r["won"], r["pnl_usd"], r["drawdown_usd"], r["kill_usd"], r["open"]))
if __name__ == "__main__":
    {"update": update, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "report"]()
