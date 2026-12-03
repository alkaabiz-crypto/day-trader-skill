# FINAL SUMMARY, second 24h run (Dec 2 14:36 to Dec 3 14:25 UTC)
- 9 pre-registered batches (B68-B76), all with the standard gates. Data time check first: Binance UTC bars, Yahoo exchange dates, DST mismatch weeks.
- New passers: 0. Nothing new goes to real money.
- Near miss on SHADOW paper only: B69, the USTEC IBS entry with an exit at the first close in profit (max 10 days). 90-92% wins, about $190-220/yr at 0.05 lot, worst drop -$115 to -$185. It failed the 2024+ random-entry check, and an average loss is about 4x an average win. Ledger: ibs_paper/ustec_ibs_profit_paper.py from 2026-12-02.
- Fails: B68 high-win IBS pick; B70 200-day trend guard; B71 quick-profit exit on BTC Williams/NR4; B72 BTC big days -> US indices; B73 crypto weekly reversal; B74 pre-holiday; B75 round-number support (BTC/ETH); B76 Turnaround Tuesday (strong on NDX in every era but fails on 47 other ETFs since 2012, and half its days are already USTEC IBS days).
- Live set unchanged (4): USTEC IBS, BTC Williams, BTC NR4, BTC weekly Williams.

# Second 24-hour research run, Dec 2-3 2026 (day-trader-skill only)
Asked by Hazza Dec 2 14:36 UTC: "Keep it running for another 24 hours". Style: many small quick wins. Same gates as run 1
(research/run24h_dec1/NOTES.md). Data check: daily ETF/index bars are exchange-dated (no weekend dates); daily closes are not affected by
the US/EU DST mismatch weeks; crypto from Binance UTC as before.

## B68: higher-win versions of IBS on 30 US-traded equity ETFs (72 variants, discovery 1999-2011)
All 72 variants were eligible (t >= 3, beat random 100%) - the effect is broad. Pre-registered pick = highest win: IBS<0.05, close below the
5-day low, above the 200-day average, sell at the first close in profit (max 10 days): 89.5% win. Held on 30 ETFs 2012-23 (87%, t 3.2) and
2024+ (87%, t 3.0) and 17 unseen ETFs 1999-2011/2012-23, but FAILED on too few trades: 17 unseen 2024+ random check 86%, QQQ 51 and 15 trades.
## B69 (second pick, disclosed): the live USTEC IBS entry with exit "first close in profit, max 10 days" -> NEAR MISS, FAIL
ETFs: 85-87% win in every block, t 2.0-4.7, beats random 100% except 17 unseen 2024+ (90%) and QQQ 2024+ (86%) -> fails the 95% gate twice.
On USTEC 0.05 lot (today's price): 2012-23 90% win, $222/yr, worst drop -$185; 2024+ 92% win, $188/yr, drop -$115. But average loss is
~4x the average win (-$47 vs +$13), and 1990-2011 drops were -$593/-$483. Same money as the live exit (UP: 77% win, $221-230/yr).
So it is Hazza's "many small wins" shape with the same profit, but it did not clear the pre-registered gates. Not added to paper.
## B70: 200-day trend guard on USTEC IBS: FAIL. Crash drops barely improve (UP -$737 -> -$607; PROFIT -$593 -> -$370) and 2012+ $ falls 25-40%.
-> B69 put on SHADOW paper only (clearly labelled near miss, not a signal): ibs_paper/ustec_ibs_profit_paper.py from 2026-12-02, so the
   "many small wins" exit can be compared live with the normal USTEC IBS book. Added to the weekday ledger task.

## B71 (Dec 2 15:55 UTC): BTC Williams / NR4 entries with "first profitable close, max 5 days" exit (pre-registered)
- Williams: 2017-23 win 79% t3.35 rnd 100%, but 2024+ win 75% t0.98 rnd 45%, drop -$428 at 0.01 lot -> FAIL.
- NR4 long: 2017-23 win 81% t4.27; 2024+ win 82% t1.52, drop -$109, but random-entry 74% (<95%), 1/25 unseen coins beat random -> FAIL.
- Lesson: the profit-exit raises win rate but in 2024+ random entries with the same exit do about as well. Keep the original exits.

## B72 (Dec 2 17:30 UTC): BTC big day (>2 sd) -> next US session on NDX/SPY/IWM/DIA (pre-registered)
- Data timing: BTC Binance UTC day closes 00:00 UTC, before the next NY open (no look-ahead); Yahoo dates in exchange time.
- BTC crash -> buy US index open: 2017-23 t -1.4 to +0.1, random 5-47% -> FAIL everywhere. 2024+ slightly positive (IWM t1.56) but fails 2017-23.
- BTC spike -> sell US index: all negative/flat -> FAIL. Crypto shocks do not lead US indices.

## B73 (Dec 2 19:30 UTC): crypto weekly reversal (worst week of 8 in an uptrend -> buy next week), pre-registered
- BTC 2017-23 n19 win 79% t1.35 rnd 84%; 2024+ win 42% t0.02 -> FAIL. ETH 2024+ negative. 25 unseen coins (pooled by week): t0.94 / -0.47 -> FAIL.

## B74 (Dec 2 22:00 UTC): pre-holiday day on US indices/ETFs (pre-registered; calendar from SPY exchange dates)
- SPY/QQQ/NDX: t 0.3-1.3 in every era, random 45-81% -> FAIL. 47 ETFs pooled by day: 1990s-2011 t2.19 rnd 93%, 2012-23 t1.40 rnd 81% -> FAIL.
- Money too small anyway: USTEC 0.05 lot $16/yr since 2012.

## B75 (Dec 3 01:00 UTC): round-number support on BTC ($1,000 levels) and ETH ($100), hourly Binance (pre-registered)
- Buy limit at the round level after a dip into it, TP +0.4%, stop -1.2%, max 24h. All negative (BTC 2024+ win 66% but -17bp/trade t -7.7).
- Placebo: levels shifted by half a step behave the same -> round numbers carry no support. FAIL.

## B76 (Dec 3 05:10 UTC): Turnaround Tuesday (Monday down >= 1% -> buy Mon close, sell Tue close), pre-registered
- NDX strong in every era (pre-2012 t3.33, 2012-23 t2.80, 2024+ t1.82 win 69%), USTEC 0.05 lot ~$48/yr since 2012, drop -$78.
- But frozen gates FAIL: 47 other ETFs 2012-23 t1.06 rnd 92%, 2024+ t0.74; NDX 2024+ random 90% (<95%, only 16 trades); SPY 2024+ t0.37.
- Also 53 of 99 NDX signals since 2012 are USTEC IBS days already (overlaps the live rule). Not added. Same family as the IBS effect.
