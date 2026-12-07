#!/usr/bin/env python3
"""Two more single, pre-registered rules from the universe-search queue (one test each, no snooping penalty).

    python3 single_rules2.py run [--write]

PRE-REGISTERED 2026-12-07, committed before any run. Not to be changed after the result:
  utilities  long SPY while XLU/SPY (dividend-adjusted) closes BELOW its 100-day average, else in T-bills.
             Source: Bilello & Gayed (2014), "An Intermarket Approach to Beta Rotation" (SSRN 2417974);
             the 2026-12-06 universe search found the family positive on 48 of 48 settings after 2014, none at t 3.
  copper     long SPY while copper/gold (HG=F / GC=F) closes ABOVE its 100-day average, else in T-bills.
             Source: the copper-to-gold growth signal (NAJEF 2024); positive on 40 of 48 settings on 2026-12-06.
  The 100-day length is fixed in advance (named in the 2026-12-06 queue); nothing else is tuned.
  Execution, judging and the PASS bar are exactly those of single_rules.py (2026-11-30):
    decided at the close, next-open fills, 2 bp a side, dividend-adjusted, T-bill cash; judged after 2014 only;
    PASS (paper-trial hypothesis only) needs Jensen's alpha t >= 2.0 vs buy-and-hold (beta from before 2015),
    beating 95% of 200 block-shuffled random-timing placebos, and staying positive with costs doubled and
    with a one-day delay.
Research, not financial advice.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import single_rules as sr  # noqa: E402
import universe_search as us  # noqa: E402

RESULT = os.path.join(HERE, "results", "single-rules2.json")
N = 100
RULES = {
    "utilities": {"asset": "SPY", "sign": -1,
                  "signal": lambda A: us.ext_close("XLU", A["d"]) / us.ext_close("SPY", A["d"])},
    "copper": {"asset": "SPY", "sign": +1,
               "signal": lambda A: us.ext_close("HG=F", A["d"]) / us.ext_close("GC=F", A["d"])},
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="two more single pre-registered timing rules")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run")
    p.add_argument("--placebo", type=int, default=200)
    p.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd != "run":
        ap.print_help()
        return 1
    sr.N, sr.RULES, sr.RESULT = N, RULES, RESULT
    return sr.cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
