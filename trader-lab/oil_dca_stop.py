#!/usr/bin/env python3
"""The oil DCA ladder with a hard stop (one pre-registered test; the RESEARCH.md queue item).

    python3 oil_dca_stop.py run [--write]

PRE-REGISTERED 2026-12-02, committed before any run. Not to be changed after the result:
  Ladder: the simulated track's own parameters, oil.TRACK_DCA (chosen on data to 2014): first layer when the
    close is 20% below its 20-day high, one more layer at each further 8% below the last buy (max 5), sell all
    at the close when it is 3% above average cost, or after 120 days. Every buy fills at the next open.
  The one change: a hard stop. When a close is STOP_PCT (15%) or more below the average cost, sell everything
    at the NEXT open (the close is known only after it prints, so no fill at that close).
  Funds: USO (WTI) and BNO (Brent), equal weight, 5 bp a round trip and 1 bp a night (oil.COST_BPS, NIGHT_BPS).
  Judged on 2015-01-01 onward (in-sample only reported). PASS (paper hypothesis only) needs all of:
    daily t >= 3 after 2014 (the lab's bar), mean > 0 in 2015-2021 and in 2022+, in-sample mean > 0,
    beats 95% of 200 placebos with the same campaign count and random first-buy days,
    still positive at stops of 10% and 20% (neighbours) and with costs doubled.
  Also reported: the same ladder with NO stop (oil.dca) for comparison.
Research, not financial advice.
"""

import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import daily  # noqa: E402
import oil  # noqa: E402

STOP_PCT = 15.0
NEIGHBOURS = (10.0, 20.0)
RESULT = os.path.join(HERE, "results", "oil-dca-stop.json")


def dca_stop(D, p, stop_pct, cost_bps=oil.COST_BPS, night_bps=oil.NIGHT_BPS, starts=None):
    """oil.dca plus a hard stop: a close >= stop_pct below average cost exits at the next open.
    Returns ({date: bps of ladder capital}, campaigns [(start, end, bps on average cost, layers, how)])."""
    c, o, d = D["c"], D["o"], D["d"]
    n = len(c)
    cap = float(p["layers"])
    out, camps = {}, []
    starts = sorted(starts) if starts is not None else None
    si = 0
    j = 21
    while j < n - 2:
        if starts is not None:
            while si < len(starts) and starts[si] < j:
                si += 1
            if si >= len(starts):
                break
            j = starts[si]
        elif c[j] > max(c[j - 19:j + 1]) * (1 - p["drop"] / 100.0):
            j += 1
            continue
        start = j + 1
        layers = [(start, o[start])]
        k = start
        closed = False
        stop_next = False
        while k < n:
            r = 0.0
            if stop_next:
                # exit every layer at today's open: overnight move from yesterday's close, then out
                for (kb, px) in layers:
                    r += (o[k] / c[k - 1] - 1) * 1e4 / cap - night_bps / cap
                r -= len(layers) * cost_bps / 2 / cap
                avg = sum(px for _, px in layers) / len(layers)
                out[d[k]] = out.get(d[k], 0.0) + r
                camps.append((start, k, (o[k] / avg - 1) * 1e4, len(layers), "stop"))
                closed = True
                break
            for (kb, px) in layers:
                base = px if kb == k else c[k - 1]
                r += (c[k] / base - 1) * 1e4 / cap
                if kb == k:
                    r -= cost_bps / 2 / cap
                if kb < k:
                    r -= night_bps / cap
            avg = sum(px for _, px in layers) / len(layers)
            if c[k] >= avg * (1 + p["tp"] / 100.0) or k - start >= p["max_days"]:
                r -= len(layers) * cost_bps / 2 / cap
                out[d[k]] = out.get(d[k], 0.0) + r
                camps.append((start, k, (c[k] / avg - 1) * 1e4, len(layers),
                              "tp" if c[k] >= avg * (1 + p["tp"] / 100.0) else "time"))
                closed = True
                break
            out[d[k]] = out.get(d[k], 0.0) + r
            if c[k] <= avg * (1 - stop_pct / 100.0) and k + 1 < n:
                stop_next = True
            elif len(layers) < p["layers"] and k + 1 < n and c[k] <= layers[-1][1] * (1 - p["step"] / 100.0):
                layers.append((k + 1, o[k + 1]))
            k += 1
        j = (k + 1) if closed else n
    return out, camps


