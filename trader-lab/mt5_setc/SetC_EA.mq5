//+------------------------------------------------------------------+
//| SetC_EA.mq5 - day-trader-skill "Set C" (PORTFOLIO_ROBUST.md)     |
//|                                                                  |
//| Three bots in one EA, minimum sizes, Exness Standard swap-free.  |
//| Rules copied from the day-trader-skill paper code:               |
//|                                                                  |
//| 1) US500_DN3_UP  (mix_paper/robust_rules.py, rule DN3_UP)        |
//|    Daily bar = US cash session 09:30-16:00 New York from the     |
//|    US500 M5 bars; close = close of the 15:55 bar. Days with      |
//|    fewer than 47 bars (60% of 78) are not sessions (NYSE 13:00   |
//|    early closes), exactly as the research drops them.            |
//|    Signal: 3 down closes in a row (today < yesterday < day       |
//|    before < day before that). Buy 0.14 lot at the first tick at  |
//|    or after 16:10 NY that day. Exit at 16:00 NY on the first     |
//|    later session whose close is above the previous close, or on  |
//|    the 10th session after entry. One order, no stop, no adds.    |
//|    A new signal can enter on the exit day itself (16:10).        |
//|                                                                  |
//| 2) BTC_WKND_RSI2 (paper_bots/crypto_weekend.py)                  |
//|    At each H1 close that falls on Saturday/Sunday UTC:           |
//|    RSI(2) of H1 closes < 5 -> BUY, > 95 -> SELL, 0.01 BTC.       |
//|    ATR = 14-day ATR of UTC days up to the previous day (built    |
//|    from H1 bars). Up to 3 orders: next order 0.75 ATR against    |
//|    the last fill. Take profit 0.1 ATR from the average fill,     |
//|    stop 1.0 ATR from the first fill (both held at the broker     |
//|    too). Else close at the first later H1 close where RSI2       |
//|    crosses 50, max 24 H1 bars. One basket at a time.             |
//|                                                                  |
//| 3) MONTHEND_FIX  (fixflow_paper.py)                              |
//|    Last US trading day of the month: r = today's 09:30 NY open / |
//|    the month's first 09:30 open - 1 (US500 M5 bars). If r > +3%: |
//|    BUY EURUSD GBPUSD AUDUSD NZDUSD, SELL USDJPY USDCAD USDCHF;   |
//|    r < -3%: the reverse. 0.01 lot each at 15:00 London, all      |
//|    closed at 16:00 London. No stop (1-hour hold).                |
//|                                                                  |
//| Time: broker server time -> UTC (server GMT offset, auto-checked |
//| live) -> New York (US DST) and London (EU DST) by the official   |
//| rules, so it is right in summer, winter and the 2-3 weeks a year |
//| when the US and UK clocks differ.                                |
//|                                                                  |
//| Kill switch: when this EA's P&L since InpStartDate (closed +     |
//| open) falls InpKillUSD below its closed peak, it closes all its  |
//| trades and opens no new ones (reset: delete global variable      |
//| SETC_<login>_KILL with F3 in MT5).                               |
//|                                                                  |
//| No login data is used or stored. Not financial advice.           |
//+------------------------------------------------------------------+
#property copyright "day-trader-skill trader-lab"
#property version   "1.00"
#include <Trade/Trade.mqh>

input group "Bots on/off"
input bool     InpUseUS500 = true;    // 1) US500_DN3_UP
input bool     InpUseBTC   = true;    // 2) BTC_WKND_RSI2
input bool     InpUseFX    = true;    // 3) MONTHEND_FIX
input group "Symbols (suffixes m / c are tried automatically)"
input string   InpUS500 = "US500";
input string   InpBTC   = "BTCUSD";
input string   InpFX    = "EURUSD,GBPUSD,AUDUSD,NZDUSD,USDJPY,USDCAD,USDCHF";
input group "Sizes (minimum lots, do not raise)"
input double   InpLotUS500 = 0.14;
input double   InpLotBTC   = 0.01;
input double   InpLotFX    = 0.01;
input group "Rules (frozen, do not change)"
input int      InpDownDays   = 3;     // US500: down closes in a row
input int      InpMaxSess    = 10;    // US500: max sessions held
input int      InpEntryNY    = 1610;  // US500: entry HHMM New York
input int      InpEntryLastNY= 1655;  // US500: give up the entry after this
input int      InpExitNY     = 1600;  // US500: exit HHMM New York
input double   InpRsiLo      = 5;     // BTC: RSI2 below -> buy
input double   InpRsiHi      = 95;    // BTC: RSI2 above -> sell
input double   InpStepATR    = 0.75;  // BTC: next order this many ATR against the last fill
input int      InpMaxOrders  = 3;     // BTC: orders per basket
input double   InpTPATR      = 0.1;   // BTC: take profit from the average fill
input double   InpSLATR      = 1.0;   // BTC: stop from the first fill
input int      InpMaxBars    = 24;    // BTC: max H1 bars held
input double   InpFixPct     = 3.0;   // FX: S&P month-to-date move needed (%)
input group "Risk and execution"
input double   InpKillUSD     = 300;  // stop everything at this drop (EA P&L)
input bool     InpKillCloseAll= true; // close open trades when the kill switch fires
input datetime InpStartDate   = D'2026.12.01 00:00';
input double   InpMaxSpreadUS = 1.5;  // US500 points; wait (until 16:55 NY) if wider
input double   InpMaxSpreadBTCpct = 0.05; // BTC spread % of price; wait up to 10 min if wider
input int      InpServerGMTOffset = 0; // Exness MT5 server = GMT+0; checked live
input long     InpMagic = 73001;      // US500 = 73001, BTC = 73002, FX = 73003

