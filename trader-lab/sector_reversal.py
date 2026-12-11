#!/usr/bin/env python3
"""Weekly short-term reversal across the 9 original SPDR sector funds (one pre-registered test).

    python3 sector_reversal.py run [--write]

Source. Lehmann (1990, QJE) "Fads, martingales and market efficiency" and Lo & MacKinlay (1990, RFS): last
week's losers beat last week's winners next week. Here on sector funds (no survivorship problem, cheap to
trade), not single stocks.

PRE-REGISTERED 2026-12-03, committed before any run. Not to be changed after the result:
  Universe: XLK XLF XLE XLV XLY XLP XLI XLU XLB (all since Dec 1998), dividend-adjusted closes.
  Signal: at each week's last trading day, the 5-day return of each fund. Hold the 3 worst, equal weight,
    for the next week.
  Execution: decided at the week-end close, traded at the NEXT day's close (no fill at a close nobody knew
    in advance); 2 bp a side on the weight that changes.
  Benchmark: all 9 funds equal weight, rebalanced the same way (same costs).
  Judged after 2014 (1999-2014 only reported). PASS (paper hypothesis only) needs all of:
    Jensen's alpha t >= 2.0 against the benchmark (beta estimated before 2015), in-sample alpha > 0,
    beats 95% of 200 placebos that hold 3 random funds each week,
    still positive with costs doubled and with one more day of delay,
    and positive alpha on at least 3 of the 4 neighbours (lookback 3 or 10 days; hold 2 or 4 funds).
Research, not financial advice.
"""

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import daily  # noqa: E402
import universe_search as us  # noqa: E402

SECTORS = ("XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB")
LOOKBACK, HOLD = 5, 3
NEIGHBOURS = ((3, 3), (10, 3), (5, 2), (5, 4))
COST_BPS = 2.0
RESULT = os.path.join(HERE, "results", "sector-reversal.json")


def load_panel():
    """Common dates and a (days x funds) matrix of daily adjusted returns, plus T-bill rf per day."""
    series = {}
    for s in SECTORS:
        D = daily.load(s)
        if not D or not D.get("a"):
            raise SystemExit("no data for %s: run daily.py fetch" % s)
        series[s] = dict(zip(D["d"], D["a"]))
    dates = sorted(set.intersection(*(set(m) for m in series.values())))
    px = np.array([[series[s][d] for s in SECTORS] for d in dates], float)
    R = np.zeros_like(px)
    R[1:] = px[1:] / px[:-1] - 1
    spy = us.load_asset("SPY")
    rfm = dict(zip(spy["d"], spy["rf"]))
    rf = np.array([rfm.get(d, 0.0) for d in dates])
    return dates, R, rf


def month_end_idx(dates):
    """Indexes of each ISO week's last trading day (name kept from the template it shares)."""
    import datetime as _dt
    wk = [_dt.date.fromisoformat(d).isocalendar()[:2] for d in dates]
    return [k for k in range(len(dates) - 1) if wk[k + 1] != wk[k]]


def weights(R, dates, lookback=LOOKBACK, hold=HOLD, rng=None, delay=1):
    """Daily weight matrix: decided at month end k, traded at close k+delay, earning from k+delay+1."""
    n, m = R.shape
    W = np.zeros((n, m))
    ends = [k for k in month_end_idx(dates) if k >= lookback]
    for j, k in enumerate(ends):
        if rng is not None:
            pick = rng.choice(m, hold, replace=False)
        else:
            past = np.prod(1 + R[k - lookback + 1:k + 1], axis=0) - 1
            pick = np.argsort(past, kind="stable")[:hold]          # the worst performers
        start = k + delay + 1
        stop = ends[j + 1] + delay + 1 if j + 1 < len(ends) else n
        w = np.zeros(m)
        w[pick] = 1.0 / hold
        W[start:stop] = w
    return W


def port(R, W, cost_bps=COST_BPS):
    """Daily returns of weights W; costs on the change in weight on the trade day (the day before earning)."""
    r = (W * R).sum(axis=1)
    dW = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1])))).sum(axis=1)
    cost = np.zeros(len(r))
    cost[:-1] = dW[1:] * cost_bps / 1e4      # the trade happens at the close before the new weights earn
    return r - cost


