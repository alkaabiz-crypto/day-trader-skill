#!/usr/bin/env python3
"""SMALL-ACCOUNT MIX: 6 DCA bots (v1c, Nov 30) at MINIMUM lots, PAPER ONLY (added 2026-11-30 after the data audit). Rules fixed, do not change.
Backtest on audited, time-corrected data with every basket at today's prices (research/dca_ibs/TENHOUR.md):
  v1c together 2012-2026 (ETH from Aug 2017): no losing year, no losing 12-month window, ~185 baskets/yr, 91% won, worst drop $212
  (all years, open baskets at worst), ~$288/yr since 2024 (drop $71); at 2x spread $261/yr, drop $389; at 3x $226/yr, drop $474.
Books (signal at the daily close -> one basket; adds every `step` ATR against, gaps x g, lots x mult; take profit `tp` ATR from the
basket average; stop `sl` ATR from the first fill; exit rule 'up' = first close beyond the previous close (max 10 days) or N days):
  v1c (Nov 30, before any trade): GBPUSD_MON removed (its edge only exists at the Sunday 17:05 NY open, the widest-spread minute of the week;
  entering 30-60 min later it fails). FX bots now fill at ~18:00 NY, after the 17:00 rollover spread spike (backtest equal: $288/yr, drop $212).
  EURUSD_IBS  long  FX-day IBS < 0.2 -> buy 18:00 NY, exit 18:00 NY after the first up close                       step .75 ext4 x2   g1   tp.1  sl0
  USDJPY_DN3  long  3 lower FX-day closes -> buy 18:00 NY, exit 18:00 NY after the first up close                  step .75 ext3 x1   g1   tp.2  sl2.5
  USDCAD_RSI2 long  2-day RSI < 10 on FX days -> buy 18:00 NY, exit 18:00 NY after the first up close               step .75 ext1 x2   g1   tp0   sl1.5
  (ETH_VOLSP was dropped before start: with ETH data from Aug 2017 it lost $397 in the 2017-18 crash; spotted by the audit thread.)
  ETH_IBSS    SHORT UTC-day IBS > 0.8 -> sell 00:05 UTC, exit first DOWN close                  step .75 ext4 x2   g1.5 tp.1  sl.5
  USTEC_BO20  long  close > 20-day high (^NDX) -> buy 16:10 NY, exit at the close 5 sessions later step .1 ext2 x1  g1.5 tp.1  sl1
  US500_TRDN3 long  close > 200-day SMA and 3 lower closes (^GSPC) -> buy 16:10 NY, exit first up step .75 ext3 x1.5 g1.5 tp.6 sl2.5
Min lots: FX 0.01, ETH 0.1, USTEC 0.05, US500 0.14. Exness Standard swap-free costs. One $1,000 book, kill at -$300 from peak.
Data: Yahoo 5-min FX (=X) and index futures (NQ=F/ES=F, scaled per session day to ^NDX/^GSPC), official ^NDX/^GSPC daily bars,
Binance ETHUSDT 5-min/1-day. Times handled in America/New_York or UTC with daylight saving.   python3 mix_paper.py update | report
"""
import json, os, sys, urllib.request, datetime as dt, bisect
from zoneinfo import ZoneInfo
NY = ZoneInfo("America/New_York"); UTC = dt.timezone.utc
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("MIX_STATE", os.path.join(HERE, "ledger.json")); START = os.environ.get("MIX_START", "2026-11-30"); KILL = 300.0
B = {
 "EURUSD_IBS":  dict(kind="fx", sym="EURUSD=X", sig="IBS", d=1, hold="up", V=100000, lot=0.01, spr=0.00012, slp=0.00002, cfg=(0.75, 4, 2.0, 1.0, 0.1, 0.0)),
 "USDJPY_DN3":  dict(kind="fx", sym="JPY=X", sig="DN3", d=1, hold="up", V=None, lot=0.01, spr=0.013, slp=0.002, cfg=(0.75, 3, 1.0, 1.0, 0.2, 2.5)),
 "USDCAD_RSI2": dict(kind="fx", sym="CAD=X", sig="RSI2", d=1, hold="up", V=None, lot=0.01, spr=0.00022, slp=0.00002, cfg=(0.75, 1, 2.0, 1.0, 0.0, 1.5)),
 "ETH_IBSS":    dict(kind="crypto", sym="ETHUSDT", sig="IBSS", d=-1, hold="up", V=1, lot=0.1, spr=1.5e-4, slp=1e-4, prop=True, cfg=(0.75, 4, 2.0, 1.5, 0.1, 0.5)),
 "USTEC_BO20":  dict(kind="idx", sym="NQ=F", idx="^NDX", sig="BO20", d=1, hold=5, V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.1, 2, 1.0, 1.5, 0.1, 1.0)),
 "US500_TRDN3": dict(kind="idx", sym="ES=F", idx="^GSPC", sig="TRDN3", d=1, hold="up", V=1, lot=0.14, spr=0.40, slp=0.10, cfg=(0.75, 3, 1.5, 1.5, 0.6, 2.5)),
}
# EXTRA books (Nov 30 PM wide search, day-trader-skill repo rules). Run as separate paper bots by paper_bots/run_all.py, NOT in the v1c mix total.
XB = {
    "US500_QMD": dict(kind="idx", sym="ES=F", idx="^GSPC", sig="QMD", d=1, hold="sma5", V=1, lot=0.14, spr=0.40, slp=0.10, cfg=(0.75, 2, 1.0, 1.0, 0.35, 0.0)),
    "USTEC_L10": dict(kind="idx", sym="NQ=F", idx="^NDX", sig="L10H", d=1, hold="up", V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.5, 2, 1.0, 1.5, 0.2, 2.5)),
    "USTEC_OOPS": dict(kind="idx", sym="NQ=F", idx="^NDX", sig="QOO", d=1, hold="intraday", V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.75, 1, 2.0, 1.0, 0.2, 2.5)),
    # SHADOW books (Nov 30 PM wide search round 2; passed the checks but weaker: assumed costs or many variants tried). vl=True: only when US500 20-day
    # realised vol (log close-to-close) is below its 1-year (252-day) median, using only US sessions closed before the signal close.
    "US500_PLH3": dict(kind="idx", sym="ES=F", idx="^GSPC", sig="PLH3", d=1, hold="sma3", V=1, lot=0.14, spr=0.40, slp=0.10, cfg=(0.75, 2, 2.0, 1.0, 0.6, 0.0)),
    "EURJPY_RSI2S_CALM": dict(kind="fx", sym="EURJPY=X", sig="RSI2S", vl=True, d=-1, hold="up", V=645, lot=0.01, spr=0.022, slp=0.003, cfg=(0.35, 3, 2.0, 1.5, 0.1, 2.5)),
    # cash-index books: Yahoo gives the cash index only in its session (no overnight CFD path) -> fill at the official close, path = session 5-min bars
    "AUS200_HI5S_CALM": dict(kind="cash", sym="^AXJO", tz="Australia/Sydney", s0=(10, 0), s1=(16, 0), sig="HI5S", vl=True, d=-1, hold="up", V=0.65, lot=0.1, spr=1.5, slp=0.5, cfg=(0.75, 3, 2.0, 1.0, 0.0, 2.5)),
    "HK50_CRSI": dict(kind="cash", sym="^HSI", tz="Asia/Hong_Kong", s0=(9, 30), s1=(16, 0), sig="CRSI", d=1, hold="rsi65", V=0.128, lot=0.1, spr=8.0, slp=2.0, cfg=(0.5, 3, 2.0, 1.0, 0.2, 0.0)),
    "USDJPY_SESS_DIP": dict(kind="fx", sym="JPY=X", sig="SESS", d=1, hold="sessmean", V=None, lot=0.01, spr=0.013, slp=0.002, cfg=(0.5, 3, 2.0, 1.0, 0.05, 1.5)),
    # US STOCK CFD books (WIDE_stk.md EXACT passers, SHADOW). Exness stock CFD contract ASSUMED: 1 lot = 1 share, spread 0.05% + slippage 0.02% of price
    # (prop), swap-free, dividends ignored. Stock CFDs trade only in the US session -> "cash" kind: Yahoo session 5-min bars, fill at the official close.
    # lot = shares; whole=True: order k has max(1, round-half-up(lot * mult^k)) shares (backtest used fractional shares).
    **{n: dict(kind="cash", sym=sy, tz="America/New_York", s0=(9, 30), s1=(16, 0), sig=sg, d=1, hold=hd, V=1, lot=sh, whole=True, prop=True, spr=0.0005, slp=0.0002, cfg=cf)
       for n, sy, sg, hd, sh, cf in [("MSFT_QMD", "MSFT", "QMD", "sma5", 2, (0.75, 2, 1.0, 1.0, 0.35, 0.0)),
                                     ("NVDA_TRDN3", "NVDA", "TRDN3", "up", 3, (0.75, 3, 1.5, 1.5, 0.6, 2.5)),
                                     ("NVDA_DN3", "NVDA", "DN3", "up", 1, (0.5, 2, 1.5, 1.5, 0.0, 1.5)),
                                     ("SPY_RSI2", "SPY", "RSI2", "up", 1, (0.75, 1, 2.0, 1.0, 0.0, 1.5)),
                                     ("QQQ_QMD", "QQQ", "QMD", "sma5", 1, (0.75, 2, 1.0, 1.0, 0.35, 0.0))]},
    # WIDE_mtx.md passers (Nov 30 PM, "every rule on every market"): EXACT tuned-chain settings (results/mtx_report.txt), costs = search.MK.
    # hist=True (FX kind): daily FX-day bars from Yahoo 1-hour bars (2 years) before the 5-min window, so SMA100/SMA200 rules have history.
    # lstep=True: order k = lot x mult^k rounded half-up to the 0.01-lot step (backtest used fractional lots).
    "USTEC_PLH3": dict(kind="idx", sym="NQ=F", idx="^NDX", sig="PLH3", d=1, hold="sma3", V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.75, 4, 2.0, 1.5, 0.2, 0.0)),
    "US500_RSI2": dict(kind="idx", sym="ES=F", idx="^GSPC", sig="RSI2", d=1, hold="up", V=1, lot=0.14, spr=0.40, slp=0.10, cfg=(0.35, 1, 2.0, 1.0, 0.35, 1.5)),
    "EURJPY_QMD": dict(kind="fx", sym="EURJPY=X", hist=True, sig="QMD", d=1, hold="sma5", V=645, lot=0.01, lstep=True, spr=0.022, slp=0.003, cfg=(0.2, 3, 1.5, 1.0, 0.2, 2.5)),
    # gold: Yahoo COMEX gold future (XAUUSD=X has no data). fut="GC": reads the ONE contract GC=F follows now (gold_front), older days from GC=F scaled.
    # Same 17:00 NY day and 17-18 break as histdata XAUUSD, so +12 bars = ~19:00 NY (the backtest's +60 one-minute bars after 16:59 also land ~19:00).
    "XAU_L10": dict(kind="fx", sym="GC=F", fut="GC", hist=True, sig="L10H", d=1, hold="up", V=100, lot=0.01, spr=0.20, slp=0.05, cfg=(0.35, 3, 1.0, 1.5, 0.05, 1.5)),
    # SHADOW (assumed costs / synthetic cross data in the backtest / weak holdout)
    "AUDNZD_L10": dict(kind="fx", sym="AUDNZD=X", hist=True, sig="L10H", d=1, hold="up", V=58000, lot=0.01, spr=0.00035, slp=0.00003, cfg=(0.2, 4, 2.0, 1.5, 0.35, 0.0)),
    "EURAUD_TRDN3": dict(kind="fx", sym="EURAUD=X", hist=True, sig="TRDN3", d=1, hold="up", V=65000, lot=0.01, spr=0.00035, slp=0.00003, cfg=(0.75, 4, 2.0, 1.0, 0.35, 0.0)),
    "EURJPY_PLH3": dict(kind="fx", sym="EURJPY=X", hist=True, sig="PLH3", d=1, hold="sma3", V=645, lot=0.01, lstep=True, spr=0.022, slp=0.003, cfg=(0.5, 2, 1.5, 1.0, 0.35, 0.0)),
    "JP225_TRDN3": dict(kind="cash", sym="^N225", tz="Asia/Tokyo", s0=(9, 0), s1=(15, 30), sig="TRDN3", d=1, hold="up", V=0.0067, lot=1.0, spr=8.0, slp=2.0, cfg=(0.2, 2, 2.0, 1.5, 0.6, 1.0)),
    "UK100_TRDN3": dict(kind="cash", sym="^FTSE", tz="Europe/London", s0=(8, 0), s1=(16, 30), sig="TRDN3", d=1, hold="up", V=1.3, lot=0.1, spr=1.0, slp=0.3, cfg=(0.1, 1, 2.0, 1.0, 0.35, 0.5)),
    # VIX-signal books (WIDE_vix.md part 2, Nov 30 evening; research/dca_ibs/code/vix/sigV.py). Run by run_vix() below, NOT by the daily-signal path.
    # vix: VR1 = VIX RSI2 < 10, VS1 = VIX / its 10-day avg > 1.1, VBB = VIX close > 20-day upper Bollinger band (mean + 2 sample stdev).
    # USDCHF: V=None (100000/price $ per lot); the backtest used a fixed 125000 (search.MK, 100000/0.80) -> paper $ ~2% lower at 0.82.
    "USDCHF_VIX_RSI": dict(kind="fx", sym="CHF=X", hist=True, vix="VR1", d=-1, hold="up", V=None, lot=0.01, spr=0.00020, slp=0.00002, cfg=(0.2, 3, 2.0, 1.0, 0.1, 0.0)),
    "USDCHF_VIX_SPIKE": dict(kind="fx", sym="CHF=X", hist=True, vix="VS1", d=-1, hold="up", V=None, lot=0.01, spr=0.00020, slp=0.00002, cfg=(0.5, 4, 1.0, 1.0, 0.1, 2.5)),
    "UK100_VIX_RSI": dict(kind="cash", sym="^FTSE", tz="Europe/London", s0=(8, 0), s1=(16, 30), vix="VR1", d=1, hold="up", V=1.3, lot=0.1, spr=1.0, slp=0.3, cfg=(0.1, 2, 1.5, 1.0, 0.2, 0.5)),
    # JP225: days/ATR from the ^N225 cash index, but the PATH (fills, adds, TP) from CME yen Nikkei futures NIY=F scaled to the cash index
    # (path_fut): the cash index's first 5-min bars after a gap are stale (Nov 6 2026: cash 09:00 open 60,374 vs futures/CFD 57,183).
    "JP225_VIX_BB": dict(kind="cash", sym="^N225", tz="Asia/Tokyo", s0=(9, 0), s1=(15, 30), path_fut="NIY=F", vix="VBB", d=1, hold="vixfall", V=0.0067, lot=1.0, spr=8.0, slp=2.0, cfg=(0.75, 4, 1.5, 1.5, 0.35, 0.0)),
    # OIL (WIDE_cmd.md GLN10HF, Nov 30 evening; SHADOW: oil costs ASSUMED, the same settings fail on USOIL, ~1,450 signals tried). Exness UKOIL = Brent,
    # 1 lot = 1000 bbl, costs = search.MK (spread 0.04 + slip 0.01). Data: Yahoo NYMEX Brent futures, ICE hours only, see oil_data().
    "UKOIL_L10": dict(kind="fx", sym="BZ=F", fut="BZ", sig="L10H", d=1, hold="sma5", V=1000, lot=0.01, spr=0.04, slp=0.01, cfg=(0.2, 1, 1.0, 1.0, 0.2, 1.5)),
    # CALENDAR books (WIDE_cal.md, Nov 30 late; research/dca_ibs/code/cal/sigS.py). cal=... -> signal / exit day from cal_rules.py (holiday calendars there).
    # EXACT settings from res_cal chk*.txt, costs = search.MK. hold="cal": exit after the close of the calendar exit day (FX ~17:55 NY, cash at the close).
    # ACTIVE: US500_MF_IBS. SHADOW: the rest (tiny $, single-market, likely part of the many-variant luck; JP225/HK50 costs, EURCHF spread ASSUMED).
    "US500_MF_IBS": dict(kind="idx", sym="ES=F", idx="^GSPC", sig="CAL", cal="MFIBS", d=1, hold="up", V=1, lot=0.14, spr=0.40, slp=0.10, cfg=(0.2, 1, 1.0, 1.0, 0.0, 0.0)),
    # JP225: CME yen Nikkei futures NIY=F scaled to the ^N225 cash index (fut_path, as JP225_VIX_BB; ratio from the cash 5-min close at 15:00) give the PATH
    # and the DAYS (09:00-15:00 Tokyo, >= s5 five-minute bars): the backtest's JP225 CFD day ends 15:00 (the TSE closes 15:30 since Nov 2024) and the CFD
    # also trades on Japan holidays, which the cash index does not. Entry 15:10 Tokyo. wd = Mon/Tue (chosen on 2012-19).
    "JP225_MT_LOW5": dict(kind="cash", sym="^N225", tz="Asia/Tokyo", s0=(9, 0), s1=(15, 0), s5=43, path_fut="NIY=F", sig="CAL", cal="2DLOW5", wd=(0, 1), d=1, hold="up",
                          V=0.0067, lot=1.0, spr=8.0, slp=2.0, cfg=(0.35, 1, 2.0, 1.0, 0.35, 0.0)),
    "HK50_MF_LOW5": dict(kind="cash", sym="^HSI", tz="Asia/Hong_Kong", s0=(9, 30), s1=(16, 0), sig="CAL", cal="MFLOW5", d=1, hold="up", V=0.128, lot=0.1, spr=8.0, slp=2.0,
                         cfg=(0.75, 3, 2.0, 1.5, 0.35, 0.0)),
    "EURUSD_JPHOL_S": dict(kind="fx", sym="EURUSD=X", sig="CAL", cal="JB1", d=-1, hold="cal", V=100000, lot=0.01, spr=0.00012, slp=0.00002, cfg=(0.35, 3, 2.0, 1.5, 0.35, 2.5)),
    "EURCHF_JPHOL_S": dict(kind="fx", sym="EURCHF=X", sig="CAL", cal="JB1", d=-1, hold="cal", V=125000, lot=0.01, spr=0.00025, slp=0.00003, cfg=(0.2, 3, 2.0, 1.5, 0.35, 2.5)),
    # FRA40: Yahoo CAC 40 cash index (no CAC futures on Yahoo) -> session 5-min bars, fill at the official 17:30 close (backtest CFD: 17:40 Paris)
    "FRA40_ME_S": dict(kind="cash", sym="^FCHI", tz="Europe/Paris", s0=(9, 0), s1=(17, 30), sig="CAL", cal="ME0", d=-1, hold="cal", V=1.08, lot=0.1, spr=1.2, slp=0.3,
                       cfg=(0.35, 3, 2.0, 1.5, 0.0, 1.0)),
    "USDCAD_USHOL_L": dict(kind="fx", sym="CAD=X", sig="CAL", cal="UX", d=1, hold="cal", V=None, lot=0.01, spr=0.00022, slp=0.00002, cfg=(0.2, 1, 2.0, 1.0, 0.0, 1.0)),
    "EURGBP_USHOL_S": dict(kind="fx", sym="EURGBP=X", sig="CAL", cal="UB1", d=-1, hold="cal", V=133000, lot=0.01, spr=0.00018, slp=0.00002, cfg=(0.35, 1, 2.0, 1.0, 0.35, 1.0)),
    # FX CROSS-SECTION books (WIDE_rv.md, Nov 30 late; research/dca_ibs/code/rv/sigR.py famX). SHADOW: FX ranking; random-date signals pass as often,
    # likely luck; both are one long-USD bet. rv=(B|T, L) -> signal from rv_rules.py (7 USD majors ranked by vol-adjusted L-day return at 17:00 NY);
    # entry/exit clock 18:05 NY (Fri -> Sun 18:05), hold="fav": exit 18:05 NY after the first FX-day close beyond the entry price (max 5 days).
    # EXACT settings from res_rv chk1.txt, costs = search.MK. USDCAD: V=None (100000/price); the backtest used a fixed 72500.
    "USDCAD_RANK5_L": dict(kind="fx", sym="CAD=X", sig="RV", rv=("B", 5), d=1, hold="fav", V=None, lot=0.01, spr=0.00022, slp=0.00002, cfg=(0.2, 1, 2.0, 1.0, 0.35, 0.0)),
    "AUDUSD_RANK1_S": dict(kind="fx", sym="AUDUSD=X", sig="RV", rv=("T", 1), d=-1, hold="fav", V=100000, lot=0.01, spr=0.00018, slp=0.00002, cfg=(0.35, 3, 2.0, 1.0, 0.0, 1.0)),
    # PRE-EVENT book (WIDE_preevent.md, Nov 30 night; research/dca_ibs/code/preevent/, signal GBPAUD PE_BOE_P16_R). SHADOW: sell before BoE; passes all gates but
    # fake event dates pass as often, likely luck; synthetic cross, spread assumed. ev=... -> event dates / clocks / ATR / exit-minute bars from ev_rules.py:
    # SELL 16:10 NY on the weekday before a BoE decision, exit 12:01 London on decision day (hold="ev"). EXACT chain setting, costs = search.MK (V fixed 65000);
    # lstep=True: orders 0.01, 0.02, 0.02 (the backtest used fractional 0.01, 0.015, 0.0225).
    "GBPAUD_BOE_S": dict(kind="fx", sym="GBPAUD=X", sig="EV", ev="BOE", d=-1, hold="ev", V=65000, lot=0.01, lstep=True, spr=0.00045, slp=0.00003, cfg=(0.2, 2, 1.5, 1.0, 0.6, 1.0)),
    # RANGE-EXPANSION / CLOSE-LOCATION books (WIDE_rc.md, Nov 30 night; research/dca_ibs/code/rc/ sigN.py + rc_core.py). rc=... -> day table, signal, direction,
    # 09:35 / 18:05 NY entry clock and exit (rcx "1" = same-session 15:55 NY, "F" = first session whose pre-close price is above the entry, max 3) from rc_rules.py.
    # EXACT chain settings (results/chk_real.txt), costs = search.MK. SHADOW: see run_all.py. d=1 is a placeholder: the direction comes per signal from rc_rules.
    "USTEC_WRD_FADE": dict(kind="idx", sym="NQ=F", idx="^NDX", sig="RC", rc="NWC", rcx="1", d=1, hold="rc", V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.2, 2, 1.0, 1.0, 0.5, 0.0)),
    "USTEC_WRD_BUY": dict(kind="idx", sym="NQ=F", idx="^NDX", sig="RC", rc="WRDL", rcx="F", d=1, hold="rc", V=1, lot=0.05, spr=1.30, slp=0.30, cfg=(0.75, 2, 1.0, 1.0, 0.5, 1.0)),
    "USDCAD_2LOW_L": dict(kind="fx", sym="CAD=X", sig="RC", rc="K2RL", rcx="F", d=1, hold="rc", V=None, lot=0.01, spr=0.00022, slp=0.00002, cfg=(0.35, 2, 2.0, 1.5, 0.5, 0.0)),
    # EARNINGS GAP-DOWN SHORT (BIGRR_stocks.md rule B6-EGDS setting a, Dec 1; research/dca_ibs/code/bigrr_stocks/). earn=... -> run by earn_rules.run (own
    # fixed stop/target engine on Yahoo daily bars, 10 stocks, EDGAR 8-K item 2.02 dates). SHORT 14 shares at the reaction-day close when it opened
    # >= 3.0 ATR14 below the prior close and still closes below it; stop 1.0 ATR, target 1.5 ATR, out at the 3rd day's close. Costs bst_core.COST
    # (0.07% of price per fill, ASSUMED), swap-free. SHADOW: see run_all.py.
    "STK_EARN_GAPDN_S": dict(kind="cash", sym="10 stocks", earn="B6-EGDS", d=-1, gap=3.0, stop=1.0, rr=1.5, H=3, lot=14),
    # ICT DAILY ORDER BLOCK (BIGRR_ict.md passer 1, Dec 1; research/dca_ibs/code/bigrr_ict/ ict_daily.py + ict_core build fam 'OB' / sim). ict=... -> run by
    # ict_rules.run on the US500 feed (ES=F 5-min scaled to ^GSPC, as the other US500 books), 18:00-17:00 NY session days. Limit at the order-block day's
    # open after a 2x-range displacement day, live 10 days, stop beyond the OB +0.4 pt, target 3R, out after 5 calendar session days. SHADOW: see run_all.py.
    "US500_ICT_OB": dict(kind="idx", sym="ES=F", idx="^GSPC", ict="OB", d=1, V=1, lot=0.14, spr=0.40, slp=0.10, buf=0.4, minS=8.0, rr=3.0, hold=5, live=10),
    # SHOCK-DAY CONTINUATION books (BIGRR_shock.md passers A/B/C, Dec 1; research/dca_ibs/code/bigrr_shock/ shk_core + shk_fam F3). shock=... -> run by
    # shock_rules.run (own engine, one order per signal, every pair/coin, no DCA): a close >= k x prior-day ATR14 from the previous close (FX/oil: in the
    # outer 25% of the day range) -> trade WITH it at the close (16:00 NY; crypto 00:00 UTC). Costs/lots = search.MK. SHADOW: see run_all.py.
    "FX_STRONG_CLOSE": dict(kind="fx", sym="13 FX pairs", shock="FX", d=1, k=2.5, strong=True, stop=1.5, rr=1.0, H=5, lot=0.01, one_per_day=True),
    "CRYPTO_STRONG_DAY": dict(kind="crypto", sym="BTCUSDT+ETHUSDT", shock="CRY", d=1, k=2.5, strong=False, stop=1.5, rr=2.0, H=5, lot=0.01),
    "OIL_STRONG_CLOSE": dict(kind="fx", sym="CL=F+BZ=F", shock="OIL", d=1, k=2.0, strong=True, stop=1.5, rr=1.0, H=3, lot=0.01),
    # ROBUST-BY-DESIGN books (ROBUST_DESIGN.md, Dec 1; research/dca_ibs/code/robust_design/ core.py + exact.py). rob=... -> run by robust_rules.run on the
    # US500/USTEC feed (mix_paper.data idx kind). ONE order, long, buy 16:10 NY on the signal day, exit at 16:00 NY on the exit day; target/stop in units of
    # sig = 20-day stdev of daily log close returns, checked on DAILY CLOSES only (no intraday orders); max 10 days. Costs = search.MK. ACTIVE.
    "US500_R_QMD4": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="QMD4", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    "US500_R_BAND": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="BB15", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    "US500_R_3DN": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="DN3", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    "USTEC_R_RSI2": dict(kind="idx", sym="NQ=F", idx="^NDX", rob="RSI2_5", d=1, V=1, lot=0.05, spr=1.30, slp=0.30),
    # PORTFOLIO_ROBUST.md set C, S&P leg (code/portfolio_robust/rp_build.py, same exact.py engine): 3 down closes -> buy 16:10 NY, sell 16:00 NY on the
    # first up close (max 10 days), no stop. ACTIVE.
    "US500_DN3_UP": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="DN3_UP", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    # Dec 4 2026 exit study (research/exit_study_dec4): same as US500_DN3_UP plus sell at a 09:30 NY open that is > 0.1 ATR14 above entry. SHADOW.
    # Dec 4 exit study round 2: US500_R_3DN plus sell at a 09:30 NY open > 0.1 x sig x close above entry. SHADOW.
    "US500_R_3DN_OX": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="DN3_TOX", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    "US500_DN3_UP_OX": dict(kind="idx", sym="ES=F", idx="^GSPC", rob="DN3_UPOX", d=1, V=1, lot=0.14, spr=0.40, slp=0.10),
    # Dec 5 2026 run3 B120: same DN3_UP rule on USTEC (^NDX 1990-2026 t3.0-4.2, rnd >= 95%, drop <= $340; QQQ 2nd source + 16:10 fill check hold). SHADOW.
    "USTEC_DN3_UP": dict(kind="idx", sym="NQ=F", idx="^NDX", rob="DN3_UP", d=1, V=1, lot=0.05, spr=1.30, slp=0.30),
}
def _cal():
    import importlib.util as iu
    if "cal_rules" not in globals():
        sp = iu.spec_from_file_location("cal_rules", os.path.join(HERE, "cal_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["cal_rules"] = m
    return globals()["cal_rules"]
def _rv():
    import importlib.util as iu
    if "rv_rules" not in globals():
        sp = iu.spec_from_file_location("rv_rules", os.path.join(HERE, "rv_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["rv_rules"] = m
    return globals()["rv_rules"]
def _ev():
    import importlib.util as iu
    if "ev_rules" not in globals():
        sp = iu.spec_from_file_location("ev_rules", os.path.join(HERE, "ev_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["ev_rules"] = m
    return globals()["ev_rules"]
def _rcr():
    import importlib.util as iu
    if "rc_rules" not in globals():
        sp = iu.spec_from_file_location("rc_rules", os.path.join(HERE, "rc_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["rc_rules"] = m
    return globals()["rc_rules"]
def yget(sym, rng, iv, pp=False):
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s&includePrePost=%s" % (urllib.request.quote(sym), rng, iv, str(pp).lower())
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    return [(r["timestamp"][i], q["open"][i], q["high"][i], q["low"][i], q["close"][i]) for i in range(len(r["timestamp"])) if None not in (q["open"][i], q["high"][i], q["low"][i], q["close"][i])]
def bget(sym, iv, start_ms, n):
    out = []; t = start_ms
    while len(out) < n:
        u = f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={iv}&startTime={t}&limit=1000"
        k = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
        if not k: break
        out += [(x[0] // 1000, float(x[1]), float(x[2]), float(x[3]), float(x[4])) for x in k]; t = k[-1][0] + 1
        if len(k) < 1000: break
    return out
def fxday(t): return (t.astimezone(NY) + dt.timedelta(hours=7)).date().isoformat()
def session_day(t):
    d = t.date() + dt.timedelta(days=1) if t.time() >= dt.time(17, 0) else t.date()
    while d.weekday() >= 5: d += dt.timedelta(days=1)
    return d.isoformat()
def data(b):
    """returns (days list, S dict day->h,l,c,t_end), bars [(datetime, o,h,l,c)], entry time function"""
    S = {}
    if b.get("fut") == "BZ": return oil_data(b)
    if b["kind"] == "fx":
        sym = gold_front() if b.get("fut") == "GC" else b["sym"]
        raw = [(dt.datetime.fromtimestamp(t, NY), o, h, l, c) for t, o, h, l, c in yget(sym, "60d", "5m", True)]
        for t, o, h, l, c in raw:
            d = fxday(t); s = S.setdefault(d, dict(h=h, l=l, n=0)); s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1; s["end"] = t + dt.timedelta(minutes=5)
        days = [d for d in sorted(S) if S[d]["n"] >= (216 if b.get("hist") else 150)]  # hist bots: 3/4 of a day (drops holiday half days like Dec 25)
        if b.get("hist") and days:  # older FX days from 1-hour bars (only days before the first full 5-min day)
            S1 = fxdays_1h(sym); old = [d for d in sorted(S1) if d < days[0] and S1[d]["n"] >= 18 and S1[d]["end"].hour == 17]  # full day (not a holiday half day)
            if sym != b["sym"]:  # one futures contract: use it only where its 1-hour data is dense; older days = continuous GC=F scaled to it
                S2 = fxdays_1h(b["sym"]); full = [d for d in sorted(S2) if d < days[0] and S2[d]["n"] >= 18 and S2[d]["end"].hour == 17]; j = len(full)
                while j > 0 and full[j - 1] in old: j -= 1
                d1 = full[j] if j < len(full) else days[0]; k = (S1 if j < len(full) else S)[d1]["c"] / S2[d1]["c"] if d1 in S2 else 1.0
                for d in full[:j]: S1[d] = dict(S2[d], h=S2[d]["h"] * k, l=S2[d]["l"] * k, c=S2[d]["c"] * k)
                old = full[:j] + [d for d in old if d >= d1]
            for d in old: S[d] = S1[d]
            days = old + days
        # v1c: fills ~1 hour of TRADING after the 17:00 NY day end (12 / 11 five-minute bars), so a Friday close fills Sunday ~18:00 NY, never at the thin Sunday open
        tl_ = [x[0] for x in raw]
        def after(d, nb):
            i = bisect.bisect_left(tl_, S[d]["end"]) + nb
            return tl_[i] if i < len(tl_) else S[d]["end"] + dt.timedelta(minutes=5 * nb)
        return days, S, raw, lambda d: after(d, 12), lambda d: after(d, 11)
    if b["kind"] == "crypto":
        now = int(dt.datetime.now(UTC).timestamp() * 1000)
        raw = [(dt.datetime.fromtimestamp(t, UTC), o, h, l, c) for t, o, h, l, c in bget(b["sym"], "5m", now - 60 * 86400000, 20000)]
        for t, o, h, l, c in bget(b["sym"], "1d", now - 400 * 86400000, 400):
            S[dt.datetime.fromtimestamp(t, UTC).date().isoformat()] = dict(h=h, l=l, c=c)
        days = sorted(S)[:-1]  # last day still open
        endf = lambda d: dt.datetime.combine(dt.date.fromisoformat(d) + dt.timedelta(days=1), dt.time(0, 0), UTC)
        return days, S, raw, lambda d: endf(d) + dt.timedelta(minutes=5), endf
    if b["kind"] == "cash":  # cash index (Yahoo session-only 5-min bars) + synthetic bars at the close and close+10 min priced at the official close
        z = ZoneInfo(b["tz"]); s0 = dt.time(*b["s0"]); s1 = dt.time(*b["s1"])
        if not b.get("s5"):
            for t, o, h, l, c in yget(b["sym"], "2y", "1d"): S[dt.datetime.fromtimestamp(t, z).date().isoformat()] = dict(h=h, l=l, c=c)
        raw = [(dt.datetime.fromtimestamp(t, z), o, h, l, c) for t, o, h, l, c in yget(b["sym"], "60d", "5m")]
        raw = [x for x in raw if s0 <= x[0].time() < s1]; d0 = raw[0][0].date().isoformat() if raw else "9"
        if b.get("s5"):  # days from the session 5-min bars s0..s1 (>= s5 bars), not the official daily bar
            for t, o, h, l, c in raw:
                s = S.setdefault(t.date().isoformat(), dict(h=h, l=l, n=0)); s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1
            S = {d: s for d, s in S.items() if s["n"] >= b["s5"]}
        endf = lambda d: dt.datetime.combine(dt.date.fromisoformat(d), s1, z)
        days = sorted(S); now = dt.datetime.now(z)
        if days and days[-1] == now.date().isoformat() and now < endf(days[-1]) + dt.timedelta(minutes=15): days = days[:-1]
        for d in days:
            if d >= d0: raw += [(endf(d) + dt.timedelta(minutes=m), S[d]["c"], S[d]["c"], S[d]["c"], S[d]["c"]) for m in (0, 10)]
        raw.sort(key=lambda x: x[0])
        return days, S, raw, lambda d: endf(d) + dt.timedelta(minutes=10), endf
    for t, o, h, l, c in yget(b["idx"], "2y", "1d"):
        S[dt.datetime.fromtimestamp(t, NY).date().isoformat()] = dict(o=o, h=h, l=l, c=c)
    fut = [(dt.datetime.fromtimestamp(t, NY), o, h, l, c) for t, o, h, l, c in yget(b["sym"], "60d", "5m", True)]
    fc = {}
    for t, o, h, l, c in fut:
        if t.time() < dt.time(16, 0): fc[t.date().isoformat()] = c
    ratio = {d: S[d]["c"] / fc[d] for d in fc if d in S}; rk = sorted(ratio)
    def rat(t):  # last KNOWN cash/futures ratio (no lookahead); on a contract-roll session day use that day's own ratio
        d = t.date().isoformat(); j = bisect.bisect_right(rk, d) - 1
        if j >= 0 and rk[j] == d and t.time() < dt.time(16, 0): j -= 1
        own = ratio.get(session_day(t))
        if j < 0: return own or 1.0
        last = ratio[rk[j]]
        return own if own and abs(own / last - 1) > 0.003 else last
    raw = [(t, o * r, h * r, l * r, c * r) for t, o, h, l, c in fut for r in [rat(t)]]
    days = sorted(S); now = dt.datetime.now(NY)
    if days and days[-1] == now.date().isoformat() and now.time() < dt.time(16, 15): days = days[:-1]
    endf = lambda d: dt.datetime.combine(dt.date.fromisoformat(d), dt.time(16, 0), NY)
    return days, S, raw, lambda d: endf(d) + dt.timedelta(minutes=10), endf
def fxdays_1h(sym, ice=False):
    """FX days (17:00 NY) from Yahoo 1-hour bars, 2 years: {day: h, l, c, n bars, end}; ice=True drops bars in the ICE Brent break"""
    S1 = {}
    for t, o, h, l, c in yget(sym, "730d", "1h", True):
        t = dt.datetime.fromtimestamp(t, NY)
        if ice and ice_closed(t): continue
        d = fxday(t); s = S1.setdefault(d, dict(h=h, l=l, n=0)); s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1; s["end"] = t + dt.timedelta(hours=1)
    return S1
def gold_front():
    """the COMEX gold contract (GCG27.CMX style) that Yahoo's continuous GC=F follows now. GC=F itself jumps 0.5-2% at each roll (contango)
    and flips between two contracts hour by hour on roll days, so the gold bot reads ONE contract (no roll inside its 60-day 5-min window)."""
    ref = yget("GC=F", "5d", "5m", True)[-1][4]; now = dt.datetime.now(NY); best = None
    for k in range(5):
        m0 = now.month + k; y = now.year + (m0 - 1) // 12; m = (m0 - 1) % 12 + 1
        if m % 2: continue
        sym = "GC%s%02d.CMX" % ("GJMQVZ"[m // 2 - 1], y % 100)
        try: px = yget(sym, "5d", "5m", True)[-1][4]
        except Exception: continue
        if best is None or abs(px / ref - 1) < best[0]: best = (abs(px / ref - 1), sym)
    return best[1] if best and best[0] < 0.003 else "GC=F"
LON = ZoneInfo("Europe/London")
def ice_closed(t):
    """True for bars from 17:00 NY to 01:00 London: the ICE Brent / histdata UKOIL break (NYMEX Brent on Globex trades 18:00-20:00 NY thinly)"""
    tn = t.astimezone(NY); tl = t.astimezone(LON)
    return tn.time() >= dt.time(17, 0) and (tl.date() == tn.date() or tl.hour < 1)
def brent_front():
    """the NYMEX Brent contract (BZG27.NYM style) with the most 5-min bars over the last 5 days = the active front month. Deferred months are thin
    on Yahoo (20-100 five-minute bars a day); continuous BZ=F switches ~1-2 weeks before expiry and flips between two contracts on roll days."""
    now = dt.datetime.now(NY); best = None
    for k in range(5):
        m0 = now.month + k; y = now.year + (m0 - 1) // 12; m = (m0 - 1) % 12 + 1
        sym = "BZ%s%02d.NYM" % ("FGHJKMNQUVXZ"[m - 1], y % 100)
        try: n = len(yget(sym, "5d", "5m", True))
        except Exception: continue
        if best is None or n > best[0]: best = (n, sym)
    return best[1] if best and best[0] >= 300 else "BZ=F"
def oil_data(b):
    """UKOIL_L10 (Brent). DAYS (signal, SMA100, ATR) = Yahoo continuous front-month BZ=F, FX day 17:00 NY, ICE hours only (20:00 -> 17:00 NY),
    like the backtest's histdata UKOIL, itself a front-month CFD with monthly roll gaps (2025-26 signal days: 17 of 21 agree; a roll-free
    single-contract day series agreed only 15/21 and added false signals, because in 2026's $2-5/month backwardation it sits ~4% lower vs its
    SMA100). Last 60 days from 5-min bars (>= 150 bars), older from 1-hour bars (>= 12 bars, closing 13:00 NY or later: keeps US-holiday days,
    on which ICE/the CFD trade). PATH (fills, adds, TP, stop) = ONE contract (brent_front), so a roll jump never fills an add, TP or stop.
    Entry = first contract bar at/after the reopen (first BZ=F bar after the day end, ~20:00 NY) + 60 min (~21:00 NY = the backtest's day end
    + 5 + 55 one-minute bars); rule exit = reopen + 55 min (~20:55 NY)."""
    S = {}; ct = []
    for t, o, h, l, c in yget(b["sym"], "60d", "5m", True):
        t = dt.datetime.fromtimestamp(t, NY)
        if ice_closed(t): continue
        d = fxday(t); s = S.setdefault(d, dict(h=h, l=l, n=0)); s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1; s["end"] = t + dt.timedelta(minutes=5); ct.append(t)
    days = [d for d in sorted(S) if S[d]["n"] >= 150]
    S1 = fxdays_1h(b["sym"], True); old = [d for d in sorted(S1) if days and d < days[0] and S1[d]["n"] >= 12 and S1[d]["end"].hour >= 13]
    for d in old: S[d] = S1[d]
    days = old + days
    raw = [(dt.datetime.fromtimestamp(t, NY), o, h, l, c) for t, o, h, l, c in yget(brent_front(), "60d", "5m", True)]
    raw = [x for x in raw if not ice_closed(x[0])]; tl_ = [x[0] for x in raw]
    def after_m(d, mins):
        i = bisect.bisect_left(ct, S[d]["end"]); t = (ct[i] if i < len(ct) else S[d]["end"] + dt.timedelta(hours=3)) + dt.timedelta(minutes=mins)
        j = bisect.bisect_left(tl_, t)
        return tl_[j] if j < len(tl_) else t
    return days, S, raw, lambda d: after_m(d, 60), lambda d: after_m(d, 55)
def vl_flags():
    """US500 calm flag per US date: 20-day realised vol (stdev of log close-to-close, ^GSPC) < its 252-day median (only where the median exists)."""
    import math, statistics
    G = sorted((dt.datetime.fromtimestamp(t, NY).date().isoformat(), c) for t, o, h, l, c in yget("^GSPC", "5y", "1d"))
    r = [None] + [math.log(G[i][1] / G[i - 1][1]) for i in range(1, len(G))]; rv = [None] * len(G); out = {}
    for i in range(21, len(G)): rv[i] = statistics.stdev(r[i - 19:i + 1])
    for i in range(21 + 251, len(G)): out[G[i][0]] = rv[i] < statistics.median(rv[i - 251:i + 1])
    return out
def rsi2_days(days, S):  # Wilder-style RSI(2) (EMA alpha 0.5) of daily closes, stored as S[d]["_r2"]
    for i, d in enumerate(days):
        s = S[d]; ch = s["c"] - S[days[i - 1]]["c"] if i else 0.0
        s["_u2"] = 0.5 * max(ch, 0.0) + 0.5 * (S[days[i - 1]]["_u2"] if i else 0.0); s["_d2"] = 0.5 * max(-ch, 0.0) + 0.5 * (S[days[i - 1]]["_d2"] if i else 0.0)
        s["_r2"] = 100 - 100 / (1 + s["_u2"] / s["_d2"]) if s["_d2"] > 0 else (100.0 if s["_u2"] > 0 else 50.0)
def signals(b, days, S):
    tr = []; A = {}; sig = {}
    if b["sig"] in ("RSI2S", "CRSI"): rsi2_days(days, S)
    for i, d in enumerate(days):
        s = S[d]; pc = S[days[i - 1]]["c"] if i else s["c"]
        tr.append(max(s["h"] - s["l"], abs(s["h"] - pc), abs(s["l"] - pc))); A[d] = sum(tr[-14:]) / 14 if len(tr) >= 14 else None
        ibs = (s["c"] - s["l"]) / (s["h"] - s["l"]) if s["h"] > s["l"] else 0.5
        dn = lambda q: i >= q + 1 and S[days[i - q]]["c"] < S[days[i - q - 1]]["c"]
        n = b["sig"]
        if n == "IBS": sig[d] = ibs < 0.2
        elif n == "IBSS": sig[d] = ibs > 0.8
        elif n == "DN3": sig[d] = dn(0) and dn(1) and dn(2)
        elif n == "RSI2":
            ch = s["c"] - pc; s["_u"] = max(ch, 0.0) if i == 0 else 0.5 * max(ch, 0.0) + 0.5 * S[days[i - 1]]["_u"]
            s["_d"] = max(-ch, 0.0) if i == 0 else 0.5 * max(-ch, 0.0) + 0.5 * S[days[i - 1]]["_d"]
            sig[d] = i >= 20 and s["_d"] > 0 and 100 - 100 / (1 + s["_u"] / s["_d"]) < 10
        elif n == "MON": sig[d] = dt.date.fromisoformat(d).weekday() == 4
        elif n == "VOLSP": sig[d] = len(tr) >= 50 and sum(tr[-5:]) / 5 > 1.5 * sum(tr[-50:]) / 50 and dn(0)
        elif n == "BO20": sig[d] = i >= 20 and s["c"] > max(S[x]["h"] for x in days[i - 20:i])
        elif n == "TRDN3": sig[d] = i >= 200 and s["c"] > sum(S[x]["c"] for x in days[i - 199:i + 1]) / 200 and dn(0) and dn(1) and dn(2)
        elif n == "QMD":  # Connors multiple days down: above 200-day SMA, below 5-day SMA, 4 of the last 5 closes down
            sig[d] = i >= 200 and s["c"] > sum(S[x]["c"] for x in days[i - 199:i + 1]) / 200 and s["c"] < sum(S[x]["c"] for x in days[i - 4:i + 1]) / 5 \
                and sum(S[days[j]]["c"] < S[days[j - 1]]["c"] for j in range(i - 4, i + 1)) >= 4
        elif n == "L10H":  # 10-day lowest close while above the 100-day SMA (pullback in uptrend)
            sig[d] = i >= 100 and s["c"] > sum(S[x]["c"] for x in days[i - 99:i + 1]) / 100 and s["c"] <= min(S[x]["c"] for x in days[i - 9:i + 1])
        elif n == "QOO": sig[d] = i >= 15  # Williams Oops!: real trigger checked intraday in run_book (open below yesterday's low)
        elif n == "PLH3":  # sigP PLH3: above the 200-day SMA and 3 lower daily highs in a row
            sig[d] = i >= 200 and s["c"] > sum(S[x]["c"] for x in days[i - 199:i + 1]) / 200 and all(S[days[j]]["h"] < S[days[j - 1]]["h"] for j in range(i - 2, i + 1))
        elif n == "RSI2S": sig[d] = i >= 20 and s["_r2"] > 90  # sigW RSI2S: daily RSI2 > 90 -> short
        elif n == "HI5S": sig[d] = i >= 20 and s["c"] >= max(S[x]["c"] for x in days[i - 4:i + 1])  # sigW HI5S: close = 5-day high close -> short
        elif n == "CRSI":  # sigrepo QCR: Connors cumulative RSI2 (2-day sum) < 35 and close > 200-day SMA
            sig[d] = i >= 200 and s["c"] > sum(S[x]["c"] for x in days[i - 199:i + 1]) / 200 and s["_r2"] + S[days[i - 1]]["_r2"] < 35
        elif n == "SESS": sig[d] = i >= 1  # USDJPY session-mean dip: real trigger checked intraday in run_book
    if b.get("vl"):  # US500 calm filter: FX day d uses the US session of the same date (closes 16:00 NY, before the 17:00 FX day end); Asia/Europe use the prior US session
        F = vl_flags(); fk = sorted(F); same = b["kind"] == "fx"
        for d in days:
            j = (bisect.bisect_right(fk, d) if same else bisect.bisect_left(fk, d)) - 1
            sig[d] = bool(sig.get(d)) and j >= 0 and F[fk[j]]
    return A, sig
def _earn():
    import importlib.util as iu
    if "earn_rules" not in globals():
        sp = iu.spec_from_file_location("earn_rules", os.path.join(HERE, "earn_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["earn_rules"] = m
    return globals()["earn_rules"]
def _ict():
    import importlib.util as iu
    if "ict_rules" not in globals():
        sp = iu.spec_from_file_location("ict_rules", os.path.join(HERE, "ict_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["ict_rules"] = m
    return globals()["ict_rules"]
def _shock():
    import importlib.util as iu
    if "shock_rules" not in globals():
        sp = iu.spec_from_file_location("shock_rules", os.path.join(HERE, "shock_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["shock_rules"] = m
    return globals()["shock_rules"]
def _rob():
    import importlib.util as iu
    if "robust_rules" not in globals():
        sp = iu.spec_from_file_location("robust_rules", os.path.join(HERE, "robust_rules.py")); m = iu.module_from_spec(sp); sp.loader.exec_module(m); globals()["robust_rules"] = m
    return globals()["robust_rules"]
def run_book(name, b):
    if b.get("rob"): return _rob().run(name, b, *data(b), START)
    if b.get("earn"): return _earn().run(name, b, yget, START)
    if b.get("ict"): return _ict().run(name, b, data(b)[2], START)
    if b.get("shock"):
        import types
        return _shock().run(name, b, types.SimpleNamespace(yget=yget, bget=bget, ice_closed=ice_closed, brent_front=brent_front), START)
    if b.get("vix"): return run_vix(name, b)
    days, S, bars, entf, endf = data(b)
    if b.get("cal"):  # calendar books: path_fut -> path AND days from the futures scaled to the cash index (the CFD also trades on cash holidays)
        if b.get("path_fut"): bars = fut_path(b["path_fut"], days, S, endf); days, S = _cal().fut_days(b, bars, endf)
        days = _cal().day_list(b, days, S)
    if b.get("rv"): days = _rv().day_list(S); entf = endf = _rv().clock(bars)  # rv books: backtest day list, 18:05 NY clock for entry AND exit
    A, sig = signals(b, days, S)
    if b.get("cal"): sig, XD = _cal().signals(b, days, S)
    if b.get("rv"): sig = _rv().signals(b, days, yget, fxday)
    if b.get("rc"): days, A, sig, entf, RCD, RCX = _rcr().setup(b, S, bars)  # rc books: keys = signal days, per-signal direction RCD, exit RCX(day, entry open)
    if b.get("ev"): days, A, sig, entf, endf, bars, EVI = _ev().setup(b, S, bars)  # ev books: keys = entry NY dates, 16:10 NY entry, release+1 min exit
    st, ext, mult, g, tp, sl = b["cfg"]; D = b["d"]; trades = []; openb = None; k = 0; busy_until = None
    while k < len(days):
        d = days[k]
        if d < START or A.get(d) is None or not sig.get(d) or (busy_until and entf(d) < busy_until): k += 1; continue
        At = A[d]; t0 = entf(d)
        if b.get("rc"): D = RCD[d]
        if b["hold"] == "intraday":  # Oops!: session open below prior cash low -> buy the bar after price trades back up to that low; out 15:55 NY
            At = A[days[k - 1]]; lvl = S[days[k - 1]]["l"]; day = [x for x in bars if x[0].date().isoformat() == d and dt.time(9, 30) <= x[0].time() < dt.time(15, 55)]
            t0 = None
            if day and day[0][0].time() == dt.time(9, 30) and day[0][1] < lvl:
                for j, x in enumerate(day[1:], 1):  # buy-stop at the prior low (fills at the low, or the bar open if it gaps above)
                    if x[2] >= lvl: t0 = x[0]; fill0 = (x[0], max(lvl, x[1]), x[2], x[3], x[4]); break
            if t0 is None: k += 1; continue
        if b["hold"] == "sessmean":  # sigI XM3LH: 02:00-16:00 NY session; every 15 min 03:00-15:00 the first time |last close - mean of closes since 02:00|
            # > 0.3 x ATR (previous FX day's ATR14) decides the day (once/day, either side); only a dip (below the mean) is bought, only if ATR14 >= its 100-day median
            if "_A1" not in b: b["_A1"] = fx_atr_1h(b["sym"])
            A1, VR1, d1 = b["_A1"]; j = bisect.bisect_left(d1, d)
            if j < 1 or j >= len(d1) or d1[j] != d or A1.get(d1[j - 1]) is None or VR1.get(d1[j - 1]) is None or VR1[d1[j - 1]] < 1: k += 1; continue
            At = A1[d1[j - 1]]; dd = dt.date.fromisoformat(d)
            sess = [x for x in bars if x[0].date() == dd and dt.time(2, 0) <= x[0].time() < dt.time(16, 0)]
            t0 = None
            if sess and sess[0][0].time() <= dt.time(2, 10) and any(x[0].time() >= dt.time(16, 0) for x in bars if x[0].date() == dd):
                for mm in range(180, 901, 15):
                    tm = dt.time(mm // 60, mm % 60); cl = [x[4] for x in sess if x[0].time() < tm]; nx = [x for x in sess if x[0].time() >= tm]
                    if len(cl) < 3 or not nx: continue
                    dev = cl[-1] - sum(cl) / len(cl)
                    if abs(dev) > 0.3 * At:
                        if dev < 0: t0 = nx[0][0]
                        break
            if t0 is None: k += 1; continue
        path = [x for x in bars if x[0] >= t0]
        if not path: break
        if b["hold"] == "intraday": path[0] = fill0
        if b["hold"] == "intraday": t_x = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(15, 55), NY); xd = d
        elif b["hold"] == "sessmean": t_x = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(16, 0), NY); xd = d
        elif b["hold"] in ("sma3", "rsi65"):  # exit at the close of the first day with close > 3-day SMA / RSI2 > 65 (max 10 days)
            xd = None
            for j in range(k + 1, min(k + 11, len(days))):
                hit = S[days[j]]["c"] > sum(S[x]["c"] for x in days[j - 2:j + 1]) / 3 if b["hold"] == "sma3" else S[days[j]]["_r2"] > 65
                if hit or j == k + 10: xd = days[j]; break
        elif b["hold"] == "sma5":
            xd = None
            for j in range(k + 1, min(k + 11, len(days))):
                if S[days[j]]["c"] > sum(S[x]["c"] for x in days[j - 4:j + 1]) / 5 or j == k + 10: xd = days[j]; break
        elif b["hold"] == "up":
            xd = None
            for j in range(k + 1, min(k + 11, len(days))):
                if (D > 0 and S[days[j]]["c"] > S[days[j - 1]]["c"]) or (D < 0 and S[days[j]]["c"] < S[days[j - 1]]["c"]) or j == k + 10: xd = days[j]; break
        elif isinstance(b["hold"], int): xd = days[k + b["hold"]] if k + b["hold"] < len(days) else None
        elif b["hold"] == "ev": xd = d
        elif b["hold"] == "rc": xd = None
        elif b["hold"] == "cal": xd = next((x for x in days[k + 1:k + 12] if x >= XD[d]), None)
        elif b["hold"] == "fav":  # rv books: first FX-day close beyond the entry bar's open (no spread), max 5 days; exit at the 18:05 NY clock after it
            xd = next((x for j, x in enumerate(days[k + 1:k + 6]) if D * (S[x]["c"] - path[0][1]) > 0 or j == 4), None)
        if b["hold"] not in ("intraday", "sessmean"): t_x = endf(xd) if xd else None
        if b["hold"] == "rc": t_x = RCX(d, path[0][1])
        sp = (lambda p: b["spr"] * p) if b.get("prop") else (lambda p: b["spr"]); sl_ = (lambda p: b["slp"] * p) if b.get("prop") else (lambda p: b["slp"])
        o0 = path[0][1]; px = [o0 + D * (sp(o0) if D > 0 else 0) + D * sl_(o0)] if D > 0 else [o0 - sl_(o0)]
        lots = [b["lot"]]; first = px[0]; worst = 0.0; ex = why = tx = None
        V = (lambda p: 100000 / p) if b["V"] is None else (lambda p: b["V"])
        for t, o, h, l, c in path:
            if t_x and t >= t_x: ex = (o - sl_(o)) if D > 0 else (o + sp(o) + sl_(o)); why = "rule exit"; tx = t; break
            n0 = len(px)
            while len(px) < ext + 1:
                lvl = px[-1] - D * st * At * g ** (len(px) - 1)
                if D > 0 and l + sp(l) > lvl: break
                if D < 0 and h < lvl: break
                if b.get("rv") and sl > 0 and D * (first - lvl) >= sl * At: break  # rv books: an add at/beyond the basket stop cannot fill before the stop (5-min bar order)
                px.append((min(lvl, o + sp(o)) + sl_(o)) if D > 0 else (max(lvl, o) - sl_(o))); lots.append(max(1, int(b["lot"] * mult ** len(lots) + 0.5)) if b.get("whole") else (round(max(1, int(b["lot"] * mult ** len(lots) / 0.01 + 0.5)) * 0.01, 2) if b.get("lstep") else round(lots[-1] * mult, 2)))
            tl = sum(lots); avg = sum(p * q for p, q in zip(px, lots)) / tl
            adv = (l - avg) if D > 0 else (avg - (h + sp(h)))
            worst = min(worst, tl * V(c) * adv)
            if sl > 0 and ((D > 0 and l <= first - sl * At) or (D < 0 and h + sp(h) >= first + sl * At)):
                ex = (min(first - sl * At, o) - sl_(o)) if D > 0 else (max(first + sl * At, o + sp(o)) + sl_(o)); why = "basket stop"; tx = t; break
            if tp > 0 and len(px) == n0 and ((D > 0 and h >= avg + tp * At) or (D < 0 and l + sp(l) <= avg - tp * At)):
                ex = (max(avg + tp * At, o) - sl_(o)) if D > 0 else (min(avg - tp * At, o + sp(o)) + sl_(o)); why = "take profit"; tx = t; break
        tl = sum(lots); avg = sum(p * q for p, q in zip(px, lots)) / tl
        if ex is None:
            last = path[-1][4]; openb = dict(date=d, fills=[round(p, 5) for p in px], lots=lots, mark_usd=round(tl * V(last) * D * (last - avg), 2), worst_usd=round(worst, 2))
            if b.get("rc"): openb["side"] = "buy" if D > 0 else "sell"
            break
        pnl = tl * V(ex) * D * (ex - avg)
        trades.append(dict(book=name, date=d, exit_time=tx.astimezone(NY).strftime("%Y-%m-%d %H:%M NY"), why=why, orders=len(px), pnl_usd=round(pnl, 2), worst_usd=round(worst, 2)))
        if b.get("cal") or b.get("rv") or b.get("rc"): trades[-1]["entry_time"] = path[0][0].astimezone(NY).strftime("%Y-%m-%d %H:%M NY")
        if b.get("rc"): trades[-1]["side"] = "buy" if D > 0 else "sell"
        if b.get("ev"): trades[-1].update(entry_time=path[0][0].astimezone(NY).strftime("%Y-%m-%d %H:%M NY"), exit_london=tx.astimezone(LON).strftime("%Y-%m-%d %H:%M London"), **EVI.get(d, {}))
        busy_until = tx; k += 1
        if b["hold"] in ("intraday", "sessmean"): busy_until = None
    return trades, openb
def vix_days():
    """Yahoo ^VIX daily closes (2 years), keyed by NY date; each close is usable only from 16:15 NY of its date (the VIX close; the
    research checked the last 5-min VIX bar = the CBOE close on 59/59 days). Today's bar is dropped until 16:30 NY (still live before).
    Features as research/dca_ibs/code/vix/vixfeat.py: spk = VIX / 10-day mean (incl. today), bbu = VIX > 20-day mean + 2 x 20-day sample stdev,
    rsi = RSI2 with pandas ewm(alpha=0.5, adjust=True) of the up/down moves."""
    import statistics
    V = {}
    for t, o, h, l, c in yget("^VIX", "2y", "1d"): V[dt.datetime.fromtimestamp(t, NY).date().isoformat()] = c
    vd = sorted(V); now = dt.datetime.now(NY)
    if vd and vd[-1] == now.date().isoformat() and now.time() < dt.time(16, 30): vd = vd[:-1]
    v = [V[d] for d in vd]; F = []; nu = du = nd = dd_ = 0.0
    for i, d in enumerate(vd):
        f = dict(d=d, vix=v[i], avail=dt.datetime.combine(dt.date.fromisoformat(d), dt.time(16, 15), NY))
        f["spk"] = v[i] / (sum(v[i - 9:i + 1]) / 10) if i >= 9 else None
        f["bbu"] = (v[i] > sum(v[i - 19:i + 1]) / 20 + 2 * statistics.stdev(v[i - 19:i + 1])) if i >= 19 else False
        if i >= 1:  # ewm(alpha=.5, adjust=True): mean_t = (x_t + .5 num_{t-1}) / (1 + .5 den_{t-1})
            ch = v[i] - v[i - 1]; nu = max(ch, 0.0) + 0.5 * nu; nd = max(-ch, 0.0) + 0.5 * nd; du = 1.0 + 0.5 * du
            f["rsi"] = 100 - 100 / (1 + nu / nd) if nd > 0 else 100.0
        else: f["rsi"] = None
        F.append(f)
    return F
def run_vix(name, b):
    """VIX-signal DCA book (sigV.py rules). Event = VIX close of day D meeting b['vix']; entry = first market bar at/after 16:20 NY on D
    (VIX close 16:15 + 5 min, no look-ahead). FX: skipped if that bar is > 3 h later (as sigV.py). Cash index (session-only Yahoo bars):
    the entry is the next session open (the backtest CFD reopens ~18:00 NY the same evening); Friday events are skipped (backtest CFD closed
    for the weekend, 0 Friday entries since 2019) and so are events whose next session opens > 30 h later (holiday). ATR = ATR14 of the last
    market day closed before the entry. Exit 'up' = close of the first market day ending after the entry that closes in the trade direction
    vs the day before (max 10 days, counted like sigV.py) -> FX: ~18:00 NY (after the 17:00 rollover; backtest 17:00), cash: official close.
    Exit 'vixfall' = first later VIX close with VIX < its 10-day mean (max 10 VIX days) -> first market bar at/after 16:20 NY that day."""
    days, S, bars, entf, endf = data(b); F = vix_days()
    if b.get("path_fut"): bars = fut_path(b["path_fut"], days, S, endf)
    tr = []; A = {}
    for i, d in enumerate(days):
        s = S[d]; pc = S[days[i - 1]]["c"] if i else s["c"]
        tr.append(max(s["h"] - s["l"], abs(s["h"] - pc), abs(s["l"] - pc))); A[d] = sum(tr[-14:]) / 14 if len(tr) >= 14 else None
    dend = (lambda d: S[d]["end"]) if b["kind"] == "fx" else endf
    cond = {"VR1": lambda f: f["rsi"] is not None and f["rsi"] < 10, "VS1": lambda f: f["spk"] is not None and f["spk"] > 1.1, "VBB": lambda f: f["bbu"]}[b["vix"]]
    tl_ = [x[0] for x in bars]; st, ext, mult, g, tp, sl = b["cfg"]; D = b["d"]; trades = []; openb = None; busy_until = None
    V = (lambda p: 100000 / p) if b["V"] is None else (lambda p: b["V"])
    sp = lambda p: b["spr"]; sl_ = lambda p: b["slp"]
    for k, f in enumerate(F):
        if f["d"] < START or not cond(f): continue
        t0 = f["avail"] + dt.timedelta(minutes=5); i0 = bisect.bisect_left(tl_, t0)
        if i0 >= len(bars): break  # no market bar yet after this VIX close
        te = bars[i0][0]
        if busy_until and te <= busy_until: continue
        if b["kind"] == "fx" and te - t0 > dt.timedelta(hours=3): continue
        if b["kind"] == "cash" and (dt.date.fromisoformat(f["d"]).weekday() == 4 or te - t0 > dt.timedelta(hours=3 if b.get("path_fut") else 30)): continue
        q = bisect.bisect_right([dend(d) for d in days], te) - 1  # last market day closed at/before the entry bar
        if q < 20 or A.get(days[q]) is None: continue
        At = A[days[q]]; xd = None; t_x = None
        if b["hold"] == "up":
            for j in range(q + 1, min(q + 11, len(days))):
                if dend(days[j]) <= te: continue
                if (D > 0 and S[days[j]]["c"] > S[days[j - 1]]["c"]) or (D < 0 and S[days[j]]["c"] < S[days[j - 1]]["c"]) or j == q + 10: xd = days[j]; break
            t_x = endf(xd) if xd else None
        else:  # vixfall
            for j in range(k + 1, min(k + 11, len(F))):
                if (F[j]["spk"] is not None and F[j]["spk"] < 1.0) or j == k + 10: t_x = F[j]["avail"] + dt.timedelta(minutes=5); break
        path = bars[i0:]
        o0 = path[0][1]; px = [o0 + sp(o0) + sl_(o0)] if D > 0 else [o0 - sl_(o0)]
        lots = [b["lot"]]; first = px[0]; worst = 0.0; ex = why = tx = None
        for t, o, h, l, c in path:
            if t_x and t >= t_x: ex = (o - sl_(o)) if D > 0 else (o + sp(o) + sl_(o)); why = "rule exit"; tx = t; break
            n0 = len(px)
            while len(px) < ext + 1:
                lvl = px[-1] - D * st * At * g ** (len(px) - 1)
                if D > 0 and l + sp(l) > lvl: break
                if D < 0 and h < lvl: break
                px.append((min(lvl, o + sp(o)) + sl_(o)) if D > 0 else (max(lvl, o) - sl_(o))); lots.append(round(lots[-1] * mult, 2))
            tl = sum(lots); avg = sum(p * q_ for p, q_ in zip(px, lots)) / tl
            adv = (l - avg) if D > 0 else (avg - (h + sp(h)))
            worst = min(worst, tl * V(c) * adv)
            if sl > 0 and ((D > 0 and l <= first - sl * At) or (D < 0 and h + sp(h) >= first + sl * At)):
                ex = (min(first - sl * At, o) - sl_(o)) if D > 0 else (max(first + sl * At, o + sp(o)) + sl_(o)); why = "basket stop"; tx = t; break
            if tp > 0 and len(px) == n0 and ((D > 0 and h >= avg + tp * At) or (D < 0 and l + sp(l) <= avg - tp * At)):
                ex = (max(avg + tp * At, o) - sl_(o)) if D > 0 else (min(avg - tp * At, o + sp(o)) + sl_(o)); why = "take profit"; tx = t; break
        tl = sum(lots); avg = sum(p * q_ for p, q_ in zip(px, lots)) / tl
        if ex is None:
            last = path[-1][4]; openb = dict(date=f["d"], fills=[round(p, 5) for p in px], lots=lots, mark_usd=round(tl * V(last) * D * (last - avg), 2), worst_usd=round(worst, 2)); break
        pnl = tl * V(ex) * D * (ex - avg)
        trades.append(dict(book=name, date=f["d"], entry_time=te.astimezone(NY).strftime("%Y-%m-%d %H:%M NY"), exit_time=tx.astimezone(NY).strftime("%Y-%m-%d %H:%M NY"),
                           why=why, orders=len(px), pnl_usd=round(pnl, 2), worst_usd=round(worst, 2)))
        busy_until = tx
    return trades, openb
def fut_path(sym, days, S, endf):
    """5-min futures bars (incl. overnight) scaled to the cash index: ratio = cash close / last futures close before that cash close; each bar
    uses the last ratio known before it, except when its own session's ratio differs > 0.3% (a contract roll), as data() does for US500/USTEC."""
    fut = [(dt.datetime.fromtimestamp(t, NY), o, h, l, c) for t, o, h, l, c in yget(sym, "60d", "5m", True)]; ft = [x[0] for x in fut]
    ends = [endf(d) for d in days]; ratio = {}
    for d, e in zip(days, ends):
        i = bisect.bisect_left(ft, e) - 1
        if i >= 0 and e - ft[i] <= dt.timedelta(minutes=30): ratio[d] = S[d]["c"] / fut[i][4]
    out = []
    for t, o, h, l, c in fut:
        j = bisect.bisect_right(ends, t) - 1; last = next((ratio[days[x]] for x in range(j, -1, -1) if days[x] in ratio), None)
        own = ratio.get(days[j + 1]) if j + 1 < len(days) else None
        r = own if own and (last is None or abs(own / last - 1) > 0.003) else (last or 1.0)
        out.append((t, o * r, h * r, l * r, c * r))
    return out
def fx_atr_1h(sym):
    """FX-day (17:00 NY) ATR14 and ATR14 / its 100-day median, from Yahoo 1-hour bars (1 year), keyed by FX day; plus the sorted FX day list."""
    import statistics
    S1 = {}
    for t, o, h, l, c in yget(sym, "1y", "1h", True):
        d = fxday(dt.datetime.fromtimestamp(t, NY)); s = S1.setdefault(d, dict(h=h, l=l, n=0)); s["h"] = max(s["h"], h); s["l"] = min(s["l"], l); s["c"] = c; s["n"] += 1
    d1 = [d for d in sorted(S1) if S1[d]["n"] >= 12]; tr = []; A1 = {}; VR1 = {}; al = []
    for i, d in enumerate(d1):
        s = S1[d]; pc = S1[d1[i - 1]]["c"] if i else s["c"]; tr.append(max(s["h"] - s["l"], abs(s["h"] - pc), abs(s["l"] - pc)))
        if len(tr) >= 14: A1[d] = sum(tr[-14:]) / 14; al.append(A1[d])
        if len(al) >= 100: VR1[d] = A1[d] / statistics.median(al[-100:])
    return A1, VR1, d1
def update():
    old = json.load(open(STATE)) if os.path.exists(STATE) else {"trades": []}
    allT = []; opens = {}; errs = {}
    for name, b in B.items():
        try:
            T, o = run_book(name, b); allT += T; opens[name] = o
        except Exception as e: errs[name] = str(e)[:120]
    seen = {(t["book"], t["date"]) for t in allT}
    first = {}
    for t in allT: first[t["book"]] = min(first.get(t["book"], "9"), t["date"])
    keep = [t for t in old.get("trades", []) if (t["book"], t["date"]) not in seen and t["date"] < first.get(t["book"], "9")]
    T = sorted(keep + allT, key=lambda t: t["exit_time"]); eq = peak = 0.0; stopped = False
    for t in T:
        if peak - (eq + t["worst_usd"]) >= KILL: stopped = True
        eq += t["pnl_usd"]; peak = max(peak, eq)
    json.dump(dict(updated=dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M NY"), start=START, trades=T, open=opens, errors=errs, equity=round(1000 + eq, 2), status="STOPPED" if stopped else "ACTIVE"), open(STATE, "w"), indent=1)
    report()
def report():
    s = json.load(open(STATE)); T = s["trades"]
    print("Small-account mix v1c (6 DCA bots, min lots, $1000, paper only) since %s: %d baskets, %d won, net $%+.2f, equity $%.2f, %s" % (s["start"], len(T), sum(t["pnl_usd"] > 0 for t in T), sum(t["pnl_usd"] for t in T), s["equity"], s["status"]))
    for n in B:
        bt = [t for t in T if t["book"] == n]; o = s["open"].get(n)
        print("  %-12s %2d baskets %2d won net $%+7.2f%s" % (n, len(bt), sum(t["pnl_usd"] > 0 for t in bt), sum(t["pnl_usd"] for t in bt), (" | OPEN %s %d orders marked $%+.2f" % (o["date"], len(o["fills"]), o["mark_usd"])) if o else ""))
    if s.get("errors"): print("  data errors:", s["errors"])
if __name__ == "__main__":
    {"update": update, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "report"]()