CTrade trade;
string symUS = "", symBTC = "";
string symFX[7]; int fxSign[7]; int nFX = 0;
string GV;
int    srvOff = 0;
long   MAGIC_US, MAGIC_BTC, MAGIC_FX;

//=== helpers ===============================================================
string Resolve(string s)
  {
   string suf[] = {"", "m", "c", ".", "_"};
   for(int i = 0; i < ArraySize(suf); i++)
     {
      string c = s + suf[i];
      if(SymbolSelect(c, true) && SymbolInfoDouble(c, SYMBOL_POINT) > 0) return c;
     }
   return "";
  }
void Log(string what)
  {
   Print("SetC | ", what);
   int h = FileOpen("SetC_log.csv", FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE) return;
   FileSeek(h, 0, SEEK_END);
   FileWrite(h, TimeToString(TimeCurrent(), TIME_DATE | TIME_SECONDS), what);
   FileClose(h);
  }
double GVGet(string k, double d = 0) { return GlobalVariableCheck(GV + k) ? GlobalVariableGet(GV + k) : d; }
void   GVSet(string k, double v)     { GlobalVariableSet(GV + k, v); }
void   GVDel(string k)               { GlobalVariableDel(GV + k); }
double NormLot(string s, double lot)
  {
   double step = SymbolInfoDouble(s, SYMBOL_VOLUME_STEP), mn = SymbolInfoDouble(s, SYMBOL_VOLUME_MIN), mx = SymbolInfoDouble(s, SYMBOL_VOLUME_MAX);
   if(step <= 0) step = 0.01;
   double l = MathRound(lot / step) * step;
   if(l < mn) { Log(StringFormat("WARNING %s minimum lot %.2f is above the planned %.2f; using the minimum", s, mn, lot)); l = mn; }
   return NormalizeDouble(MathMin(mx, l), 2);
  }
double NormPx(string s, double p) { return NormalizeDouble(p, (int)SymbolInfoInteger(s, SYMBOL_DIGITS)); }
void SetFilling(string s)
  {
   long fl = SymbolInfoInteger(s, SYMBOL_FILLING_MODE);
   if((fl & SYMBOL_FILLING_FOK) != 0) trade.SetTypeFilling(ORDER_FILLING_FOK);
   else if((fl & SYMBOL_FILLING_IOC) != 0) trade.SetTypeFilling(ORDER_FILLING_IOC);
   else trade.SetTypeFilling(ORDER_FILLING_RETURN);
  }

//=== time ==================================================================
datetime NowServer() { datetime t = TimeTradeServer(); return t > 0 ? t : TimeCurrent(); }
datetime ToUTC(datetime server) { return server - srvOff * 3600; }
datetime Day(datetime t) { return t - t % 86400; }
int HHMM(datetime t) { MqlDateTime m; TimeToStruct(t, m); return m.hour * 100 + m.min; }
datetime MakeDate(int y, int mo, int d) { MqlDateTime m; m.year = y; m.mon = mo; m.day = d; m.hour = 0; m.min = 0; m.sec = 0; return StructToTime(m); }
datetime NthSunday(int year, int mon, int nth)
  {
   datetime t = MakeDate(year, mon, 1); MqlDateTime m; TimeToStruct(t, m);
   return t + ((7 - m.day_of_week) % 7 + 7 * (nth - 1)) * 86400;
  }
datetime LastSunday(int year, int mon)
  {
   datetime e = (mon == 12 ? MakeDate(year + 1, 1, 1) : MakeDate(year, mon + 1, 1)) - 86400;
   MqlDateTime m; TimeToStruct(e, m);
   return e - m.day_of_week * 86400;
  }
