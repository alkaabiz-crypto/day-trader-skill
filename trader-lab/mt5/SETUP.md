# US500 IBS DCA Expert Advisor (MT5)

`US500_IBS_DCA_EA.mq5` trades the day-trader-skill paper book **US500** (IBS-timed DCA basket) by itself on Exness MT5.
Rules are frozen and are the same as `dca_ibs_paper.py` (research 2026-11-29):

| Step | Rule |
|---|---|
| Signal | New York regular session 9:30-16:00, built from the US500 M5 bars: IBS = (close - low) / (high - low) below 0.2, and no basket open. Sessions with fewer than 70 M5 bars (half days) do not count. |
| ATR | 14-session average true range of those sessions, signal day included. Frozen for the basket. |
| Entry | Market buy 0.38 lot at the first tick at or after 16:10 New York (01:10 UAE in winter). If a basket was still open at 16:10, that day is skipped. Spread must be 1.5 points or less; it waits until 16:55 at most. |
| Adds | 0.57 lot when the price is 0.35 ATR below the last fill, then 0.85 lot another 0.525 ATR lower. At most 3 orders. |
| Take profit | Whole basket at the average fill + 0.35 ATR. Set on every position at the broker, moved after each add. |
| Stop | Whole basket at the first fill - 1.5 ATR, set at the broker. |
| Exit | Otherwise close everything at 16:00 New York on the first later session that closes above the previous one, or on the 10th session. |
| Kill switch | When the EA's own equity since `InpStartDate` falls `InpKillUSD` below its closed peak, it opens no new basket (the open one keeps its own exit, as on paper). |

Magic number 62001 (Plan A uses 51001-51004, so the two never touch each other's trades). Log: `MQL5/Files/IBSDCA_log.csv`. Signal table (IBS and ATR for the last ~40 sessions): `MQL5/Files/IBSDCA_signals.csv`. The EA never needs or stores your login.

## Sizes
- Paper size: 0.38 / 0.57 / 0.85 lot, kill 300.
- Half size (first real-money weeks): `InpLot1=0.19`, `InpLot2=0.29`, `InpLot3=0.43`, `InpKillUSD=150`. 0.19 is above the Exness US500 minimum of 0.14.

## Logic check (`ea_mirror_check.py`)
The EA's `Step()` is ported line by line to Python and walked over the same Yahoo 5-minute bars as the paper script:
- With SPY sessions (as the paper), it gives the same baskets as the paper engine, basket for basket (8 of 8 over Sep 22-Nov 27 2026, same orders, exit reason and P&L).
- With futures sessions (closest to the Exness CFD, which the EA reads), IBS signals agree with SPY on 45 of 46 days; ATR is about 4% lower. The one miss (Sep 23, IBS 0.195 vs 0.222) sat right on the 0.2 line.

MetaEditor runs only on Windows, so the .mq5 must be compiled there (F7, 0 errors expected).

## Install (Windows, Exness DEMO first)
1. Copy `US500_IBS_DCA_EA.mq5` into `<MT5 folder>\MQL5\Experts\` and compile it (MetaEditor F7).
2. Market Watch: show US500 (or US500m).
3. Tools > Options > Charts: Max bars in chart = Unlimited. Open a US500 M5 chart and scroll back about 2 months.
4. Drag the EA onto the US500 M5 chart. Inputs: `InpStartDate` = today, lots as above. Common tab: Allow Algo Trading.
5. Check the Experts tab: a line "start US500m lots ... sessions loaded N" with N of 15 or more.

The terminal must be running at 16:00-16:55 New York (01:00-01:55 UAE in winter) on trading days and during the basket.
For a PC that is not on all night, use a VPS (MetaQuotes built-in hosting, about $10-15 a month: right-click the account > Register a Virtual Server).

Not financial advice. Backtests and paper trades can differ from live trading; losses are possible.
