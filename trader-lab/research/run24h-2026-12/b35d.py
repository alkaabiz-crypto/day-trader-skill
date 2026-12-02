import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b35lib import *
def rets(B): return {B[i][0]: B[i][4] / B[i-1][4] - 1 for i in range(1, len(B))}
def corr(a, b):
    k = sorted(set(a) & set(b)); x = [a[i] for i in k]; y = [b[i] for i in k]; n = len(k)
    mx, my = sum(x) / n, sum(y) / n
    return sum((p - mx) * (q - my) for p, q in zip(x, y)) / math.sqrt(sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y))
def shift(a, k):
    ks = sorted(a); return {ks[i]: a[ks[i - k]] for i in range(k, len(ks))}
def ibs_rule(B, cost, th=0.2):
    tr = []; pos = None
    for t in range(1, len(B)):
        d, O, H, L, C = B[t]
        if pos is not None:
            if C > B[t-1][4]: tr.append((d, C / pos - 1 - cost)); pos = None
            continue
        if H > L and (C - L) / (H - L) < th: pos = C
    return tr
if __name__ == '__main__':
    # DATA CHECK: index dates vs a second source (ETF) and vs a lagged copy
    for i, e in (("^NDX", "QQQ"), ("^GSPC", "SPY")):
        a, b = rets(yahoo(i)), rets(yahoo(e))
        print("DATA CHECK %s vs %s: same-day corr %.3f, 1-day-lag corr %.3f" % (i, e, corr(a, b), corr(a, shift(b, 1))))
    IDX = ["^NDX", "^GSPC", "^DJI", "^RUT", "^IXIC", "^GDAXI", "^FTSE", "^N225", "^HSI", "^AXJO", "^FCHI", "^STOXX50E", "^SSMI", "^AEX", "^IBEX", "^KS11", "^TWII", "^BSESN", "^GSPTSE", "^MXX", "^BVSP"]
    for s in IDX:
        B = yahoo(s); B = [b for b in B if b[2] > b[3]]  # real high/low only
        tr = ibs_rule(B, 0.0002)
        out = []
        for a, b, lab in (("1900", "2000", "<2000"), ("2000", "2016", "2000-15"), ("2016", "2024", "2016-23"), ("2024", "2100", "2024+")):
            x = summ([v for v in tr if a <= v[0] < b])
            out.append("%s n%d %+.0fbp t%.1f win%.0f" % (lab, x["n"], x["mean_bp"], x["t"], x["win"]) if x["n"] else "%s -" % lab)
        print("%-9s from %s: %s" % (s, B[0][0], " | ".join(out)))