// US: DST from 2nd Sunday of March 07:00 UTC to 1st Sunday of November 06:00 UTC
int NYOffset(datetime utc)
  {
   MqlDateTime m; TimeToStruct(utc, m);
   return (utc >= NthSunday(m.year, 3, 2) + 7 * 3600 && utc < NthSunday(m.year, 11, 1) + 6 * 3600) ? -4 : -5;
  }
// UK: BST from last Sunday of March 01:00 UTC to last Sunday of October 01:00 UTC
int LonOffset(datetime utc)
  {
   MqlDateTime m; TimeToStruct(utc, m);
   return (utc >= LastSunday(m.year, 3) + 3600 && utc < LastSunday(m.year, 10) + 3600) ? 1 : 0;
  }
datetime ToNY(datetime server)  { datetime u = ToUTC(server); return u + NYOffset(u) * 3600; }
datetime ToLon(datetime server) { datetime u = ToUTC(server); return u + LonOffset(u) * 3600; }

// NYSE full-day closures 2024-2030 (checked against the official rules: observed dates, Good Friday from Easter)
int HOL[] = {20240101,20240115,20240219,20240329,20240527,20240619,20240704,20240902,20241128,20241225,
             20250101,20250109,20250120,20250217,20250418,20250526,20250619,20250704,20250901,20251127,20251225,
             20260101,20260119,20260216,20260403,20260525,20260619,20260703,20260907,20261126,20261225,
             20270101,20270118,20270215,20270326,20270531,20270618,20270705,20270906,20271125,20271224,
             20280117,20280221,20280414,20280529,20280619,20280704,20280904,20281123,20281225,
             20290101,20290115,20290219,20290330,20290528,20290619,20290704,20290903,20291122,20291225,
             20300101,20300121,20300218,20300419,20300527,20300619,20300704,20300902,20301128,20301225};
bool USTradingDay(datetime d)
  {
   MqlDateTime m; TimeToStruct(d, m);
   if(m.day_of_week == 0 || m.day_of_week == 6) return false;
   int k = m.year * 10000 + m.mon * 100 + m.day;
   for(int i = 0; i < ArraySize(HOL); i++) if(HOL[i] == k) return false;
   return true;
  }
bool LastUSTradingDayOfMonth(datetime d)
  {
   if(!USTradingDay(d)) return false;
   MqlDateTime m; TimeToStruct(d, m);
   for(datetime x = d + 86400; ; x += 86400)
     {
      MqlDateTime q; TimeToStruct(x, q);
      if(q.mon != m.mon) return true;
      if(USTradingDay(x)) return false;
     }
   return true;
  }

//=== positions =============================================================
int CountPos(long magic, string s = "")
  {
   int n = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      if(PositionGetTicket(i) == 0) continue;
      if(PositionGetInteger(POSITION_MAGIC) != magic) continue;
      if(s != "" && PositionGetString(POSITION_SYMBOL) != s) continue;
      n++;
     }
   return n;
  }
void CloseMagic(long magic, string why)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0 || PositionGetInteger(POSITION_MAGIC) != magic) continue;
      string s = PositionGetString(POSITION_SYMBOL);
      SetFilling(s); trade.SetExpertMagicNumber(magic);
      if(!trade.PositionClose(tk)) Log(StringFormat("close %s failed %d", s, trade.ResultRetcode()));
     }
   Log("closed magic " + IntegerToString(magic) + ": " + why);
  }
double Floating(long magic)
  {
   double f = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      if(PositionGetTicket(i) == 0 || PositionGetInteger(POSITION_MAGIC) != magic) continue;
      f += PositionGetDouble(POSITION_PROFIT) + PositionGetDouble(POSITION_SWAP);
     }
   return f;
  }

//=== kill switch (all three bots together) ==================================
bool Killed() { return GVGet("KILL") > 0; }
void UpdateKill()
  {
   if(Killed()) return;
   if(!HistorySelect(InpStartDate, NowServer() + 86400)) return;
   double eq = 0, peak = 0;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong d = HistoryDealGetTicket(i);
      long mg = HistoryDealGetInteger(d, DEAL_MAGIC);
      if(mg != MAGIC_US && mg != MAGIC_BTC && mg != MAGIC_FX) continue;
      eq += HistoryDealGetDouble(d, DEAL_PROFIT) + HistoryDealGetDouble(d, DEAL_SWAP) + HistoryDealGetDouble(d, DEAL_COMMISSION);
      if(HistoryDealGetInteger(d, DEAL_ENTRY) != DEAL_ENTRY_IN) peak = MathMax(peak, eq);
     }
   double now = eq + Floating(MAGIC_US) + Floating(MAGIC_BTC) + Floating(MAGIC_FX);
   if(peak - now >= InpKillUSD)
     {
      GVSet("KILL", 1);
      Log(StringFormat("KILL SWITCH: Set C P&L %.2f vs peak %.2f (limit %.0f). No new trades.", now, peak, InpKillUSD));
      if(InpKillCloseAll) { CloseMagic(MAGIC_US, "kill switch"); CloseMagic(MAGIC_BTC, "kill switch"); CloseMagic(MAGIC_FX, "kill switch"); }
     }
  }

