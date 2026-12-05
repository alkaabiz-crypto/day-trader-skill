import sys; sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(__file__.replace("b44_fetch.py", "b35_fetch.py")).read().split("syms = [")[0])
syms = "KO PEP WMT JNJ PG XOM CVX BAC C WFC GS MS INTC CSCO ORCL IBM HD MCD NKE DIS BA CAT MMM GE F GM PFE MRK ABBV UNH V MA PYPL ADBE CRM QCOM TXN AVGO COST SBUX T VZ CMCSA BABA UBER LLY TMO ABT BMY AMGN GILD LMT RTX HON UPS FDX AAPL MSFT NVDA AMZN META GOOGL TSLA AMD NFLX JPM".split()
import concurrent.futures as cf
with cf.ThreadPoolExecutor(6) as ex:
    for s in ex.map(yahoo, syms): print(s[:2], end=" ")
