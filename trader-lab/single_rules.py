#!/usr/bin/env python3
"""Two single, pre-registered rules picked from the universe-search queue (one test each, no snooping penalty).

    python3 single_rules.py run [--write]

PRE-REGISTERED 2026-11-30, committed before any run. Not to be changed after the result:
  credit  long SPY while HYG/IEF (dividend-adjusted) closes above its 50-day average, else in T-bills.
          Source: Gilchrist & Zakrajsek (2012, AER); the universe search (2026-11-28) found it positive on
          SPY after 2014 but far from the multiple-testing bar.
  xle     long USO while XLE closes above its 50-day average, else flat (T-bills). Source: the 2026-11-29
          universe search (positive on 7 of 8 USO settings after 2014, none at t 3).
  The 50-day length is fixed in advance (the middle of the grid); nothing else is tuned.
  Execution: universe_search.returns_for (decided at the close, next-open fills, 2 bp ETF / 5 bp + 1 bp a
  night for oil funds, dividend-adjusted, T-bill cash).
  Judged after 2014 only. PASS (paper-trial hypothesis only) needs all of:
    Jensen's alpha t >= 2.0 against buy-and-hold (beta from data before 2015),
    beats 95% of 200 random-timing placebos with the same fraction of days invested (block-shuffled),
    still positive with costs doubled and with a one-day delay.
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
import universe_search as us  # noqa: E402

RESULT = os.path.join(HERE, "results", "single-rules.json")
N = 50
RULES = {
    "credit": {"asset": "SPY", "signal": lambda A: us.ext_close("HYG", A["d"]) / us.ext_close("IEF", A["d"]), "sign": +1},
    "xle": {"asset": "USO", "signal": lambda A: us.ext_close("XLE", A["d"]), "sign": +1},
}


def position(A, rule):
    _, _, sig = next(us.ratio_signals(rule["asset"], rule["signal"](A), rule["sign"], ns=(N,)))
    return np.maximum(sig, 0.0)


def alpha_t(r, A, bh, post):
    rf = A["rf"]
    x, bx = r - rf, bh - rf
    pre = ~post
    beta = float(np.cov(x[pre], bx[pre])[0, 1] / np.var(bx[pre], ddof=1)) if np.var(bx[pre]) > 0 else 0.0
    e = (x - beta * bx)[post]
    sd = e.std(ddof=1)
    return (e.mean() / sd * math.sqrt(len(e)) if sd > 0 else 0.0), float(e.mean() * 1e4)


def placebo(pos, rng, block=20):
    """Block-shuffle the position path: same share of days invested, random timing."""
    n = len(pos)
    blocks = [pos[i:i + block] for i in range(0, n, block)]
    order = rng.permutation(len(blocks))
    return np.concatenate([blocks[k] for k in order])[:n]


def evaluate(name, rule, placebos=200, seed=11):
    A = us.load_asset(rule["asset"])
    oil = rule["asset"] in us.OIL
    cost, night = (5.0, 1.0) if oil else (2.0, 0.0)
    pos = position(A, rule)
    post = np.array(A["d"]) > us.IS_END
    bh = us.returns_for(A, np.ones(len(pos)), cost, night)
    r = us.returns_for(A, pos, cost, night)
    t, bp = alpha_t(r, A, bh, post)
    rng = np.random.default_rng(seed)
    beats = 0
    for _ in range(placebos):
        tp, _ = alpha_t(us.returns_for(A, placebo(pos, rng), cost, night), A, bh, post)
        beats += t > tp
    pb = beats / placebos if placebos else 0.0
    t2, _ = alpha_t(us.returns_for(A, pos, 2 * cost, 2 * night), A, bh, post)
    t_delay, _ = alpha_t(us.returns_for(A, np.nan_to_num(us.shift(pos, 1)), cost, night), A, bh, post)
    invested = float(pos[post].mean())
    ok = t >= 2.0 and pb >= 0.95 and t2 > 0 and t_delay > 0
    return {"asset": rule["asset"], "alpha_t": round(t, 2), "alpha_bp_day": round(bp, 2), "placebo_beats": pb,
            "t_costs_x2": round(t2, 2), "t_delay_1d": round(t_delay, 2), "invested_after_2014": round(invested, 2),
            "verdict": "PASS (paper hypothesis only)" if ok else "FAIL"}


def cmd_run(a):
    out = {}
    for name, rule in RULES.items():
        st = evaluate(name, rule, a.placebo)
        out[name] = st
        print("  %-7s %s  alpha t %+.2f (%+.2f bp/day)  placebo %.0f%%  costs x2 t %+.2f  1-day delay t %+.2f  "
              "invested %.0f%%  %s" % (name, st["asset"], st["alpha_t"], st["alpha_bp_day"], 100 * st["placebo_beats"],
                                      st["t_costs_x2"], st["t_delay_1d"], 100 * st["invested_after_2014"],
                                      st["verdict"]))
    print("Research, not financial advice.")
    if a.write:
        with open(RESULT, "w") as fh:
            json.dump(out, fh, indent=1)
        print("Wrote %s" % os.path.relpath(RESULT, HERE))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="two single pre-registered timing rules")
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