//=== US500 sessions from M5 bars ===========================================
datetime sD[]; double sC[]; int sN = 0;          // full sessions (>= 47 bars), completed, oldest first
datetime aD[]; double aO[]; int aN = 0;          // every NY day with 09:30-16:00 bars (for month-end opens; today included)
datetime lastBuild = 0;
bool BuildSessions()
  {
   if(symUS == "") return false;
   datetime now = NowServer();
   MqlRates r[]; ArraySetAsSeries(r, false);
   int n = CopyRates(symUS, PERIOD_M5, now - 45 * 86400, now, r);
   if(n <= 0) { Log("no US500 M5 history yet (" + IntegerToString(GetLastError()) + ")"); return false; }
   datetime nyNow = ToNY(now);
   datetime dD[]; double dO[], dC[]; int dN[]; int k = -1;
   for(int i = 0; i < n; i++)
     {
      if(r[i].time + 300 > now) continue;              // bar still open
      datetime ny = ToNY(r[i].time);
      int hm = HHMM(ny);
      if(hm < 930 || hm >= 1600) continue;
      datetime d = Day(ny);
      if(k < 0 || dD[k] != d)
        {
         k++; ArrayResize(dD, k + 1); ArrayResize(dO, k + 1); ArrayResize(dC, k + 1); ArrayResize(dN, k + 1);
         dD[k] = d; dO[k] = r[i].open; dN[k] = 0;
        }
      dC[k] = r[i].close; dN[k]++;
     }
   sN = 0; aN = 0; ArrayResize(sD, 0); ArrayResize(sC, 0); ArrayResize(aD, 0); ArrayResize(aO, 0);
   for(int j = 0; j <= k; j++)
     {
      ArrayResize(aD, aN + 1); ArrayResize(aO, aN + 1); aD[aN] = dD[j]; aO[aN] = dO[j]; aN++;
      if(dN[j] < 47) continue;                                  // early close / gap: not a session
      if(dD[j] == Day(nyNow) && HHMM(nyNow) < 1600) continue;   // today, not finished
      ArrayResize(sD, sN + 1); ArrayResize(sC, sN + 1); sD[sN] = dD[j]; sC[sN] = dC[j]; sN++;
     }
   lastBuild = now;
   return sN > 0;
  }
int SessionIndex(datetime d) { for(int i = sN - 1; i >= 0; i--) if(sD[i] == d) return i; return -1; }
bool DownRun(int i)
  {
   if(i < InpDownDays) return false;
   for(int q = 0; q < InpDownDays; q++) if(!(sC[i - q] < sC[i - q - 1])) return false;
   return true;
  }

