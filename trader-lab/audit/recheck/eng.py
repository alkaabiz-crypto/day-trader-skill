# Independent DCA basket engine (written from scratch for the Nov 29 re-verification; shares no code with the research threads).
# Prices are 1-min BID bars. Long buys at ask = bid + spread, sells at bid. Short sells at bid, buys back at ask.
# Every fill pays `slip`. Within a bar the price is assumed to travel AGAINST us first:
#   long: add levels and the stop are processed from the highest price downward (whichever is higher happens first),
#   then a take-profit is allowed only if no add happened in that bar. Stop and TP in the same bar -> stop.
import numpy as np
from numba import njit

@njit(cache=True)
def basket(o, h, l, c, e, d, atr, spread, slip, cv, lots, step, stepm, stop, stop_from_first, tp, xi, maxbars, addok, nxtdec):
    """One basket starting at bar e (market order at the bar open). Returns (exit_bar, pnl, worst_float, n_orders).
    xi: forced exit bar (exit at its open), -1 none. maxbars: exit at open of bar e+maxbars (0 none).
    addok[i]: adds allowed at bar i. nxtdec: unused placeholder."""
    n = len(o); px = np.zeros(16); lt = np.zeros(16); k = 1
    if d > 0: px[0] = o[e] + spread + slip
    else: px[0] = o[e] - slip
    lt[0] = lots[0]; nx = len(lots); gap = step * atr; first = px[0]; worst = 0.0
    i = e
    while i < n:
        if i > e:
            force = (xi >= 0 and i >= xi) or (maxbars > 0 and i - e >= maxbars)
            if force:
                ex = o[i] - slip if d > 0 else o[i] + spread + slip
                tl = 0.0; ws = 0.0
                for j in range(k): tl += lt[j]; ws += lt[j] * px[j]
                return i, tl * cv * d * (ex - ws / tl), min(worst, tl * cv * d * (ex - ws / tl)), k
        added = False
        # walk the adverse side of the bar
        while True:
            tl = 0.0; ws = 0.0
            for j in range(k): tl += lt[j]; ws += lt[j] * px[j]
            avg = ws / tl
            if stop > 0:
                ref = first if stop_from_first else avg
                sp = ref - d * stop * atr
            else:
                sp = -1e18 if d > 0 else 1e18
            if k < nx and addok[i]:
                al = px[k - 1] - d * gap      # add level in fill (ask for long / bid for short) terms
            else:
                al = -1e18 if d > 0 else 1e18
            if d > 0:
                # long: stop on bid low; add when ask low (l+spread) reaches al
                hit_s = l[i] <= sp; hit_a = l[i] + spread <= al
                if hit_s and (not hit_a or sp >= al - spread):
                    f = min(sp, o[i]) - slip
                    p = tl * cv * (f - avg); return i, p, min(worst, p), k
                if hit_a:
                    px[k] = min(al, o[i] + spread) + slip; lt[k] = lots[k]; k += 1; gap *= stepm; added = True; continue
            else:
                # short: stop on ask high; add when bid high reaches al
                hit_s = h[i] + spread >= sp; hit_a = h[i] >= al
                if hit_s and (not hit_a or sp <= al + spread):
                    f = max(sp, o[i] + spread) + slip
                    p = tl * cv * (avg - f); return i, p, min(worst, p), k
                if hit_a:
                    px[k] = max(al, o[i]) - slip; lt[k] = lots[k]; k += 1; gap *= stepm; added = True; continue
            break
        tl = 0.0; ws = 0.0
        for j in range(k): tl += lt[j]; ws += lt[j] * px[j]
        avg = ws / tl
        fl = tl * cv * ((l[i] - slip - avg) if d > 0 else (avg - h[i] - spread - slip))
        if fl < worst: worst = fl
        if tp > 0 and not added:
            if d > 0 and h[i] >= avg + tp * atr:
                f = max(avg + tp * atr, o[i]) if i > e else avg + tp * atr
                p = tl * cv * (f - slip - avg); return i, p, worst, k
            if d < 0 and l[i] + spread <= avg - tp * atr:
                f = min(avg - tp * atr, o[i] + spread) if i > e else avg - tp * atr
                p = tl * cv * (avg - f - slip); return i, p, worst, k
        i += 1
    # still open at the end of data: mark at last close
    tl = 0.0; ws = 0.0
    for j in range(k): tl += lt[j]; ws += lt[j] * px[j]
    p = tl * cv * d * ((c[n - 1] if d > 0 else c[n - 1] + spread) - ws / tl)
    return -1, p, min(worst, p), k
