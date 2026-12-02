import sys, os, numpy as np, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from b36eng import *; from b36 import signals, run
ALL = "BTC ETH XRP LTC BNB ADA LINK BCH XLM TRX ETC EOS DOGE SOL DOT AVAX ATOM NEO VET ZEC DASH ALGO FIL NEAR".split()
def validate(sigfn, runfn, label, seen=("BTC", "ETH"), split=2021):
    out = {}; rng = np.random.default_rng(11)
    for c in ALL:
        D = feats(load(c)); idx, side = sigfn(D)
        ret, ii = runfn(D, idx, side, cost_of(c)); yr = D["year"][ii]
        pool = np.where(~np.isnan(D["sig"]) & ~np.isnan(D["sma200"]))[0]
        sel = (yr > split) if c in seen else np.ones(len(ret), bool)
        R = ret[sel]; P = []
        for p in range(100):
            ri = np.sort(rng.choice(pool[(D["year"][pool] > split) if c in seen else slice(None)], sel.sum(), replace=False))
            P.append(runfn(D, ri, side, cost_of(c))[0].sum())
        out[c] = (len(R), R.mean() * 1e4 if len(R) else 0, tstat(R), (R > 0).mean() if len(R) else 0, (R.sum() > np.array(P)).mean(), R)
        print("%-5s %s n%d %+.1fbp t%.2f win%.0f%% placebo %.0f%%" % (c, "post-%d" % split if c in seen else "UNSEEN all yrs", *out[c][:2], out[c][2], 100 * out[c][3], 100 * out[c][4]))
    un = [v for c, v in out.items() if c not in seen]
    pooled = np.concatenate([v[5] for v in un])
    verdict = all(out[c][2] >= 2 for c in seen) and np.mean([v[1] > 0 for v in un]) >= 0.6 and tstat(pooled) >= 2
    print("%s: unseen positive %d/%d, beat 95%% placebo %d, pooled unseen t %.2f -> %s" % (label, sum(v[1] > 0 for v in un), len(un), sum(v[4] >= .95 for v in un), tstat(pooled), "PASS" if verdict else "FAIL"))
    return verdict, out
if __name__ == "__main__":
    for fam, k, filt, x, y, mh, *_ in pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b36_leads.pkl"), "rb")):
        validate(lambda D: signals(D, fam, k, filt), lambda D, i, s, cst: run(D, i, s, x, y, mh, cst), "%s k%d f%d tp%s sl%s m%d" % (fam, k, filt, x, y, mh))