//=== bot 1: US500_DN3_UP ===================================================
void StepUS()
  {
   if(symUS == "") return;
   datetime now = NowServer(), ny = ToNY(now), today = Day(ny);
   int hm = HHMM(ny);
   if(now - lastBuild >= 60 || (hm >= InpExitNY && hm < 1700 && SessionIndex(today) < 0 && now - lastBuild >= 5)) BuildSessions();
   if(!InpUseUS500) return;                                          // sessions are still built for the month-end bot
   int cnt = CountPos(MAGIC_US, symUS);

   //--- exit
   if(cnt > 0)
     {
      datetime eDate = (datetime)GVGet("U_EDATE");
      if(eDate == 0)   // lost state: entry day = NY date of the fill (entries are at 16:10 NY)
        {
         for(int i = PositionsTotal() - 1; i >= 0; i--)
            if(PositionGetTicket(i) != 0 && PositionGetInteger(POSITION_MAGIC) == MAGIC_US)
               eDate = Day(ToNY((datetime)PositionGetInteger(POSITION_TIME)));
         GVSet("U_EDATE", (double)eDate); Log("US500 state rebuilt: entry day " + TimeToString(eDate, TIME_DATE));
        }
      int ei = SessionIndex(eDate);
      if(ei < 0) { if(sN > 0 && sD[0] < eDate) Log("US500: entry day " + TimeToString(eDate, TIME_DATE) + " is not a full session?"); }
      else
         for(int j = ei + 1; j < sN && j <= ei + InpMaxSess; j++)
            if(sC[j] > sC[j - 1] || j == ei + InpMaxSess)
              {
               CloseMagic(MAGIC_US, StringFormat("US500 exit: %s close %.2f %s (session %d after entry)", TimeToString(sD[j], TIME_DATE), sC[j],
                                                 sC[j] > sC[j - 1] ? "first up close" : "10-session limit", j - ei));
               GVDel("U_EDATE"); cnt = 0;
               break;
              }
     }

   //--- entry, once per NY day at/after 16:10
   if(hm >= InpEntryNY && GVGet("U_DEC") != (double)today)
     {
      if(cnt > 0) { GVSet("U_DEC", (double)today); return; }        // still in a trade: today's signal is skipped (as the research)
      int si = SessionIndex(today);
      if(hm > InpEntryLastNY) { GVSet("U_DEC", (double)today); if(si >= 0 && DownRun(si)) Log("US500 entry window missed for " + TimeToString(today, TIME_DATE)); return; }
      if(si < 0) { if(hm >= InpEntryNY + 5) GVSet("U_DEC", (double)today); return; }  // no full session today
      bool sig = DownRun(si);
      if(!sig || today < Day(InpStartDate) || Killed())
        {
         GVSet("U_DEC", (double)today);
         Log(StringFormat("US500 %s close %.2f (prev %.2f) -> %s", TimeToString(today, TIME_DATE), sC[si], si > 0 ? sC[si - 1] : 0,
                          !sig ? "no signal" : (Killed() ? "signal, kill switch on" : "signal, before start date")));
         return;
        }
      double bid = SymbolInfoDouble(symUS, SYMBOL_BID), ask = SymbolInfoDouble(symUS, SYMBOL_ASK);
      if(bid <= 0 || ask - bid > InpMaxSpreadUS) return;               // wait for a normal spread
      SetFilling(symUS); trade.SetExpertMagicNumber(MAGIC_US);
      double lot = NormLot(symUS, InpLotUS500);
      if(trade.Buy(lot, symUS, 0, 0, 0, "SetC US500 DN3"))
        {
         GVSet("U_EDATE", (double)today); GVSet("U_DEC", (double)today);
         Log(StringFormat("US500 ENTRY %s: %d down closes, buy %.2f at %.2f", TimeToString(today, TIME_DATE), InpDownDays, lot, trade.ResultPrice()));
        }
      else Log("US500 entry failed " + IntegerToString(trade.ResultRetcode()) + ", retrying");
     }
  }

//=== bot 2: BTC_WKND_RSI2 ==================================================
// RSI2 exactly as crypto_weekend.rsi2: u += 0.5*(up - u), v += 0.5*(down - v), first change 0
void RSI2(const MqlRates &r[], int n, double &out[])
  {
   ArrayResize(out, n); double u = 0, v = 0;
   for(int i = 0; i < n; i++)
     {
      double d = i > 0 ? r[i].close - r[i - 1].close : 0;
      u += 0.5 * (MathMax(d, 0) - u); v += 0.5 * (MathMax(-d, 0) - v);
      out[i] = v > 0 ? 100 - 100 / (1 + u / v) : 50;
     }
  }
// 14-day ATR of complete UTC days before day dUTC, days built from the H1 bars
double DailyATR(const MqlRates &r[], int n, datetime dUTC)
  {
   datetime dd[]; double dh[], dl[], dc[]; int k = -1;
   for(int i = 0; i < n; i++)
     {
      datetime u = ToUTC(r[i].time), d = Day(u);
      if(d >= dUTC) break;
      if(k < 0 || dd[k] != d)
        { k++; ArrayResize(dd, k + 1); ArrayResize(dh, k + 1); ArrayResize(dl, k + 1); ArrayResize(dc, k + 1); dd[k] = d; dh[k] = r[i].high; dl[k] = r[i].low; }
      dh[k] = MathMax(dh[k], r[i].high); dl[k] = MathMin(dl[k], r[i].low); dc[k] = r[i].close;
     }
   if(k < 15 || dd[k] != dUTC - 86400) return 0;     // need 15 days ending yesterday
   double a = 0;
   for(int j = k - 13; j <= k; j++) a += MathMax(dh[j] - dl[j], MathMax(MathAbs(dh[j] - dc[j - 1]), MathAbs(dl[j] - dc[j - 1])));
   return a / 14;
  }
