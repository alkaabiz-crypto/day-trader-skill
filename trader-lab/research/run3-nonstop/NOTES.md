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
