# FINAL SUMMARY (Dec 2 2026, 13:15 UTC)
- 33 batches (B35-B67), roughly 1,700 rule variants, every one frozen-tested on unseen markets and/or years with random-entry checks.
  New passers: 0. Nothing new goes on paper.
- Re-check of the 7 signal strategies on clean Binance data: 3 failed (BTC Williams short, ETH London, coin basket) and are now WATCH ONLY
  in signals/today.json. Survivors: BTC Williams, BTC NR4, BTC weekly Williams (weakest), USTEC IBS (strongest: holds on 47 unseen ETFs).
- Best low-risk mix for one account: NR4 + weekly Williams + USTEC IBS at min lots, no losing year 2017-26, worst drop -$243,
  about +$440/yr since 2024 (B65). Tail risk: USTEC IBS lost -$598 (scaled) in the 2000-02 crash; keep the kill rule.
- Main lessons: crypto backtests must use Binance (Yahoo wicks inflate breakouts); pool cross-market trades by day; watch for look-ahead
  in "confirmation" filters (B63); small take-profits destroy breakout edges (B39); the robust high-win effect is daily IBS on US-traded
  equity indices, and nothing tested gives 80-90% wins with a real edge.

# 24-hour research run, Dec 1-2 2026 (day-trader-skill only)

Asked by Hazza Dec 1 13:25 UTC: "keep searching for 24 hours". Style: many small quick wins, short holds. Paper only.
Gates: discovery on one slice, then FROZEN rules on unseen years and unseen markets, random-timing placebo, Exness costs,
worst drop <= $300 at the traded lot. Crypto data: Binance (data.binance.vision), all bars checked on 00:00 UTC / whole hours.

## Data checks (passed)
- Binance daily bars: every open time is exactly 00:00 UTC (asserted). Hourly: whole hours; 215 odd rows skipped.
- BTC Binance vs Yahoo daily closes: 3,363 days, median difference 0.09%.
- ^NDX vs QQQ daily returns: same-day corr 0.98, one-day-lag corr -0.06 (dates line up). ^GSPC vs SPY: 0.98 / -0.07.
- Index tests use daily closes only, so the intraday US/EU DST mismatch weeks do not touch them.

## B35: frozen re-check of the 7 passers (rules unchanged)
| Rule | Binance 2017-26 (0.01 lot) | Unseen markets | Verdict |
|---|---|---|---|
| BTC Williams | t 5.26, 2024+ t 1.85, worst -$239 | 16/25 unseen coins positive (works on big coins) ; BTC 2014-15 t 4.5 | KEEP |
| BTC NR4 | t 4.43, 2024+ t 2.29, worst -$162 | 21/25 unseen coins positive | KEEP |
| BTC weekly Williams | t 3.45, 2024+ t 1.28, worst -$145 | beats random weeks' median on 33/36 coins | KEEP |
| BTC Williams short | t 1.41 (Yahoo said 2.95) | 10/25 positive | FAIL (Yahoo wick artifact) |
| ETH London | ETH t 3.94 | 12/23 other coins positive, 2 with t>=2 | FAIL (ETH-only luck) |
| USTEC IBS | NDX 2000-15 t 2.7, 2016-23 t 5.2, 2024+ t 2.4 | US indices 2000+ yes; pre-2000 NDX t -1.0; 16 non-US indices no | KEEP, US-only |
| Coin basket | big coins t 1.8-4.8 at 10 bp | see Williams | KEEP |
Signals file: rules 5 and 7 now WATCH ONLY (not to trade).

## B36: hourly crypto dip/fade/momentum with small target (324 variants): 0 pass
Only discovery lead (FADE k2, short spikes in a downtrend, 63% win) lost on BTC/ETH 2022+ and on 18 of 22 unseen coins.

## B37: crypto time-of-day (576 variants): 0 pass
9 discovery leads (mostly "buy at 15:00 or 21:00 UTC, hold 2-8h"), all faded after 2023.

## B38: crypto daily mean reversion, exit first up close (144 variants): 0 pass
RSI2<10 and 3 down closes win 77% on BTC/ETH 2017-21, but no edge on BTC/ETH 2022+. Alt coins look strong when every trade is
counted separately (32/34 coins positive), but trades on the same day are the same bet: grouped by day, 2024+ t 0.27. Lesson: pool
across coins by day, never by trade.