int BTCBasket(double &first, double &last, double &avg, double &vol, int &side)
  {
   int cnt = 0; first = last = avg = vol = 0; side = 0; long t0 = 0, t1 = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      if(PositionGetTicket(i) == 0 || PositionGetInteger(POSITION_MAGIC) != MAGIC_BTC) continue;
      double p = PositionGetDouble(POSITION_PRICE_OPEN), v = PositionGetDouble(POSITION_VOLUME);
      long t = PositionGetInteger(POSITION_TIME_MSC);
      if(cnt == 0 || t < t0) { t0 = t; first = p; }
      if(cnt == 0 || t >= t1) { t1 = t; last = p; }
      side = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      avg += p * v; vol += v; cnt++;
     }
   if(vol > 0) avg /= vol;
   return cnt;
  }
void BTCSetStops(double sl, double tp)
  {
   double pt = SymbolInfoDouble(symBTC, SYMBOL_POINT);
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0 || PositionGetInteger(POSITION_MAGIC) != MAGIC_BTC) continue;
      if(MathAbs(PositionGetDouble(POSITION_SL) - sl) < pt && MathAbs(PositionGetDouble(POSITION_TP) - tp) < pt) continue;
      trade.SetExpertMagicNumber(MAGIC_BTC);
      if(!trade.PositionModify(tk, sl, tp)) Log("BTC SL/TP set failed " + IntegerToString(trade.ResultRetcode()) + " (EA also watches the levels)");
     }
  }
