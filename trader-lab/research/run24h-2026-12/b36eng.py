"""Hourly crypto short-hold engine (b36+). Signal at the close of hour i, entry at the open of hour i+1.
Exit: stop (checked first in a bar, conservative), else target, else the close of the last bar of the max hold."""
import numpy as np, os, math
NPZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "b35d/npz")
COST = dict(BTC=2.5e-4, ETH=5e-4, PAXG=6e-4)
def cost_of(c): return COST.get(c, 1e-3)
def load(c):
    a = np.load(os.path.join(NPZ, c + ".npy")); return dict(t=a[:, 0], o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4])
def feats(D):
    c = D["c"]; r = np.r_[0, np.diff(np.log(c))]
    import pandas as pd
    s = pd.Series(r); sig = s.rolling(168).std().shift(0).values
    sma200 = pd.Series(c).rolling(200).mean().values
    D["r"] = r; D["sig"] = sig; D["sma200"] = sma200
    import datetime as dt
    D["hour"] = ((D["t"] // 3600) % 24).astype(int); D["dow"] = (((D["t"] // 86400) + 3) % 7).astype(int)  # Mon=0
    D["year"] = np.array([1970 + int(x // 31556952) for x in D["t"]])  # approx, refined below
    D["year"] = (np.datetime64("1970-01-01") + (D["t"].astype("int64") * 1000000).astype("timedelta64[us]")).astype("datetime64[Y]").astype(int) + 1970
    return D
def simulate(D, idx, side, tp, sl, m, cost):
    """idx: signal bars; tp/sl: arrays of fractional distances (per entry); returns per-trade net returns and entry index"""
    n = len(D["c"]); idx = idx[(idx + m) < n]
    if len(idx) == 0: return np.array([]), idx
    j = idx + 1; e = D["o"][j]
    W = j[:, None] + np.arange(m)[None, :]
    H = D["h"][W]; L = D["l"][W]
    if side == 1:
        stp = e * (1 - sl[:len(idx)] if np.ndim(sl) else e * 0 + 1 - sl); tg = e * (1 + (tp if np.ndim(tp) == 0 else tp[:len(idx)]))
        stp = e * (1 - (sl if np.ndim(sl) == 0 else sl[:len(idx)]))
        hs = L <= stp[:, None]; ht = H >= tg[:, None]
    else:
        stp = e * (1 + (sl if np.ndim(sl) == 0 else sl[:len(idx)])); tg = e * (1 - (tp if np.ndim(tp) == 0 else tp[:len(idx)]))
        hs = H >= stp[:, None]; ht = L <= tg[:, None]
    big = m + 1
    fs = np.where(hs.any(1), hs.argmax(1), big); ft = np.where(ht.any(1), ht.argmax(1), big)
    x = D["c"][j + m - 1].copy()
    st = fs <= ft; tt = (ft < fs)
    # stop: fill at the stop, or the bar open if it gapped through
    if side == 1:
        x = np.where(st & (fs < big), np.minimum(stp, D["o"][j + np.minimum(fs, m - 1)]), x)
        x = np.where(tt & (ft < big), np.maximum(tg, np.where(ft > 0, D["o"][j + np.minimum(ft, m - 1)], tg)), x)
        x = np.where(tt & (ft < big), tg, x)  # conservative: target fill at the target
    else:
        x = np.where(st & (fs < big), np.maximum(stp, D["o"][j + np.minimum(fs, m - 1)]), x)
        x = np.where(tt & (ft < big), tg, x)
    ret = side * (x / e - 1) - cost
    return ret, idx
def tstat(x):
    x = np.asarray(x); n = len(x)
    if n < 3 or x.std(ddof=1) == 0: return float("nan")
    return x.mean() / (x.std(ddof=1) / math.sqrt(n))
