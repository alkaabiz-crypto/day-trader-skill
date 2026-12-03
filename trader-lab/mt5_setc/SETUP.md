SET C BOT FOR MT5 - SETUP (day-trader-skill)
===========================================

WHAT IT DOES
One EA file runs all 3 Set C bots at minimum size:
 1. US500 dip: after 3 down days, buy 0.14 lot at 16:10 New York. Sell at 16:00 on the first up day (max 10 days). No stop.
 2. BTC weekend: Sat/Sun only. Sharp hourly move (RSI2 under 5 or over 95) -> bet on a snap-back, 0.01 BTC, up to 3 orders.
    Small take profit, stop at 1 daily ATR, else out when RSI2 crosses 50 or after 24 hours.
 3. Month-end: about 5 times a year, if the S&P moved more than 3% in the month, trade the 7 USD pairs
    (0.01 lot each) from 15:00 to 16:00 London on the last US trading day.
Safety: if Set C is down $300 from its best point, the EA closes its trades and stops.
Clock: it converts the broker clock to New York and London time itself (summer, winter and the odd weeks
when US and UK clocks change on different dates). Checked hour by hour for 2024-2030: 0 errors.

START ON THE DEMO ACCOUNT FIRST (Exness demo 473105313).

STEP 1 - ON YOUR PC (about 10 minutes)
 1. Open "MT5 Plan A (D drive)" from the desktop. Log in to the demo account if asked.
 2. Copy SetC_EA.mq5 into:  D:\data claude btc\MT5\MQL5\Experts\
 3. In MT5 press F4 (MetaEditor opens). Find SetC_EA under Experts, open it, press F7.
    The bottom box must say "0 errors". (If not, send me a photo of the errors.)
 4. Back in MT5: File > New Chart > US500 (or US500m). Set it to M5. Press Home a few times to load history.
 5. Open a BTCUSD H1 chart the same way (history loads by itself).
 6. Drag SetC_EA from Navigator (Expert Advisors) onto the US500 M5 chart.
    Common tab: tick "Allow Algo Trading". Inputs tab: leave everything as is
    (InpStartDate = 2026.12.01 is fine). Press OK.
 7. Make sure the "Algo Trading" button at the top is green.
 8. Open the Experts tab at the bottom. You should see a line starting "SetC | start:" that lists
    US500, BTCUSD, the 7 pairs, "server GMT+0" and "US500 sessions loaded" with a number above 12.
    Take a photo of that line and send it to me.
 Plan A keeps running; the two EAs use different ID numbers and do not touch each other's trades.

STEP 2 - MAKE IT RUN WITH THE PC OFF (MT5 VPS)
 1. In MT5, Navigator (Ctrl+N) > Accounts > right-click the demo account > "Register a Virtual Server".
 2. Pick the server closest to Exness (the list shows the lowest ping). Monthly price is shown there (about $15).
 3. Choose "Migrate Experts and indicators" and confirm. MT5 copies the open charts and the EA to the VPS.
 4. After that, the VPS runs the EA 24/7. Your PC can be switched off.
    To see what the VPS is doing: Navigator > right-click the VPS > Journal.
 Important: after migrating, set "Algo Trading" OFF on the PC copy (or close it), so the EA does not run twice.
 If you change anything on the PC charts, migrate again.

WHAT TO EXPECT
 - US500: about 1-2 trades a month. BTC: about 3 a week, weekends only. Month-end: about 5 a year.
 - Backtest at today's prices: about +$150-200 a year, worst drop $150-260 (2008 type crash).
   Live trading can be 1.3-2x worse. Not a 90% win bot: about 75-80% of trades win.
 - First month-end check: Dec 31 2026 (only trades if the S&P is up or down more than 3% for December).

GOING TO REAL MONEY (later, only after the demo matches)
 Run the demo 4-8 weeks. I compare every demo trade with the paper bots. If they match, attach the same
 EA to the real Exness account (Standard, swap-free) the same way, with InpStartDate = the start day.
 Do not raise the lot sizes.

SYMBOL NAMES
 The EA finds US500 / US500m, BTCUSD / BTCUSDm, EURUSD / EURUSDm etc. by itself.
 If a symbol is missing it stops and the Experts tab says "symbol not found: ...".

FILES (project files, day-trader-skill-research/mt5_setc/)
 SetC_EA.mq5               the EA
 SETUP.md                  this guide
 README.md                 rules, checks and test results
 mirror_check_result.txt   EA logic vs the paper/research rule code, trade by trade
 audit.txt                 data timezone/DST check (passed)
 code/                     the Python checks