def alpha_t(r, b, rf, post):
    x, bx = r - rf, b - rf
    pre = ~post
    v = np.var(bx[pre], ddof=1)
    beta = float(np.cov(x[pre], bx[pre])[0, 1] / v) if v > 0 else 0.0
    e = x - beta * bx
    def t(z):
        sd = z.std(ddof=1)
        return z.mean() / sd * math.sqrt(len(z)) if sd > 0 and len(z) > 2 else 0.0
    return t(e[post]), float(e[post].mean() * 1e4), t(e[pre]), beta


def evaluate(placebos=200, seed=5):
    dates, R, rf = load_panel()
    live = np.array([k >= LOOKBACK + 2 for k in range(len(dates))])
    post = (np.array(dates) > us.IS_END) & live
    ew = np.zeros_like(R)
    ew[:] = 1.0 / R.shape[1]
    ew[:LOOKBACK + 2] = 0.0
    b = port(R, ew)
    W = weights(R, dates)
    r = port(R, W)
    t, bp, t_is, beta = alpha_t(r, b, rf, post)
    rng = np.random.default_rng(seed)
    beats = 0
    for _ in range(placebos):
        tp, _, _, _ = alpha_t(port(R, weights(R, dates, rng=rng)), b, rf, post)
        beats += t > tp
    pb = beats / placebos if placebos else 0.0
    t2 = alpha_t(port(R, W, 2 * COST_BPS), port(R, ew, 2 * COST_BPS), rf, post)[0]
    t_delay = alpha_t(port(R, weights(R, dates, delay=2)), b, rf, post)[0]
    nb = {"%d/%d" % (lb, h): round(alpha_t(port(R, weights(R, dates, lb, h)), b, rf, post)[0], 2)
          for lb, h in NEIGHBOURS}
    nb_pos = sum(v > 0 for v in nb.values())
    ok = t >= 2.0 and t_is > 0 and pb >= 0.95 and t2 > 0 and t_delay > 0 and nb_pos >= 3
    ann = lambda x: 100 * 252 * float(x.mean())  # noqa: E731
    return {"dates": [dates[0], dates[-1]], "alpha_t": round(t, 2), "alpha_bp_day": round(bp, 2),
            "in_sample_alpha_t": round(t_is, 2), "beta": round(beta, 2), "placebo_beats": pb,
            "t_costs_x2": round(t2, 2), "t_delay_1d": round(t_delay, 2), "neighbours_t": nb,
            "strategy_ann_pct_after_2014": round(ann(r[post]), 2), "benchmark_ann_pct_after_2014": round(ann(b[post]), 2),
            "verdict": "PASS (paper hypothesis only)" if ok else "FAIL"}


def cmd_run(a):
    st = evaluate(a.placebo)
    print("Weekly sector reversal (3 worst of 9 SPDR sectors over 5 days), %s to %s:" % tuple(st["dates"]))
    print("  after 2014: strategy %+.1f%%/yr vs equal weight %+.1f%%/yr; beta %.2f" % (
        st["strategy_ann_pct_after_2014"], st["benchmark_ann_pct_after_2014"], st["beta"]))
    print("  alpha t %+.2f (%+.2f bp/day), in-sample t %+.2f, placebo %.0f%%, costs x2 t %+.2f, 1-day delay t %+.2f" % (
        st["alpha_t"], st["alpha_bp_day"], st["in_sample_alpha_t"], 100 * st["placebo_beats"], st["t_costs_x2"],
        st["t_delay_1d"]))
    print("  neighbours (lookback/hold): %s" % ", ".join("%s %+.2f" % kv for kv in st["neighbours_t"].items()))
    print("  verdict: %s" % st["verdict"])
    print("Research, not financial advice.")
    if a.write:
        with open(RESULT, "w") as fh:
            json.dump(st, fh, indent=1)
        print("Wrote %s" % os.path.relpath(RESULT, HERE))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="weekly sector reversal, one pre-registered test")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run")
    p.add_argument("--placebo", type=int, default=200)
    p.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd != "run":
        ap.print_help()
        return 1
    return cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