void StepBTC()
  {
   if(symBTC == "") return;
   datetime now = NowServer();
   MqlRates r[]; ArraySetAsSeries(r, false);
   int n = CopyRates(symBTC, PERIOD_H1, 0, 700, r);
   if(n < 400) return;
   while(n > 0 && r[n - 1].time + 3600 > now) n--;                 // completed bars only
   if(n < 400) return;
   double R[]; RSI2(r, n, R);
   datetime te = r[n - 1].time + 3600;                              // close time (server) of the last completed bar
   double first, last, avg, vol; int side;
   int cnt = BTCBasket(first, last, avg, vol, side);
   if(cnt == 0 && GVGet("B_N") > 0) { Log("BTC basket gone (broker take profit or stop)"); GVSet("B_N", 0); GVSet("B_FREE", (double)now); }

   //--- new completed H1 bar: rule exit, then entry
   if((double)te != GVGet("B_LAST"))
     {
      GVSet("B_LAST", (double)te);
      if(cnt > 0)
        {
         datetime e = (datetime)GVGet("B_TE"); int D = (int)GVGet("B_D");
         if(e == 0 || D == 0) { e = te; D = side; GVSet("B_TE", (double)e); GVSet("B_D", D); Log("BTC state lost: hold timer restarted"); }
         for(int q = 0; q < n; q++)                                  // first bar close after entry with RSI2 across 50, or the 24th
           {
            datetime c = r[q].time + 3600;
            if(c <= e) continue;
            int nb = (int)((c - e) / 3600);
            if((D > 0 && R[q] > 50) || (D < 0 && R[q] < 50) || nb >= InpMaxBars)
              {
               CloseMagic(MAGIC_BTC, StringFormat("BTC rule exit: bar close %s RSI2 %.1f, %d bars", TimeToString(c), R[q], nb));
               GVSet("B_N", 0); cnt = 0; GVSet("B_FREE", (double)c); break;
              }
           }
        }
      MqlDateTime u; TimeToStruct(ToUTC(te), u);
      bool weekend = (u.day_of_week == 6 || u.day_of_week == 0);
      int D = R[n - 1] < InpRsiLo ? 1 : (R[n - 1] > InpRsiHi ? -1 : 0);
      if(cnt == 0 && weekend && D != 0 && te >= InpStartDate && te >= (datetime)GVGet("B_FREE") && !Killed())
        {
         double A = DailyATR(r, n, Day(ToUTC(te)));
         if(A <= 0) Log("BTC signal but no ATR (need 16 days of H1 history)");
         else { GVSet("B_PEND", D); GVSet("B_PTE", (double)te); GVSet("B_A", A);
                Log(StringFormat("BTC signal %s UTC: RSI2 %.2f -> %s, ATR %.1f", TimeToString(ToUTC(te)), R[n - 1], D > 0 ? "BUY" : "SELL", A)); }
        }
     }

   double bid = SymbolInfoDouble(symBTC, SYMBOL_BID), ask = SymbolInfoDouble(symBTC, SYMBOL_ASK);
   if(bid <= 0 || ask <= 0) return;
   SetFilling(symBTC); trade.SetExpertMagicNumber(MAGIC_BTC);
   double lot = NormLot(symBTC, InpLotBTC);

   //--- pending entry (first tick after the signal bar close; waits up to 10 min for a normal spread)
   int P = (int)GVGet("B_PEND");
   if(P != 0 && cnt == 0)
     {
      datetime pte = (datetime)GVGet("B_PTE"); double A = GVGet("B_A");
      if(now - pte > 600) { Log("BTC entry skipped: spread too wide for 10 min"); GVSet("B_PEND", 0); }
      else if((ask - bid) / bid * 100 <= InpMaxSpreadBTCpct)
        {
         bool ok = P > 0 ? trade.Buy(lot, symBTC, 0, 0, 0, "SetC BTC 1") : trade.Sell(lot, symBTC, 0, 0, 0, "SetC BTC 1");
         if(ok)
           {
            double f = trade.ResultPrice() > 0 ? trade.ResultPrice() : (P > 0 ? ask : bid);
            GVSet("B_PEND", 0); GVSet("B_N", 1); GVSet("B_TE", (double)pte); GVSet("B_D", P);
            Log(StringFormat("BTC ENTRY %s %.2f at %.2f, ATR %.1f: TP %.2f, stop %.2f, add at %.2f", P > 0 ? "BUY" : "SELL", lot, f, A,
                             f + P * InpTPATR * A, f - P * InpSLATR * A, f - P * InpStepATR * A));
            cnt = BTCBasket(first, last, avg, vol, side);
           }
         else Log("BTC entry failed " + IntegerToString(trade.ResultRetcode()) + ", retrying");
        }
     }

   //--- manage the basket: adds, stop, take profit
   if(cnt > 0)
     {
      double A = GVGet("B_A"); int D = (int)GVGet("B_D"); if(D == 0) D = side;
      if(A <= 0) { Log("BTC basket without ATR: closing"); CloseMagic(MAGIC_BTC, "no ATR"); GVSet("B_N", 0); return; }
      GVSet("B_N", cnt);
      if(cnt < InpMaxOrders)
        {
         double lvl = last - D * InpStepATR * A;
         if((D > 0 && ask <= lvl) || (D < 0 && bid >= lvl))
           {
            bool ok = D > 0 ? trade.Buy(lot, symBTC, 0, 0, 0, "SetC BTC add") : trade.Sell(lot, symBTC, 0, 0, 0, "SetC BTC add");
            if(ok) Log(StringFormat("BTC add %d at %.2f (level %.2f)", cnt + 1, trade.ResultPrice(), lvl));
            else Log("BTC add failed " + IntegerToString(trade.ResultRetcode()));
            cnt = BTCBasket(first, last, avg, vol, side);
           }
        }
      double sl = NormPx(symBTC, first - D * InpSLATR * A), tp = NormPx(symBTC, avg + D * InpTPATR * A);
      if((D > 0 && bid <= sl) || (D < 0 && ask >= sl)) { CloseMagic(MAGIC_BTC, StringFormat("BTC basket stop %.2f", sl)); GVSet("B_N", 0); GVSet("B_FREE", (double)now); return; }
      if((D > 0 && bid >= tp) || (D < 0 && ask <= tp)) { CloseMagic(MAGIC_BTC, StringFormat("BTC take profit %.2f", tp)); GVSet("B_N", 0); GVSet("B_FREE", (double)now); return; }
      BTCSetStops(sl, tp);
     }
  }

