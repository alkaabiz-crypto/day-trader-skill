//+------------------------------------------------------------------+
//| US500_IBS_DCA_EA.mq5 - day-trader-skill US500 IBS DCA basket      |
//|                                                                  |
//| Same rules as the paper book US500 in                            |
//| dca_ibs_paper.py (day-trader-skill research, 2026-11-29):        |
//|                                                                  |
//|  Signal  New York regular session 9:30-16:00 from the US500 M5   |
//|          bars: IBS = (close-low)/(high-low) < 0.2, and no basket. |
//|          A session counts only with 70+ M5 bars (half days skip). |
//|  ATR     14-session average true range of those session bars,    |
//|          the signal day included. Frozen for the whole basket.   |
//|  Entry   Market buy Lot1 at the first tick at/after 16:10 NY.    |
//|          If the basket was still open at 16:10, that day is      |
//|          skipped (no re-entry after a late TP or stop).          |
//|  Adds    When Ask <= last fill - 0.35 ATR x 1.5^(orders-1):      |
//|          buy Lot2, then Lot3. At most 3 orders.                  |
//|  TP      Whole basket at average fill + 0.35 ATR (set on every   |
//|          position at the broker, moved after each add).          |
//|  Stop    Whole basket at first fill - 1.5 ATR (set at the broker)|
//|  Exit    Otherwise close all at 16:00 NY on the first later      |
//|          session whose close is above the previous session's    |
//|          close, or on the 10th session after entry.              |
//|  Kill    When this EA's equity (closed + open, since StartDate)  |
//|          falls KillUSD below its closed peak, no new baskets.    |
//|          The open basket keeps its own TP/stop/exit, as on paper.|
//| No login data is used or stored. Attach it in a terminal where   |
//| you are already logged in. Not financial advice.                 |
//+------------------------------------------------------------------+
#property copyright "day-trader-skill trader-lab"
#property version   "1.00"
#include <Trade/Trade.mqh>

input group "Symbol (an 'm' suffix is tried automatically)"
input string   InpSymbol = "US500";
input group "Lots (paper size 0.38 / 0.57 / 0.85; half size 0.19 / 0.29 / 0.43)"
input double   InpLot1 = 0.38;
input double   InpLot2 = 0.57;
input double   InpLot3 = 0.85;
input group "Rules (frozen, do not change)"
input double   InpIBS       = 0.20;   // IBS below this = signal
input int      InpATRDays   = 14;
input double   InpStepATR   = 0.35;   // first add this many ATR below the last fill
input double   InpGapMult   = 1.5;    // each later gap x this
input int      InpMaxOrders = 3;
input double   InpTPATR     = 0.35;   // basket take profit above the average fill
input double   InpStopATR   = 1.5;    // basket stop below the first fill
input int      InpMaxSessions = 10;
input int      InpEntryNY   = 1610;   // HHMM New York
input int      InpEntryLastNY = 1655; // give up today's entry after this
input int      InpExitNY    = 1600;
input group "Risk and execution"
input double   InpKillUSD   = 300;    // use 150 at half size
input datetime InpStartDate = D'2026.11.30 00:00';
input double   InpMaxSpread = 1.5;    // index points; wait (until EntryLast) if wider
input int      InpServerGMTOffset = 0; // Exness MT5 server = GMT+0; checked live
input long     InpMagic     = 62001;  // Plan A uses 51001-51004

CTrade trade;
string sym = "";
string GV;               // global-variable prefix
int    srvOff = 0;       // server minus GMT, hours

// sessions (valid, completed, oldest first)
datetime sD[]; double sH[], sL[], sC[], sATR[], sIBS[]; int sN = 0;
datetime lastBuild = 0;

//--- small helpers ------------------------------------------------------
string Resolve(string s)
  {
   if(SymbolSelect(s, true) && SymbolInfoDouble(s, SYMBOL_POINT) > 0) return s;
   if(SymbolSelect(s + "m", true)) return s + "m";
   return "";
  }
void Log(string what)
  {
   Print("IBS-DCA | ", what);
   int h = FileOpen("IBSDCA_log.csv", FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE) return;
   FileSeek(h, 0, SEEK_END);
   FileWrite(h, TimeToString(TimeCurrent(), TIME_DATE | TIME_SECONDS), what);
   FileClose(h);
  }