def run(funds, stop_pct, cost_bps=oil.COST_BPS, starts=None):
    all_dates = sorted({d for D in funds.values() for d in D["d"]})
    per, camps = {}, {}
    for s, D in funds.items():
        st = starts.get(s) if starts else None
        if stop_pct is None:
            per[s], cc = oil.dca(D, oil.TRACK_DCA, cost_bps, starts=st)
            camps[s] = [x + ("",) for x in cc]
        else:
            per[s], camps[s] = dca_stop(D, oil.TRACK_DCA, stop_pct, cost_bps, starts=st)
    ser = daily.portfolio(per, all_dates)
    st = {part: daily.stats([r for d, r in ser if daily.period_of(d) == part]) for part in ("is", "oos", "ho")}
    st["post"] = daily.stats([r for d, r in ser if daily.period_of(d) != "is"])
    return st, camps


def evaluate(placebos=200, seed=29):
    funds = oil.load(oil.FUNDS)
    st, camps = run(funds, STOP_PCT)
    rnd = random.Random(seed)
    beats = 0
    for _ in range(placebos):
        starts = {s: sorted(rnd.sample(range(25, len(D["c"]) - 30), len(camps[s]))) if camps[s] else []
                  for s, D in funds.items()}
        tp = run(funds, STOP_PCT, starts=starts)[0]["post"]["t"]
        beats += st["post"]["t"] > tp
    pb = beats / placebos if placebos else 0.0
    nb = {str(s): round(run(funds, s)[0]["post"]["t"], 2) for s in NEIGHBOURS}
    t2 = run(funds, STOP_PCT, 2 * oil.COST_BPS)[0]["post"]["t"]
    nostop = run(funds, None)[0]
    n_stops = sum(1 for v in camps.values() for x in v if x[4] == "stop")
    ok = (st["post"]["t"] >= daily.POST_T and st["oos"]["mean"] > 0 and st["ho"]["mean"] > 0
          and st["is"]["mean"] > 0 and pb >= 0.95 and all(v > 0 for v in nb.values()) and t2 > 0)
    return {"stop_pct": STOP_PCT, "campaigns": sum(len(v) for v in camps.values()), "stops_hit": n_stops,
            "is_t": round(st["is"]["t"], 2), "oos_t": round(st["oos"]["t"], 2), "ho_t": round(st["ho"]["t"], 2),
            "post_t": round(st["post"]["t"], 2), "placebo_beats": pb, "neighbours_post_t": nb,
            "costs_x2_post_t": round(t2, 2), "no_stop_post_t": round(nostop["post"]["t"], 2),
            "no_stop_is_t": round(nostop["is"]["t"], 2),
            "verdict": "PASS (paper hypothesis only)" if ok else "FAIL"}


def cmd_run(a):
    r = evaluate(a.placebo)
    print("Oil DCA ladder (TRACK_DCA) with a %.0f%% hard stop on USO + BNO: %d campaigns, %d stopped out." % (
        r["stop_pct"], r["campaigns"], r["stops_hit"]))
    print("  t: in-sample %+.2f | 2015-21 %+.2f | 2022+ %+.2f | after 2014 %+.2f (bar 3.0)" % (
        r["is_t"], r["oos_t"], r["ho_t"], r["post_t"]))
    print("  placebo %.0f%% | stops 10%%/20%%: %s | costs x2 %+.2f | no stop: in-sample %+.2f, after 2014 %+.2f" % (
        100 * r["placebo_beats"], ", ".join("%s%% %+.2f" % kv for kv in r["neighbours_post_t"].items()),
        r["costs_x2_post_t"], r["no_stop_is_t"], r["no_stop_post_t"]))
    print("  verdict: %s" % r["verdict"])
    print("Simulated only. Research, not financial advice.")
    if a.write:
        with open(RESULT, "w") as fh:
            json.dump(r, fh, indent=1)
        print("Wrote %s" % os.path.relpath(RESULT, HERE))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="oil DCA ladder with a hard stop, one pre-registered test")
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
