# Run 3: nonstop research (Hazza Dec 3 22:44 UTC "keep running recommended things to do never stop")
Gates: pre-2024 t>=2, 2024+ t>=1 net>0, random >= 95%, frozen unseen markets/years, Exness costs/min lots, worst drop < $300 (coordinator allows < $400 on $1k), no overfitting.

## Data check (Dec 3 22:50 UTC): PASS
- BTC Binance vs Yahoo closes median diff 0.087% (3,363 days). NDX vs QQQ same-day corr 0.980, lag corr -0.06 (dates aligned); in US/EU DST mismatch weeks corr 0.990 (748 days) -> no date shift.

## B77: crypto daily cross-sectional reversal (buy yesterday's worst of 11 Exness coins, hold 1 day): FAIL
- Worse than a random coin (2024+ rnd 4%); unseen 25 coins also fail. Losers keep losing.
## B78 (mirror, disclosed): buy yesterday's best coin: FAIL
- 2017-23 t1.58, unseen t1.69-2.23 but win 45%, $1k drops -$1,200 to -$3,600. Not his style either.
## B79: big gap-up continuation in large US stocks (2 ATR gap, close in top half, hold 1 day): FAIL
- Frozen 27 stocks 2012-23 t-0.89, 2024+ t-1.80.

## B80 (Dec 4 00:30 UTC): improve Set C leg 1 US500_DN3_UP (pre-listed variants), ^GSPC daily, US500 0.14 lot at 6,850, Exness cost
| variant | 1990-2011 | 2012-23 | 2024+ |
| BASE (buy close, first up close, max 10) | 74% win $48/yr drop -$232 rnd 99% | 75% $35/yr -$153 rnd 93% | 78% $87/yr -$69 rnd 100% |
| ENTRY_OPEN (buy next open) | 75% $48 -$231 | 70% $27 -$163 rnd 84% | 73% $63 -$68 |
| EXIT_PROFIT (first close above entry) | 90% $40 -$297 rnd 88% | 92% $44 -$181 rnd 86% | 95% $95 -$83 |
| EXIT_UP_OR_5 | same as base | | |
| DN2 | 68% $47 -$246 rnd 83% | 74% $56 rnd 80% | 73% $92 rnd 88% |
| DN4 | 78% $26 -$197 | 85% $23 -$107 | 88% $63 -$60 (frozen weaker: NDX 2024+ t-0.1, ETFs 2012-23 t0.5) |
- Verdict: keep BASE unchanged. Entry timing matters: buying at the next open instead of the close costs ~25% of profit since 2012 and fails random -> Vembit/any bot must buy near the 16:00 NY close.
- EXIT_PROFIT gives 90-95% wins at similar $/yr but fails random (86-88%) - same story as B69. Not adopted.
- Markets: DN3_UP on NDX holds (t 4.1/2.9/3.0) but USTEC 0.05 lot drop -$339 (1990-2011) / -$300 (2012-23): over $300, inside the $400 allowance; $65-117/yr. DJI weaker (2024+ t1.2), RUT fails pre-2012. Candidate only, not added (would stack on the US500 leg's drops).

## B81 (Dec 4 01:00 UTC): Set C leg 2 BTC_WKND_RSI2 as ONE order (simple-bot version), hourly Binance, pre-listed variants
- One order at the signal close (E0): 2017-23 win 79% t1.73 rnd 90%, 2024+ win 75% t1.20, $30-54/yr, drop -$85/-$102 -> weaker than the paper DCA version ($79-159/yr); fails t>=2.
- One bar late (E1, next hourly close): profit falls ~30-40%, rnd 80/92%. NOTP (no take-profit): slightly better $ (t1.58/1.47) but win 71%.
- Weekdays: no edge (t -1.3 to 0.25) -> weekend effect confirmed again. Other coins 2024+: all negative (ETH, SOL, XRP, BNB, ADA, LTC) -> BTC only.
- Verdict: no improvement. For Vembit: keep the full paper rules (up to 3 orders, TP 0.1 ATR, stop 1 ATR) and enter right at the hourly close; a late or one-order copy loses most of the edge.

## B82 (Dec 4 02:00 UTC): DN3_UP (Set C leg 1 rule) on 16 non-US indices: 0/16 pass
- Works 1990-2011 on some European indices (FTSE t3.5, CAC t2.6, IBEX t2.4, AEX t2.3) but dead 2012-23 everywhere (t -1.8 to 1.8). GER40 drops -$820 to -$878 at 0.1 lot.
- Like IBS, the 3-down effect is US-only. Don't run it on GER40/UK100/JP225.

## B83 (Dec 4 04:10 UTC): portfolio check of the live set + Set C leg 1 (closed P&L, min lots, today's prices; intra-trade dips not counted)
- Singles 2017+: USTEC IBS $297/yr drop -$148; US500 DN3 $62/yr -$84; BTC Williams $307 -$280; NR4 $208 -$131; weekly Williams $184 -$210.
- Best low-risk mix: IBS + DN3 + NR4: $566/yr 2017+ (2024+ $404/yr), drop -$150, worst year +$299. All five together: $1,057/yr, drop -$282.
- BUT crash eras (no BTC data): USTEC IBS 1990s drop -$737, 2000-02 -$598 at today's prices; US500 DN3 only -$48 / -$43 (closed P&L; -$232 with intra-trade lows, B80).
- So US500 DN3 is the safest leg; USTEC IBS carries Nasdaq-crash risk beyond the $300-400 limit. No new rule; information for the real-money choice.

## B84 (Dec 4 06:00 UTC): crash-risk swap, worst point inside trades counted, today's prices
| era | USTEC IBS 0.05 | US500 IBS 0.14 | US500 DN3 0.14 |
| 1990-99 | $30/yr drop -$767 | $32 -$130 | $33 -$88 |
| 2000-02 | $5 -$706 | -$11 -$216 | $89 -$92 |
| 2003-06 | $164 -$127 | $103 -$52 | $41 -$32 |
| 2007-09 | $328 -$230 | $230 -$236 | $74 -$232 |
| 2010-19 | $141 -$297 | $45 -$145 | $20 -$103 |
| 2020-23 | $380 -$180 | $214 -$102 | $73 -$110 |
| 2024+ | $232 -$177 | $92 -$117 | $87 -$69 |
- US500 IBS (already on paper, us500_ibs_paper.py) keeps every era's drop under $240 at 0.14 lot; USTEC IBS breaks $700 in 1990s/2000-02. For real money prefer US500 IBS / US500 DN3 over USTEC IBS. Not a new rule.

## B85 (Dec 4 08:05 UTC): one US500 bot taking IBS<0.2 OR 3-down, first up close exit: FAIL
- More trades and $88-142/yr 2003-2026 (drop -$117 to -$236), but 1990-99 rnd 56%, 2000-02 rnd 50% ($-2/yr), 2024+ rnd 93%.
- ETFs pooled 2012-23 t0.4. Worse than DN3 alone on unseen years -> keep the two rules separate (DN3 alone beats random in every era).

## B86 (Dec 4 10:10 UTC): US500 DN3 + take-profit limit at entry + 0.25 ATR: FAIL
- Win rises to 83-89% but $/yr halves (1990s $2/yr t0.5, 2000-11 $17 t1.8, 2012-23 $22, 2024+ $44 vs base $33/$60/$35/$87). Frozen weaker (ETFs 2012-23 t-0.3).
- The small TP cuts the winners that pay for the losers. Keep the base exit (first up close).

## B87 (Dec 4 12:10 UTC): calm-market guard (20-day vol < 25%) on USTEC/US500 IBS: FAIL
- NDX 1990s still -$646 drop with the guard (-$767 without), profits cut ~40% since 2003. US500 guard: drops similar, profit lower.
- Side finding: IBS (no guard) loses to random entries in 1990-99 (NDX rnd 7%, SPX 45%) and 2000-02 (50%/38%): IBS is a post-2003 effect; DN3 beat random in every era (B80/B86). Another reason to prefer US500 DN3 as the core index leg.

## Improvement (Dec 4 13:40 UTC, Hazza "keep doing smart ideas and improve everything")
- ibs_paper/trend_paper.py: the CALM book decided "NY session finished" with a fixed 21:00 UTC (winter only). Now uses the New York clock (16:00 NY), right in summer and winter. Checked on 5 sample times (summer/winter, before/after close, after UTC midnight). Backup of the old file in the scratchpad.

## B88 (Dec 4 13:45 UTC): weekly 3-down on US500: FAIL
- 1990-2002 t0.6 rnd 47%, 2024+ win 40% (n5); frozen ETFs t -0.1 to 1.7. Only 2012-23 works. The 3-down effect is a daily one.

## Check (Dec 4 17:15 UTC): mix_paper index books (incl. Set C US500_DN3_UP) convert Yahoo timestamps with America/New_York zoneinfo -> DST-correct; no change needed.
## B89 (Dec 4 17:15 UTC): DN3_UP on gold, silver, oil, FX and bond ETFs: 0/12 pass
- Gold (GC=F) t0.2/0.3/1.1, XAU 1 oz drops -$423 to -$879. Bonds TLT works pre-2024 (t2.6/2.3) but 2024+ t-0.2. Equity-only effect.

## Dec 4 17:30 UTC: Hazza away, full permission to find ideas/skills on GitHub. Read (not run) tradermonty/claude-trading-skills (public) for ideas; all tests are my own code.
## B90: Stockbee momentum burst (4% up day on rising volume, close near high, no prior run-up; hold 3 days, stop = signal-day low), 54 stocks: FAIL
- Discovery stocks t0.5/1.1/0.6; frozen 2012-23 t2.25 but 1990-2011 t0.4 and 2024+ t1.1 rnd 93%; win ~49%, $1k/trade drops -$500 to -$2,300.
## B91: exhaustion / undercut-reclaim hammer (undercut 5-day low, reclaim, long lower wick, after a 3% pullback; first up close exit): FAIL
- SPX 2012-23 90% win t4.7 but only 20 trades, 1990-2011 t0.3 rnd 44%, 0 trades 2024+. ETFs t-0.4/0.3/1.0. Stocks 2012+ t2.0/2.9 but 1990-2011 rnd 6%.

## B92 (Dec 4 17:50 UTC): COT contrarian (leveraged funds crowded short = 10th pct of 3 years -> buy), CFTC TFF data (publicreporting.cftc.gov, saved in data_cot/): FAIL
- Timing check: COT is as of Tuesday, released Friday 15:30 ET; I act at the close of the first session >= report date + 6 days (Monday) -> no look-ahead even on holiday-delayed releases.
- US500 2009-15 win 83% t3.0 rnd 90%; 2016-23 t1.6 rnd 63%; 2024+ t0.0. NDX/DJI/BTC similar: no era-stable edge, 2024+ dead everywhere. Crowded-long side: nothing.

## Check (Dec 4 19:40 UTC): paper_bots ledgers looked missing in `ls` on the network mount but exist (test -f + read): US500_DN3_UP updated 13:34 NY, 0 trades, ACTIVE. Mount listings can lag; read files directly.
## B93 (Dec 4 19:45 UTC): BTC_WKND_BAND exit variants (pre-registered): MEAN exit = SHADOW paper
| exit | 2017-23 | 2024+ |
| BASE 12 h (paper) | win 65% t3.04 rnd 100% $52/yr drop -$45 | win 71% t1.90 rnd 97% $43/yr drop -$43 |
| MEAN (first close >= SMA20, max 12 h) | win 68% t2.93 rnd 100% $39/yr drop -$37 | win 79% t1.83 rnd 100% $33/yr drop -$31 |
| MID (first close in profit) | win 89% t2.33 | win 86% t0.66 rnd 77% -> fail |
- MEAN frozen on 8 other coins: 2024+ all positive (t0.6-2.5), rnd 92-100%; pre-2024 XRP/DOGE ~0. Passes the gates, but it is a variant of the active bot, not a new edge (same entries), and makes ~25% less.
- -> SHADOW paper BTC_WKND_BAND_MEAN (paper_bots/crypto_wkband.py exit="mean", run_all.py crypto group). Checked on Sep 2026: same entries, mean exit after 4 h on one trade (+$3.98 vs +$3.17).

## B94 (Dec 4 20:20 UTC): weekday mirror of the band dip (placebo for B93): FAIL as expected
- BTC weekdays 12 h exit: 2017-23 t0.05 rnd 13%, 2024+ t-1.10; MEAN exit t0.97 / -0.72. ETH and 8 coins mostly ~0. The weekend effect is real (weekdays have none).

## Dec 4 21:15 UTC: repo's own daily lab (trader-lab/daily.py fetch + backtest, 177 variants, 40 symbols, IS to 2014, OOS to 2021, HOLDOUT after): log daily_lab_dec4.log
- Data: daily.py maps Yahoo timestamps with the symbol's gmtoffset; daily bars are stamped at the session open, so the date never crosses midnight in summer or winter -> dates OK (DST cannot shift a daily date).
- Only s_r3 (Connors R3) passes (holdout t2.65, placebo p 0.000); still passes at 10 bp. On SPY/QQQ/DIA/IWM alone it fails (OOS t0.46, holdout t0.44).
## B95: frozen re-test of R3 on names the lab never used: FAIL
- 38 unseen large stocks: 1996-2011 t10.2, 2012-23 t2.77 rnd 100%, 2024+ t1.64 rnd 90%; $1k/day pooled drop -$406/-$672/-$518 (> $400). Survivor bias (today's big names).
- 33 unseen ETFs: 2012-23 t0.08 rnd 8% -> fails. Not added.

## Dec 4 21:30 UTC: repo's hourly lab (trader-lab/hourly.py, 732 sessions 2023-12 to 2026-12, 49 symbols, 54 variants): 0 passers
- Best: gap/first-hour extend (holdout t1.99 but OOS t-1.74), first-hour momentum (post t0.14). Time-of-day, lunch, ORB60, 80-20, stretch: all negative. Log hourly_lab_dec4.log.

## Dec 4 21:45 UTC: repo's 5-minute lab (trader-lab/lab.py, 68 sessions Aug-Dec 2026, 40 symbols, 5 bp): 0 survivors
- ORB5, noise band, gap, intraday momentum, lunch, EOD reversal: none positive in-sample and out-of-sample. Only 68 sessions -> weak evidence either way. Log lab5min_dec4.log.

## B96 (Dec 4 21:55 UTC): DN3 overnight only (buy close, sell next open): FAIL
- US500 2012-23 t1.57 rnd 86%, $9/yr; NDX 2012-23 t0.99; ETFs 2012-23 t-1.9. 2024+ strong (t~3) but one era. Keep the first-up-close exit.

## Fix (Dec 4 21:55 UTC): signals.py USTEC IBS now follows the paper ledger
- Dec 4: Yahoo daily-chart QQQ IBS 0.20 (< 0.2 -> signal said HOLD/buy) vs ledger (5-min bars at 16:10 NY) 0.21 (no buy). signals.py now reads ibs_paper/ledger.csv for the same session and uses its IBS and position. Re-run: "none today", matching the ledger. Backup in scratchpad (signals.bak).

## Dec 4 22:10 UTC: repo's trend lab (trader-lab/trend.py, 17 ETFs 1998+): 0 passers (no strategy beats equal-weight in every period). daily.py freeze: added s_d7 and s_donch (fill=open) as near misses for the lab's forward test (results/frozen.json).

## B97 (Dec 4 22:20 UTC): robustness of ACTIVE BTC_WKND_BAND on 2h / 4h bars (same 12 h hold)
- All 12 cells have positive mean return (BTC 2h/4h +24 to +105bp), but few trades: BTC 2h 2017-23 t0.75 rnd 70%, 4h t0.48. ETH 2h strong (t2.18/4.27).
- Read: the effect is not a 1-hour-bar fluke (same sign everywhere), but the 1h version is the one with enough trades to trust. No change.

## B98 (Dec 4 22:40 UTC): month-end pension rebalancing on US500 (new to this repo): FAIL (near miss, consistent but too weak)
- Rule: at the close of the 4th-last trading day, US500 MTD return minus long-bond fund MTD return; trade against the winner (long if bonds won, short if stocks won) to month-end close.
- SIGN version (VUSTX bonds): 1990-2011 t1.02 rnd 87% $13/yr; 2012-23 t1.93 rnd 98% $27/yr; 2024+ t1.67 rnd 93% $35/yr; drop -$266. 2nd source TLT: same picture (2024+ rnd 86%).
- Frozen ^DJI/^RUT mostly positive (DJI t1.2-3.1), ^NDX weaker. z>1 versions too few trades (t<1 in 2012-23).
- Positive in every era but random-check misses 95% in 2024+ and money is tiny ($13-35/yr at min lot). Not added.

## B99 (Dec 4 22:50 UTC): big bond-rally day -> buy US500 (rates lead-lag): FAIL (dead since 2024)
- Signal: long-bond fund (VUSTX to 2002, TLT after) daily return > 1.5 sd of prior 60 days; buy US500 at close.
- BU_UP (exit first up close, max 5): 1990-2011 win 71% t2.56 rnd 99% $33/yr; 2012-23 win 73% t2.53 rnd 98% $35/yr; 2024+ win 67% t0.26 rnd 36% $4/yr. Frozen NDX/DJI positive to 2023.
- Worked for 34 years, then stopped when stocks and bonds started moving together (2022+). Fails the 2024+ gate. Bond-selloff shorts/longs: nothing.

## B100 (Dec 4 23:00 UTC): weekly short-term reversal across 54 large US stocks (buy the 3/5 worst weekly losers above their 200-day average): FAIL (decayed)
- K5: 1996-2011 t3.98 rnd 100% $239/yr; 2012-23 t2.07 rnd 78% $121/yr drop -$415; 2024+ t0.37 rnd 17%. K3 and "only in down weeks" same story.
- Classic reversal effect was strong before 2012 and no longer beats random picks of the same stocks. Not added.

## B101 (Dec 4 23:10 UTC): lunar cycle (days around new moon vs other days): FAIL
- US500 new-moon days: 1990-2011 +5.4 bp/day vs other days (t 1.41); 2012-23 t 0.36; 2024+ t -0.38. DJI/RUT/NDX same fade-out. BTC/ETH: new moon worse since 2024 (t -2.2/-1.7). No effect.
- Also checked: CBOE put/call history (2006-2019 only) cannot meet the 2024+ gate; AAII sentiment download blocked by the site (not retried).

## B102 (Dec 4 23:30 UTC): earnings-season index drift: FAIL
- US500 daily return in peak earnings weeks (trading days 8-30 after quarter-end) vs other days: +4 to +5 bp/day better in every era but t 0.67-1.26; DJI/RUT/NDX same (t 0.3-1.6). Too weak to trade.
- US500_DN3_UP split by season: better in season on US500 (52/42 bp vs 26/26) but the other way on NDX and DJI since 2012. No filter added; keep DN3 as is.

## Dec 5 01:50 UTC: paper-bot checks
- BTC_WKND_RSI2 (Active, Set C) took 2 paper trades Sat Dec 5 00:00/01:00 UTC, both take profit +$3.93 (worst -$3.54). Fills come from 5-min Binance bars, so same-hour entry/exit is handled in order. OK.
## B103 (Dec 5 01:55 UTC): US500_DN3_UP filled at 16:10 NY (paper/EA time) instead of the 16:00 close, SPY 5-min 2016-2026
- Data/DST check passed: 09:30 open-bar spike (9-12 bp vs 4-6 bp before) in summer, winter and the US/EU mismatch weeks.
- 16:00 close: 2016-23 n94 win 78% +34.7 bp t2.47; 2024+ n41 win 80% +60.5 bp t2.76.
- 16:10 fill:  2016-23 win 73% +30.7 bp t2.17; 2024+ win 76% +57.3 bp t2.68. Costs ~4 bp/trade (~$0.35 at 0.14 lot). Rule still holds at the real fill time. No change.

## B104 (Dec 5 02:25 UTC): ACTIVE BTC_WKND_BAND fill-timing stress (hourly Binance, base 12 h exit)
- On time:      2017-23 win 65% +48 bp t3.04 $52/yr drop -$45 | 2024+ win 71% +43 bp t1.90 $43/yr
- 1 h late:     2017-23 win 58% +30 bp t1.89 | 2024+ +35 bp;  2 h late: 2017-23 +17 bp t1.12 | 2024+ +40 bp
- +5 / +10 bp extra slippage: +43 / +38 bp (2017-23), still t>2.4.
- Read: the bot must buy right at the signal hour's close (EA/paper do: they act at the new bar). A late fill loses about 40% of the edge. Extra spread hurts much less. No change.

## B105 (Dec 5 02:55 UTC): MONTHEND_FIX (Set C leg 3) window check, Yahoo 1h FX Mar 2024 - Nov 2026 (London clock via zoneinfo, so UK summer/winter time handled)
- 14 signal month-ends (S&P month move > +/-3%). 7-pair basket, mean per event, before costs:
  13-14 +3.1 bp (t1.3) | 14-15 -0.9 bp | 15-16 (the paper window) +13.0 bp t3.63, 13 of 14 won | 16-17 -2.5 bp | 14-16 +12.1 bp
- The move sits exactly in the hour before the 16:00 London fix and is gone after it. Paper timing (enter 15:00, exit 16:00 London) is right. No change.

## B106 (Dec 5 03:30 UTC): volume filter on BTC_WKND_BAND (signal-hour volume vs prior 7-day hourly mean; Binance 1h klines from data.binance.vision): FAIL
- BTC high volume (>2x): 2017-23 n28 +33 bp t0.65 (worse than all trades, +48 bp t3.04); 2024+ n7 only. Low volume (<1x): 2017-23 +1 bp. ETH: no help either.
- The middle volume bucket holds most of the profit, but that was not pre-registered, so it is not used. Keep the bot unfiltered.

## B107 (Dec 5 03:45 UTC): taker-sell imbalance filter on BTC_WKND_BAND (Binance 1h taker-buy share): FAIL
- Seller flush (taker-buy share < 0.45): BTC 2017-23 +49 bp (same as all trades), 2024+ +39 bp, random-subset check 55%/40%. Buy-back (>= 0.5) weaker. ETH no help. Order flow adds nothing, as in earlier runs. Keep the bot unfiltered.

## B108 (Dec 5 04:15 UTC): BTC_WKND_BAND split by the prior US500 week (down week vs up week): FAIL
- BTC after a down stock week +60/+42 bp, after an up week +42/+43 bp (2017-23 / 2024+); random-subset 30-71%. ETH flips sides. Stock-market mood does not help. Keep unfiltered.

## B109 (Dec 5 04:40 UTC): "Sell in May" season split of US500_DN3_UP: FAIL (no season filter)
- US500 Nov-Apr vs May-Oct: 1990-2011 36 vs 35 bp; 2012-23 55 vs 8 bp (t 2.3); 2024+ 68 vs 62 bp. Only one era differs; DJI/NDX no difference; RUT flips in 2024+. Summer trades still pay. Keep trading all year.

## B110 (Dec 5 05:10 UTC): weekend band mirrors (short spikes in a downtrend, short any spike, buy dips in a downtrend): FAIL
- Short spike below SMA200: 2017-23 positive on all 9 coins (BTC +36 bp, rnd 100%) but 2024+ negative on 6 of 9 (BTC -21 bp). Short any spike and downtrend dip-buys: ~0 or negative.
- Only the original (long dip in an uptrend) works in both eras. No change.

## B111 (Dec 5 05:35 UTC): mechanism test, weekend band dip on US market holidays (weekdays, no S&P session), 9 coins pooled: inconclusive, nothing to trade
- Holidays: 2017-23 n93 -68 bp; 2024+ n45 +102 bp (too few, flips sign). Normal weekdays: +3 / -14 bp. Weekends: +40 bp t3.8 / +53 bp t4.5.
- The weekend effect is real and strong on the pooled coins in both eras; holidays do not copy it, so it is not simply "US stocks closed". Nothing new to trade.

## B112 (Dec 5 06:05 UTC): ALT weekend band basket (rule frozen from BTC_WKND_BAND; 7 alts, $600 per trade, assumed 15 bp alt-CFD cost): FAIL on drop
- ALT7 all signals: 2017-23 n619 win 53% +31 bp t2.38 $180/yr rnd 96%, drop -$418; 2024+ n295 win 57% +50 bp t3.60 $304/yr rnd 100%, drop -$242.
- 16 unseen coins: 2017-23 +40 bp t4.1 (13/16 coins positive), 2024+ +20 bp t2.0 (8/16) but drop -$871/-$618 (many coins dip together on the same weekend).
- The edge is real across coins, but stacking many alt trades in the same selloff breaks the $400 limit.
## B113 (pre-registered follow-up): same basket, max ONE open alt trade at a time: FAIL
- 2017-23 -2 bp, 2024+ +12 bp (t0.8); unseen coins ~0. The first signal of a selloff is the weak one; the profit sits in the deeper, later dips. Not added. BTC_WKND_BAND (Active) + ETH_WKND_BAND (Shadow) stay as they are.

## B114 (Dec 5 06:30 UTC): alt weekend band basket, max 3 open trades, $400 each: NEAR MISS, not added (alt basket closed)
- ALT7 at 15 bp: 2017-23 n540 win 53% +29 bp t2.04 $99/yr drop -$256; 2024+ n243 win 56% +45 bp t3.07 $148/yr drop -$121. At 30 bp: 2017-23 t1.00.
- 16 unseen coins at 15 bp: 2017-23 +27 bp t2.31; 2024+ +10 bp t0.71 (weak); at 30 bp 2024+ negative.
- Fails the unseen-market check since 2024 and doubles-cost check; alt CFD costs at Exness are only assumed; win rate ~53% (not the many-small-wins style). FRED liquidity data was blocked by the network proxy (not retried).

## B115 (Dec 5 06:55 UTC): weekend cross-section reversal in crypto (Saturday 00 UTC buy Friday's worst coin above SMA200): FAIL
- 9 main coins, 12 h hold: 2017-23 +46 bp but random-coin check 53% (same as picking any coin); 2024+ +4 bp. 48 h hold: same. Unseen 16 coins mixed. Picking the loser adds nothing beyond the weekend drift.

## B116 (Dec 5 07:25 UTC): index shock-day reversal (US500 falls > 2 ATR, closes near the low -> buy close, sell first up close): FAIL
- 1990-2011 win 85% t2.21 rnd 98%; 2012-23 win 72% t1.12 rnd 86%; 2024+ 9 of 9 won. Only ~4 trades a year, $10-25/yr; 2012-23 misses the random check; frozen RUT negative before 2012. Not added (rare and weak in the middle era).

## B117 (Dec 5 07:50 UTC): short US500 after 3 / 5 up closes (mirror of DN3): FAIL
- UP3: 1990-2011 $13/yr t1.37; 2012-23 -$4/yr; 2024+ -$29/yr. UP5 similar. Up-streaks do not reverse; only down-streaks do (the long-only DN3 stays).

## B118 (Dec 5 08:15 UTC): BTC_WKND_BAND with a resting limit buy at the band (fills intra-hour) instead of buying the hourly close: FAIL (keep close entry)
- BTC limit: 2017-23 n263 win 65% +27 bp t1.95 rnd 93% $66/yr drop -$111; 2024+ n100 +32 bp t2.33 rnd 97% $65/yr drop -$49.
- Base close entry: +48 bp t3.04 $52/yr drop -$45 / +43 bp $43/yr. Limit gives twice the trades at half the edge, more drop, misses the random check before 2024. Alts: mixed, same pattern.

## B119 (Dec 5 08:45 UTC): US500_DN3_UP with one add (second 0.14 lot after a 1-ATR further drop): FAIL (keep single order)
- US500: win 74->79% and more $/yr in every era (+$23/+$9/+$16), but worst drop grows faster: -$232 -> -$379, -$153 -> -$237; profit-per-drop worse in all 3 eras. DJI/RUT same. Not added.

## B120 (Dec 5 09:10 UTC): USTEC_DN3_UP (Set C's 3-down rule on USTEC, 0.05 lot, cost 2.12 pt): PASS -> SHADOW paper
- ^NDX: 1990-2011 n310 win 71% $117/yr drop -$340 t4.23 rnd 100%; 2012-23 n144 win 74% $65/yr drop -$300 t3.00 rnd 95%; 2024+ n33 win 76% $100/yr drop -$48 t3.11 rnd 95%.
- 2nd source QQQ (Yahoo): 1999-2011 +87 bp t4.16, 2012-23 +44 bp t3.10, 2024+ +65 bp t3.14. QQQ 5-min (2016+, DST open-spike check as B103): 16:10 fill +56/+63 bp vs 16:00 close +56/+69 bp.
- Together with US500_DN3_UP on one $1k account: drop -$432 in 1990-2011 (over $400) -> run it as its own shadow book, not added to Set C.
- Paper: mix_paper.py XB/B book "USTEC_DN3_UP" (rob="DN3_UP" on the NQ/^NDX feed, same engine as US500_DN3_UP) + run_all.py indices group, SHADOW. Engine check on Sep-Dec bars: 2 trades (Nov 2 +$5.44, Nov 16 -$4.85). Ledger start 2026-11-30, 0 trades yet.

## Dec 5 09:20 UTC: Hazza's new rule "Dont test from 1990 just from 2000" -> eras now 2000-2011 / 2012-2023 / 2024+ (B121 restatement)
- US500_DN3_UP: 2000-11 n164 win 74% $60/yr drop -$232 (Oct 2008) | 2012-23 $35/yr drop -$153 | 2024+ $87/yr drop -$69.
- USTEC_DN3_UP: 2000-11 n172 win 73% $167/yr drop -$307 (Feb 2001) | 2012-23 $65/yr drop -$300 | 2024+ $100/yr drop -$48.
- Both on one $1k: 2000-11 $228/yr drop -$432 (Oct 2008) | 2012-23 $100/yr drop -$365 | 2024+ $187/yr drop -$73 -> still over $400, USTEC_DN3_UP stays its own shadow bot.
- Set C (US500 DN3 + BTC_WKND_RSI2 + MONTHEND_FIX): only the US500 leg existed before 2012 -> 2000-11 $60/yr drop $232; 2012-23 and 2024+ unchanged ($146 / $201 per yr).
- $1k mix (mix1k.py): its 2000-11 numbers were already from 2000 (US slot +$87/yr drop $176; QuantConnect check said that drop is closer to ~$284); 2012+ unchanged.
- Dec 5 09:16 UTC update (Hazza left it to us): judge on 2012-2023 + 2024+; 2000-2011 only as a crash check (2008 drop < $400). USTEC_DN3_UP + US500_DN3_UP together fail that crash check (-$432), so nothing changes.

## B122 (Dec 5 09:35 UTC, new periods): DN3_UP on US30 (^DJI) and US2000 (^RUT), $1,000 per trade: FAIL
- DJI 2012-23 t1.95 rnd 83%, 2024+ t1.20 rnd 86%. RUT 2012-23 t2.10 rnd 84%, 2024+ t2.09 rnd 90%. Positive but do not beat random entries. 3-down works best on US500 and USTEC only.

## B123 (Dec 5 10:00 UTC, new periods): ONE-SLOT 3-down (US500 0.14 lot or USTEC 0.05 lot, one trade at a time, US500 first): PASS -> SHADOW mix DTS_DN3_SLOT
- 2000-11 (crash check) n214 win 71% $124/yr drop -$232 | 2012-23 n191 win 76% $57/yr drop -$210 | 2024+ n48 win 79% $103/yr drop -$69.
- vs US500 3-down alone: $35 -> $57/yr (2012-23), $87 -> $103 (2024+), profit/drop better in both judged eras; 2008 drop unchanged ($232). Both legs already beat random on their own (B80, B120).
- Paper: paper_bots/mix1k.py "DTS_DN3_SLOT" combines the US500_DN3_UP and USTEC_DN3_UP ledgers with one slot (no new trade logic), start 2026-12-04, kill $400.

## B124 (Dec 5 10:25 UTC): DTS_DN3_SLOT + BTC_WKND_BAND on one $1k (MONTHEND_FIX left out: no FX hourly before 2024 here)
- SLOT+BTC: 2017-23 n226 win 72% $135/yr drop -$110 | 2024+ n97 win 75% $146/yr drop -$69.
- US500 3-down + BTC: 2017-23 $96/yr drop -$110 | 2024+ $130/yr drop -$69.
- The slot adds ~$16-39/yr with the same worst drop. Supports using DTS_DN3_SLOT as the index leg of a $1k mix once it proves itself on paper. (Mix ledgers already combine; no new bot.)

## B125 (Dec 5 10:55 UTC): crash check (2000-2011 drop < $400, new period rule) of the robust index paper bots, using their own robust_rules.plan() on daily cash closes: ALL PASS
- 2000-11 drops: US500_R_QMD4 -$247, US500_R_BAND -$259, US500_R_3DN -$350, USTEC_R_RSI2 -$272, US500_DN3_UP -$232, USTEC_DN3_UP -$279 (all < $400; all profitable in every period).
- Known exception (B84): ACTIVE USTEC IBS (ibs_paper) had -$706 in 2000-02 at 0.05 lot -> fails the crash check; fine for paper, not for real money as a single $1k bot.

## B126 (Dec 5 11:20 UTC): wider one-slot book (US500 DN3 > USTEC DN3 > US500 R_QMD4 > USTEC R_RSI2): FAIL (keep the 2-leg slot)
- 4-leg: 2012-23 $50/yr drop -$326 | 2024+ $103/yr drop -$123. 2-leg (same plan() code): $55/yr drop -$210 | $106/yr drop -$69. More legs crowd out the better 3-down trades and raise the drop.

## B127 (Dec 5 11:50 UTC): 3-down split by day-3 close location (IBS < 0.3 vs >= 0.3): FAIL as a filter (keep all signals)
- Weak-close signals carry most of the profit in 2012-23 (US500 $28 of $35/yr, NDX $52 of $65), but in 2024+ the strong-close side earned more per trade on both. Dropping either side cuts $/yr; drops barely change. No filter.

## B128 (Dec 5 12:20 UTC): crypto "down into the weekend" (Sat+Sun down [WKD2] or Fri+Sat+Sun down [WKD3] -> buy Sunday UTC close, sell first up day, max 5): FAIL
- BTC WKD2: 2017-23 n56 win 64% +121 bp t1.67 rnd 90%; 2024+ n36 win 89% +151 bp t3.83 rnd 98%. ETH weaker (t1.2/1.3). Alts: strong since 2024 on SOL/XRP/ADA, weak or negative before.
- Strong only since 2024 (one regime); misses the random check in 2017-23. Not added; worth a re-look after more 2025-26 data.

## B129 (Dec 5 12:55 UTC): turn-of-month index long (buy close 2nd-to-last trading day, sell close 3rd trading day): FAIL
US500 2012-23 $25/yr t1.38 rnd 62%, 2024+ $33/yr rnd 56%; USTEC 2012-23 $55/yr rnd 64%, 2024+ rnd 65%; USTEC 2000-11 drop $464.
Frozen DJI/RUT: rnd 39-63% since 2012. The TOM effect was real before 2012 (rnd ~90%) but is no better than random holds now. Nothing on paper.

## B130 (Dec 5 13:30 UTC): ETH/BTC (and alt/BTC) ratio mean reversion, z20 <= -2 / >= +2, exit z back to 0 or 10 days: FAIL
ETH long-ratio 2018-23 n47 win 34% -$1,411 (rnd 0.4%: worse than random), drop $1,504; short-ratio -$1,355. Frozen 8 alt/BTC pairs mostly negative 2018-23.
Crypto ratios trend after 2-sd moves instead of reverting. (Also two-legged with a short, not halal.) Nothing on paper.

## B131 (Dec 5 14:05 UTC): crypto hour-of-day long (best BTC hour picked on 2018-21 = 21:00 UTC, held 1 hour): FAIL
In-sample 2018-21 +4.4 bp/trade after cost (t1.9). Frozen: BTC 2022-23 -5.3 bp (t-2.2, drop $436 at $1k), 2024+ +0.6 bp (t0.4); ETH 2022-23 -8.9 bp; 16 other coins pooled negative after cost.
Hour-of-day effects in crypto do not hold out of sample. Nothing on paper.

## B132 (Dec 5 14:35 UTC): "first dip after a new 52-week high" (down close within 5 sessions of a 52-week closing high, exit first up close): FAIL
US500 2012-23 -$1/yr (rnd 2%), 2024+ $21/yr rnd 10%; USTEC $37/$30 per yr rnd 25-28%; DJI/RUT rnd 13-69%. Win rates ~70% but WORSE than random entries with the same exit:
shallow dips near highs bounce less than ordinary days. Dip-buys need a real dip (3 down closes etc.). Nothing on paper.

## B133 (Dec 5 15:05 UTC): BTC weekend move -> Monday US500/USTEC (lead-lag): FAIL
Monday open->close on BTC Fri->Sun return: 2018-23 t+0.9 (US500) / -0.1 (USTEC), 2024+ t-2.4 / -2.7 (reversal, only 135 Mondays, 4 big weekends). Sign not stable; Mon->Tue t -0.3 to -0.8.
No trade rule run (pre-registered gate: same sign |t|>2 in both eras). Nothing on paper.

## B134 (Dec 5 15:35 UTC): bullish key-reversal day (lower low, close above prior high, after a decline), exit first up close: FAIL
US500 2012-23 -$2/yr rnd 19%, 2024+ n6; USTEC $14/yr rnd 76%; DJI/RUT rnd 5-76%; BTC/ETH rnd 33-61%. Rare (2-4 a year) and no better than random entries.
Candle reversal days add nothing to index or crypto dip-buying. Nothing on paper.

## B135 (Dec 5 16:10 UTC): relative-weakness shock (USTEC down and >= 1% worse than US500 on the day -> buy, exit first up close): FAIL
USTEC 2012-23 $38/yr t2.03 rnd 92%, 2024+ $76/yr rnd 89% (both under 95%); 2000-11 crash drop $692 (over $400). Frozen RUT rnd 38-75%, DJI too few.
Close to DN3 in spirit but weaker and fails the crash check. Nothing on paper.

## B136 (Dec 5 16:45 UTC): sector-breadth washout (all 9 SPDR sectors down today + US500 down 2 of last 3 -> buy at close, exit first up close): NEAR MISS, not on paper
- USTEC 0.05: 2012-23 n196 win 70% $86/yr t3.13 rnd 97.2% drop $203; 2024+ n23 win 91% $141/yr rnd 100%; 2000-11 crash drop $307. Non-DN3 days alone still +$73/$66 per yr. All own gates met.
- US500 0.14: 2012-23 $42/yr t2.43 rnd 93.7% (under 95%), 2024+ $63/yr rnd 99.5%.
- B136b frozen follow-up (pre-registered): DJI 2012-23 rnd 94% ok; RUT 2012-23 rnd 74% FAIL. Neighbours on USTEC: all-9-down without the US500 condition rnd 96% ok;
  8-of-9 down rnd 84% FAIL (and 2000-11 drop $459). 2 of 4 robustness checks fail -> the exact setting looks partly lucky. Not put on paper.

## B137 (Dec 5 17:10 UTC): crypto breadth washout (>= 90% of 35 coins down on the UTC day + BTC down 2 of 3 -> buy BTC/ETH, exit first up close, max 5): FAIL
BTC 2018-23 $259/yr t2.16 rnd 94.6% but drop $431 at $1k; 2024+ $93/yr rnd 46%. ETH 2018-23 rnd 81%, 2024+ -$44/yr. Faded since 2024. Nothing on paper.

## B138 (Dec 5 17:45 UTC): Bollinger re-entry (close back above the lower band after closing below it), exit first up close: FAIL
US500 2012-23 $3/yr rnd 29%; USTEC $14/yr rnd 43%; DJI/RUT rnd 1-53%. Waiting for the re-entry loses the bounce: buying while still below the band (R_BAND) is the version that works. Nothing on paper.

## B139 (Dec 5 18:20 UTC): credit dip (HYG high-yield bond ETF down 3 closes -> buy the index, exit first up close): FAIL
US500 2012-23 $28/yr rnd 64%, 2024+ rnd 80%; USTEC $57/$64 per yr rnd 70-73%; DJI/RUT rnd 33-78%. Non-DN3 days add ~nothing on US500. Credit dips don't beat random index entries. Nothing on paper.
(Paper ledgers checked same time: all 78 DTS ledgers readable; a handful of trades since Nov 30, no errors.)

## B140 (Dec 5 18:50 UTC): global washout (>= 90% of 23 country ETFs down + US500 down 2 of 3 -> buy index, exit first up close): FAIL
US500 2012-23 rnd 52%, USTEC rnd 63%, DJI/RUT rnd 51-52% (2000-11 was ~95%: an old effect). The breadth idea does not carry to a second universe,
which also weakens the B136 sector-breadth near miss (keep it off paper). Nothing on paper.

## B141 (Dec 5 19:25 UTC): index limit dip-buy (after a down close, limit 0.5 ATR below it next day, must trade through; exit first up close): FAIL
US500 2012-23 $5/yr rnd 1%; USTEC $70/yr rnd 29%; DJI/RUT negative 2012-23. Intraday limit fills catch falling knives: worse than buying a random price on random days.
Same lesson as B118 (BTC): buy the close after the signal, not a resting limit. Nothing on paper.

## B142 (Dec 5 19:55 UTC): gold/silver ratio reversion, single long leg (buy silver when the ratio is 2 sd high, buy gold when 2 sd low): FAIL
Silver leg 2012-23 -$42/yr rnd 14% drop $603; gold leg 2012-23 $21/yr rnd 90%, 2024+ rnd 69%. Like crypto ratios (B130), the metal ratio does not snap back reliably. Nothing on paper.

## Dec 5 20:20-20:55 UTC: 1-min histdata rebuilt (container reset had wiped /tmp/claude-0/w)
SPXUSD / NSXUSD / XAUUSD 2012-Nov 13 2026 re-downloaded (75 files), prep.py -> dstfix/fix.py (2019+ mismatch-week +60 min) -> audit_v2.py:
ALL PASSED (SPX/NDX 122 checks, gold 77: official close, 9:30 spike, gold 17:00 break, summer/winter, US/EU mismatch weeks, Yahoo daily 2nd source).
Ref files for the 2nd-source check built from the Yahoo daily JSONs in the lab (^GSPC, ^NDX, GC=F).

## B143 (Dec 5 20:55 UTC): intraday momentum (overnight-to-10:00 move >= 0.5% -> trade the same direction 15:30-16:00 NY): FAIL
US500 2012-23 n958 win 51% -$8/yr gross -0.2 bp; 2024+ -$33/yr (t-2.6, reversal). USTEC -$17/-$35 per yr. No last-half-hour momentum on index CFDs after costs. Nothing on paper.

## B144 (Dec 5 21:05 UTC): end-of-day reversal on big down days (day <= -1% by 15:50 NY -> buy 15:50; exit 16:00 or next 10:00), 1-min v2 data: FAIL
US500 exit 16:00 2012-23 -$8/yr (t-1.9: the last 10 minutes keep falling), exit next 10:00 -$5/yr; USTEC -$16 / +$12 per yr rnd 0-31%; gold negative. No MOC reversal edge. Nothing on paper.

## B145 (Dec 5 21:35 UTC): overnight-panic reversal (index <= prior close -1% at 08:00 NY -> buy 08:00, sell 10:00), 1-min v2, cost x2 for overnight spread: FAIL (pre-registered 1%)
US500 1%: 2012-23 n89 win 48% $5/yr t0.7 (rnd 97%), 2024+ rnd 85%. USTEC 1%: $17/$22 per yr t1.45, rnd 99.9/93%.
Reported neighbour 1.5% looks cleaner (US500 win 65%/88%, USTEC 65%/72%, rnd 100%, t ~2) but only $11-29/yr at min lot, ~4-6 trades/yr, and it was not the pre-registered setting.
Idea noted for a frozen re-test if more index 1-min data is added; not on paper.

## B146 (Dec 5 22:30 UTC): FROZEN test of B145's 1.5% overnight-panic reversal on UK100 / JP225 (histdata 1-min, new download): FAIL
Data: UKXGBP and JPXJPY 2012-Nov 2026 pass audit_v2 (93 / 89 checks incl. mismatch weeks + Yahoo 2nd source); GRXEUR fails audit (known: different instrument 2020-23) -> skipped as pre-registered. Feb-Jul 2023 skipped (histdata holes).
Pre-open (open - 90 min) <= prior cash close -1.5% -> buy, sell open + 30 min, 2 bp cost: UK100 2012-23 n22 -3.9 bp; JP225 n72 +5.7 bp t0.8, 2024+ n42 -12.9 bp. Pooled 2012-23 rnd 92.5%, 2024+ mean -15.8 bp rnd 5%.
The US 1.5% result does not carry to other markets -> treat it as luck. Nothing on paper.

## B147 (Dec 5 22:45 UTC): gold 3-down on clean 1-min sessions (17:00 NY closes, buy 18:05 after rollover, exit first up close): FAIL
2012-23 n139 win 51% -$54/yr rnd 23%, drop $1,471 (1 oz at today's price); 2024+ $252/yr rnd 84% (bull market drift). Confirms B89 on clean data: 3-down is an equity-index effect only. Nothing on paper.

## B148 (Dec 5 23:15 UTC): JP225 lunch-break reversal (morning <= -1% -> buy 12:30 Tokyo, sell cash close), 1-min v2 audited: FAIL
JP225 2012-23 n124 win 47% -2.2 bp rnd 59%; 2024+ +12.8 bp rnd 99% (only recent). Short mirror ~0. UK100 lunch analog negative. Nothing on paper.

## B149 (Dec 5 23:45 UTC): 3-down on HOURLY bars in the US cash session (exit first up hour or 16:00): FAIL
US500 2012-23 n804 win 56% -$36/yr (t-3.5, worse than random), USTEC -$43/yr; 2024+ ~0. Intraday down-runs keep going; the 3-down edge exists only on daily closes. Nothing on paper.

## B150 (Dec 6 00:15 UTC): weekend-gap reversal (Sunday reopen <= Friday close -0.75% -> buy reopen+5 min, sell Monday 10:00 NY): FAIL (too few, t<2)
US500 2012-23 n26 win 73% $8/yr t1.1 (rnd 99.5%), 2024+ n8 $16/yr; USTEC n28 $16/yr t1.3, 2024+ rnd 41%; gold frozen n4-6 negative. Only ~2 trades/yr and t well under 2. Nothing on paper.

## B151 (Dec 6 00:50 UTC): late-day flush (last 30 min of the cash session <= -0.5% -> buy 16:10 NY, sell next 10:00): NEAR MISS, not on paper
- US500: 2012-23 n91 win 59% $14/yr t1.50 rnd 99.2% drop $87; 2024+ n17 win 71% $20/yr rnd 97.8%.
- USTEC: 2012-23 n114 win 56% $25/yr t1.47 rnd 98.7%; 2024+ n24 win 71% $75/yr t2.77 rnd 99.9%.
- Beats random in every era but fails the pre-registered t > 2 in 2012-23 on both, and the money is small ($14-25/yr at min lot).
- B151b frozen (informative): JP225 (14:30-15:00 flush, buy 15:10, sell next 09:30) 2012-23 n72 +36 bp t2.2 rnd 100%, 2024+ n15 rnd 97%; UK100 2012-23 n34 +2 bp rnd 52%.
- Mixed transfer (JP yes, UK no) -> keep as an idea; a pooled pre-registered test would be needed before paper.

## B152 (Dec 6 01:40 UTC): FROZEN test of B151 late-day flush on 3 unseen indices (CAC40, ASX200, HSI; new histdata download): FAIL
- Data: all three pass audit_v2 mismatch-week checks, but the original close-match audit has no rules for them, so a 2nd-source check was added: our price at the official close minute vs Yahoo close.
  CAC40 and HSI match best at shift 0 (corr 0.986 / 0.990) = OK. ASX200 matches better at +60 min (corr 0.999 vs 0.967) = clock problem in histdata AUXAUD -> its result is NOT trusted (do not use AUXAUD until fixed).
- Rule unchanged (last 30 min <= -0.5% -> buy close+10 min, sell next open+30, 2 bp): CAC 2012-23 n67 -0.3 bp; HSI n30 +19 bp t0.7; pooled 2012-23 rnd 86.6% (under 95%). 2024+ only 10 trades.
- With B151's t1.5 and B151b's UK100 miss, the late-day flush is not robust enough for paper. Closed.

## B153 (Dec 6 01:55 UTC): US midday reversal (down >= 1% from the open by 12:00 NY -> buy 12:00, sell 16:00): FAIL
US500 2012-23 n96 win 46% -$1/yr rnd 44%, 2024+ rnd 4%; USTEC rnd 27-69%; CAC frozen rnd 36-59% (HSI produced no rows: lunch-break bars missing at 12:59, not fixed since the rule already fails). Nothing on paper.

## B154 (Dec 6 02:25 UTC): gold NY-morning flush reversal (08:00 -> 11:00 NY <= -1% -> buy 11:00, sell 16:30): FAIL
2012-23 n102 win 50% -$38/yr (t-1.6, rnd 1%: drops keep going), drop $481; 2024+ +$38/yr rnd 77%. Nothing on paper.

## B155 (Dec 6 03:00 UTC): Asia-close shock -> US day (JP225 or HSI cash close <= -1.5% -> buy US500/USTEC 09:31-16:00 NY): FAIL
JP signal: 2012-23 rnd 35-58% (US500 -$1/yr), only 2024+ strong. HSI signal: 2012-23 rnd ~99% t1.8-1.9 but 2024+ rnd 36-61%. Eras flip; no stable index-to-index lead-lag. Nothing on paper.

## B156 (Dec 6 03:30 UTC): stock-bond correlation regime filter on DN3_UP (take signals only when 60-day S&P/TLT correlation < 0): FAIL
US500 $/drop 2012-23 0.16 vs 0.21 unfiltered, 2024+ 1.05 vs 1.31; USTEC 0.18 vs 0.19 and 0.14 vs 2.26 (since 2024 most signals are in positive-correlation regimes). No filter; keep plain DN3. Nothing changed.

## B157 (Dec 6 04:00 UTC): saturation check (no new test)
Checked the remaining ideas against all logs (run3 NOTES + dca_ibs WIDE_*/TENHOUR/BIGRR_*): EIA oil events, OPEX, TOM, London reversal, lead-lag, COT, VIX, breadth, credit,
calendar, candles, ICT, volume profile, gaps, ORB, intraday momentum/reversals, crypto weekend/hour/ratio/breadth have all been tested and failed.
Since B120/B123 (both 3-down, Dec 5) 36 more families failed; 3 near misses (B136 sector breadth, B145 1.5% overnight panic, B151 late-day flush) each failed their frozen check.
Plan: keep one new pre-registered family per wake but at a slower pace (hourly), and favour truly new data (new markets/data sources) over more variants on the same index data.

## B158 (Dec 6 05:05 UTC): one-slot mega-cap pullback (worst 2-day loser among M7 above SMA200 after 2 down closes, $1k, exit first up close): FAIL
M7 2012-23 n678 win 67% $274/yr t4.1 rnd 98%, but 2024+ -$17/yr rnd 27% (dead since 2024), drop $391. Frozen 40 other large stocks: rnd 48-58%. Nothing on paper.

## B159 (Dec 6 06:05 UTC): verification of the 3-down bots on real CFD 1-min prices (histdata v2, audited), entry 16:10 NY CFD price, exit 16:00 CFD: HOLDS
US500_DN3_UP 2012-23 n139 win 70% $31/yr t2.50 (daily-close test $31 t2.53); 2024+ n40 win 80% $91/yr t3.63 ($99).
USTEC_DN3_UP 2012-23 n132 win 69% $48/yr t2.19 ($51 t2.31); 2024+ n32 win 75% $100/yr t3.02 ($111).
Real CFD fills cost only ~0-10% of the profit. No change to the bots (both stay as they are; DTS_DN3_SLOT inherits this).

## B160 (Dec 6 07:10 UTC): calm-vol double sizing for the 3-down bots (2x min lot when 20-day vol < 1-year median): FAIL (pre-registered "both indices")
US500: $/drop 0.23 vs 0.21 (2012-23), 1.84 vs 1.31 (2024+), crash drop $257 -> slightly better. USTEC: 0.26 vs 0.19 but 2024+ 1.86 vs 2.26 (worse), 2012-23 drop $360.
The US500 gain in 2012-23 is marginal (0.02) and it adds lots; keep fixed min lot. No change.

## B161 (Dec 6 08:10 UTC): one-slot M7 3-down (worst 3-day loser among M7 with 3 lower closes, $1k, exit first up close): FAIL
M7 2012-23 n527 win 68% $287/yr t4.4 rnd 100%; 2024+ $115/yr but t0.8 rnd 62%. Frozen 40 large stocks: rnd 54-55%, drop $789. The M7 result is the 2012-23 mega-cap bull run, not a transferable rule. Nothing on paper.

## B162 (Dec 6) XAU_L10 base-form frozen transfer to silver: FAIL
Data: histdata v2 XAUUSD/XAGUSD 1-min, audit_v2 PASS (XAG 61 checks, ref SLV). Session close 17:00 NY, entry 19:00 NY, exit first up close (max 10), 3 bp, $4,200 notional, skip Feb-Jul 2023.
- XAUUSD 2012-23: n73 win 51% -$24/yr t-0.46 rnd 33% drop $727 | 2024+: n24 win 71% $156/yr rnd 69% drop $653
- XAGUSD 2012-23: n66 win 42% -$184/yr t-2.32 rnd 5% drop $2,632 | 2024+: n27 win 56% $220/yr rnd 56%
Verdict: silver fails -> XAU_L10 flagged GOLD-ONLY. Also: base form (no adds/TP) on CFD 17:00 closes does NOT beat random on gold 2012-23; the Active bot's edge comes from its adds/TP and COMEX daily-close timing. Next (B163): replay the exact paper XAU_L10 rules on CFD 1-min fills to check the Active bot holds.

## B163 (Dec 6) XAU_L10 exact paper rules on CFD fills: already verified, HOLDS (no new run)
dstfix/results/compare.txt (exact bot: 0.01 lot, 3 adds x1.5, TP 0.05 ATR, stop 1.5 ATR, on histdata v2 XAUUSD after both DST fixes):
$33/yr 2012-23, $67/yr 2024+, drop $111/$50, win 99/100%, n 151/51 -> PASS. So the bot holds on CFD fills; B162 shows its edge is the
tiny-TP + adds structure (base 1-order form ~random), and it is gold-only (silver fails). XAU_L10 stays Active, flagged gold-only.

## B164 (Dec 6 11:30 UTC) FROZEN DN3_UP (3 down closes, buy close+10 min, exit first up close) on CAC40/UK100/JP225/HK50 CFD 1-min v2: FAIL
Audit: dataguard_v2 pass all 4. $1,000 notional, 2 bp. 2012-23: CAC n159 $15/yr t0.73; UK n165 $5 t0.32; JP n161 $28 t1.41; HK n154 -$4 t-0.18.
2024+: CAC $47 t2.39; UK $1; JP $130 t3.19; HK $43 t1.29. Pooled 2012-23 n639 mean $0.79 rnd 66% (needs 95%); pooled 2024+ rnd 99%.
3-down dip is a US-index effect in 2012-23 on CFD fills; its 2024+ strength abroad is the recent bull market. Nothing on paper.

## B165 (Dec 6 12:20 UTC) Gold-silver intraday lead-lag (08:20-11:00 NY lead >= 0.5%, laggard flat -> trade laggard 11:00-16:55): FAIL
v2 1-min, dataguard pass. Silver leg 2012-23 n30 $23/yr t1.32 rnd 95.2% but 2024+ n19 -$7/yr rnd 54%; frozen gold-lag leg 2012-23 -$8/yr rnd 23%. Too few trades and no catch-up out of sample. Nothing on paper.

## B166 (Dec 6 13:25 UTC) US500 vs USTEC late-day spread reversion (|NDX-SPX 09:35-15:30| >= 0.6%, trade 15:30-15:58): FAIL
v2 1-min, dataguard pass, half days removed. USTEC leg 2012-23 n270 -$17/yr t-1.82 rnd 0.5% (spread keeps widening into the close, not reverting); 2024+ +$6 rnd 80%.
Frozen US500 leg 2012-23 +$7/yr rnd 99.5% but 2024+ -$8 rnd 10%. The 2012-23 "continuation" flips in 2024+, and $ are tiny at min lots. Nothing on paper.

## B167 (Dec 6 14:25 UTC) Lunch-break reversal (morning move >= 0.8% -> fade it in the afternoon session): FAIL
v2 1-min, dataguard pass, 2 bp, $1,000 notional. JP225 2012-23 n415 -$6/yr t-0.51 rnd 55%; 2024+ n177 $24/yr rnd 94%. Frozen HK50 2012-23 n561 -$3/yr; 2024+ -$27/yr. No lunch-break edge in Asian indices. Nothing on paper.

## B168 (Dec 6 15:25 UTC) European open vs US500 overnight mispricing (|gap - SPX move| >= 0.4% -> fade 08:05-10:30 London): FAIL
v2 1-min, dataguard pass. UK100 2012-23 n719 -$17/yr rnd 32%; 2024+ -$58/yr rnd 0.3%. Frozen CAC40 2012-23 -$27/yr; 2024+ -$34/yr. Opening mispricing does not revert in the first 2.5 h (if anything it extends). Nothing on paper.

## B169 (Dec 6 16:30 UTC) Gold 08:30 NY data-spike follow-through (|08:29->08:35| >= 0.3%, trade with it 08:36-10:00): FAIL
v2 1-min, dataguard pass. Gold 2012-23 n220 -$23/yr rnd 52% (gross ~$0/trade); 2024+ -$43/yr. Frozen silver 2012-23 -$50/yr; 2024+ +$60 rnd 82%. Post-release gold drift is ~zero both ways (no fade either). Nothing on paper.

## B170 (Dec 6 17:30 UTC) Crypto US-open continuation (|09:00->11:00 NY| >= 1% -> trade with it 11:00-16:00 NY, weekdays): FAIL (2018-23)
Binance 1h, UTC stamps (us stamps 2025+ handled). BTC+ETH pooled 2018-23 n1030 -$0.58/trade rnd 51%; 2024+ n540 +$2.55/trade rnd 100% (ETH t3.13, BTC t1.42).
Frozen 16 coins 2018-23 -$0.96/trade rnd 51%; 2024+ n5223 +$1.07/trade rnd 100%.
Fails the pre-registered 2018-23 gate. WATCH ITEM: US-hours continuation appears on all coins only since 2024 (spot-ETF era). Not on paper; recheck after 6+ more months of data before any new test.

## B171 (Dec 6 18:35 UTC) Big-gap fade from open+30 min to close (|gap| >= 1 ATR): FAIL
v2 1-min, dataguard pass, US half days removed. US pooled 2012-23 n1046 -$0.29/trade rnd 21%; 2024+ +$0.61 rnd 94%. Frozen UK/CAC 2012-23 -$0.58 rnd 6%; 2024+ +$0.28.
Same picture as WIDE_rc gap fills: big gaps do not reverse after the first 30 min. Nothing on paper.

## B172 (Dec 6 19:35 UTC) Gold weekend reversal (week move >= 2% -> fade Fri 16:50 -> Mon 10:00 NY): FAIL
v2 1-min, dataguard pass. Gold 2012-23 n146 -$42/yr rnd 21%; 2024+ +$49 rnd 72%. Frozen silver (3%) 2012-23 -$219/yr rnd 0.6% (big weeks continue over the weekend); 2024+ -$36. Nothing on paper.

## B173 (Dec 6 20:35 UTC) Watch check of B170 crypto US-open continuation by half: STABLE in both halves (still fails the 2018-23 gate)
BTC+ETH 2024 n217 +$1.23/trade rnd 92%; 2025-26 n323 +$3.43 rnd 100% (ETH t3.29). Other 16 coins 2024 n2015 +$0.46 rnd 99.4%; 2025-26 n3208 +$1.46 rnd 100%.
Effect starts with the US spot-ETF era (Jan 2024) and grows. Plausible mechanism: US-hours ETF/institutional flow. Next (B174): frozen test on ~15 UNSEEN coins 2024-26 (Binance hourly download) + 2x cost + drop; if it holds, put on SHADOW paper labelled "post-2024 regime only".

## B174 (Dec 6 21:45 UTC) FROZEN B170 crypto US-open continuation on 15 UNSEEN coins 2024-26: FAIL (cost)
Binance spot 1h (data.binance.vision). Unseen pooled n5292: 10 bp +$0.83/trade rnd 100% (12/15 coins positive); 20 bp -$0.17/trade -> fails the pre-registered 2x-cost gate. Per-coin drops $143-$982 at $1k notional.
BTC+ETH 2024+ at 10 bp (2x their cost): n540 +$2.05/trade, drop $136-143 (but BTC/ETH are in-sample, and 2018-23 failed).
Verdict: a real but thin post-2024 effect, eaten by alt-coin costs. Not on paper. Keep as watch item: re-test BTC/ETH-only frozen in mid-2027 on the new data only.

## B175 (Dec 6 22:45 UTC) Month-end last-hour index buy (last trading day, final hour): FAIL
v2 1-min, dataguard pass. US500 2012-23 n138 -$0.06/trade rnd 62% ($-1/yr); 2024+ n34 +$1.25 rnd 99.7% ($15/yr). Frozen UK+CAC 2012-23 -$0.30 rnd 11%; 2024+ -$0.42. No month-end last-hour flow edge before 2024. Nothing on paper.

## B176 (Dec 6 23:45 UTC) Gold Asia-session reversion of the NY move (|08:20->16:50 NY| >= 1% -> fade 19:00 -> 02:00 NY): FAIL
v2 1-min, dataguard pass. Gold 2012-23 n269 -$19/yr rnd 66%; 2024+ +$51 rnd 83%. Frozen silver 2012-23 -$119/yr rnd 3% (NY moves continue in Asia); 2024+ -$43. Nothing on paper.

## B177 (Dec 7 00:45 UTC) Fade the overnight (US-hours) move in the Asian home session (JP225, frozen HK50; |overnight| >= 1%): FAIL
v2 1-min, dataguard pass. JP225 2012-23 n655 -$19/yr rnd 33%; 2024+ -$10. Frozen HK50 2012-23 -$38/yr rnd 6%; 2024+ -$55. Overnight moves are not reversed in the home session. Nothing on paper.

## B178 (Dec 7 01:50 UTC) Friday-afternoon long / Monday-morning short (US500, frozen UK100): FAIL
v2 1-min, dataguard pass. US500 Fri 14:00-15:58 long 2012-23 n567 $18/yr t1.92 rnd 99.9% but 2024+ -$12 rnd 41%; frozen UK Fri -$17/yr rnd 4.5%.
US500 Mon 09:35-11:30 short 2012-23 -$9/yr rnd 45%; 2024+ -$27. UK Mon short -$6/yr. Nothing on paper.

## B179 (Dec 7 02:55 UTC) Gold quiet-morning (range < 0.4 ATR) midday break, hold to 16:50 NY: FAIL
v2 1-min, dataguard pass. Quiet mornings rare (51 of ~920 break days). Gold 2012-23 n44 win 34% -$1/yr rnd 64%; 2024+ n7. Frozen silver 2012-23 n33 $6/yr rnd 82%. Same as WIDE_rc: compression breakouts have no edge. Nothing on paper.

## B180 (Dec 7 04:05 UTC) London opening-range (08:00-09:00) breakout on FX, hold to 16:00 London: FAIL
New data: histdata EURUSD + GBPUSD 2012-Nov 2026 (50 files) -> prep -> dstfix (+60 min in 2019+ mismatch weeks, ~204k rows) -> audit_v2 PASS (75 checks each; no Yahoo 2nd source, EURUSD=X unusable). Now in /tmp/claude-0/w/v2.
EURUSD 2012-23 n2769 -$65/yr t-3.59 rnd 2% (breakouts fade); 2024+ -$9. Frozen GBPUSD 2012-23 +$10/yr rnd 99% but 2024+ -$26. Nothing on paper.

## B181 (Dec 7 05:00 UTC) London opening-range false-break FADE on EURUSD (idea from B180 in-sample), frozen GBPUSD: FAIL
EURUSD 2012-23 n2769 +$12/yr rnd 98% but 2024+ -$45/yr; GBPUSD 2012-23 -$92/yr rnd 0.7%, 2024+ -$56. Neither follow nor fade of the London range works across pairs and eras. Nothing on paper.

## B182 (Dec 7 06:00 UTC) FX NY-morning fade of the London move (|03:00->08:00 NY| >= 0.4% -> fade 08:05-11:00): FAIL
EURUSD 2012-23 n342 +$1/yr rnd 81%; 2024+ n32 ~0. Frozen GBPUSD 2012-23 -$16/yr rnd 8%; 2024+ -$7. Nothing on paper.

## B183 (Dec 7 07:10 UTC) Gotobi Tokyo-fix (long USDJPY 08:00 -> 09:54 Tokyo on 5/10/15/20/25/month-end): FAIL
New data: histdata USDJPY 2012-Nov 2026 -> prep -> dstfix (203k rows shifted) -> audit_v2 PASS (75 checks). EURJPY frozen = EURUSD x USDJPY.
USDJPY 2012-23 n879 gross +1.9 bp/trade vs +0.1 bp other days (rnd 100%) but net only $3/yr per $1k; 2024+ n217 -$4/yr rnd 48%. EURJPY 2012-23 +$2/yr rnd 100%; 2024+ -$3.
The gotobi effect was real but tiny before 2024 and is gone since; costs eat it. Nothing on paper.

## B184 (Dec 7 08:05 UTC) Risk-off/on day -> USDJPY overnight (US500 >= 1% move by 15:00 NY -> trade USDJPY 15:00-20:00 NY): FAIL
Short leg 2012-23 n203 -$1/yr rnd 80%; 2024+ +$1. Mirror long leg 2012-23 -$3/yr; 2024+ ~0. No overnight yen follow-through after big US days. Nothing on paper.

## B185 (Dec 7 09:05 UTC) WM 16:00 London fix pre-fix drift on non-month-end days (|08:00->15:30| >= 0.3% -> trade with it 15:30-15:59): FAIL
EURUSD 2012-23 n979 -$3.5/yr (gross +0.6 bp, rnd 96%) ; 2024+ -$10/yr. GBPUSD 2012-23 +$1/yr (gross +1.6 bp, rnd 100%); 2024+ -$14/yr t-2.70.
A small pre-fix drift existed before 2024 but is below costs and reversed since. Nothing on paper.

## B186 (Dec 7 10:10 UTC) Gold London PM-fix pre-fix drift (|08:00->14:30 London| >= 0.5% -> with it 14:30-14:59): FAIL
Gold 2012-23 n789 -$56/yr (gross +1 bp vs 3 bp cost) rnd 89%; 2024+ -$49. Frozen silver 2012-23 -$87/yr; 2024+ -$181. Nothing on paper.

## SATURATION SUMMARY B157-B186 (Dec 7): 0 new passers in 30 tests. Closed families (skip in future runs unless new data):
- Frozen transfers of the US 3-down dip to non-US CFD indices (B164) and of XAU_L10 to silver (B162): US/gold-only effects.
- Intraday lead-lag / spread reversion: gold-silver (B165), US500-USTEC (B166).
- Session effects: Asian lunch reversal (B167), Asian overnight fade (B177), European open mispricing (B168), big-gap fade after 30 min (B171), London FX opening range follow AND fade (B180-181), FX NY fade of London (B182).
- Event/fix flows: gold 08:30 spike (B169), month-end last hour indices (B175), gotobi Tokyo fix (B183, real but < costs, gone 2024+), WM 16:00 fix drift (B185), gold PM fix (B186), risk-off yen overnight (B184).
- Weekly/calendar intraday: Fri afternoon / Mon morning (B178), gold weekend reversal (B172), gold Asia reversion (B176), quiet-morning breakouts (B179).
- Watch only: crypto US-open continuation (B170/B173/B174), real since 2024 but thin after alt-coin costs; re-test BTC/ETH-only on new data mid-2027.
Pattern: several effects pass 2012-23 at rnd 95%+ then flip in 2024+, and frozen markets rarely agree. Pace slowed to every 2 hours; next runs should prefer genuinely new data (new instruments, order-book/volume, fundamentals) over new rules on the same bars.

## B187 (Dec 7 12:20 UTC) Perp funding filter (skip when last funding > 0.01%) on BTC_WKND_BAND / ETH_WKND_BAND: FAIL
New data: Binance USD-M fundingRate monthly 2019-09..2026-11 (83 files each). Rebuilt bot from bn1h.
BTC 2019-23: all $20/yr drop $29 -> kept $16/yr drop $9 (skipped trades weaker, +0.69 vs +1.24). 2024+: all $57/yr -> kept $28/yr; the 7 skipped high-funding trades averaged +$11.8 (best ones).
ETH frozen: same story (2024+ $19 -> $9). Funding filter helps in 2019-23, hurts badly in 2024+. Keep bots unfiltered. Nothing changed on paper.

## B188 (Dec 7 14:25 UTC) Open-interest flush filter (keep only if perp OI fell over prior 24 h) on BTC/ETH_WKND_BAND: FAIL (narrowly), LEAD
CFTC COT (first choice) blocked: cftc.gov refused by the proxy (not worked around). Used Binance USD-M daily metrics (5-min OI) for the 311 trade days/prior days, 2021-12+.
BTC 2021-12..23: all n38 $17/yr drop $7 -> kept n20 $16/yr (mean +1.63 vs skipped +0.10). 2024+: all n49 $57/yr drop $65 -> kept n28 $40/yr drop $18 (mean +4.10 vs +2.32).
ETH frozen: kept mean > all in both eras (1.35 vs 0.89; 2.04 vs 1.61). Fails the pre-registered $/yr >= 90% rule in BTC 2024+ (40 vs 57), so no paper change.
LEAD: OI-down dips are better per trade in all 4 cells and cut BTC 2024+ drop 65 -> 18. Next (B189): frozen test on ~10 other coins with OI data (no new tuning); if kept-mean > all on most coins, consider an OI-filtered SHADOW variant.

## B189 (Dec 7 16:25 UTC) FROZEN B188 OI-flush filter on 10 other coins (SOL DOGE AVAX DOT ATOM ETC XLM TRX FIL NEAR): FAIL (narrowly)
Binance USD-M daily metrics for 1,492 trade/prior days. $1,000 notional, 10 bp.
2021-12..23: kept beats all on 9/10 coins; pooled all n360 +$4.28/trade -> kept n233 +$7.31.
2024+: kept beats all on only 6/10 coins (pre-registered need 7); pooled all n445 +$4.37 -> kept n262 +$5.16.
Verdict: pre-registered gate missed by one coin in 2024+, so no paper change. Evidence leans positive (pooled better in both eras, 15/20 coin-eras). WATCH: re-test frozen on new data mid-2027; do not re-tune.

## B190 (Dec 7 18:25 UTC) Taker sell-pressure filter (taker buy/sell vol ratio < 1 in the hour before entry) on the weekend band dip: FAIL (narrowly)
BTC kept > all both eras (0.74 vs 0.69; 6.03 vs 3.34). ETH 2021-23 kept 0.44 < all 0.59 -> fails; 2024+ 2.27 > 1.61. Frozen 10 coins: kept > all 7/10 in both eras, pooled 4.63 vs 3.68 and 4.92 vs 4.37.
Same as B188-189: order-flow/positioning filters improve the dip mildly and consistently but miss the strict gates; they also halve trade count (fewer $ per year). No paper change. WATCH with the OI filter; re-test both frozen mid-2027.

## B191 (Dec 7 20:45 UTC) Oil EIA-report follow-through (Wed |10:29->10:35 NY| >= 0.5% -> with it 10:36-14:25): FAIL
New data: histdata WTIUSD + BCOUSD -> prep -> dstfix -> audit_v2 PASS (WTI 64 checks incl. daily corr vs Yahoo CL=F; Brent 70; v2/USOIL.npy = link to WTIUSD for Brent's partner check).
DATA GAP: histdata has NO WTIUSD for 2024-01..2026-05 (empty files); Brent complete.
WTI 2012-23 n199 -$6/yr rnd 51%; Brent 2012-23 n156 -$8/yr rnd 44%; Brent 2024+ n13. No EIA follow-through. Nothing on paper.

## B192 (Dec 7 22:30 UTC) Brent-WTI spread mean reversion (20-day z >= 2, exit |z| < 0.5 or 10 days, $500 per leg): FAIL
v2 daily 16:50 NY closes, both pass audit_v2. 2012-17 n58 win 59% -$7.5/yr; 2018-23 n50 win 64% +$0.3/yr; full rnd 65%. Spread reverts often but costs on 4 fills eat it. Nothing on paper (and no WTI 2024+ data anyway).

## B193 (Dec 8 00:25 UTC) UKOIL_L10 exact paper rules on histdata Brent CFD fills: already verified, HOLDS (lookup, no new run)
dstfix/results/compare.txt (exact bot GLN10HF, after both DST fixes): $36/yr 2012-23, $102/yr 2024+, drop $126/$145, win 93/96%, n 112/26 -> PASS. UKOIL_L10 stays Shadow as set.
A frozen WTI check is not possible for 2024+ (no histdata WTI Jan 2024-May 2026) and B162 showed the base 1-order form is not where these L10 bots' edge comes from, so it was skipped.

## B194 (Dec 8 02:30 UTC) Frozen 3-down on Euro Stoxx 50 (histdata ETXEUR): NOT RUN - data unusable
histdata ETXEUR has data only Jan 2012-Feb 2019 (17 of 25 files empty), last price ~9,009 (Euro Stoxx 50 is ~3,000-5,000: wrong instrument or scale), and audit_v2 FAILS (autumn 2013 open spike fits +60 min). Not used. ETXEUR blocked.

## B195 (Dec 8 04:45 UTC) FROZEN 3-down on FX daily (17:00 NY closes, buy 17:10, exit first up close), 5 pairs: FAIL
New data: histdata AUDUSD + USDCAD 2012-Nov 2026 -> prep -> dstfix -> audit_v2 PASS (31/29 checks).
2012-23: AUDUSD -$3/yr, USDCAD +$17 t3.17, EURUSD -$1, GBPUSD +$1, USDJPY +$16 t2.10 (2/5 clearly positive; need 4). Pooled n914 +$0.36/trade rnd 94.6%; 2024+ pooled +$0.39 rnd 55%.
Note: USD-long pairs (USDCAD, USDJPY; also existing paper bots USDJPY_DN3 and USDCAD_RSI2) carry it; it is a USD-dip effect, not a general FX one. Nothing new on paper.

## B196 (Dec 8 06:45 UTC) FROZEN "USD-dip 3-down" (buy USD after 3 USD-down 17:00 NY closes) on unseen USDCHF + NZDUSD-inverted: FAIL
New data: histdata USDCHF + NZDUSD 2012-Nov 2026 -> prep -> dstfix -> audit_v2 PASS (31/30).
USDCHF 2012-23 -$6/yr (fails "both positive"); NZDUSD-inv +$14 t1.71. Pooled 2012-23 rnd 63%; 2024+ +$0.33/trade rnd 57%.
Extra unseen legs (inverted EUR/GBP/AUD): 2012-23 all mildly positive (t 0.5-1.5) but 2024+ mixed. B195's USDCAD/USDJPY strength does not generalise to a USD-dip rule. Nothing on paper.
v2 FX now: EURUSD GBPUSD USDJPY AUDUSD USDCAD USDCHF NZDUSD.

## B197 (Dec 8 08:45 UTC) Cross-sectional FX 1-day reversal (7 majors vs USD; buy worst, sell best, hold 1 day): FAIL
v2 CFD 1-min, all 7 pass audit_v2. 2012-17 -$53/yr t-2.36; 2018-23 -$76/yr t-4.29; 2024+ -$72/yr t-2.84; rnd 74% (random pairs also lose costs; gross ~0).
Daily FX cross-sectional reversal is absent; 6 fills a day of cost bury it. Closes the FX ranking family (with RANK bots). Nothing on paper.

## B198 (Dec 8 10:50 UTC) Perp-discount filter (premium index < 0 at entry) on the weekend band dip: FAIL (clearly)
New data: Binance USD-M premiumIndexKlines 1h, 12 coins 2021-11..2026-11 (61 files each).
Kept trades are WORSE everywhere: BTC 0.58 vs 0.91 and 1.76 vs 3.34; ETH 0.83 vs 0.89 and 0.60 vs 1.61; frozen 10 coins kept>all only 2/10 in both eras (pooled 3.17 vs 4.29, 3.19 vs 4.37).
Most dips already trade at a perp discount; the few with a premium do better. Opposite of the forced-selling idea. Nothing on paper.

## B199 (Dec 9) WEEKDAY OI-flush band dip: FAIL
Weekday hourly band dip (close < SMA20-2sd, > SMA200, exit 12h), keep only if perp OI fell over 24 h. Metrics downloaded for trade days only (OI coverage 100%).
BTC: all -$76/yr (2021-23), -$59/yr (2024+); kept (OI down) -$26/yr and +$3/yr (mean +0.10, drop $171). ETH kept -$37/yr and -$14/yr (worse than all in 2021-23).
Frozen 10 coins: kept beat all on 6/10 (2021-23) and 4/10 (2024+); pooled kept mean +0.25 then -1.09.
The plain weekday dip loses; OI-down only makes it lose less. Weekend effect stays weekend-only. OI filter family: closed for weekdays.

## B200 (Dec 9) Cross-sectional crypto 1-day reversal (buy worst 3 of 18 coins, hold 24 h, 10 bp/side): FAIL
Mean/day 2019-21 +0.10% (rnd 6%), 2022-23 -0.27%, 2024+ -0.18%; full rnd 4% (worse than random coins). Losers keep losing: the opposite side (buy best 3 = momentum) is only a LEAD, not tested (single pre-registered rule; would need its own pre-reg B201 with frozen eras and cost of 18-coin spot being long-only/halal-clean). Nothing on paper.

## B201 (Dec 9) Cross-sectional crypto 1-day momentum (buy best 3 of 18 coins, hold 24 h, 10 bp/side): FAIL
Mean/day 2019-21 +0.27% (rnd 80%), 2022-23 -0.23% (rnd 48%), 2024+ +0.03% (rnd 100%, but mostly beating a falling market, ~$112/yr per $1k); full rnd 99% driven by 2019-21 and 2024+ only. Frozen 15 new coins 2024+: -0.19%/day, rnd 45% -> does not transfer. Fails 2022-23 gate and frozen gate. Cross-sectional daily crypto rules (B200 reversal, B201 momentum) closed. Nothing on paper.

## B202 (Dec 9) Weekend BTC move -> Monday US500/USTEC cash session (09:35-15:55 NY, trade with BTC weekend sign when move >= trailing median): FAIL
audit_v2 guard passed for SPXUSD/NSXUSD. US500 2018-23 n99 -$0.10/trade (win 54%, rnd 44%), 2024+ n69 -$1.09 (rnd 7%). USTEC 2018-23 -$0.17 (rnd 36%), 2024+ -$0.63 (rnd 20%). Crypto weekend moves carry no information for Monday stocks. Nothing on paper.

## B203 (Dec 9) FX weekend-gap fade (7 majors, Sunday open vs Fri 17:00 NY close, exit at gap fill / Mon 17:00 NY, stop 2x gap): FAIL on executability
Pre-registered form (enter at the first Sunday bar's open, 3 bp cost) looked like a pass: main (EUR GBP JPY AUD) n455 +$0.46/trade win 72% (2012-23), n151 +$1.27 (2024+); frozen (CAD CHF NZD) +$0.63 / +$0.92; rnd 100% (placebo = random sign on same trades, weak). But net edge is only ~0.2-1 bp per trade (~$15-20/yr per $1k) and lives in the first print only: entering 5 min after the open leaves +$0.22/+$0.06/+$0.74 (2012-17/2018-23/2024+) and 15 min later is negative in 2012-23; cost 6 bp leaves +$0.19/+$0.30/+$0.80 at zero delay, negative with a 5-min delay. The Sunday first-bar print is not tradable on Exness (wide/stale quotes), so no pass. Not on paper. WATCH only if tick data (Exness archive) show a tradable Sunday-open price with spread < 2 pips; edge size would stay < $25/yr per $1k.

## B204 (Dec 9) Gold fixed 4-hour window drift (train 2012-17, frozen 2018-23 / 2024+): FAIL
48 candidates (24 UTC start hours x long/short, entry +5 min, cost $0.40/oz). 2012-17 winner = short 06:00-10:00 UTC, +$0.23/oz. Frozen: 2018-23 -$0.62 (rnd 17%), 2024+ -$0.69; silver (same window, 3 bp) negative in all eras. Pure winner's curse; no fixed gold time-of-day drift. Nothing on paper.

## B205 (Dec 10) Crypto day-of-week drift (train BTC 2019-21, frozen 2022-23 / 2024+, 17 other coins): FAIL
Even the best of 14 (weekday, direction) candidates (Friday long) is -1.8 bp/trade after 10 bp in training; frozen BTC -9.4 bp (2022-23) and -8.8 bp (2024+), other coins -5.2 / -5.3 bp. No weekday effect survives costs. Nothing on paper.

## B206 (Dec 10) Sector-ETF 1-day reversal (9 SPDR sectors, buy worst 2, MOC to MOC, Yahoo adj closes 2012-26): FAIL
At 4 bp/side: 2012-17 -$59/yr per $1k (rnd 42%), 2018-23 -$105/yr (rnd 24%), 2024+ +$27/yr (rnd 94%); at 8 bp all eras negative. Sector reversal is just the market minus costs. Nothing on paper. Pattern now 8 straight fails (B199-B206): fixed-time, calendar, cross-sectional and crypto-positioning ideas on plain bars are saturated.

## B207 (Dec 10) FROZEN 3-down dip on Treasury bond ETFs (TLT, IEF; GLD reference): FAIL
TLT 2012-23 n164 +0.07%/trade at 8 bp (rnd 97%) but 2024+ n43 -0.09% (rnd 64%); IEF 2012-23 -0.13% (rnd 50%); GLD negative both eras (rnd 12-15%). The dip rule is equity-index specific; bonds do not carry it. Nothing on paper.

## B208 (Dec 10 09:45 UTC) No new test (no new data class ready); health check only
paper_runs/status.json 08:39 UTC: every runner job ok, fails_in_a_row 0 (paper_bots 319 s, mix, DCA/WSHORT/UKOIL/fixflow shadows, vembit_twin, all ibs_paper books). 80 DTS bots with ledgers; 22 have closed trades, 41 closed trades total so far, too few for any frozen re-check (review bars not reached). Nothing changed.

## B209 (Dec 10) VIX term-structure inversion -> next-day SPY long (new data ^VIX/^VIX3M/^VIX9D): FAIL
S1 VIX9D/VIX>1: 2012-17 rnd 97%, 2018-23 -0.06% (rnd 29%), 2024+ rnd 96%; negative at 8 bp overall (-0.07%/trade). S2 VIX/VIX3M>1 (backwardation, n250): +0.09%/trade at 4 bp (rnd 96%) but 2018-23 +0.04% (rnd 72%) and 2024+ rnd 79%; at 8 bp 2018-23 -0.04%, 2024+ +0.02%. Fails all-eras gate; weak positive tilt only. Related to the earlier finding that VIX filters help nothing. Nothing on paper. WATCH only: S2 mean is positive at 4 bp in every era; re-test frozen mid-2027.

## B210 (Dec 10) FROZEN 3-down dip on international/EM equity ETFs (EEM EFA EWJ EWZ FXI EWG): FAIL
At 8 bp, 2012-23 rnd >= 95% on 0 of 6 (EEM 85%, EWZ 87%, FXI 89%, EFA 25%, EWJ 36%, EWG 71%); means ~0 (-0.15% to +0.21%/trade). 2024+ positive on 5 of 6 (EEM/EFA/EWJ/EWG +0.4-0.5%, rnd 91-97%) but FXI -0.66%. 2024+ strength matches the US dip rebound; the 2012-23 period shows no edge. Consistent with B164: the dip rule is a US-index effect. Nothing on paper.