double GVGet(string k, double d = 0) { return GlobalVariableCheck(GV + k) ? GlobalVariableGet(GV + k) : d; }
void   GVSet(string k, double v)     { GlobalVariableSet(GV + k, v); }
double NormLot(double lot)
  {
   double step = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP), mn = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN), mx = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
   lot = MathRound(lot / step) * step;
   return NormalizeDouble(MathMax(mn, MathMin(mx, lot)), 2);
  }
double NormPx(double p) { return NormalizeDouble(p, (int)SymbolInfoInteger(sym, SYMBOL_DIGITS)); }

//--- time ---------------------------------------------------------------
// US DST: 2nd Sunday of March 07:00 UTC to 1st Sunday of November 06:00 UTC
datetime NthSunday(int year, int mon, int nth)
  {
   MqlDateTime m; m.year = year; m.mon = mon; m.day = 1; m.hour = 0; m.min = 0; m.sec = 0;
   datetime t = StructToTime(m); TimeToStruct(t, m);
   int add = (7 - m.day_of_week) % 7;
   return t + (add + 7 * (nth - 1)) * 86400;
  }
int NYOffset(datetime utc)
  {
   MqlDateTime m; TimeToStruct(utc, m);
   datetime a = NthSunday(m.year, 3, 2) + 7 * 3600, b = NthSunday(m.year, 11, 1) + 6 * 3600;
   return (utc >= a && utc < b) ? -4 : -5;
  }
datetime ToNY(datetime server) { datetime utc = server - srvOff * 3600; return utc + NYOffset(utc) * 3600; }
datetime NowServer() { datetime t = TimeTradeServer(); return t > 0 ? t : TimeCurrent(); }
datetime Day(datetime t) { return t - t % 86400; }
int HHMM(datetime t) { MqlDateTime m; TimeToStruct(t, m); return m.hour * 100 + m.min; }

//--- sessions from M5 bars -------------------------------------------------
bool BuildSessions()
  {
   datetime now = NowServer();
   MqlRates r[];
   ArraySetAsSeries(r, false);
   int n = CopyRates(sym, PERIOD_M5, now - 60 * 86400, now, r);
   if(n <= 0) { Log("no M5 history yet (CopyRates " + IntegerToString(GetLastError()) + ")"); return false; }
   datetime nyNow = ToNY(now);
   datetime dD[]; double dH[], dL[], dC[]; int dN[]; int k = -1;
   for(int i = 0; i < n; i++)
     {
      if(r[i].time + 300 > now) continue;               // bar not closed yet
      datetime ny = ToNY(r[i].time);
      int hm = HHMM(ny);
      if(hm < 930 || hm >= 1600) continue;
      datetime d = Day(ny);
      if(k < 0 || dD[k] != d)
        {
         k++; ArrayResize(dD, k + 1); ArrayResize(dH, k + 1); ArrayResize(dL, k + 1); ArrayResize(dC, k + 1); ArrayResize(dN, k + 1);
         dD[k] = d; dH[k] = r[i].high; dL[k] = r[i].low; dN[k] = 0;
        }
      dH[k] = MathMax(dH[k], r[i].high); dL[k] = MathMin(dL[k], r[i].low); dC[k] = r[i].close; dN[k]++;
     }
   sN = 0;
   ArrayResize(sD, 0); ArrayResize(sH, 0); ArrayResize(sL, 0); ArrayResize(sC, 0); ArrayResize(sATR, 0); ArrayResize(sIBS, 0);
   double tr[]; int nt = 0;
   for(int j = 0; j <= k; j++)
     {
      if(dN[j] < 70) continue;                                   // half day or gap: not a session
      if(dD[j] == Day(nyNow) && HHMM(nyNow) < 1600) continue;    // today, not finished
      ArrayResize(sD, sN + 1); ArrayResize(sH, sN + 1); ArrayResize(sL, sN + 1); ArrayResize(sC, sN + 1); ArrayResize(sATR, sN + 1); ArrayResize(sIBS, sN + 1);
      sD[sN] = dD[j]; sH[sN] = dH[j]; sL[sN] = dL[j]; sC[sN] = dC[j];
      double pc = sN > 0 ? sC[sN - 1] : dC[j];
      ArrayResize(tr, nt + 1);
      tr[nt] = MathMax(dH[j] - dL[j], MathMax(MathAbs(dH[j] - pc), MathAbs(dL[j] - pc))); nt++;
      double a = 0;
      if(nt >= InpATRDays) { for(int q = nt - InpATRDays; q < nt; q++) a += tr[q]; a /= InpATRDays; }
      sATR[sN] = a;
      sIBS[sN] = dH[j] > dL[j] ? (dC[j] - dL[j]) / (dH[j] - dL[j]) : 0.5;
      sN++;
     }
   lastBuild = now;
   return sN > 0;
  }
