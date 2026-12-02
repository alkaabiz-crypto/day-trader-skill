"""B36 PRE-REGISTERED (Dec 1 2026, before any result): hourly crypto short holds, Hazza style (small target, high win rate).
Families: DIP long (hour return < -k sigma), FADE short (> +k sigma), MOMO long (> +k sigma); k 2/3/4; filter none or 200h SMA side;
target 0.5/1/2 sigma, stop 2/4 sigma, max hold 3/12/24h. sigma = std of the last 168 hourly log returns.
DISCOVERY: BTC+ETH, 2017-08..2021-12 only. A variant is a lead if pooled discovery t >= 3 and it beats 95% of 100 random-entry placebos
(same exits, same count, same years). VALIDATION frozen: BTC & ETH 2022-2026-10 (t >= 2 each coin with costs), and 22 unseen coins all years:
>= 60% positive after 10 bp cost, pooled unseen t >= 2. Costs: BTC 2.5 bp, ETH 5 bp, alts 10 bp, PAXG 6 bp."""
import sys, os, numpy as np, itertools, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import *
rng = np.random.default_rng(7)
def signals(D, fam, k, filt):
    r, s, c, sm = D["r"], D["sig"], D["c"], D["sma200"]; ok = ~np.isnan(s) & ~np.isnan(sm)
    if fam == "DIP": m = r < -k * s; f = c > sm; side = 1
    elif fam == "FADE": m = r > k * s; f = c < sm; side = -1
    else: m = r > k * s; f = c > sm; side = 1
    if filt: m = m & f
    return np.where(m & ok)[0], side
def run(D, idx, side, x, y, mh, cost):
    s = D["sig"][idx]; return simulate(D, idx, side, x * s, y * s, mh, cost)
GRID = list(itertools.product(["DIP", "FADE", "MOMO"], [2, 3, 4], [0, 1], [0.5, 1, 2], [2, 4], [3, 12, 24]))
if __name__ == "__main__":
    data = {c: feats(load(c)) for c in ["BTC", "ETH"]}
    leads = []
    for fam, k, filt, x, y, mh in GRID:
        R = []; P = np.zeros(100)
        for c, D in data.items():
            idx, side = signals(D, fam, k, filt); idx = idx[D["year"][idx] <= 2021]
            ret, idx = run(D, idx, side, x, y, mh, cost_of(c)); R.append(ret)
            pool = np.where(~np.isnan(D["sig"]) & ~np.isnan(D["sma200"]) & (D["year"] <= 2021))[0]
            for p in range(100):
                ri = np.sort(rng.choice(pool, len(idx), replace=False)) if len(idx) else idx
                rr, _ = run(D, ri, side, x, y, mh, cost_of(c)); P[p] += rr.sum()
        R = np.concatenate(R); t = tstat(R); pct = (R.sum() > P).mean()
        if len(R) >= 100 and t >= 3 and pct >= 0.95:
            leads.append((fam, k, filt, x, y, mh, len(R), R.mean() * 1e4, t, (R > 0).mean(), pct))
            print("LEAD %s k%d f%d tp%.1f sl%d m%d: n%d %+.1fbp t%.2f win%.0f%% placebo %.0f%%" % (fam, k, filt, x, y, mh, len(R), R.mean() * 1e4, t, 100 * (R > 0).mean(), 100 * pct), flush=True)
    print("discovery leads: %d of %d" % (len(leads), len(GRID)))
    pickle.dump(leads, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b36_leads.pkl"), "wb"))
