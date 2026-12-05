"""B66: neighbour stability of the 3 BTC survivors on Binance (no new rule; a check that they are not knife-edge picks).
Williams K 0.4-0.8; NR3/NR4/NR5/NR7; weekly K 0.4-0.8. t whole / before 2024 / 2024+."""
import sys, os, numpy as np, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b35lib import binance, tstat
B = binance("BTC"); C = 2.5e-4
def W(k):
    return [(B[t][0], B[t][4] / max(B[t][1] + k * (B[t-1][2] - B[t-1][3]), B[t][1]) - 1 - C) for t in range(1, len(B)) if B[t][2] >= B[t][1] + k * (B[t-1][2] - B[t-1][3])]
def NR(n):
    out = []
    for t in range(51, len(B)):
        d, O, H, L, Cl = B[t]; k = t - 1; rg = [B[j][2] - B[j][3] for j in range(k - n + 1, k + 1)]
        if rg[-1] > min(rg): continue
        up = B[k][4] > sum(b[4] for b in B[t-50:t]) / 50
        if up and H >= B[k][2]: out.append((d, Cl / max(B[k][2], O) - 1 - C))
        elif not up and L <= B[k][3]: out.append((d, 1 - Cl / min(B[k][3], O) - C))
    return out
def WW(K):
    out = []
    for i, b in enumerate(B):
        day = dt.date.fromisoformat(b[0])
        if day.weekday() != 0 or i < 7: continue
        prev = B[i-7:i]; lv = b[1] + K * (max(x[2] for x in prev) - min(x[3] for x in prev)); e = None
        for j in range(i, min(i + 7, len(B))):
            if e is None and B[j][2] >= lv: e = max(lv, B[j][1])
            if dt.date.fromisoformat(B[j][0]).weekday() == 6:
                if e: out.append((B[j][0], B[j][4] / e - 1 - C))
                break
    return out
def show(lab, tr):
    x = [v for _, v in tr]; a = [v for d, v in tr if d < "2024"]; b = [v for d, v in tr if d >= "2024"]
    print("%-14s n%d t%.2f | pre t%.2f | 2024+ t%.2f" % (lab, len(x), tstat(x), tstat(a), tstat(b)))
for k in (0.4, 0.5, 0.6, 0.7, 0.8): show("Williams K%.1f" % k, W(k))
for n in (3, 4, 5, 7): show("NR%d" % n, NR(n))
for k in (0.4, 0.5, 0.6, 0.7, 0.8): show("Weekly K%.1f" % k, WW(k))