int SessionIndex(datetime d) { for(int i = sN - 1; i >= 0; i--) if(sD[i] == d) return i; return -1; }

void WriteSignalTable()
  {
   int h = FileOpen("IBSDCA_signals.csv", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE) return;
   FileWrite(h, "ny_date", "high", "low", "close", "ibs", "atr14", "signal");
   for(int i = 0; i < sN; i++)
      FileWrite(h, TimeToString(sD[i], TIME_DATE), DoubleToString(sH[i], 2), DoubleToString(sL[i], 2), DoubleToString(sC[i], 2),
                DoubleToString(sIBS[i], 3), DoubleToString(sATR[i], 2), (sATR[i] > 0 && sIBS[i] < InpIBS) ? "BUY" : "");
   FileClose(h);
  }

//--- basket --------------------------------------------------------------
int Basket(double &first, double &last, double &avg, double &vol, datetime &tFirst)
  {
   int cnt = 0; first = 0; last = 0; avg = 0; vol = 0; tFirst = 0; datetime tLast = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      if(PositionGetTicket(i) == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym || PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      double p = PositionGetDouble(POSITION_PRICE_OPEN), v = PositionGetDouble(POSITION_VOLUME);
      datetime t = (datetime)(PositionGetInteger(POSITION_TIME_MSC) / 1000);
      if(cnt == 0 || t < tFirst) { tFirst = t; first = p; }
      if(cnt == 0 || t >= tLast) { tLast = t; last = p; }
      avg += p * v; vol += v; cnt++;
     }
   if(vol > 0) avg /= vol;
   return cnt;
  }
void CloseBasket(string why)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym || PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      if(!trade.PositionClose(tk)) Log("close failed " + IntegerToString(trade.ResultRetcode()));
     }
   Log("basket closed: " + why);
  }
void SetStops(double sl, double tp)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym || PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      double hp = SymbolInfoDouble(sym, SYMBOL_POINT) / 2;
      if(MathAbs(PositionGetDouble(POSITION_SL) - sl) < hp && MathAbs(PositionGetDouble(POSITION_TP) - tp) < hp) continue;
      if(!trade.PositionModify(tk, sl, tp)) Log("SL/TP set failed " + IntegerToString(trade.ResultRetcode()) + " (EA also watches the levels itself)");
     }
  }
double LotFor(int k) { return NormLot(k == 0 ? InpLot1 : (k == 1 ? InpLot2 : InpLot3)); }

//--- kill switch: this EA's equity since InpStartDate --------------------------
void UpdateKill(double floating)
  {
   if(GVGet("KILL") > 0) return;
   if(!HistorySelect(InpStartDate, NowServer() + 86400)) return;
   double eq = 0, peak = 0;
   ulong ds[]; int nd = 0;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong d = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(d, DEAL_MAGIC) != InpMagic || HistoryDealGetString(d, DEAL_SYMBOL) != sym) continue;
      ArrayResize(ds, nd + 1); ds[nd++] = d;
     }
   for(int i = 0; i < nd; i++)
     {
      eq += HistoryDealGetDouble(ds[i], DEAL_PROFIT) + HistoryDealGetDouble(ds[i], DEAL_SWAP) + HistoryDealGetDouble(ds[i], DEAL_COMMISSION);
      // the peak moves only on whole closed baskets (the paper book's closed equity)
      bool basketDone = HistoryDealGetInteger(ds[i], DEAL_ENTRY) != DEAL_ENTRY_IN &&
                        (i == nd - 1 ? (floating == 0) : HistoryDealGetInteger(ds[i + 1], DEAL_ENTRY) == DEAL_ENTRY_IN);
      if(basketDone) peak = MathMax(peak, eq);
     }
   if(peak - (eq + floating) >= InpKillUSD)
     {
      GVSet("KILL", 1);
      Log(StringFormat("KILL: EA equity %.2f vs peak %.2f (limit %.0f). No new baskets; open basket keeps its own exit.", eq + floating, peak, InpKillUSD));
     }
  }