//=== bot 3: MONTHEND_FIX ===================================================
void StepFX()
  {
   if(nFX == 0 || symUS == "") return;
   datetime now = NowServer(), lon = ToLon(now), ny = ToNY(now);
   int lhm = HHMM(lon);
   int cnt = CountPos(MAGIC_FX);
   if(cnt > 0 && (lhm >= 1600 || Day(lon) != (datetime)GVGet("F_DAY")))
     { CloseMagic(MAGIC_FX, "month-end fix: 16:00 London exit"); return; }
   if(lhm < 1500 || lhm >= 1510 || GVGet("F_DEC") == (double)Day(lon)) return;
   datetime today = Day(ny);
   GVSet("F_DEC", (double)Day(lon));
   if(!LastUSTradingDayOfMonth(today)) return;
   if(now - lastBuild >= 30) BuildSessions();
   double o0 = 0, o1 = 0; MqlDateTime t; TimeToStruct(today, t);
   for(int i = 0; i < aN; i++)
     {
      MqlDateTime q; TimeToStruct(aD[i], q);
      if(q.year == t.year && q.mon == t.mon && o0 == 0) o0 = aO[i];
      if(aD[i] == today) o1 = aO[i];
     }
   if(o0 <= 0 || o1 <= 0) { Log("month-end: missing US500 09:30 opens for this month, no trade"); return; }
   double rr = o1 / o0 - 1;
   if(MathAbs(rr) * 100 <= InpFixPct) { Log(StringFormat("month-end %s: S&P month-to-date %.2f%% -> no trade", TimeToString(today, TIME_DATE), rr * 100)); return; }
   if(today < Day(InpStartDate) || Killed()) { Log("month-end signal but before start date / kill switch on"); return; }
   GVSet("F_DAY", (double)Day(lon));
   int dir = rr > 0 ? 1 : -1;
   trade.SetExpertMagicNumber(MAGIC_FX);
   for(int i = 0; i < nFX; i++)
     {
      SetFilling(symFX[i]);
      double lot = NormLot(symFX[i], InpLotFX);
      int d = dir * fxSign[i];
      bool ok = d > 0 ? trade.Buy(lot, symFX[i], 0, 0, 0, "SetC fix") : trade.Sell(lot, symFX[i], 0, 0, 0, "SetC fix");
      Log(StringFormat("month-end %s %s %.2f %s at %.5f", ok ? "OPEN" : "FAILED", d > 0 ? "BUY" : "SELL", lot, symFX[i], trade.ResultPrice()));
     }
   Log(StringFormat("month-end %s: S&P month-to-date %+.2f%% -> USD %s into the London fix", TimeToString(today, TIME_DATE), rr * 100, dir > 0 ? "weaker" : "stronger"));
  }

//=== events ================================================================
datetime lastKill = 0;
void Step()
  {
   if(NowServer() - lastKill >= 5) { lastKill = NowServer(); UpdateKill(); }
   if(InpUseUS500 || InpUseFX) StepUS();
   if(InpUseBTC) StepBTC();
   if(InpUseFX) StepFX();
  }
int OnInit()
  {
   MAGIC_US = InpMagic; MAGIC_BTC = InpMagic + 1; MAGIC_FX = InpMagic + 2;
   GV = "SETC_" + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)) + "_";
   srvOff = InpServerGMTOffset;
   if(!MQLInfoInteger(MQL_TESTER))
     {
      int det = (int)MathRound((double)(TimeTradeServer() - TimeGMT()) / 3600.0);
      if(det != srvOff && MathAbs(det) <= 14) { Log(StringFormat("server GMT offset %d detected (input %d), using %d", det, srvOff, det)); srvOff = det; }
     }
   if(InpUseUS500 || InpUseFX) { symUS = Resolve(InpUS500); if(symUS == "") { Print("SetC | symbol not found: ", InpUS500); return INIT_FAILED; } }
   if(InpUseBTC) { symBTC = Resolve(InpBTC); if(symBTC == "") { Print("SetC | symbol not found: ", InpBTC); return INIT_FAILED; } }
   nFX = 0;
   if(InpUseFX)
     {
      string p[]; int np = StringSplit(InpFX, ',', p);
      for(int i = 0; i < np && nFX < 7; i++)
        {
         StringTrimLeft(p[i]); StringTrimRight(p[i]);
         string s = Resolve(p[i]);
         if(s == "") { Print("SetC | symbol not found: ", p[i]); return INIT_FAILED; }
         symFX[nFX] = s; fxSign[nFX] = StringSubstr(p[i], 0, 3) == "USD" ? -1 : 1; nFX++;
        }
     }
   if(AccountInfoInteger(ACCOUNT_MARGIN_MODE) != ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
      Log("WARNING: account is not in hedging mode; the BTC basket needs hedging (Exness MT5 accounts are hedging by default)");
   trade.SetDeviationInPoints(50);
   BuildSessions();
   string fx = ""; for(int i = 0; i < nFX; i++) fx += " " + symFX[i] + (fxSign[i] > 0 ? "(+)" : "(-)");
   Log(StringFormat("start: US500=%s BTC=%s FX=%s | server GMT%+d | now NY %s, London %s | US500 sessions loaded %d | kill %.0f | start date %s",
                    symUS, symBTC, fx, srvOff, TimeToString(ToNY(NowServer())), TimeToString(ToLon(NowServer())), sN, InpKillUSD, TimeToString(InpStartDate, TIME_DATE)));
   if((InpUseUS500 || InpUseFX) && sN < 12) Log("WARNING: under 12 US500 sessions of M5 history; open a US500 M5 chart and scroll back");
   EventSetTimer(5);
   return INIT_SUCCEEDED;
  }
void OnDeinit(const int reason) { EventKillTimer(); }
void OnTick()  { Step(); }
void OnTimer() { Step(); }
//+------------------------------------------------------------------+
