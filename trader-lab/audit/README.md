# Audit of all day-trader-skill backtests and paper code (Nov 29 2026, night)

day-trader-skill only. tradingagents has its own audit file. The DST fix and data audit were already done by the DCA thread (research/dca_ibs/TIMEZONE_BUG.md) and are not repeated here.

## Data check (mandatory rule): PASSED
histdata 1-min data was downloaded fresh and loaded as New York local time with DST (SPXUSD, NSXUSD, XAUUSD, 2012 to 13 Nov 2026).
- The 9:30 NY spike lands at 9:30-9:31 in January and July, and the 17:00 NY break is empty in both seasons.
- The 16:00 close vs Yahoo official closes gives a correlation of 0.997 in winter and in summer, with no day shift.
- Binance BTC vs Yahoo BTC-USD closes: correlation 0.996, no day shift.

## Mistakes found and fixed
1. **The crypto price source made the BTC and alt-coin breakouts look better than they are.** Yahoo crypto bars are an averaged multi-exchange price. Their ranges are about 7% narrower than a real exchange and the wicks are smoothed. The same rules on Binance (a real exchange), Jan 2018-Oct 2026, 0.01 lot, $11.40/BTC round trip:
   - BTC Williams k0.6: $162/yr (Yahoo, t 3.83) vs **$100/yr (Binance, t 2.33)**, with a $250 drop. Since 2024 it is $155/yr (t 1.43), and 2025 was -$72.
   - BTC NR4 by SMA50: $103/yr vs **$84/yr (t 3.19)**, with a $159 drop. Since 2024 it is $105/yr, and 2025 was -$116.
   - BTC WSHORT: $66/yr (t 2.20) vs **$31/yr (t 1.06)**. Since 2024 it is $40/yr (t 0.55). **It no longer passes.**
   - Crypto Williams basket (10 coins, $100 each, 20 bp): since 2024, $233/yr on Yahoo vs **-$5/yr with a $390 drop on Binance**. **It fails.**
   - Fix: new ibs_paper/cryptofeed.py, this repo's own copy. williams_paper, btc_more_paper, crypto_williams_paper, eth_london_paper, trend_paper (BTC Donchian), signals/signals.py and crash_skip_paper now take crypto bars from Binance spot klines, with Yahoo as a fallback. Index and ETF data is unchanged.
2. **Price level (already found by the DCA thread, but the summary said "still passes").** Scaled to today's price, US500 3-down DCA at 0.21 lot has a **$626** pre-2024 worst drop (TIMEZONE_BUG.md, audit round 2). That is above the $300 limit. Even the 0.14 minimum lot would be about $420. So by Hazza's rule it does not pass. It stays on paper as a watch book only.

## Checked and fine
- The IBS DCA engine (eng.py): no look-ahead. Entries fill at the next bar's open at the ask, exits at the bid, the stop is checked before the take-profit, and there is no take-profit on a bar that added.
- The paper DCA bot already scales futures to the index per session day (roll fix) and takes its signal from ^GSPC/^NDX (no ETF dividend drop).
- Entry minute: histdata has bars at 16:10 NY on 88-95% of days. From 16:15 to 18:00 NY there are no bars on most days (none since 2024), so anything inside that window is filled at the 18:00 open. That is not look-ahead, but a take-profit that gaps through is filled at the better open.
- Dashboard cards match the ledgers.

## Still open (needs Hazza's PC)
- The Exness US500 spread at 16:10 NY and Exness's own BTC D1 bars have not been checked. Export them from MT5 when the PC is on.

## Independent re-check of the 7-bot minimum-lot mix (Nov 29 2026, 23:00 UTC)
This uses my own engine (research/audit_recheck/), histdata FX/US500/USTEC (FX data check passed: the 8:30 NY spike lands in January and July, and the data matches CME futures with 0.96 correlation and no shift), Yahoo official index daily bars, Binance ETH 1-min from Aug 2017, today's price for index and ETH, and the paper's costs and rules.
- 2024+: +$380/yr, 94% won, worst drop $67 (closed) to $207 (every basket at its worst). Claimed: $358/yr, drop $208. REPRODUCED.
- 2012-23: NOT reproduced. With ETH data from Aug 2017, the Dec 2017-Jan 2018 ETH crash makes ETH_VOLSP lose $250 in 2017 and $147 in 2018. 2017 ends at -$95 for the mix, and the worst drop is **$620 (closed) to $939**. Claimed: drop $212 and no losing year. If ETH is started in 2019, my numbers match the claim (2017 +141, 2018 +246, drop $118-386). So the research almost certainly had no ETH data for 2017-18.
- With 2x costs: 2024+ $351/yr, drop $74-208. Pre-2024: drop $622-942, with 2012 and 2017 losing.
- Without the 2 ETH bots (5 bots): 2012-23 $218/yr, drop $115-383. 2024+ $295/yr, drop $68-117.

## Re-check of the REVISED 7-bot mix (ETH_VOLSP dropped, USDCAD_RSI2 added), Nov 29 2026, 23:00 UTC
This uses the same independent engine with ETH data from Aug 2017. The USDCAD data check passed: the 8:30 spike lands in January and July, and the data matches 1/6C=F with 0.93 correlation and no shift.
- Years: 2012 +220, 2013 +281, 2014 +156, 2015 +235, 2016 +285, 2017 +133, 2018 +284, 2019 +133, 2020 +618, 2021 +212, 2022 +356, 2023 +298, 2024 +368, 2025 +369, 2026 +204 (to 13 Nov). **No losing year: REPRODUCED.**
- 2012-23: +$268/yr, 92% won, worst drop $138 (closed baskets) to $407 (every open basket at its worst on the same day). Claimed $212, which sits inside that range.
- 2024+: **+$329/yr** (claimed $298), 93% won, worst drop $82-131. REPRODUCED.
- ETH_IBSS in 2017-18: 94 baskets, +$3, worst basket -$18. The crash does not hurt it.
- With 2x costs: no losing year (2012 +7). 2012-23 $210/yr with a $187-464 drop, 2024+ $295/yr with an $84-134 drop.