//--- main step -----------------------------------------------------------
void Step()
  {
   if(sym == "") return;
   datetime now = NowServer(), ny = ToNY(now), today = Day(ny);
   int hm = HHMM(ny);
   if(now - lastBuild >= 60 || (hm >= 1600 && hm < 1700 && SessionIndex(today) < 0 && now - lastBuild >= 5)) BuildSessions();

   double first, last, avg, vol; datetime tFirst;
   int cnt = Basket(first, last, avg, vol, tFirst);
   double bid = SymbolInfoDouble(sym, SYMBOL_BID), ask = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(bid <= 0 || ask <= 0) return;

   if(cnt == 0 && GVGet("N") > 0)
     {
      Log("basket gone (broker take profit or stop hit)");
      GVSet("N", 0);
     }
   UpdateKill(cnt > 0 ? vol * (bid - avg) * SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE) / SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE) : 0);

   //--- manage an open basket
   if(cnt > 0)
     {
      double A = GVGet("ATR");
      datetime eDate = (datetime)GVGet("EDATE");
      if(A <= 0)   // lost state (new terminal): rebuild from the first fill's signal day
        {
         datetime d = Day(ToNY(tFirst));
         if(HHMM(ToNY(tFirst)) < 1600) d -= 86400;
         int si = -1; for(int i = sN - 1; i >= 0; i--) if(sD[i] <= d) { si = i; break; }
         if(si < 0 || sATR[si] <= 0) { Log("open basket but no ATR to manage it"); return; }
         A = sATR[si]; eDate = sD[si]; GVSet("ATR", A); GVSet("EDATE", (double)eDate);
         Log(StringFormat("state rebuilt: signal day %s ATR %.2f", TimeToString(eDate, TIME_DATE), A));
        }
      GVSet("N", cnt);
      double sl = NormPx(first - InpStopATR * A), tp = NormPx(avg + InpTPATR * A);
      // stop and take profit (broker holds them too; this is the backup)
      if(bid <= sl) { CloseBasket(StringFormat("basket stop %.2f", sl)); GVSet("N", 0); return; }
      if(bid >= tp) { CloseBasket(StringFormat("take profit %.2f", tp)); GVSet("N", 0); return; }
      // IBS exit: first session after entry with close > previous close, or the 10th
      int ei = SessionIndex(eDate);
      if(ei >= 0)
         for(int j = ei + 1; j < sN && j <= ei + InpMaxSessions; j++)
            if(sC[j] > sC[j - 1] || j == ei + InpMaxSessions)
              {
               datetime xt = sD[j] + (InpExitNY / 100) * 3600 + (InpExitNY % 100) * 60;
               if(ny >= xt)
                 {
                  CloseBasket(StringFormat("IBS exit: %s close %.2f %s, session %d", TimeToString(sD[j], TIME_DATE), sC[j],
                                           sC[j] > sC[j - 1] ? "up" : "10th", j - ei));
                  GVSet("N", 0); return;
                 }
               break;
              }
      // adds
      if(cnt < InpMaxOrders)
        {
         double lvl = last - InpStepATR * A * MathPow(InpGapMult, cnt - 1);
         if(ask <= lvl)
           {
            double lot = LotFor(cnt);
            if(trade.Buy(lot, sym, 0, sl, 0, "IBSDCA add " + IntegerToString(cnt + 1)))
               Log(StringFormat("add %d: %.2f lot at %.2f (level %.2f)", cnt + 1, lot, trade.ResultPrice(), lvl));
            else Log("add failed " + IntegerToString(trade.ResultRetcode()));
            cnt = Basket(first, last, avg, vol, tFirst);
            tp = NormPx(avg + InpTPATR * A);
           }
        }
      SetStops(sl, tp);
     }

   //--- entry decision, once per New York day at/after 16:10
   if(hm >= InpEntryNY && GVGet("DEC") != (double)today)
     {
      if(cnt > 0) { GVSet("DEC", (double)today); return; }      // basket was open at 16:10: day skipped
      int si = SessionIndex(today);
      if(hm > InpEntryLastNY) { GVSet("DEC", (double)today); if(si >= 0 && sIBS[si] < InpIBS) Log("entry window missed for " + TimeToString(today, TIME_DATE)); return; }
      if(si < 0) { if(hm >= InpEntryNY + 5) GVSet("DEC", (double)today); return; }   // no full session today (weekend/holiday/half day)
      WriteSignalTable();
      bool sig = sATR[si] > 0 && sIBS[si] < InpIBS;
      if(!sig || today < Day(InpStartDate) || GVGet("KILL") > 0)
        {
         GVSet("DEC", (double)today);
         Log(StringFormat("%s IBS %.3f ATR %.2f -> %s", TimeToString(today, TIME_DATE), sIBS[si], sATR[si],
                          !sig ? "no signal" : (GVGet("KILL") > 0 ? "signal, but kill switch is on" : "signal, before start date")));
         return;
        }
      if(ask - bid > InpMaxSpread) return;                       // wait for a normal spread
      if(!SymbolInfoInteger(sym, SYMBOL_TRADE_MODE)) return;
      double A = sATR[si];
      double lot = LotFor(0);
      double sl = NormPx(ask - InpStopATR * A);
      if(trade.Buy(lot, sym, 0, sl, 0, "IBSDCA 1"))
        {
         double f = trade.ResultPrice() > 0 ? trade.ResultPrice() : ask;
         GVSet("ATR", A); GVSet("EDATE", (double)today); GVSet("N", 1); GVSet("DEC", (double)today);
         SetStops(NormPx(f - InpStopATR * A), NormPx(f + InpTPATR * A));
         Log(StringFormat("ENTRY %s IBS %.3f ATR %.2f: buy %.2f at %.2f, TP %.2f, stop %.2f, adds at %.2f / %.2f",
                          TimeToString(today, TIME_DATE), sIBS[si], A, lot, f, f + InpTPATR * A, f - InpStopATR * A,
                          f - InpStepATR * A, f - InpStepATR * A - InpStepATR * A * InpGapMult));
        }
      else Log("entry failed " + IntegerToString(trade.ResultRetcode()) + ", retrying");
     }
  }

