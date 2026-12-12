#!/usr/bin/env python3
"""One more single, pre-registered oil rule: WTI backwardation (one test, no snooping penalty).

    python3 single_rules3.py run [--write]

PRE-REGISTERED 2026-12-11, committed before any run. Not to be changed after the result:
  backwardation  long USO while the EIA WTI front contract (F1) closes ABOVE the second contract (F2),
                 else in T-bills. Nothing is tuned: the threshold is zero (F1 > F2), no trend filter.
                 Source: the roll-yield / term-structure literature (Gorton, Hayashi and Rouwenhorst 2013,
                 "The Fundamentals of Commodity Futures Returns"; Erb and Harvey 2006): futures earn more
                 when the curve is backwardated. The lab's oilbrain (2026-11-25) saw backwardation at
                 +6.0 bp a session, t 1.49, after 2014 at a one-session horizon; this is the plain
                 long-or-cash version of that idea, judged once.
  Data: the EIA daily contract 1 and 2 prices (oil.load_curve, trader-lab/data/daily/EIA_CL_curve.json),
        which end on 2024-04-05. The test is therefore judged on 2015-01-01 to 2024-04-05 only; the
        asset series is cut at the curve's last date so no day without a known curve is counted.
        A missing curve day carries the last known value forward (no look-ahead).
  Execution, judging and the PASS bar are exactly those of single_rules.py (2026-11-30):
    decided at the close, next-open fills, oil costs of 5 bp a side plus 1 bp a night, dividend-adjusted,
    T-bill cash; judged after 2014 only; PASS (paper-trial hypothesis only) needs Jensen's alpha t >= 2.0
    vs buy-and-hold USO (beta from before 2015), beating 95% of 200 block-shuffled random-timing
    placebos, and staying positive with costs doubled and with a one-day delay.
Research, not financial advice.
"""

import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import single_rules as sr  # noqa: E402
import universe_search as us  # noqa: E402
import oil  # noqa: E402

RESULT = os.path.join(HERE, "results", "single-rules3.json")
CURVE_END = "2024-04-05"
RULES = {"backwardation": {"asset": "USO"}}


def curve_position(dates, curve):
    """1.0 on days whose last known F1 is above F2 (carried forward), else 0.0. curve: date -> (F1, F2)."""
    pos = np.zeros(len(dates))
    last = None
    for i, d in enumerate(dates):
        if d in curve:
            last = curve[d]
        if last is not None and last[0] > last[1]:
            pos[i] = 1.0
    return pos


def position(A, rule):
    return curve_position(A["d"], oil.CURVE)


def cut(A, end):
    """The asset dict A with every series cut at the last date <= end."""
    k = sum(1 for d in A["d"] if d <= end)
    return {key: v[:k] for key, v in A.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description="pre-registered WTI backwardation timing rule")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run")
    p.add_argument("--placebo", type=int, default=200)
    p.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd != "run":
        ap.print_help()
        return 1
    oil.load_curve()
    if not oil.CURVE:
        raise SystemExit("no EIA curve: run oil.py fetch first")
    end = min(CURVE_END, max(oil.CURVE))
    base = us.load_asset
    us.load_asset = lambda sym: cut(base(sym), end)
    sr.position, sr.RULES, sr.RESULT = position, RULES, RESULT
    return sr.cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
