# Pre-registration: famous daily strategies on Exness costs (written 2026-11-26, before any run)

Data (offline, from the repo's stores): US500 proxy = SPY session bars 2016-01 to 2026-11 (data/idx/spy),
USTEC proxy = QQQ (data/idx/qqq); XAUUSD and EURUSD 5-minute bars 2022-11 to 2026-11 (data/fx), daily bars cut at 17:00 New York.
Rules use their published default settings. No parameter is tuned.

Fills: signal rules decide on day t's close and trade at day t+1's open. Calendar rules (overnight, turn of month,
turnaround Tuesday) trade at the close, which an always-open CFD can do at 16:00.

Costs (Exness's own pages did not load; third-party figures, made cautious):
- spread per round trip: US500/USTEC 2 bp, XAUUSD 1.5 bp, EURUSD 1.5 bp; no commission (Standard)
- Standard swap per calendar night held (Wednesday rollovers are triple in practice; counted as calendar nights):
  indices long 6.5%/yr, short 1%/yr; gold long 5%/yr, short 1%/yr; EURUSD long 2.5%/yr, short 0.5%/yr (all /360)
- Swap-free: swap 0. Caveat: extended swap-free fees after some nights are unknown and ignored.
- stress: everything x2

Periods: indices IS 2016-2020, JUDGED 2021-01 to 2026-11. Gold/EURUSD IS to 2024-06, JUDGED 2024-07 on (short, weak).
PASS (per rule x market x account): IS net mean > 0, JUDGED t >= 3.0 (about 18 rules x 4 markets x 2 accounts tested),
JUDGED Sharpe above buy-and-hold's under the same account, still positive at 2x costs, and beating 95% of
200 circular time-shift placebos of its own position series on the judged period.
Also reported: $1,000 from 2024-01-02 to the end, with the worst drop.

Rules: buyhold, sma200, golden 50/200, tsmom 252, turtle20 (20/10), turtle55 (55/20), macd 12/26/9, supertrend 10/3,
ema 9/21 cross, rsi2 (Connors: RSI2<10 above SMA200, out close>SMA5), double7, ibs (<0.2 in, >0.8 out),
bollinger 20/2 (below lower in, above mid out), overnight (close to open daily), turn of month (last trading day-1 close
to 3rd trading day close), turnaround tuesday (Monday down close to Tuesday close), donchian-breakout long-short on gold/fx
via turtle rules; trend rules are long/flat on indices, long/short on gold and EURUSD; mean-reversion rules long-only.
Thu Nov 26 20:55:59 UTC 2026

## Batch 2 (written after batch 1's results, before batch 2 runs; same data, costs, gates)
rsi14 30/70 (long below 30, out above 70; long-short on gold/fx: short above 70, out below 30), stoch 14/3 (k<20 in, k>80 out),
williams %R 14 (<-90 in, >-10 out), cci 20 (<-100 in, >0 out), adx 14 > 25 with +DI>-DI (trend, long/flat or LS),
parabolic SAR 0.02/0.2, ichimoku (close above cloud long, below short/flat), hull 55 slope, keltner 20/2 ATR breakout,
nr7 breakout (after a narrowest-of-7 range day, long above its high, exit 5 days), inside-day breakout (same, 5 days),
3 down closes buy (out on first up close), cumulative RSI(2) (sum of 2 days < 35 above SMA200, out RSI2 > 65),
heikin-ashi colour (long green, out/short red), 10-week (50-day) SMA weekly-style filter, halloween (long Nov-Apr only).

## Batch 3: the gold-trend lead on long history (written before downloading any long data)
Data: Yahoo daily GC=F (gold futures) from 2000, plus SPY, QQQ, EURUSD=X, IEF, TLT, GLD (adjusted closes) for a dividend-correct mix rerun.
Rules, unchanged settings: sma200, ichimoku, sma50 long/short on gold; plus buyhold. Costs as batch 1 (XAUUSD 1.5 bp, swap long 5%/yr, short 1%/yr).
Judged period: 2010-01 to 2024-06 (BEFORE the batch-1 judged window, so the lead is tested on years it never saw), IS 2000-2009.
PASS: IS mean > 0, judged t >= 3 (3 rules), judged Sharpe > gold buy-and-hold's, positive at 2x costs, placebo >= 95%.
Thu Nov 26 21:36:28 UTC 2026

## Batch 4: old repo ideas re-run at measured Exness Standard costs (written before any run)
Costs (measured Standard spreads given 2026-11-26, plus 0.4 bp slippage per round trip; $0 commission):
US500/SPY and USTEC/QQQ 1.0 bp, IWM/DIA proxies 1.0 bp, XAUUSD 1.0 bp, EURUSD 1.2 bp, BTCUSD 1.5 bp (spread ~$6 on ~$60k), ETH 1.5 bp.
Overnight: Standard as batch 1 (indices long 6.5%/yr, short 1%; BTC 3 bp a night as in dtc_btc), swap-free 0.
Each repo engine runs UNCHANGED (rules, data, splits, its own pass bar); only its cost constants are replaced, from a
scratch runner, without editing repo files:
 a. lab.py 5-minute rules on the 4-year SPY/QQQ/IWM store (bar: lab.py's gates, OOS t >= 3)
 b. hourly.py time-of-day rules (its bar)
 c. candles.py parts 1 (stocks->index ETFs not possible; run as written with stocks at 1.0 bp is NOT Exness-realistic for
    single stocks, so reported only as a lower bound) and 2 (daily patterns at 1.0 bp, crypto 1.5 bp) (bar t >= 3.5)
 d. catalog.py 60 named strategies, 5 bp -> 1.0 bp, crypto 20 bp -> 1.5 bp (bar t >= 3.5)
 e. dtc_btc.py, spread 6 -> 1.5 bp, swap 3 -> 0 and 3 (its bar)
 f. oilbrain/brain.py: no measured USOIL spread was given, so its 5 bp stays; nights 1 bp -> 0 (swap-free)
 g. the 15:30 reversal shadow trial at 1.0 bp
 h. my batches 1-2 at the new costs
New lower costs make more rules look better by construction, so the bars are NOT lowered.
Thu Nov 26 21:41:18 UTC 2026

## Batch 4 follow-up (written after catalog showed coppock t 3.64 and trix_15 t 3.57 at the new costs, before any check)
Checks for coppock and trix_15, all on the catalog's own positions and judged period (2016 on):
 1. per-market judged alpha t (where does it come from)
 2. 500 circular time-shift placebos of each market's positions, pooled alpha: must beat 95%
 3. both halves positive: 2016-2020 and 2021-2026
 4. Standard account: long swap charged (ETFs/indices 6.5%/yr per calendar night, BTC/ETH 3 bp a day) - does it survive?
 5. $1,000 on BTC alone from 2024-01-01, swap-free and Standard, vs holding BTC
Only if 2 and 3 hold is it called a candidate for a forward (paper) test. It is never called proven.

## Batch 5 (written 2026-11-26 22:40 UTC, before any run): earlier years, real lot sizes
A. Coppock and TRIX 15 exactly as in catalog.py (its build()), on 2000-01 to 2015-12 only: SPY, QQQ, GLD/GC=F, EURUSD=X
   (years the catalog's judged period never used; BTC/ETH have no data then). Swap-free, 1 bp round trip.
   Confirmation needs pooled alpha t >= 2.0 on 2000-2015 AND positive in each market's mean.
B. Lot sizing on $1,000: exposure of one minimum lot at the last price (US500 0.14, USTEC 0.05, XAUUSD 0.01 = 1 oz,
   BTCUSD 0.01, EURUSD 0.01 = 1,000 EUR). Report worst historical 1-day, 1-month and peak-to-trough loss in $ at min lot.
C. Dual momentum rotation (Antonacci-style, monthly): hold the best 12-month performer of US500, USTEC, gold, BTC if its
   12-month return > 0, else cash; and a 3-asset version without BTC. Judged 2016 on (BTC from 2015). Swap-free, 1 bp.
   PASS: Sharpe above an equal-weight hold of the same assets, t on excess vs that hold >= 3.
Thu Nov 26 22:34:51 UTC 2026

## Batch 6 (written before running): Bitcoin, the only market where a 0.01 minimum lot (~$630) fits a $1,000 account
Yahoo BTC-USD daily (UTC days) 2014-09 on. IS before 2020-01-01, JUDGED 2020 on. Swap-free, 1.5 bp round trip
(spread $6.40 on ~$60k ~ 1.1 bp + slippage). Long or flat, one 0.01 lot.
Rules: sma200 (Mayer filter), mayer_dip (long when price/SMA200 < 1.0, out above 1.5), donchian 20/10, sma50/200 cross,
vol_filter (long only when 30-day realized vol is below its trailing 1-year median), weekend (hold only Fri 00:00 to Mon 00:00 UTC),
weekdays (hold Mon-Fri only), tom (last 2 and first 3 UTC days of the month), coppock and trix (catalog definitions, for reference).
PASS: IS mean > 0, judged t >= 3, judged Sharpe > BTC hold's, positive at 2x cost, beats 95% of 200 time-shift placebos.
Thu Nov 26 22:36:04 UTC 2026

## Batch 6 follow-up (written after donchian 20/10 on BTC passed at t 3.00, before any check)
Robustness, reported not tuned: judged halves 2020-2022 and 2023-2026; neighbour settings 15/7, 25/12, 30/15, 55/20;
the same 20/10 rule on ETH (2017 on, judged 2020 on); and 1-lot dollar results from 2024 on a $1,000 account.
Called a forward-test candidate only if both halves are positive, most neighbours are positive judged, and ETH is positive.

## Batch 7 (written before running): all 29 batch 1-2 rules on 26 years of US500 and USTEC
Yahoo dividend-adjusted SPY (US500, whose CFD also gets dividend adjustments) and QQQ (USTEC), 2000-01 to 2026-11.
IS 2000-2012 (two crashes), JUDGED 2013 on. Swap-free, 1.0 bp. Long or flat. Dollar results at the minimum lot:
US500 0.14 (~1.0x a $1,000 account), USTEC 0.05 (~1.3x). Same PASS bar as batch 1.
Thu Nov 26 22:38:02 UTC 2026

## Batch 8 (written before running): close-fill mean reversion, possible only because index CFDs trade at 16:00 NY
The repo found IBS's edge is the overnight bounce, lost with next-open fills. An Exness CFD can be bought at 15:59 New York.
Rules filled AT the signal day's close (approximating a 15:59 order; cost 1.5 bp to cover the gap from the official close):
 ibs_close (IBS < 0.2 in, out at the first close above the prior close), ibs_close_08 (out when IBS > 0.8),
 rsi2_close (Wilder RSI2 < 10 above SMA200, out close > SMA5), double7_close.
US500 and USTEC, Yahoo adjusted SPY/QQQ 2000 on, IS 2000-2012, JUDGED 2013 on, swap-free. Same PASS bar as batch 1.
Thu Nov 26 22:39:14 UTC 2026

## Batch 8 realism check (written after ibs_close passed, before this check)
Danger: batch 8 decides on the close AND fills at that same close (look-ahead). Realistic version, on the repo's
extended-hours 5-minute SPY/QQQ bars (data/idx, 2016-2026): signal from the 9:30-16:00 session OHLC; entry and exit
filled at the first 5-minute bar opening at or after 16:10 New York (an order placed after the cash close, while the
CFD still trades). Cost 1.5 bp. Confirmation needs 2016-2026 t >= 3 for ibs_close and ibs_close_08 on each market,
positive in 2016-2020 and 2021-2026, placebo >= 95%. Price-only data (no dividends), so buy-and-hold is understated slightly.

## Batch 10 (written 2026-11-26 ~23:00 UTC, before any run): 18 well-known intraday setups with stop-loss and take-profit
Data: repo 5-minute bars. US500 = SPY, USTEC = QQQ (data/idx, 2016-2026, session 9:30-16:00 NY, entries 9:35-15:00,
flat at 15:55). XAUUSD, EURUSD (data/fx, 2022-11 to 2026-11, session 03:00-15:55 NY, entries 03:00-12:00, Asian range
19:00-03:00 NY). One trade per setup per day (the first signal). Entry at the next bar's open after the signal bar closes.
Bracket: stop SL and target TP set from the 14-day average daily range (ADR): SL in {0.15, 0.30} x ADR, TP = R x SL,
R in {1, 2, 3} (6 variants). If a bar touches both, the STOP is assumed first. Unfilled by the flat time: out at market.
Costs per round trip (Exness measured spread + slippage): US500 1.0 bp, USTEC 0.65 bp, XAUUSD 0.85 bp, EURUSD 1.0 bp.
No swap (flat daily; swap-free anyway). Dollars at min lot: US500 0.14 (~$950), USTEC 0.05 (~$1,250), XAUUSD 0.01 (~$3,740),
EURUSD 0.01 (~$1,100).
Setups (L long, S short):
 orb15 / orb30: break of the first 15/30-minute range, both sides
 dip_open: buy when price falls 0.5 ADR below the day's open (buy low); rally_open: short 0.5 ADR above (sell high)
 vwap_pb: after 10:30 (FX: after 05:00), in the direction of price vs VWAP at 10:30, enter on the first touch of VWAP
 bb_rev: 5-min close outside Bollinger(20,2): fade it back
 rsi_rev: 5-min RSI(14) < 30 long / > 70 short
 pdhl_break: break of the previous day's high (L) or low (S)
 pdhl_fade: touch of the previous day's high (S) or low (L), i.e. support/resistance bounce
 sweep: price trades beyond the previous day's low/high, then a 5-min close back inside: trade the reclaim (liquidity sweep)
 gap_fill: open gapped >= 0.2 ADR from the previous close: trade toward the previous close at the open (indices only)
 ema_cross: 5-min EMA9 crosses EMA21 (first cross after 10:00 / FX 04:00)
 pivot_bounce: classic floor pivots from yesterday: touch S1 long, R1 short
 first30_mom: first 30 minutes moved > 0.3 ADR: continue at 10:00
 inside_break: the 2nd 5-min bar inside the 1st: trade the break of the 1st bar
 three_pb: 3 lower 5-min closes while above EMA50 -> long; 3 higher closes while below -> short
 london_break (FX/gold only): break of the Asian range after 03:00 NY
 ny_reversal: at 10:00, fade the move from the open if > 0.4 ADR
Choice and judging: the variant with the best in-sample mean is chosen per setup x market. IS: indices before 2022,
FX/gold before 2024-07. JUDGED after. PASS needs IS t > 0, judged t >= 3.0, positive at 2x cost, and beating 95% of
1,000 random-direction placebos (each trade's side flipped at random, re-simulated with the same bracket).
Thu Nov 26 22:54:56 UTC 2026

## Batch 11 (written 2026-11-26 23:40 UTC, before any run)
A. The repo's skill chain as one system (scanner > entry > exit > Time Machine > budget > risk), replayed on the 40-name
   4-year 5-minute store (data/long), 2024-01-02 to 2026-11-25, $1,000 account. Copy of bot.py's stock rule:
   at 10:17, 11:17, 12:17, 13:17, 14:17 NY, names whose 5-min close broke above the 9:30-9:45 range high and are still above,
   ranked by traded value so far; 2 a run, 5 a day; entry next 5-min open; stop = range midpoint; target 2R; out 15:55;
   $10 risk a trade (shares = 10 / (entry - stop)), notional cap $1,000; risk check: stop the day after -$30.
   Variant TM: also require the Time Machine's history check (the same rule on that stock's previous 59 sessions hit the
   target first at least as often as the stop first). Costs: 3 bp round trip (Exness stock CFD spreads are not measured; 5 bp stress).
   The news skill can't be replayed (no headline archive) and is left out; this is stated in the report.
B. Breakout strategies on daily bars (Yahoo adjusted SPY = US500, QQQ = USTEC, GC=F gold, BTC-USD), swap-free 1 bp (BTC 1.5):
   squeeze (Bollinger 20/2 width at a 120-day low, then a close above the upper band; out below the 20-day mean),
   darvas (box = 20-day high not exceeded for 3 days; buy a close above it; out below the box low),
   high52 (close at a 252-day high; out below the 50-day mean), weekly_high (close above the prior 5-day high; out below the
   prior 5-day low), nr4 (after a narrowest-of-4 range day, buy a break of its high; out after 5 days),
   williams (Larry Williams volatility breakout: buy intraday at open + 0.6 x prior range, out at the close; stop-free),
   atr_channel (close above SMA20 + 2 ATR14; out below SMA20), donchian_bracket (20-day breakout, stop 2 ATR, target 4 ATR).
   Long only (gold long and short for the channel rules). IS: before 2013 (BTC before 2020); judged after.
   PASS as batch 1 (judged t >= 3, Sharpe above holding, 2x cost positive, placebo >= 95%, IS mean > 0).
Thu Nov 26 23:33:55 UTC 2026

## Batch 11 follow-up (written after Williams volatility breakout passed on BTC t 5.96 and gold t 3.14, before checks)
Darvas results equal buy-and-hold exactly: an exit bug, so darvas is excluded (not re-run with a fix tonight).
Checks for williams (buy-stop at open + k x yesterday's range, out at the day's close):
 k neighbours 0.4 / 0.5 / 0.7 / 0.8 (reported, not chosen); halves 2020-22 and 2023-26 (gold: 2013-19 and 2020-26);
 3x cost; ETH; and the exact intraday path on the repo's 1-hour BTC bars (data/fx1h, 2024-11 on): fill at the level
 when an hour's high reaches it, exit at the last hour before 00:00 UTC; compare to the daily-bar result on the same days.

## B98 (Dec 4 22:35 UTC) PRE-REGISTERED: month-end pension rebalancing flow on US500 (not tested before in this repo)
Idea (Harvey et al. 2025): when stocks beat bonds in a month, balanced funds sell stocks into month-end; when bonds win, they buy.
Signal at the close of the 4th-last trading day of the month: rel = ^GSPC month-to-date return minus long-bond fund (VUSTX adjclose) MTD return.
z = rel / std of the same quantity over the prior 36 months. Exit at the last trading day's close (3-day hold).
Variants (all listed now): Z1 (long if z<-1, short if z>+1); SIGN (long if rel<0, short if rel>0); LONG_Z1 (long leg only).
Gates: 1990-2011 / 2012-23 / 2024+ each positive at US500 0.14 lot, 6,850, cost 0.6 pt; random check (same count, same side mix,
random 3-day windows) >=95% in 2012-23 and 2024+; drop < $400 (daily lows); frozen on ^DJI ^RUT ^NDX; 2nd source: TLT adjclose 2003+.
DST: daily closes only (exchange-time dates), cannot shift.

## B99 (Dec 4 22:45 UTC) PRE-REGISTERED: bond-rally -> stocks next day (rates lead-lag)
Signal at the close: TLT (adjclose; VUSTX before 2002-08) daily return > +1.5 x its prior 60-day std ("BOND_UP") or < -1.5 x ("BOND_DN").
Variants: BU_LONG (buy US500 at close after BOND_UP, sell next close); BU_UP (same, exit first up close, max 5); BD_SHORT (short after BOND_DN, next close);
BD_LONG (buy after BOND_DN, next close). Same gates as B98 (eras, random >=95% 2012-23 and 2024+, drop<$400, frozen ^DJI ^RUT ^NDX).

## B100 (Dec 4 22:55 UTC) PRE-REGISTERED: weekly short-term reversal across large US stocks (Exness stock CFDs)
Universe: the 54-stock list of B95 (survivor-biased; the random check draws from the same names, which controls for it).
At each week's last close: among names above their 200-day average, buy the K worst 5-day performers; sell at next week's last close.
Variants: K3, K5, and K3_DN (only weeks when SPY 5-day return < 0). $1,000 split equally, cost 10 bp per side total.
Random check: K random above-SMA200 names in the same weeks (1000 draws). Eras 1996-2011 / 2012-23 / 2024+. Drop from weekly marks. Gates as usual.

## B101 (Dec 4 23:05 UTC) PRE-REGISTERED: lunar cycle (Dichev & Janes 2003) on US500 and BTC
New moon times from the mean synodic month (29.530589 d, epoch 2000-01-06 18:14 UTC; error < 1 day, fine for a +/-3 day window).
NM: hold US500 long from the close 4 sessions before... simplified: daily close-to-close returns on days within +/-3 calendar days of new moon, long only.
FM: same around full moon (control, expected worse). Compare vs all other days (Welch t) and vs random 7-day windows. Eras 1990-2011/2012-23/2024+.
BTC: same on Binance daily 2017-23 / 2024+. CBOE put/call (2006-2019 only) and AAII (blocked) can't meet the 2024+ gate: skipped.

## B102 (Dec 4 23:30 UTC) PRE-REGISTERED: earnings-season index drift
Peak season = trading days 8-30 after each calendar quarter-end. Compare US500 daily close-to-close returns in season vs outside (Welch t),
and the US500_DN3_UP rule split by season (does it work better or worse in season?). Eras 1990-2011/2012-23/2024+. Frozen DJI/RUT/NDX.

## B106 (Dec 5 03:20 UTC) PRE-REGISTERED: volume filter on BTC_WKND_BAND (base 12 h exit)
Signal hour's quote volume vs mean of prior 168 hours. HIVOL = ratio > 2 (capitulation), LOVOL = ratio < 1. Report all, HI and LO.
Pass = the filtered version beats unfiltered on t AND $/drop in 2017-23 and 2024+, and its random check (subsets of the base trades, same count) >= 95% in both.
Frozen on ETH.

## B107 (Dec 5 03:45 UTC) PRE-REGISTERED: taker-sell imbalance filter on BTC_WKND_BAND
Signal hour taker-buy share (taker buy base / volume). SELLFLUSH = share < 0.45; BUYBACK = share >= 0.5. Same pass rule as B106. Frozen on ETH.

## B108 (Dec 5 04:10 UTC) PRE-REGISTERED: BTC_WKND_BAND split by the prior US stock week (risk mood)
US500 week (Fri close / prior Fri close): WEEK_DN (< 0) vs WEEK_UP (>= 0). Same pass rule as B106 (beat all trades, random subset >= 95% both eras). Frozen on ETH.

## B109 (Dec 5 04:35 UTC) PRE-REGISTERED: "Sell in May" season split of US500_DN3_UP
WINTER = Nov-Apr signals, SUMMER = May-Oct. Pass for a season filter: the skipped season must be <= 0 or clearly worse (t of difference > 2) in all 3 eras, and frozen on DJI/RUT/NDX.

## B110 (Dec 5 05:05 UTC) PRE-REGISTERED: mirror short of the weekend band: weekend hourly close > SMA20 + 2 SD and < SMA200 -> short, 12 h exit
Also SHORT_ANY (no SMA200 condition) and LONG_DNTREND (long band dip when BELOW SMA200). BTC, ETH, frozen 8 coins. Random weekend hours, same side, same count.

## B111 (Dec 5 05:30 UTC) PRE-REGISTERED: does the weekend band dip also work on US market holidays (weekdays with no S&P session)?
Mechanism test: if the edge comes from TradFi being closed, the band dip should also pay on US holidays. Same rule (close < SMA20-2SD, > SMA200, 12 h exit), BTC + ETH + 8 coins pooled. Compare with normal weekdays.

## B112 (Dec 5 06:00 UTC) PRE-REGISTERED: ALT weekend band basket (rule frozen from BTC_WKND_BAND, base 12 h exit)
Coins: the 8 alts of B93 (SOL XRP BNB ADA LTC DOGE LINK + ETH excluded since it has its own shadow bot) -> 7 alts. $600 notional per trade (like BTC 0.01 lot), cost 15 bp
(Exness alt CFD spread ~0.1% + 0.05% slip, ASSUMED as in earlier alt tests). Pooled account: worst drop on 12h marks (close-to-close, plus intra-trade low from hourly lows).
Gates: 2017-23 and 2024+ positive, pooled random check (each coin: random weekend hours above SMA200, same count) >= 95% both eras, drop < $400.
Unseen check: the same on the coins in npz NOT in this list (if they have enough data).

## B113 (Dec 5 06:10 UTC) PRE-REGISTERED (follow-up to B112, which failed only on drop): ALT7 basket with max ONE open alt trade at a time
(first signal in time wins; ties by fixed coin order SOL XRP BNB ADA LTC DOGE LINK). $600 and $800 per trade, 15 bp and 30 bp cost. Same gates. Unseen 16 coins same way.

## B114 (Dec 5 06:25 UTC) PRE-REGISTERED (last follow-up of B112, then the alt basket is closed): max 3 open alt trades, $400 each ($1,200 max exposure), 15 and 30 bp cost; ALT7 and unseen 16. Same gates. (FRED liquidity data blocked by the proxy; not retried.)

## B115 (Dec 5 06:50 UTC) PRE-REGISTERED: weekend cross-section reversal in crypto
Each Saturday 00:00 UTC: among BTC ETH SOL XRP BNB ADA LTC DOGE LINK with hourly close > hourly SMA200, buy the worst Friday (prior 24 h) performer;
exit Saturday 12:00 (12 h, like the band rule) [W12] or Sunday 24:00 (48 h) [W48]. $600, cost BTC/ETH own, alts 15 bp. Random: random eligible coin, same times (2000 draws).
Frozen: same on the 16 unseen coins.

## B116 (Dec 5 07:20 UTC) PRE-REGISTERED: index shock-day reversal
Day's drop (close vs prior close) > 2 x ATR14 (prior) AND close in the lowest 25% of the day's range -> buy close, sell first up close (max 10 days).
Variant SHOCK_ANY (no close-location condition). US500 eras, random same-count, drop at 0.14 lot; frozen DJI/RUT/NDX. Overlap with DN3 reported.

## B117 (Dec 5 07:45 UTC) PRE-REGISTERED: mirror of DN3 = 3 up closes -> SHORT US500 at close, cover first down close (max 10). Also UP5 (5 up closes). Eras, random, frozen DJI/RUT/NDX.

## B118 (Dec 5 08:10 UTC) PRE-REGISTERED: BTC_WKND_BAND with a resting LIMIT buy at the band (instead of buying the close)
Each weekend hour: level = prior hour's SMA20 - 2 SD (of closes up to the prior hour); if prior close > SMA200 and the hour's low < level - 1 bp -> filled at level
(or at the open if the open is already below). Exit 12 h after the fill hour's close. Compare with base (close entry). BTC, ETH, frozen 7 alts at 15 bp. Random weekend fills, same count.

## B119 (Dec 5 08:40 UTC) PRE-REGISTERED: US500_DN3_UP with ONE add (0.14 lot more) when a close is >= 1 ATR14 below the first entry, same exit (first up close, max 10 days from first entry).
Compare $/yr, drop, $/drop vs base in 3 eras (^GSPC, 6,850, 0.6 pt cost per order). Frozen DJI/RUT/NDX as % per unit. Pass = better $/drop in all 3 eras and drop < $400.

## B120 (Dec 5 09:05 UTC) PRE-REGISTERED: USTEC_DN3_UP (same rule as US500_DN3_UP on ^NDX) at USTEC 0.05 lot, NDX 27,065, cost 2.12 pt
Eras 1990-2011 / 2012-23 / 2024+, random same-count >= 95% in 2012-23 and 2024+, drop < $400; plus a combined US500+USTEC DN3 account (both rules, daily marks) drop < $400.

## B122 (Dec 5 09:30 UTC) PRE-REGISTERED (new periods: judge 2012-23 + 2024+, 2000-11 crash check only): DN3_UP frozen on ^DJI (US30) and ^RUT (US2000)
$1,000 notional per trade, cost 2 bp. Pass = both judged eras t>2 and rnd >= 95%, 2000-11 drop < $400. (Non-US indices already failed in B82.)

## B123 (Dec 5 10:00 UTC) PRE-REGISTERED: ONE-SLOT DN3 (US500 0.14 lot and USTEC 0.05 lot share one slot; a signal is taken only when no DN3 trade is open; same day both -> US500 first)
Judge 2012-23 + 2024+ (vs US500 alone: more $/yr, drop < $400); crash check 2000-11 drop < $400.

## B124 (Dec 5 10:25 UTC) PRE-REGISTERED: new Set C candidate = DTS_DN3_SLOT + BTC_WKND_BAND (0.01 BTC, 12 h exit) on one $1k (MONTHEND_FIX excluded: no hourly FX history before 2024 here)
Compare with US500_DN3_UP + BTC_WKND_BAND. Periods 2017-23 (BTC data start) and 2024+; drop < $400 by trade order (closed + intra-trade lows).

## B126 (Dec 5 11:15 UTC) PRE-REGISTERED: wider one-slot index book: US500_DN3_UP > USTEC_DN3_UP > US500_R_QMD4 > USTEC_R_RSI2 (one trade at a time, priority order)
vs the 2-leg slot (B123). Pass = more $/yr in 2012-23 and 2024+ AND better or equal $/drop in both, crash check 2000-11 drop < $400.

## B127 (Dec 5 11:45 UTC) PRE-REGISTERED: DN3 + weak close on day 3 (IBS < 0.3) vs DN3 + strong close (IBS >= 0.3), US500 and USTEC, first-up-close exit.
Pass for the filter = filtered side beats the other in both judged eras on both indices and $/drop not worse than base.

## B128 (Dec 5 12:15 UTC) PRE-REGISTERED: crypto "3-down into the weekend": UTC daily closes Fri, Sat, Sun all down (each < prior) -> buy Sunday 24:00 UTC close, sell at first up daily close (max 5 days).
Also WKD2: Sat and Sun both down. BTC (0.01, cost 2.5bp+$6.40), ETH; frozen 7 alts at 15 bp. Random: random Sunday closes, same exit, same count. Judge 2017-23 + 2024+.

## B129 (Dec 5 12:50 UTC) PRE-REGISTERED: turn-of-month (TOM) index long: buy close of the 2nd-to-last trading day of each month, sell close of the 3rd trading day of the new month (4 sessions).
US500 0.14 lot (^GSPC, 6,850, 0.6 pt), USTEC 0.05 (^NDX, 27,065, 2.12 pt). Frozen ^DJI/^RUT at 2 bp per $1k. Random: random 4-session holds, same count, 1000 draws.
Pass = 2012-23 and 2024+ both positive, t>2 in 2012-23, rnd >= 95% both judged eras, 2000-11 drop < $400; frozen DJI/RUT positive in both judged eras.

## B130 (Dec 5 13:25 UTC) PRE-REGISTERED: ETH/BTC ratio mean reversion (pairs). Daily UTC closes, r = ETH/BTC, z = (ln r - mean20)/sd20 of ln r.
z <= -2 -> long ETH $1k + short BTC $1k at the close; exit at the first close with z >= 0, max 10 days. Mirror z >= +2 -> short ETH / long BTC. Cost ETH 3.5 bp + BTC 1.8 bp + $6.40/0.01 lot scaled (~2.9 bp at $1k... use 3 bp) per side each leg.
Random: same count of random entry days, same hold lengths (shuffled), same direction. Judge 2018-23 + 2024+. Pass = both eras positive, rnd >= 95% both, drop < $400;
frozen on 8 alt/BTC pairs (SOL LTC XRP ADA BNB LINK DOGE BCH at 15 bp per leg) pooled positive in both eras with rnd >= 95%.

## B131 (Dec 5 14:00 UTC) PRE-REGISTERED: crypto hour-of-day seasonality. Pick on BTC 2018-2021 ONLY: the single UTC hour (open->close of that 1h bar) with the highest mean return, long only.
Frozen test: BTC 2022-23 and 2024+, ETH and 16 other coins in bn1h (2022+). Cost: BTC 3 bp round trip, ETH 4 bp, alts 15 bp. Also the 2-sided weekday/weekend split of the same hour.
Pass = picked hour positive after cost in 2022-23 and 2024+ on BTC with t>2 in each, and pooled other coins positive after cost; drop < $400 at 0.01 BTC... (trade size $1k notional).

## B132 (Dec 5 14:30 UTC) PRE-REGISTERED: "first dip after a new high". Index closed at a 52-week closing high within the last 5 sessions, today is a down close
-> buy at the close, sell at the first up close (max 10). US500 0.14 / USTEC 0.05 (Exness costs), frozen ^DJI/^RUT at $1k 2 bp. Random: random entries, same count, same exit rule.
Pass = judged eras 2012-23 and 2024+ positive, t>2 in 2012-23, rnd >= 95% both, 2000-11 drop < $400; frozen DJI/RUT rnd >= 90% in 2012-23.

## B133 (Dec 5 15:00 UTC) PRE-REGISTERED: BTC weekend move -> Monday US index (lead-lag). w = BTC Friday 24:00 UTC close -> Sunday 24:00 UTC close.
Targets: ^GSPC / ^NDX Monday open->close (09:30-16:00 NY) and Monday close->Tuesday close. Test: regression t of target on w, eras 2018-23 / 2024+.
Trade (only if same sign, |t|>2 in both eras): |w| >= 5% -> trade the index Monday open->close in the indicated direction, US500 0.14 / USTEC 0.05 Exness cost; random Mondays same count, rnd >= 95%.

## B134 (Dec 5 15:30 UTC) PRE-REGISTERED: bullish key-reversal day (daily candle). low < prior low AND close > prior high AND close[t-1] < close[t-6] (came after a decline)
-> buy at the close, sell at the first up close (max 10). US500 0.14 / USTEC 0.05 Exness costs; frozen ^DJI/^RUT ($1k, 2 bp) and BTC/ETH daily (UTC, $1k, 3/4 bp).
Random entries same count same exit. Pass = 2012-23 and 2024+ positive with rnd >= 95% on US500 or USTEC, t>2 in 2012-23, 2000-11 drop < $400, frozen markets pooled rnd >= 90%.

## B135 (Dec 5 16:05 UTC) PRE-REGISTERED: relative-weakness shock. Day return of index X minus ^GSPC <= -1.0% AND X closed down -> buy X at close, sell first up close (max 10).
X = ^NDX (USTEC 0.05 lot, 2.12 pt). Frozen: ^RUT and ^DJI vs ^GSPC ($1k, 2 bp). Random same count same exit.
Pass = USTEC 2012-23 + 2024+ positive, t>2 in 2012-23, rnd >= 95% both, 2000-11 drop < $400; frozen RUT pooled rnd >= 90% in 2012-23.

## B136 (Dec 5 16:35 UTC) PRE-REGISTERED: sector-breadth washout. 9 SPDR sectors (XLB XLE XLF XLI XLK XLP XLU XLV XLY): all 9 closed down today AND ^GSPC down 2 of the last 3 closes
-> buy US500 (0.14, 0.6 pt) / USTEC (0.05, 2.12 pt) at the close, exit first up close (max 10). Random same count same exit.
Pass = 2012-23 + 2024+ positive, t>2 in 2012-23, rnd >= 95% both, 2000-11 drop < $400, and adds to DN3: on signal days that are NOT DN3 days, still positive in both judged eras.
B136b follow-up (pre-registered before looking): USTEC met all gates (US500 rnd 93.7% in 2012-23 fails). Frozen checks for the USTEC version:
(1) same signal traded on ^DJI and ^RUT ($1k, 2 bp): rnd >= 90% in 2012-23 on both; (2) neighbours 8-of-9 sectors down and all-9-down without the GSPC 2-of-3 condition: USTEC both judged eras positive, rnd >= 90%;
(3) placebo with the sector condition replaced by a random 9-down-rate day (done by rnd already). Pass -> SHADOW USTEC_SECT9 paper bot.

## B137 (Dec 5 17:05 UTC) PRE-REGISTERED: crypto breadth washout. Of the 35 non-BTC Binance coins with data that day (need >= 15), >= 90% closed down (UTC daily) AND BTC down 2 of last 3
-> buy BTC $1k at the close (cost 3 bp), exit first up close (max 5). Same on ETH (4 bp). Random same count same exit. Judge 2018-23 + 2024+.
Pass = both coins both eras positive, rnd >= 95% both eras on BTC, drop < $400.

## B138 (Dec 5 17:40 UTC) PRE-REGISTERED: Bollinger re-entry. Prior close < lower band (SMA20 - 2 SD of closes), today's close back above today's lower band
-> buy at the close, exit at the first close above the prior close (max 10). US500 0.14 / USTEC 0.05 Exness costs; frozen ^DJI/^RUT $1k 2 bp. Random same count same exit.
Pass = US500 or USTEC: 2012-23 + 2024+ positive, t>2 in 2012-23, rnd >= 95% both, 2000-11 drop < $400; frozen DJI and RUT rnd >= 90% in 2012-23.

## B139 (Dec 5 18:15 UTC) PRE-REGISTERED: credit dip. HYG (high-yield bond ETF, Yahoo close) down 3 closes in a row -> buy US500 / USTEC at the index close, exit first index up close (max 10).
Also split: on days that are also index DN3 vs not. Random same count same exit. HYG starts Apr 2007 (crash check 2007-11 only).
Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, crash drop < $400, and non-DN3 subset positive both eras. Frozen: same signal on ^DJI/^RUT rnd >= 90%.

## B140 (Dec 5 18:45 UTC) PRE-REGISTERED: global washout (out-of-family check of B136's breadth idea on a different universe). US-listed country ETFs
(EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWU EWW EWY EWZ EZA EEM EFA): >= 90% of those with data closed down AND ^GSPC down 2 of last 3
-> buy US500 0.14 / USTEC 0.05 at the close, exit first up close (max 10). Same gates as B136 plus frozen DJI/RUT rnd >= 90% in 2012-23.

## B141 (Dec 5 19:20 UTC) PRE-REGISTERED: index limit dip-buy on daily bars. After a down close on day t, rest a limit buy for day t+1 at L = close[t] - 0.5*ATR10.
Filled if low[t+1] <= L - 0.05*ATR10 (penetration, no touch fills); fill price = min(open[t+1], L). Exit at the first close (after the fill day) above its prior close, max 10; the fill day's close counts for drop.
US500 0.14 / USTEC 0.05 Exness costs; frozen ^DJI/^RUT. Random: same count of random fill days at a random price between that day's low and high, same exit.
Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, crash drop < $400, frozen DJI+RUT rnd >= 90% in 2012-23.

## B142 (Dec 5 19:50 UTC) PRE-REGISTERED: gold/silver ratio reversion, single long leg. r = GLD/SLV, z = (ln r - mean20)/sd20.
z >= +2 (silver cheap vs gold) -> buy silver (SLV as XAGUSD proxy, $1k, cost 5 bp) at the close, exit first close with z <= 0 or 10 days.
Mirror single leg: z <= -2 -> buy gold (GLD, 3 bp), same exit. Random same count same hold lengths. Eras 2007-11 (crash check), 2012-23, 2024+.
Pass = both judged eras positive, rnd >= 95% both, drop < $400.

## B143 (Dec 5 20:20 UTC) PRE-REGISTERED (runs once the 1-min histdata rebuild + v2 DST fix + audit_v2 pass): intraday momentum (Gao-Han-Li-Zhou 2018) on US500 / USTEC.
r1 = return from prior 16:00 NY close to 10:00 NY; if |r1| >= 0.5% (pre-set), trade in the direction of r1 from 15:30 to 16:00 NY (last half hour). US500 0.14 / USTEC 0.05,
Exness costs (US500 0.6 pt, USTEC 2.12 pt). Random: same count of random sessions, same 15:30-16:00 window, random direction matching the signal's long/short mix.
Pass = 2012-23 + 2024+ positive, t>2 in 2012-23, rnd >= 95% both, drop < $400. (Earlier test only had 68 sessions of 5-min data.)

## B144 (Dec 5 21:00 UTC) PRE-REGISTERED: end-of-day reversal on big down days (1-min v2 data). Day move = 15:50 price / 09:31 open price - 1 <= -1.0%
-> buy at 15:50 NY. Exit A: 16:00 close (MOC window). Exit B: next session 10:00 NY. US500 0.14 / USTEC 0.05, Exness cost per trade. Random: same count of random sessions, same windows.
Pass (either exit, both must be reported) = 2012-23 + 2024+ positive, t>2 in 2012-23, rnd >= 95% both, drop < $400; frozen on the other index and on gold (XAUUSD, 0.01 lot = 1 oz, $0.20 spread).

## B145 (Dec 5 21:30 UTC) PRE-REGISTERED: overnight-panic reversal (1-min v2). At 08:00 NY, if price <= prior 16:00 close - 1.0% -> buy at 08:00, exit 10:00 NY (same session).
US500 0.14 / USTEC 0.05 Exness cost (overnight spreads are wider: cost x2). Random: same count of random sessions, same 08:00-10:00 window. Frozen: the other index; also threshold 0.75% and 1.5% reported (not chosen).
Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, drop < $400, both indices.

## B146 (Dec 5 22:00 UTC) PRE-REGISTERED FROZEN test of B145's 1.5% neighbour (overnight-panic reversal), rule fixed before any new data is loaded:
Markets: UKXGBP (open 08:00 London, prior close 16:30), GRXEUR (open 09:00 Berlin, close 17:30), JPXJPY (open 09:00 Tokyo, close 15:00; 15:30 from 2024-11-05). Each must pass audit_v2 (else skipped).
Entry = last price in the 10 min up to (open - 90 min) local; if price <= prior local close x (1 - 1.5%) -> buy; exit = price at open + 30 min. Cost: 2 bp (overnight spread assumption).
Pass = pooled frozen markets beat random same-window entries at rnd >= 95% in 2012-23 AND mean positive in 2024+, and US500/USTEC 1.5% (08:00->10:00) unchanged from B145. Then SHADOW paper.

## B147 (Dec 5 22:40 UTC) PRE-REGISTERED: gold 3-down on clean 1-min data (B89 used Yahoo GC=F daily, which had a date bug). Session close = last price before 17:00 NY.
3 down session closes in a row -> buy at 18:05 NY (after the rollover spread), exit at the first later session close above its prior close (max 10). XAUUSD 0.01 lot (1 oz), cost $0.20+$0.10 slip.
Random same count same exit. Judge 2012-23 + 2024+: positive, t>2 2012-23, rnd >= 95% both, drop < $400 (1 oz at $4,200 today).

## B148 (Dec 5 23:10 UTC) PRE-REGISTERED: JP225 lunch-break reversal (1-min v2 JPXJPY). Morning move = 11:30 Tokyo price / 09:00 open - 1 <= -1.0%
-> buy at 12:30 Tokyo (afternoon session open), exit at the cash close (15:00; 15:30 from 2024-11-05). Cost 2 bp (JP225 spread assumption). Random: same count, random days, same window.
Mirror reported (morning >= +1% -> short) but long is the test. Frozen: UK100 analog = 12:00 London lunch (morning 08:00-12:00 <= -1%, buy 13:00, exit 16:30). Pass = JP 2012-23 + 2024+ positive, t>2, rnd >= 95% both, UK frozen rnd >= 90%.

## B149 (Dec 5 23:40 UTC) PRE-REGISTERED: 3-down on HOURLY bars in the US cash session (transfer test of DN3). Hourly closes at 10:30, 11:30 ... 15:30 NY (+16:00).
3 consecutive lower hourly closes (all inside the same session) -> buy at that close, exit at the first higher hourly close, else at 16:00 (no overnight). US500 0.14 / USTEC 0.05 Exness cost.
Random: same count of random in-session hourly entries, same exit. Pass = 2012-23 + 2024+ positive after cost, t>2, rnd >= 95% both.

## B150 (Dec 6 00:10 UTC) PRE-REGISTERED: weekend-gap reversal. Sunday evening reopen (first 1-min bar on Sunday NY + 5 min) vs Friday 16:00 NY (gold: Friday last price before 17:00).
Gap <= -0.75% -> buy at reopen+5 min, exit Monday 10:00 NY. Cost x2 (thin Sunday spread). US500 0.14 / USTEC 0.05; frozen gold 1 oz (cost $0.60). Mirror (gap >= +0.75% -> fade short) reported.
Random: all other Sunday reopens, same window, same count. Pass = 2012-23 + 2024+ positive, rnd >= 95% both, t>2 2012-23, frozen gold rnd >= 90%.

## B151 (Dec 6 00:45 UTC) PRE-REGISTERED: late-day flush. Last 30 min (15:30 -> 16:00 NY) fall <= -0.5% -> buy at 16:10 NY (CFD after-close price), exit next session 10:00 NY.
US500 0.14 / USTEC 0.05 Exness cost (x1.5 for the 16:10 spread). Random: same count of random sessions, same 16:10 -> 10:00 window. Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, drop < $400, both indices.
B151b (informative only, primary failed t>2): same rule frozen on UK100 (last 30 min 16:00->16:30 London, buy 16:40, exit next 08:30) and JP225 (14:30->15:00 Tokyo, buy 15:10, exit next 09:30; from 2024-11-05 close 15:30). 2 bp cost.

## B152 (Dec 6 01:15 UTC) PRE-REGISTERED FROZEN test of B151 late-day flush on 3 UNSEEN indices (data not yet downloaded): FRXEUR (CAC40, close 17:30 Paris),
AUXAUD (ASX200, close 16:00 Sydney), HKXHKD (HSI, close 16:00 HK). Last 30 min of the cash session <= -0.5% -> buy 10 min after the close, exit next session open + 30 min (same as US 16:10 -> 10:00), cost 2 bp.
Each market must pass audit_v2 (else skipped). Pass = pooled unseen markets rnd >= 95% in 2012-23 and pooled mean positive in 2024+. Then SHADOW paper US500/USTEC versions.

## B153 (Dec 6 01:50 UTC) PRE-REGISTERED: US midday reversal. 12:00 NY price <= 09:31 open -1.0% -> buy 12:00, exit 16:00 NY. US500 0.14 / USTEC 0.05 Exness cost.
Frozen: CAC (13:30 Paris vs 09:01 open, exit 17:30) and HSI (13:00 HK after lunch vs 09:31 open, exit 16:00), 2 bp. Random same count same window.
Pass = US500+USTEC 2012-23 and 2024+ positive, t>2, rnd >= 95%; frozen pooled rnd >= 90% in 2012-23.

## B154 (Dec 6 02:20 UTC) PRE-REGISTERED: gold NY-morning flush reversal (1-min v2 XAUUSD). 11:00 NY price <= 08:00 NY price -1.0% -> buy 11:00, exit 16:30 NY (before the 17:00 break).
1 oz (0.01 lot), cost $0.30. Random: same count of random days, same window. Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, drop < $400 at today's price.

## B155 (Dec 6 02:55 UTC) PRE-REGISTERED: Asia-close shock -> US day. JP225 Tokyo cash close (15:00; 15:30 from 2024-11-05) vs prior Tokyo close <= -1.5% -> buy US500 / USTEC at 09:31 NY same date, exit 16:00 NY.
Frozen second signal: HSI close (16:00 HK) <= -1.5%. Exness costs. Random: same count of random US sessions, same 09:31-16:00 window.
Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, for the JP signal on both US indices, and HSI signal rnd >= 90% in 2012-23.

## B156 (Dec 6 03:25 UTC) PRE-REGISTERED: stock-bond correlation regime filter for DN3_UP (US500 0.14, USTEC 0.05). rho = 60-day correlation of daily returns ^GSPC vs TLT (Yahoo, adjclose ya_TLT), known at the signal close.
Take DN3 signals only when rho < 0 (bonds hedge) vs only when rho >= 0. Filter passes if the rho<0 side has better $/drop than unfiltered DN3 in 2012-23 AND 2024+ on both indices, and crash check 2002-11 drop < $400.

## B158 (Dec 6 05:00 UTC) PRE-REGISTERED: one-slot mega-cap pullback. Universe M7 = AAPL MSFT NVDA AMZN META GOOGL TSLA (Yahoo daily, split-adjusted closes as given).
When flat: at the close, among M7 names above their 200-day SMA and down 2 closes in a row, buy the one with the worst 2-day return ($1,000), exit at its first up close (max 5). Cost 10 bp round trip.
Random: same count of random (day, M7-name) entries, same exit. Frozen: same rule on 40 other large US stocks in b35d (one slot). Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, frozen rnd >= 90% 2012-23, drop < $400.

## B159 (Dec 6 06:00 UTC) PRE-REGISTERED verification: US500_DN3_UP and USTEC_DN3_UP on the actual CFD 1-min prices (histdata SPXUSD/NSXUSD v2), 2012-Nov 2026.
Signal from the cash close (Yahoo ^GSPC/^NDX, as the bot does); entry = CFD price at 16:10 NY, exit = CFD price at 16:00 NY on the exit day. Compare with the daily-close backtest. Pass = 2012-23 and 2024+ still positive, t>2 in 2012-23 (keeps the bots as they are).

## B160 (Dec 6 07:05 UTC) PRE-REGISTERED sizing test: US500_DN3_UP / USTEC_DN3_UP with double size (0.28 / 0.10 lot) when 20-day realised vol at the signal is below its trailing 1-year median, else min lot.
Pass = $/drop better than fixed min lot in 2012-23 AND 2024+ on both, and 2002-11 crash drop < $400.

## B161 (Dec 6 08:05 UTC) PRE-REGISTERED: one-slot M7 3-down. When flat, among M7 names with 3 lower closes in a row (no trend filter, as DN3_UP), buy the worst 3-day return ($1k), exit first up close (max 10). Cost 10 bp.
Random same count (day, name) entries same exit. Frozen 40 other large stocks (one slot). Pass = 2012-23 + 2024+ positive, t>2 2012-23, rnd >= 95% both, frozen rnd >= 90% 2012-23, drop < $400.

## B162 (Dec 6 09:10 UTC) PRE-REGISTERED frozen transfer of the ACTIVE gold rule XAU_L10 (base form, no adds/TP/stop): session close (17:00 NY) is the lowest close of 10 sessions while above its 100-session average
-> buy at 19:00 NY, exit at the first later session close above its prior close (max 10). Gold (sanity) and SILVER (XAGUSD histdata 1-min, new download, must pass audit_v2), 3 bp cost.
Pass for robustness = silver 2012-23 and 2024+ mean positive with rnd >= 90% (same-count random 19:00 entries, same exit). Informative: if silver fails, XAU_L10 stays Active but is flagged gold-only.

## B164 (Dec 6 11:15 UTC) FROZEN transfer of DN3_UP (US500/USTEC 3-down shadow) to 4 non-US indices on CFD 1-min v2
Rule frozen: 3 down local cash closes in a row -> buy 10 min after close; exit at first later local close above the prior close (max 10 sessions); no stop; one trade at a time.
Markets/closes: CAC40 FRXEUR 17:30 Paris; UK100 UKXGBP 16:30 London; JP225 JPXJPY 15:00 Tokyo; HK50 HKXHKD 16:00 HK. Cost 2 bp; $1,000 notional (~min lot); skip Feb-Jul 2023.
Pass = pooled 2012-23 rnd >= 95% AND pooled 2024+ mean > 0 AND >= 3 of 4 markets positive 2012-23. Pass -> shadow paper per market.

## B165 (Dec 6 12:15 UTC) Gold-silver intraday lead-lag on v2 1-min (new: same-day cross-metal catch-up)
Window W = 08:20 -> 11:00 NY. Signal: gold W-return >= +0.5% and silver W-return <= +0.1% -> buy silver 11:00 NY, sell 16:55 NY (same day). Mirror short: gold <= -0.5% and silver >= -0.1% -> sell silver.
Cost 3 bp silver; $4,200 notional; skip Feb-Jul 2023. Frozen check: same rule with roles swapped (silver leads >= +1.0%/-1.0%, gold lags +-0.1% -> trade gold).
Pass = silver leg 2012-23 rnd >= 95% and 2024+ mean > 0 AND swapped gold leg 2012-23 mean > 0.

## B166 (Dec 6 13:20 UTC) US500 vs USTEC late-day spread reversion (v2 1-min SPXUSD/NSXUSD)
s = NDX return 09:35->15:30 NY minus SPX return same window. s <= -0.6% -> buy USTEC 15:30, sell 15:58; s >= +0.6% -> sell USTEC 15:30, buy back 15:58.
Cost USTEC 2.12 pt, US500 0.6 pt; $ at min lots, today's prices (NDX 27,065 x0.05, SPX 6,850 x0.14). Skip Feb-Jul 2023 and NYSE half days.
Frozen check: trade US500 instead, signal sign flipped (SPX lags when s >= +0.6% -> buy US500; s <= -0.6% -> sell US500).
Pass = USTEC leg 2012-23 rnd >= 95% and 2024+ mean > 0 AND frozen US500 leg 2012-23 mean > 0.

## B167 (Dec 6 14:20 UTC) Lunch-break reversal: JP225 (JPXJPY), frozen HK50 (HKXHKD), v2 1-min
JP225: morning return 09:00->11:30 Tokyo. <= -0.8% -> buy 12:35, sell 14:55; >= +0.8% -> sell 12:35, cover 14:55. Cost 2 bp, $1,000 notional, skip Feb-Jul 2023.
Frozen HK50: morning 09:30->12:00 HK, trade 13:05->15:55, same thresholds.
Pass = JP225 2012-23 rnd >= 95% and 2024+ mean > 0 AND HK50 2012-23 mean > 0.

## B168 (Dec 6 15:20 UTC) European open mispricing vs US500 overnight (v2 1-min UKXGBP, frozen FRXEUR)
All times London. gap = index 08:05 / prior-day 16:30 - 1; us = SPX CFD 08:00 today / prior-day 16:30 - 1; x = gap - us.
x <= -0.4% -> buy 08:05, sell 10:30; x >= +0.4% -> sell 08:05, cover 10:30. Cost 2 bp, $1,000 notional, skip Feb-Jul 2023.
Pass = UK100 2012-23 rnd >= 95% and 2024+ mean > 0 AND frozen CAC40 2012-23 mean > 0.

## B169 (Dec 6 16:25 UTC) Gold 08:30 NY data-spike follow-through (v2 1-min XAUUSD, frozen XAGUSD)
Move = price 08:35 / price 08:29 - 1 (NY). |move| >= 0.3% -> trade WITH it at 08:36, exit 10:00 NY. Silver threshold 0.5%. Cost 3 bp, $4,200 notional, skip Feb-Jul 2023.
Pass = gold 2012-23 rnd >= 95% and 2024+ mean > 0 AND silver 2012-23 mean > 0. (If gold rnd <= 5%, the fade is noted only; a fade would need its own frozen re-test.)

## B170 (Dec 6 17:25 UTC) Crypto US-open continuation (Binance 1h spot, UTC stamps -> NY)
Weekdays only. r = close of 10:00-11:00 NY bar / open of 09:00 NY bar - 1. |r| >= 1.0% -> trade WITH it from 11:00 NY to 16:00 NY (close of 15:00 bar). Cost 10 bp round trip (5 bp BTC/ETH), $1,000 notional.
Main = BTC+ETH pooled; frozen = 16 other coins in b35d/bn1h pooled. Eras 2018-2023 (crypto start) and 2024+.
Pass = main 2018-23 rnd >= 95% and 2024+ mean > 0 AND frozen 2018-23 mean > 0.

## B171 (Dec 6 18:30 UTC) Big-gap fade after the first 30 min (v2 1-min; differs from WIDE_rc gap-fill: entry 30 min after open, time exit)
gap = open price (first 1-min after cash open) / prior cash close - 1; ATR = 14-day mean |close-to-close| %. |gap| >= 1 ATR -> FADE at open+30 min, exit 5 min before cash close.
US: SPXUSD, NSXUSD (09:30-16:00 NY; costs 0.6/2.12 pt -> as bp of today's price). Frozen: UKXGBP (08:00-16:30 London), FRXEUR (09:00-17:30 Paris), 2 bp. $1,000 notional, skip Feb-Jul 2023, half days removed (US).
Pass = US pooled 2012-23 rnd >= 95% and 2024+ mean > 0 AND frozen pooled 2012-23 mean > 0.

## B172 (Dec 6 19:30 UTC) Gold weekend reversal (v2 1-min XAUUSD, frozen XAGUSD)
w = Friday 16:50 NY price / previous Friday 16:50 - 1. w <= -2% (silver -3%) -> buy Fri 16:50, sell Mon 10:00 NY; w >= +2% (+3%) -> sell, cover Mon 10:00. Cost 3 bp, $4,200 notional, skip Feb-Jul 2023.
Pass = gold 2012-23 rnd >= 95% and 2024+ mean > 0 AND silver 2012-23 mean > 0.

## B173 (Dec 6 20:30 UTC) Watch-item check of B170 (crypto US-open continuation): same frozen rule, eras 2024 and 2025-26 separately; also weekend-free "US holiday" placebo not needed. No paper either way; just records whether the 2024+ effect is stable.

## B174 (Dec 6 21:30 UTC) FROZEN B170 rule on 15 UNSEEN coins, 2024-01..2026-11 (Binance spot 1h monthly klines)
Coins: LINK LTC ADA XRP BNB BCH UNI AAVE ICP APT ARB OP INJ SUI POL (MATIC before Sep 2024 if POL missing). Rule unchanged; cost 10 bp; also run at 20 bp (2x).
Plus BTC+ETH at 2x cost (10 bp) 2024+. Worst drop at $1k notional per coin (close-to-close, per-coin).
Pass = unseen pooled 2024+ rnd >= 95% and mean > 0 at 20 bp AND BTC+ETH mean > 0 at 10 bp. Pass -> SHADOW paper "post-2024 regime only, fails 2018-23".

## B175 (Dec 6 22:40 UTC) Month-end last-hour index flow (v2 1-min)
Last trading day of each month (by data days): US500 buy 15:00 NY, sell 15:58 (half days removed). Frozen: UK100 15:30 -> 16:28 London, CAC40 16:30 -> 17:28 Paris.
Costs: US500 0.6 pt (bp of today's price), UK/CAC 2 bp. $1,000 notional, skip Feb-Jul 2023. Placebo = random non-month-end days, same count.
Pass = US500 2012-23 rnd >= 95% and 2024+ mean > 0 AND frozen UK+CAC pooled 2012-23 mean > 0.

## B176 (Dec 6 23:40 UTC) Gold Asia-session reversion of the NY move (v2 1-min XAUUSD, frozen XAGUSD)
NY move = price 16:50 / price 08:20 NY - 1 (weekdays Mon-Thu so Asia follows same night). |move| >= 1.0% (silver 1.5%) -> FADE at 19:00 NY, exit 02:00 NY next morning (Tokyo session). Cost 3 bp, $4,200 notional, skip Feb-Jul 2023.
Pass = gold 2012-23 rnd >= 95% and 2024+ mean > 0 AND silver 2012-23 mean > 0.

## B177 (Dec 7 00:40 UTC) Asian index: fade the overnight (US-hours) CFD move during the home session (v2 1-min)
JP225: ov = price 09:00 Tokyo / prior 15:00 - 1; |ov| >= 1% -> FADE 09:05 -> 14:55 Tokyo. Frozen HK50: ov = 09:30 / prior 16:00; fade 09:35 -> 15:55 HK.
Cost 2 bp, $1,000 notional, skip Feb-Jul 2023. Pass = JP225 2012-23 rnd >= 95% and 2024+ mean > 0 AND HK50 2012-23 mean > 0.

## B178 (Dec 7 01:45 UTC) Weekday-intraday seasonality: Friday afternoon long and Monday morning short (v2 1-min)
US500: Friday buy 14:00 NY sell 15:58; Monday sell 09:35 NY cover 11:30. Frozen UK100: Friday 14:30->16:28 London long; Monday 08:05->10:00 London short.
Cost US500 0.6 pt (bp of today's price), UK 2 bp, $1,000 notional, skip Feb-Jul 2023, US half days removed. Placebo = same window on other weekdays.
Pass (each leg separately) = US500 2012-23 rnd >= 95% and 2024+ mean > 0 AND UK leg 2012-23 mean > 0.

## B179 (Dec 7 02:45 UTC) Gold quiet-morning midday break (v2 1-min XAUUSD, frozen XAGUSD)
Morning range R = high-low 08:20-12:00 NY; ATR = 14-session mean of (session high-low) on 08:20-16:50 windows, prior days. If R < 0.4 ATR: first 1-min close above morning high (long) or below morning low (short) between 12:00-13:00 -> enter next bar open, exit 16:50 NY. Cost 3 bp, $4,200 notional, skip Feb-Jul 2023.
Pass = gold 2012-23 rnd >= 95% and 2024+ mean > 0 AND silver 2012-23 mean > 0.

## B180 (Dec 7 04:00 UTC) London opening-range breakout on FX (new histdata EURUSD/GBPUSD 2012-Nov 2026, prep -> dstfix -> audit_v2 PASS 75 checks each)
Range = high/low 08:00-09:00 London. First 1-min close above high (long) / below low (short) between 09:00 and 12:00 -> enter next bar open, exit 16:00 London. One trade/day.
EURUSD main, GBPUSD frozen. Cost 1 bp EUR, 1.5 bp GBP; $1,100 notional (0.01 lot); skip Feb-Jul 2023. Placebo: random direction on same entry/exit times, same count.
Pass = EURUSD 2012-23 rnd >= 95% and 2024+ mean > 0 AND GBPUSD 2012-23 mean > 0.

## B181 (Dec 7 04:55 UTC) London opening-range FALSE-BREAK fade on EURUSD (idea taken from B180's in-sample EURUSD result, so frozen GBPUSD + 2024+ decide)
Same as B180 but trade AGAINST the first break (09:00-12:00), exit 16:00 London. Same costs/notional. Pass = EURUSD 2012-23 rnd >= 95% and 2024+ mean > 0 AND GBPUSD 2012-23 mean > 0 and 2024+ mean > 0.

## B182 (Dec 7 05:55 UTC) FX NY-morning reversal of the London move (v2 1-min EURUSD, frozen GBPUSD)
London move = price 08:00 NY / price 03:00 NY - 1. |move| >= 0.4% -> FADE at 08:05 NY, exit 11:00 NY. Cost 1 bp EUR / 1.5 bp GBP, $1,100 notional, skip Feb-Jul 2023.
Pass = EURUSD 2012-23 rnd >= 95% and 2024+ mean > 0 AND GBPUSD 2012-23 and 2024+ mean > 0.

## B183 (Dec 7 07:00 UTC) Gotobi Tokyo-fix USD demand (new data: histdata USDJPY 2012-Nov 2026 -> prep -> dstfix -> audit_v2)
Gotobi days = calendar day 5,10,15,20,25 or last day of month; if weekend, use the prior Friday. Long USDJPY at 08:00 Tokyo, sell 09:54 Tokyo (just before the 09:55 fix). Cost 1.5 bp, $1,000 notional, skip Feb-Jul 2023.
Placebo = same window on random non-gotobi weekdays. Frozen: EURJPY built from EURUSD*USDJPY (same rule).
Pass = USDJPY 2012-23 rnd >= 95% and 2024+ mean > 0 AND EURJPY 2012-23 mean > 0.

## B184 (Dec 7 08:00 UTC) Risk-off day -> yen carry unwind overnight (v2 1-min SPXUSD + USDJPY)
s = US500 price 15:00 NY / prior day 16:00 close - 1. s <= -1% -> SHORT USDJPY at 15:00 NY, cover 20:00 NY (09:00/10:00 Tokyo). Mirror (frozen-style symmetric check): s >= +1% -> LONG USDJPY same window.
Cost 1.5 bp, $1,000 notional, skip Feb-Jul 2023, US half days removed. Pass = short leg 2012-23 rnd >= 95% and 2024+ mean > 0 AND mirror long leg 2012-23 mean > 0.

## B185 (Dec 7 09:00 UTC) WM/Reuters 16:00 London fix pre-fix drift on NON-month-end days (v2 1-min)
d = price 15:30 / price 08:00 London - 1. |d| >= 0.3% -> trade WITH d at 15:30, exit 15:59 London. EURUSD main, GBPUSD frozen. Last trading day of each month excluded. Cost 1 bp EUR / 1.5 bp GBP, $1,100 notional, skip Feb-Jul 2023.
Pass = EURUSD 2012-23 rnd >= 95% and 2024+ mean > 0 AND GBPUSD 2012-23 mean > 0.

## B186 (Dec 7 10:05 UTC) Gold London PM fix (15:00 London) pre-fix drift (v2 1-min XAUUSD, frozen XAGUSD)
d = price 14:30 / price 08:00 London - 1. |d| >= 0.5% (silver 0.8%) -> trade WITH d 14:30 -> 14:59 London. Cost 3 bp, $4,200 notional, skip Feb-Jul 2023.
Pass = gold 2012-23 rnd >= 95% and 2024+ mean > 0 AND silver 2012-23 mean > 0.

## B187 (Dec 7 12:10 UTC) Perp funding as a filter on BTC_WKND_BAND (new data: Binance USD-M fundingRate monthly, BTCUSDT/ETHUSDT 2019-09..2026-11)
Rebuild BTC_WKND_BAND from bn1h (weekend hourly close < SMA20 - 2 sd and > SMA200, buy at bar close, exit 12 bars later, 0.01 BTC, cost 1.3 bp).
Filter: take the trade only if the last funding rate settled before entry is <= 0.0001 (0.01%, i.e. no long premium). Frozen check: same filter on ETH_WKND_BAND (0.1 ETH, 2.5 bp).
Pass = filtered BTC $/yr >= 90% of unfiltered AND worst drop lower, in BOTH 2019-09..2023 and 2024+, AND ETH filtered mean/trade > unfiltered in both eras.

## B188 (Dec 7 14:10 UTC) Open-interest flush filter on BTC_WKND_BAND (new data: Binance USD-M daily metrics, 5-min OI, from 2021-12)
(CFTC COT was the first choice but cftc.gov is refused by the proxy; not worked around.)
Rebuilt bot as B187. Filter: take the trade only if BTCUSDT perp open interest (sum_open_interest) at entry is LOWER than 24 h earlier (deleveraging dip). Frozen: ETH_WKND_BAND same filter.
Eras 2021-12..2023 and 2024+. Pass = BTC kept $/yr >= 90% of all AND lower drop in both eras, AND ETH kept mean/trade > all in both eras.

## B189 (Dec 7 16:15 UTC) FROZEN test of B188 OI-flush filter on 10 other coins
Coins (have 2021-26 hourly spot in bn1h): SOL DOGE AVAX DOT ATOM ETC XLM TRX FIL NEAR. Rule frozen (weekend hourly close < SMA20 - 2 sd and > SMA200, exit 12 bars; keep only if perp OI at entry < OI 24 h earlier). $1,000 notional, 10 bp cost.
Eras 2021-12..2023 and 2024+. Pass = kept mean/trade > all-trades mean on >= 7 of 10 coins in BOTH eras AND pooled kept mean > pooled all mean in both eras.
If pass -> SHADOW variant BTC_WKND_BAND_OI in DTS paper.

## B190 (Dec 7 18:15 UTC) Taker sell-pressure filter on the weekend band dip (Binance USD-M metrics, already-downloaded trade days)
(Daily dip-buy with top-trader ratio terciles would need ~20k daily files; instead an absolute-threshold filter on the existing trade days.)
Keep a weekend band-dip trade only if mean sum_taker_long_short_vol_ratio over the 12 five-min rows before entry is < 1.0 (takers net selling into the dip). Same bot rule as B188/B189.
Main BTC+ETH (bot sizes/costs as B188); frozen 10 coins as B189 ($1,000, 10 bp). Eras 2021-12..23, 2024+.
Pass = kept mean > all mean for BTC and ETH in both eras AND on >= 7/10 frozen coins in both eras AND pooled frozen kept mean > all in both eras.

## B191 (Dec 7 20:30 UTC) Oil EIA-report follow-through (new data: histdata WTIUSD/BCOUSD 2012-Nov 2026, prep -> dstfix -> audit_v2 PASS 64/70 checks, WTI daily corr vs Yahoo CL=F included)
Wednesdays: m = price 10:35 / price 10:29 NY - 1. |m| >= 0.5% -> trade WITH it 10:36 -> 14:25 NY. WTI main, Brent frozen. Cost 4 bp, $1,000 notional, skip Feb-Jul 2023.
Placebo = same window/direction count on random non-Wednesday days. Pass = WTI 2012-23 rnd >= 95% and 2024+ mean > 0 AND Brent 2012-23 mean > 0.

## B192 (Dec 7 22:25 UTC) Brent-WTI spread mean reversion (v2 daily 16:50 NY closes)
z = (log(Brent/WTI) - 20-day mean) / 20-day sd. z >= 2 -> short Brent / long WTI (equal $500 each); z <= -2 -> reverse. Exit when |z| < 0.5 or after 10 days. Cost 4 bp per leg per side, skip Feb-Jul 2023.
WTI has no histdata 2024-May 2026, so eras = 2012-17 and 2018-23 (second half acts as the hold-out). Pass = both halves mean > 0 AND full 2012-23 rnd >= 95% (random entry days, same direction count, same exit rule). Even a pass stays research-only until a 2024+ WTI source is found.

## B194 (Dec 8 02:25 UTC) FROZEN B164 3-down rule on an unseen index: Euro Stoxx 50 (histdata ETXEUR, new download -> prep -> dstfix -> audit_v2, ref Yahoo ^STOXX50E if available)
Rule exactly as B164 (3 down local closes 17:30 Paris -> buy close+10 min, exit first up close, max 10, 2 bp, $1,000). Pass = 2012-23 rnd >= 95% AND 2024+ mean > 0. (Expect fail given B164.)

## B195 (Dec 8 04:30 UTC) FROZEN 3-down rule on FX daily (17:00 NY closes), CFD 1-min v2: AUDUSD, USDCAD (new downloads) + EURUSD, GBPUSD, USDJPY
3 down closes -> buy 17:10 NY, exit first up close (max 10). 1.5 bp, $1,000 notional, skip Feb-Jul 2023. Pass = pooled 2012-23 rnd >= 95%, pooled 2024+ mean > 0, >= 4/5 pairs positive 2012-23.

## B196 (Dec 8 06:30 UTC) FROZEN "USD-dip 3-down" (idea from B195: USDCAD/USDJPY carried the FX 3-down)
Rule: buy USD after 3 consecutive USD-down closes (17:00 NY), enter 17:10, exit first USD-up close (max 10). Unseen pairs: USDCHF (as is) and NZDUSD (inverted: 3 NZDUSD up closes -> sell NZDUSD). Also report the inverted EUR/GBP/AUD legs (never tested in this direction) as extra unseen evidence.
1.5 bp, $1,000 notional, skip Feb-Jul 2023. Pass = USDCHF and NZDUSD-inv both positive 2012-23 AND pooled (2 pairs) 2012-23 rnd >= 95% AND pooled 2024+ mean > 0.

## B197 (Dec 8 08:35 UTC) Cross-sectional FX 1-day reversal, 7 majors vs USD (v2 CFD 1-min, 17:00 NY closes)
Each weekday at 17:00 NY rank the 7 currencies' 1-day return vs USD (USD-quoted pairs inverted). Buy the worst currency vs USD, sell the best, $500 each, enter 17:10, exit 17:00 next day. Cost 1.5 bp per leg per side.
(Related to the failed RANK bots; this is the plain daily version on 1-min CFD fills.) Splitting pairs makes no sense for a 7-way rank, so hold-out is by time: 2012-17 vs 2018-23 vs 2024+.
Pass = all three eras mean > 0 AND 2012-23 rnd >= 95% (random pair choice on the same days).

## B198 (Dec 8 10:40 UTC) Perp-discount filter on the weekend band dip (new data: Binance USD-M premiumIndexKlines 1h monthly)
Keep a weekend band-dip trade only if the 1h premium-index close of the entry hour is < 0 (perp below spot index = forced selling). Bot rule as B188/B189.
Main BTC+ETH (bot sizes/costs as B188), frozen 10 coins as B189 ($1,000, 10 bp). Eras 2021-12..23 and 2024+ (same as B188-190 for comparability).
Pass = kept mean > all for BTC and ETH in both eras AND >= 7/10 frozen coins in both eras AND pooled frozen kept mean > all in both eras.

## B199 (Dec 9 13:10 UTC) WEEKDAY version of the OI-flush band dip (B188/B189 lead)
Weekday (Mon-Fri UTC) hourly close < SMA20 - 2 sd and > SMA200, exit 12 bars later; keep only if perp OI at entry < OI 24 h earlier (Binance USD-M daily metrics, downloaded only for trade days and the prior day).
Main BTC (0.01, 1.3 bp) + ETH (0.1, 2.5 bp); frozen 10 coins as B189 ($1,000, 10 bp). Eras 2021-12..23 and 2024+.
Pass = kept mean > 0 AND kept mean > all mean for BTC and ETH in both eras AND >= 7/10 frozen coins kept > all in both eras AND pooled frozen kept mean > 0 in both eras. (Plain weekday band dip was already failed in XFER_band; this asks whether OI-down rescues it.)

## B200 (Dec 9 15:15 UTC) Cross-sectional crypto 1-day reversal, long-only, 18 Binance spot coins (bn1h)
Each day 00:00 UTC rank coins by prior-24h return; buy the worst 3 equal weight ($333 each), hold 24 h. Cost 10 bp per side per leg. Eras 2019-2021, 2022-23, 2024+ (coins only enter when data exists).
Placebo: 3 random coins same days (1000 draws). Pass = all eras mean/day > 0 AND full-sample rnd >= 95% vs random 3 coins. Single rule, no tuning. Also report the market (equal-weight all coins) as baseline.

## B201 (Dec 9 17:15 UTC) Cross-sectional crypto 1-day MOMENTUM, long-only (opposite side of B200 lead)
Each day 00:00 UTC buy the BEST 3 of the 18 bn1h coins by prior-24h return, hold 24 h, 10 bp per side per leg. Eras 2019-21, 2022-23, 2024+. Placebo: 3 random coins same days (200 draws).
Pass = all three eras mean/day > market (equal-weight all coins) AND mean > 0 in 2022-23 and 2024+ AND full rnd >= 95%. Frozen check: same rule on the 15 extra coins in b174d (2024+ only), pass = mean > market and rnd >= 95%. Single rule, no tuning.

## B202 (Dec 9 19:20 UTC) Weekend BTC move -> Monday US500 cash session (new cross-asset lead: crypto trades while stocks are shut)
BTC weekend return = close Sun 21:00 UTC / close Fri 21:00 UTC - 1 (Binance 1h). Monday US500 (histdata SPXUSD v2, audit passed) buy/sell 09:35 NY -> 15:55 NY, direction = sign of BTC weekend return, only when |BTC weekend| >= its trailing-52-week median |weekend|. 0.14 lot-equivalent $ at today's price, cost 0.4 pt spread. Skip Feb-Jul 2023 Mondays.
Eras 2018-2023 (2012-17 not possible: BTC futures-free Binance starts 2017-08 so 2018-23), 2024+. Placebo: same count, same direction share, random Mondays-not-selected (1000 draws). Frozen follow-up on USTEC (NSXUSD) with identical rule.
Pass = 2018-23 rnd >= 95% AND 2024+ mean > 0 AND USTEC frozen mean > 0 in both eras.

## B203 (Dec 9 21:25 UTC) FX weekend-gap fade (new: weekend open vs Friday 17:00 NY close, histdata v2 1-min)
Gap = first bar open at/after Sun 17:00 NY vs last close of Fri at 17:00 NY. Trade only if |gap| >= 0.5 x median |Mon-Fri 17:00-to-17:00 daily move| of the prior 20 days. Fade the gap at the Sunday open price, exit at gap fill (price crosses the Fri close) or Mon 17:00 NY, whichever first; stop at 2x gap. Cost 3 bp round trip (weekend-open spread wide), $1,000 notional, skip Feb-Jul 2023.
Main: EURUSD GBPUSD USDJPY AUDUSD; frozen: USDCAD USDCHF NZDUSD. Eras 2012-23 and 2024+. Placebo: random weeks, same direction share (1000 draws).
Pass = main pooled 2012-23 rnd >= 95% AND 2024+ mean > 0 AND frozen pooled 2012-23 mean > 0 and 2024+ mean > 0.

## B204 (Dec 9 23:35 UTC) Gold fixed-time-window drift: selected on 2012-17, frozen on 2018-23 and 2024+
XAUUSD (v2 1-min, UTC). For every 4-hour window starting on a whole UTC hour (24 windows, long and short), entry 5 minutes AFTER the window start (close of minute 5), exit at the close 4 h after the start, weekdays only, skip Feb-Jul 2023. Cost $0.40/oz (2x the $0.20 Exness spread). Select the single best (window, direction) by mean $/trade on 2012-17.
Pass = selected rule mean > 0 in BOTH 2018-23 and 2024+ AND 2018-23 rnd >= 95% vs random 4-hour windows same direction AND XAGUSD frozen (same window/direction, cost 0.03 USD/oz... scaled as 3 bp) mean > 0 in 2018-23 and 2024+. Winner's-curse caveat: 48 candidates, only the 2012-17 winner is carried forward.

## B205 (Dec 10 01:35 UTC) Crypto day-of-week drift: selected on 2019-21, frozen 2022-23 and 2024+, plus 16 other coins
Binance 1h closes. Trade = enter at 01:00 UTC close (1 h after the 00:00 daily roll), exit 24 h later (01:00 close), weekday label = entry day. 7 weekdays x long/short = 14 candidates; select the best on BTC 2019-21 only (cost 2x bot cost: 0.26% ... use 10 bp round trip for all).
Pass = BTC selected rule mean > 0 in 2022-23 and 2024+ AND rnd >= 95% vs other 13 candidates in at least one of those eras AND pooled the other 17 bn1h coins mean > 0 in both eras. Winner's-curse noted.

## B206 (Dec 10 03:40 UTC) Sector-ETF 1-day reversal (new instruments: 9 SPDR sectors XLK XLF XLE XLV XLY XLP XLI XLU XLB, Yahoo daily adj-close 2012-26)
Each day buy the 2 sectors with the worst 1-day return, enter at that close (MOC) and exit next close. Cost 4 bp per side (stress 8 bp). Eras 2012-17, 2018-23, 2024+. Placebo: 2 random sectors same days (1000 draws). Frozen: XLRE and XLC added to the universe do not change the rule (report only).
Pass = all three eras mean > 0 at 8 bp AND full rnd >= 95%. Yahoo daily closes are the only source (SPY already cross-checked vs QC); report flagged if results rest on one era.

## B207 (Dec 10 06:45 UTC) FROZEN 3-down dip rule on a new asset class: Treasury bond ETFs (TLT, IEF; GLD reported as gold reference)
Rule exactly as B164/B195: 3 consecutive down closes -> buy at that close (MOC), exit at first up close (max 10 days). Cost 4 bp per side (stress 8 bp). Yahoo adj closes (yahoo/*.json via lab/yload.py), 2012-23 and 2024+. Placebo: same count of entry days drawn at random with the same exit rule (1000 draws).
Pass = TLT and IEF each: 2012-23 rnd >= 95% at 8 bp AND 2024+ mean > 0.

## B209 (Dec 10 13:55 UTC) VIX term-structure inversion (new data: ^VIX, ^VIX3M, ^VIX9D daily from Yahoo) as a next-day SPY long signal
Signal at day t close: S1 = VIX9D/VIX > 1.0 (front inversion), S2 = VIX/VIX3M > 1.0 (backwardation). Long SPY (adj close) t close -> t+1 close (MOC; stress: also t+1 open-to-close next-next not needed). Cost 4 bp per side (stress 8 bp). Eras 2012-17, 2018-23, 2024+ (2012-26 only). Placebo: same count of random days (1000 draws).
Pass (per signal) = all three eras mean > 0 at 8 bp AND full-sample rnd >= 95%. Two signals only, no tuning.

## B210 (Dec 10 17:50 UTC) FROZEN 3-down dip on international/EM equity ETFs (EEM EFA EWJ EWZ FXI EWG, Yahoo adj close, new instruments)
Exactly the B207 rule and gates: 3 down closes -> buy at close (MOC), exit first up close (max 10 days); 4 bp per side, stress 8 bp; eras 2012-23, 2024+; placebo random entry days same exit rule (300 draws).
Pass = pooled over the 6 ETFs: 2012-23 mean > 0 at 8 bp with rnd >= 95% on >= 4 of 6 ETFs AND pooled 2024+ mean > 0 at 8 bp.
