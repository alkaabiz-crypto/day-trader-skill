#!/usr/bin/env python3
"""The January small-cap effect on funds: long IWM, short SPY in January only (one pre-registered test).

    python3 january_effect.py run [--write]

Source. Keim (1983, Journal of Financial Economics) "Size-related anomalies and stock return seasonality":
small firms earn most of their excess return in January; Rozeff & Kinney (1976). Tested here on funds (IWM vs
SPY, dividend-adjusted), so no survivorship problem.

PRE-REGISTERED 2026-12-04, committed before any run. Not to be changed after the result:
  Trade: at the last close of December decide; buy IWM and sell SPY (equal dollars) at the next open (the
    first trading day of January); close both at the last close of January. 2 bp a side on each leg.
  Statistic: the January spread return (IWM minus SPY, after costs), one number per year.
  Judged on the Januaries 2015 onward (2001-2014 only reported). PASS (paper hypothesis only) needs all of:
    mean January spread > 0 after 2014 and before, t >= 2.0 on the years after 2014,
    and January beating 95% of the other eleven calendar months' spreads over the same years
    (each month's mean IWM-minus-SPY spread, same costs).
Research, not financial advice.
"""

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import daily  # noqa: E402

JUDGED = "2015"
COST_BPS = 2.0
RESULT = os.path.join(HERE, "results", "january-effect.json")


def month_spreads(iwm, spy, cost_bps=COST_BPS):
    """{(year, month): IWM minus SPY return, open of the month's first day to close of its last day, after costs}.
    iwm/spy: dicts date -> (open, adj-factor-corrected open, close); use adjusted open/close."""
    common = sorted(set(iwm) & set(spy))
    by = {}
    for d in common:
        by.setdefault((int(d[:4]), int(d[5:7])), []).append(d)
    out = {}
    for ym, days in by.items():
        f, l = days[0], days[-1]
        ri = iwm[l][1] / iwm[f][0] - 1
        rs = spy[l][1] / spy[f][0] - 1
        out[ym] = ri - rs - 4 * cost_bps / 1e4      # two legs, in and out
    return out


def adjusted(sym):
    D = daily.load(sym)
    out = {}
    for i, d in enumerate(D["d"]):
        if D["c"][i] > 0:
            f = D["a"][i] / D["c"][i]
            out[d] = (D["o"][i] * f, D["a"][i])
    return out


def tstat(x):
    n = len(x)
    if n < 3:
        return 0.0
    m = sum(x) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return m / sd * math.sqrt(n) if sd > 0 else 0.0


def evaluate():
    S = month_spreads(adjusted("IWM"), adjusted("SPY"))
    years = sorted({y for y, _ in S})
    last = max(S)
    S = {k: v for k, v in S.items() if k != last}       # drop the month still in progress
    jan_post = [S[(y, 1)] for y in years if (y, 1) in S and str(y) >= JUDGED]
    jan_pre = [S[(y, 1)] for y in years if (y, 1) in S and str(y) < JUDGED]
    month_means = {}
    for m in range(1, 13):
        v = [S[(y, m)] for y in years if (y, m) in S and str(y) >= JUDGED]
        month_means[m] = sum(v) / len(v) if v else 0.0
    beats = sum(1 for m in range(2, 13) if month_means[1] > month_means[m]) / 11.0
    mp = sum(jan_post) / len(jan_post) if jan_post else 0.0
    mpre = sum(jan_pre) / len(jan_pre) if jan_pre else 0.0
    t = tstat(jan_post)
    ok = mp > 0 and mpre > 0 and t >= 2.0 and beats >= 0.95
    return {"januaries_after_2014": len(jan_post), "jan_mean_pct_after_2014": round(100 * mp, 2),
            "jan_t_after_2014": round(t, 2), "jan_mean_pct_2001_2014": round(100 * mpre, 2),
            "jan_rank_vs_other_months": round(beats, 2),
            "month_means_pct_after_2014": {m: round(100 * v, 2) for m, v in month_means.items()},
            "verdict": "PASS (paper hypothesis only)" if ok else "FAIL"}


def cmd_run(a):
    r = evaluate()
    print("January effect (long IWM, short SPY, January only), %d Januaries after 2014:" % r["januaries_after_2014"])
    print("  mean %+.2f%% (t %+.2f) | 2001-2014 mean %+.2f%% | beats %.0f%% of the other months" % (
        r["jan_mean_pct_after_2014"], r["jan_t_after_2014"], r["jan_mean_pct_2001_2014"],
        100 * r["jan_rank_vs_other_months"]))
    print("  month means after 2014: " + ", ".join("%d %+.2f" % kv for kv in r["month_means_pct_after_2014"].items()))
    print("  verdict: %s" % r["verdict"])
    print("Research, not financial advice.")
    if a.write:
        with open(RESULT, "w") as fh:
            json.dump(r, fh, indent=1)
        print("Wrote %s" % os.path.relpath(RESULT, HERE))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="January small-cap effect on IWM vs SPY, one pre-registered test")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run")
    p.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd != "run":
        ap.print_help()
        return 1
    return cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