//--- events --------------------------------------------------------------
int OnInit()
  {
   sym = Resolve(InpSymbol);
   if(sym == "") { Print("IBS-DCA | symbol not found: ", InpSymbol); return INIT_FAILED; }
   GV = "IBSDCA_" + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)) + "_" + IntegerToString(InpMagic) + "_";
   srvOff = InpServerGMTOffset;
   if(!MQLInfoInteger(MQL_TESTER))
     {
      int det = (int)MathRound((double)(TimeTradeServer() - TimeGMT()) / 3600.0);
      if(det != srvOff && MathAbs(det) <= 14) { Log(StringFormat("server GMT offset %d detected (input %d), using %d", det, srvOff, det)); srvOff = det; }
     }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(50);
   ENUM_ORDER_TYPE_FILLING fm = ORDER_FILLING_IOC;
   long fl = SymbolInfoInteger(sym, SYMBOL_FILLING_MODE);
   if((fl & SYMBOL_FILLING_FOK) != 0) fm = ORDER_FILLING_FOK;
   else if((fl & SYMBOL_FILLING_IOC) != 0) fm = ORDER_FILLING_IOC;
   else fm = ORDER_FILLING_RETURN;
   trade.SetTypeFilling(fm);
   string ses = "";
   for(int d = 1; d <= 5; d++)
     {
      datetime f, t;
      for(uint s = 0; SymbolInfoSessionTrade(sym, (ENUM_DAY_OF_WEEK)d, s, f, t); s++)
         ses += StringFormat(" d%d %s-%s", d, TimeToString(f, TIME_MINUTES), TimeToString(t, TIME_MINUTES));
     }
   BuildSessions();
   WriteSignalTable();
   Log(StringFormat("start %s lots %.2f/%.2f/%.2f kill %.0f server GMT%+d sessions loaded %d, trade hours (server):%s",
                    sym, LotFor(0), LotFor(1), LotFor(2), InpKillUSD, srvOff, sN, ses));
   if(sN < InpATRDays + 1) Log("WARNING: under 15 sessions of M5 history; open a US500 M5 chart and scroll back, or raise Max bars in chart");
   EventSetTimer(5);
   return INIT_SUCCEEDED;
  }
void OnDeinit(const int reason) { EventKillTimer(); }
void OnTick()  { Step(); }
void OnTimer() { Step(); }
//+------------------------------------------------------------------+
