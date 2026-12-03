SET C MT5 EA (day-trader-skill only; built Dec 3 2026)
=====================================================
Source rules: research/dca_ibs/PORTFOLIO_ROBUST.md set C. Code copied from day-trader-skill only:
 US500_DN3_UP  -> mix_paper/robust_rules.py (rule DN3_UP)
 BTC_WKND_RSI2 -> paper_bots/crypto_weekend.py
 MONTHEND_FIX  -> fixflow_paper/fixflow_paper.py (+ research p1k_build.fix_trades)
EA: SetC_EA.mq5, magic 73001 (US500), 73002 (BTC), 73003 (FX). Plan A = 51001-51004, IBS EA = 62001: no clash.
Sizes: US500 0.14, BTC 0.01, FX 0.01 x 7. Kill: Set C P&L $300 below its closed peak -> close all, no new trades.
Status: NOT compiled yet (no MetaEditor in the cloud; Hazza's PC was offline). Compile = SETUP.md step 1.3.

DATA CHECK (mandatory rule) - PASSED, 16/16 (audit.txt)
 histdata 1-min 2024-01..2026-11 read as Athens-7h -> UTC; checks in winter, summer AND US/UK mismatch weeks:
 - S&P 1-min moves spike at 09:30 NY open and 15:50 NY closing-imbalance (no spike an hour off)  PASS x3
 - EURUSD biggest 1-min move at 08:30 NY (US data)                                                 PASS x3
 - Gold 17:00-18:00 NY daily break empty (0-2 stray bars), bars on both sides                    PASS x3
 - S&P 15:59 NY close vs official S&P close (Yahoo ^GSPC, 2nd source): median diff 0.02%          PASS x3
   (control: session shifted one hour -> 3-6x worse), up/down day agrees 97.1% of 712 days        PASS
 - BTC Binance 1h vs Alpaca BTC/USD 1h (2nd source): median diff 0.06%; daily bars at 00:00 UTC   PASS x2
 EA clock functions (New York, London) vs the official tz database, every hour 2024-2030: 0 differences.

MIRROR CHECK - PASSED (mirror_check_result.txt, code/mirror_check.py)
 Python port of the EA, stepped bar by bar, vs the reference rule code on the same data:
 - US500_DN3_UP  2024-10-22..2026-11-13: 27/27 trades identical (entry, exit, P&L)
 - BTC_WKND_RSI2 2024-02..2026-12:      430/430 identical. The paper code has 2 extra trades: it opened a new basket
   while the old one was still open (old one stopped/TP'd later in that same 5-min bar). The EA keeps one basket at a
   time as the rule says, so it skips them (paper effect +$5 over 3 years).
 - MONTHEND_FIX  2024-01..2026-10:      34/34 month-end days and S&P month moves identical; 15/15 trades identical.
 EA-port results 2024-26 (Exness costs, min lots): US500 +$90/yr won 85%; BTC +$78/yr won 76%; month-end +$27/yr won 73%.
 Research numbers 2024+ (PORTFOLIO_ROBUST): set C +$201/yr (2x cost $169), worst drop $179.

KNOWN LIMITS
 - US500 signal uses the Exness US500 CFD's own 09:30-16:00 NY M5 bars (research: SPXUSD 1-min, same session).
 - BTC uses Exness BTCUSD H1 (research: Binance). RSI2 extremes can differ slightly between feeds.
 - BTC is timing-sensitive (PORTFOLIO_ROBUST: 15 min late entry halves the edge); the EA enters on the first tick after the
   hourly close, and skips if the spread stays > 0.05% for 10 minutes.
 - NYSE holiday list in the EA covers 2024-2030; update before 2031.
 - Needs the terminal (or MT5 VPS) running; missed 16:00/16:10 NY times are logged.