## B39: BTC Williams breakout with a small take-profit (28 variants): FAIL
A small target raises the win rate (0.1x range target: 81% win) but turns the rule into a loser; the edge is in the big days.
Best discovery pick (target 0.75x range, no stop, 61% win) on BTC 2022+: t 0.78. Plain rule stays better on every coin.

## B40: Binance perpetual funding-rate extremes (54 variants): 0 pass
No variant reached t 3 on BTC+ETH 2019-22. Near misses checked anyway (marked post-hoc): "buy when funding is in its lowest 5%" wins 84%
on BTC/ETH 2023+ but t 1.34 and only 14/26 other coins positive. "Buy when funding is high" is just trend-following with a first-profit exit.

## B41: crypto cross-sectional daily rotation (192 variants): 0 pass
One discovery lead (long yesterday's best coin, short the worst, 1 day) lost in 2022+ (t -1.5) and on 16 unseen coins (t -1.1).

## B42: futures positioning extremes (Binance daily metrics, Dec 2021+; 48 variants): 0 pass
Data: open interest, top-trader and all-account long/short ratios, taker buy/sell ratio, 24 coins (data.binance.vision, approved host).
One discovery lead: after a day of unusually heavy aggressive selling (taker ratio in its lowest 10% of 180 days), buy next 00:00 UTC open,
sell at the first close in profit (max 5 days). Win ~72%. Discovery t 2.53 (12/12 coins), 2024+ on the same coins t 2.40 (12/12),
12 unseen coins t 1.82 (10/12) -> misses the pre-registered t 2 gate. FAIL (near miss, not on paper; the daily metrics file
also arrives hours after the 00:00 UTC entry, so it could not be traded as tested).
## B43: the same idea with SPOT taker volume (to get 2017-22 history): not the same signal (spot vs futures taker ratio rank corr 0.01).
On spot it loses (2018-22 t -0.33). So no unseen-years check is possible for B42's lead.

## B44: day-trader-skill stock-CFD dip rules frozen on unseen stocks and years: FAIL (all 5)
DN3, RSI2<10, IBS<0.2, QMD4, TRDN3 (buy the close, sell the first up close): strong 1995-2009 (t 5-7 on 54 unseen stocks, beat random
entries 100%), but only ~+10 bp a trade after 0.14% cost in 2010-23 (t 1.4-2.3) and 2024+ (t 0.9-1.8; ~60% of stocks positive).
Buying at the next open instead of the close leaves +0 to +7 bp. The WIDE_stk stock passers rest on 12 hand-picked names; across 54
other large stocks the edge is mostly gone since 2010.

## B45: the robust index dip rules frozen on 30 UNSEEN equity ETFs (US sectors, size, 19 countries), 1999+: FAIL (all 4), important caveat
| rule | 1999-2011 | 2012-2023 | 2024+ |
|---|---|---|---|
| DN3_UP | +34 bp, 71% win, t 3.7, 30/30 ETFs, beats random 100% | +6 bp, t 1.0, 17/30, random 51% | +38 bp, t 2.6, 28/30, 100% |
| DN3_S5 | +44 bp, t 4.0 | +9 bp, t 0.6, random 49% | +51 bp, t 2.9 |
| RSI2<5_UP | +58 bp, 75% win, t 5.0 | +7 bp, t 0.9, random 52% | +58 bp, 77% win, t 3.8 |
| QMD4_UP | +31 bp, t 3.7 | +11 bp, t 2.0, 25/30, random 98% | +34 bp, t 2.6, random 94% |
Dip-buying on stock indices is real but comes and goes: across 30 other equity markets it did no better than random entries for 12 years
(2012-23). The US500_DN3_UP bot in the real-money set C passed on US500 itself in all eras; this says expect long flat spells.
QMD4_UP (4+ down closes in 5 days and close below the 5-day average; sell the first up close) is the most stable: just misses (94%).

## B46: coin-vs-BTC relative value (54 variants on ETH/BTC 2017-21): 0 leads.

## B47: high-volatility filter on the ETF dip-buys: does NOT fix 2012-23 (HV side beat random only 0-55% then). FAIL.

## B48: weekly Williams as a 10-coin basket (rule frozen from BTC)
$70 per coin, 10 bp cost: net $2,862 since 2017, before 2024 t 4.25, 2024+ t 1.52 (+$549), 2x cost fine, worst drop -$296, beats random weeks 100%.
It passes the WORTHY gates, but its weekly P&L correlates 0.66 with the daily coin basket already on paper -> a near-duplicate, NOT added.
BTC weekly Williams alone beats random weeks only 84% of the time (much of it is BTC's upward drift); ETH alone 92%. Both stay as they are.

## B49: gold clock-time drift on PAXG hourly (240 variants, Mon-Fri, 1 bp cost): 0 leads.
(api.alternative.me Fear & Greed was refused by the network proxy; not worked around.)

## B50: the surviving rules on corrected data, judge.py gates, at today's prices (BTC $60,566, NDX 27,065)
| rule | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | worst drop | win | trades/yr | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC Williams 0.01 | +375 | +401 | +529 | +729 | +245 | -110 | +310 | +375 | -50 | +102 | -$274 | 54% | 120 | WORTHY (drop > $300 if BTC > ~$66k) |
| BTC NR4 0.01 | +334 | +141 | +199 | +466 | +372 | +49 | +89 | +182 | -68 | +190 | -$131 | 57% | 52 | WORTHY |
| BTC weekly Williams 0.01 | +413 | +215 | +173 | +304 | +46 | -155 | +412 | +236 | +22 | +49 | -$208 | 58% | 18 | WORTHY |
| USTEC IBS 0.05 | +83 | +301 | +159 | +816 | +265 | +162 | +326 | +125 | +398 | +108 | -$148 | 77% | 38 | WORTHY |
| Coin basket $100/coin | +94 | +395 | +387 | +956 | +1527 | -497 | +279 | +367 | -173 | +152 | -$583 | | | FAIL (2024+ t 0.8, drop) |
The 4 survivors together: +$1,205 +1,057 +1,060 +2,314 +929 -55 +1,137 +918 +301 +449 (2017..2026), worst drop -$349 (Oct 2022).
Weekly correlations all <= 0.41. Coin basket now WATCH ONLY in the signals file too.
So of the 7 "worthy" rules from Nov 28, 4 survive the Dec 1 re-check: BTC Williams, BTC NR4, BTC weekly Williams, USTEC IBS.

## B51: USTEC IBS rule frozen on the 30 unseen ETFs: HOLDS (good news for the USTEC IBS bot)
| ETFs | 1999-2011 | 2012-2023 | 2024+ |
|---|---|---|---|
| 12 US sector/size ETFs | +19 bp, 69% win, t 3.1, 12/12, beats random 100% | +16 bp, 69%, t 3.1, 12/12, 100% | +17 bp, 70%, t 2.6, 11/12, 94% |
| 18 non-US country ETFs (US-listed) | +45 bp, 74%, t 7.1, 18/18, 100% | +13 bp, 70%, t 2.7, 17/18, 100% | +23 bp, 71%, t 2.8, 17/18, 97% |
Unlike 3-down-closes or RSI2 (B45), "low close in the day's range -> buy, sell first up close" kept working through 2012-23 on every
US-traded equity ETF. It fails on the home indices of other countries (B35), so it is a US-trading-hours effect, which is exactly what
USTEC IBS trades. This is the strongest out-of-sample support any rule got in this run.

## B52: IBS rule on non-equity ETFs (gold, silver, oil, bonds, dollar, euro, yen, credit): no edge anywhere. IBS is an equity effect.

## B53/B54: could foreign index CFDs (GER40, UK100, JP225, ...) traded at the US close copy USTEC IBS?
Idea: US-listed country ETFs trade in US hours, and IBS works on them (B51). Daily P&L correlation with USTEC IBS is only 0.29-0.54.
Frozen test on 17 more, never-used foreign ETFs (cost 5 bp): 1999-2011 +47 bp t 5.4 (16/16); 2012-23 +12 bp t 2.3 (16/17, beats random 100%);
2024+ +11 bp t 1.5 (13/17, random 96%) -> FAIL on the pre-registered 2024+ t >= 2 gate. Real but small: about +$3 a trade on a 0.1 lot GER40
(~45 trades a year). Also unproven on the CFD itself (only the ETF was tested). Near miss, NOT on paper.

## B55: USTEC IBS rule moved to crypto (IBS of each coin's 10:00-16:00 New York bar): FAIL. BTC t 0.6, 12/23 coins positive, by-day t 0.0.
## B56: faster IBS exit (sell at the next open, overnight only): FAIL. Win drops to 53-57%, +4-7 bp since 2012 (t 1.3-1.4) on 47 ETFs.
The IBS edge needs the normal exit (first up close); a quicker exit throws it away.

## B57: buy BTC after a weak US stock day (QQQ IBS < 0.2 and/or down > 1.5%): 0 leads (BTC 2017-21 t 0.2-1.1, no better than random US days).
## B58: Binance BTC implied-vol index (BVOL) files only exist from ~2024-25: too short for a before/after-2024 test. Skipped.
## B59: monthly Williams (K 0.6 frozen): beats random months on 27/36 coins (robust direction, like the weekly rule), but BTC has only
38 trades (+7.1% avg, beats random 81%, 2024+ +1.8%/trade): too few trades for the t >= 3 bar. Not added.

## B60: BTC/ETH around the monthly options expiry (last Friday, 08:00 UTC): no difference from other Fridays (|z| < 1.5 everywhere). 0 leads.

## B61: IBS on US30/US2000 instead of USTEC: daily P&L corr with USTEC IBS 0.60 (DIA) and 0.55 (IWM) -> near-duplicates, not added.
## B62: breadth filter for USTEC IBS (how many of 9 sector ETFs also closed near their low): no stable pattern
(broad days best in 2012-23, middle days best in 1999-2011, narrow days best in 2024+). Keep USTEC IBS unfiltered.

## B63: "take BTC Williams only when ETH also breaks out": FAIL, and a look-ahead trap worth remembering
On daily bars it looked spectacular (confirmed days t 7.4 / 3.2 / 5.0, unconfirmed days lose) because "ETH broke out today" is partly known
only after BTC has already run. Done properly on hourly bars (enter only after both have hit, at the next hour's open) the filter is
worse than the plain rule in 2017-21 (t 2.85 vs 4.94) and only slightly better after. Plain BTC Williams stays as it is.

## B64: weekly IBS (week closes near its low -> buy Friday close, sell first up week): FAIL. 47 ETFs 2012-23 +3 bp, t 0.1, worse than random.
The IBS edge is a daily (overnight/next-day) effect only.

## B65: account mixes of the 4 survivors (min lots, today's prices BTC $60,566 / NDX 27,065; 2017-2026)
| mix | $/yr 2017-23 | $/yr 2024-26 | losing years | worst drop |
|---|---|---|---|---|
| NR4 + weekly Williams + USTEC IBS | ~$820 | ~$437 | none | -$243 (Apr 2022) |
| BTC Williams + NR4 + USTEC IBS | ~$991 | ~$480 | none | -$293 (Jan 2022) |
| NR4 + USTEC IBS x2 (0.10 lot) | ~$932 | ~$549 | none | -$280 (Jun 2022) |
| all 4 | ~$1,214 | ~$586 | 2022 | -$349 (Oct 2022) |
Tail risk: USTEC IBS at 0.05 lot scaled to today's price lost -$737 at worst in the 1990s and -$598 in the 2000-02 crash (2007-09: only
-$146). The paper kill rule (-$250) is what protects against a repeat. BTC rules have no pre-2017 history on clean data.

## B66: neighbour settings of the BTC survivors (Binance, no new rule)
Williams K 0.4-0.8: whole t 3.9-5.7, 2024+ t 1.7-2.0 -> stable. NR3/4/5/7: t 3.6-4.4, 2024+ t 1.9-2.3 -> stable.
Weekly Williams K 0.4-0.8: whole t 2.0-3.6, 2024+ t 0.5-1.3 -> the weakest survivor; K 0.6 is near the best neighbour. Treat with caution.

## B67: frozen re-check of the DON paper book (BTC Donchian 20/10) on Binance
BTC 2017-26: 68 trades, 44% win, ~20-day holds, +$2,794 at 0.01 lot ($60.6k), t 2.48 (2024+ t 1.21), worst drop -$365.
Same rule positive on 33/35 unseen coins (23/35 since 2024): the trend effect is real, but BTC misses the t >= 3 and -$300 bars.
Stays as a paper book only; not a signal.
