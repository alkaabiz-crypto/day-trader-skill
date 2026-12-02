"""B57 PRE-REGISTERED: US stock weakness -> crypto snap-back. Signal: QQQ closes a US session with IBS < 0.2 (variant A) or a daily return
< -1.5% (variant B) or both (C). Then buy the coin at the 16:00 NY hourly open, sell at the first later 16:00 NY close above the entry-day
16:00 close (X=up, max 10 sessions) or after 1 session (X=1d). 6 variants. Discovery BTC 2017-2021: lead if t >= 2.5 and beats random US days 95%.
Validation frozen: BTC 2022+ t >= 2; ETH + 22 coins all years by-day t >= 2, >= 60% positive."""
import sys, os, numpy as np, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import tstat, cost_of
from b55 import sessions
from b45 import prep
q = prep("QQQ"); qd = dict(zip(q.d, zip(q.ibs, q.c.pct_change())))
def sigdays(v):
    out = set()
    for d, (ibs, r) in qd.items():
        if r != r or ibs != ibs: continue
        if (v == "A" and ibs < .2) or (v == "B" and r < -.015) or (v == "C" and ibs < .2 and r < -.015): out.add(d)
    return out
def trades(S, days, ex, cst):
    out = []; busy = -1
    for i, s in enumerate(S):
        if s[0] not in days or i <= busy or i + 11 >= len(S): continue
        j = i + 1
        if ex == "up":
            while j < i + 10 and S[j][4] <= S[i][4]: j += 1
        out.append((s[0], S[j][4] / S[i][4] - 1 - cst)); busy = j
    return out
if __name__ == "__main__":
    SB = sessions("BTC"); rng = np.random.default_rng(59); leads = []
    alld = [s[0] for s in SB]
    for v, ex in itertools.product("ABC", ["up", "1d"]):
        days = sigdays(v); tr = [x for x in trades(SB, days, ex, cost_of("BTC")) if x[0] < "2022"]; r = np.array([x[1] for x in tr])
        P = [sum(x[1] for x in trades(SB, set(rng.choice([d for d in alld if d < "2022"], len(days & set(d for d in alld if d < "2022")), replace=False)), ex, cost_of("BTC")) if x[0] < "2022") for _ in range(200)]
        pct = (r.sum() > np.array(P)).mean(); post = np.array([x[1] for x in trades(SB, days, ex, cost_of("BTC")) if x[0] >= "2022"])
        print("%s %s: BTC 2017-21 n%d %+.0fbp win%.0f%% t%.2f random %.0f%% | 2022+ n%d %+.0fbp t%.2f" % (v, ex, len(r), 1e4 * r.mean(), 100 * (r > 0).mean(), tstat(r), 100 * pct, len(post), 1e4 * post.mean(), tstat(post)))
        if tstat(r) >= 2.5 and pct >= .95: leads.append((v, ex))
    print("LEADS", leads)
