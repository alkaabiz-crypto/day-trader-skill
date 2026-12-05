# USTEC_DN3_UP, US500_DN3_UP and DTS_DN3_SLOT: exact rules for MT5 (paper only)
Source: mix_paper/robust_rules.py (rule "DN3_UP", plan() + run()), mix_paper/mix_paper.py (data feed), paper_bots/mix1k.py (DTS_DN3_SLOT).

## Single leg (USTEC_DN3_UP; US500_DN3_UP is identical except where noted)
- Symbol: USTEC (demo "USTECm"), 0.05 lot. US500 leg: US500 ("US500m"), 0.14 lot. Long only, one order, no adds, NO stop, NO target.
- Signal source: OFFICIAL CASH CLOSE of the index at 16:00 New York: ^NDX for USTEC, ^GSPC for US500 (not the CFD daily bar).
- Signal: close[today] < close[-1] AND close[-1] < close[-2] AND close[-2] < close[-3] (3 down closes in a row).
- NYSE half days (13:00 close: Jul 3 / Dec 24 when Mon-Thu, Friday after Thanksgiving) are removed from the day list: never signal/exit days; the streak counts across them.
- Entry: BUY at 16:10 New York on the signal day (paper: open of the 16:10 NY 5-min bar). Cost model: USTEC spread 1.30 + slip 0.30 pt; US500 0.40 + 0.10.
- Exit: SELL at 16:00 New York on the first later session whose cash close > the previous session's cash close (paper: open of the 16:00 NY bar that day;
  MT5: compare price at 15:59-16:00 NY with the prior day's 16:00 price). If no up close, exit 16:00 NY on the 10th session after entry.
- One trade at a time; the next entry needs a NEW signal on a day after the exit day.
- Paper kill: $300 drop from peak on its own $1,000 ledger.

## DTS_DN3_SLOT (one $1,000 account)
- Legs US500_DN3_UP and USTEC_DN3_UP share ONE slot: at most one position open across both.
- A signal is taken only if no slot trade is open and its 16:10 NY entry is after the previous slot trade's exit. Same-day signals on both: US500 wins, USTEC skipped.
- Each leg keeps its own exit (first up close of ITS index, max 10 sessions).
- Kill: stop the mix at a $400 drop from peak (open-trade lows count).
- Backtest (today's prices, min lots): 2012-23 $57/yr drop $210 | 2024+ $103/yr drop $69 | 2000-11 crash check drop $232.

## Time / DST
All times are New York local time with US daylight saving. Convert from Exness server time (GMT+0) using US DST rules, not EU rules
(US/EU mismatch weeks in March and late Oct-early Nov shift the hour).
