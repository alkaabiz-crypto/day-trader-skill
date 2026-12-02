import sys
exec(open(__file__.replace("b45_fetch.py", "b35_fetch.py")).read().split("syms = [")[0])
syms = "XLK XLF XLE XLV XLI XLY XLP XLU XLB IWM DIA MDY EFA EEM EWJ EWG EWU EWC EWA EWH EWZ EWT EWY EWQ EWL EWP EWI EWN EWS EWW".split()
import concurrent.futures as cf
with cf.ThreadPoolExecutor(6) as ex:
    for s in ex.map(yahoo, syms): print(s[:2], end=" ")
