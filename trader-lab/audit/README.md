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
