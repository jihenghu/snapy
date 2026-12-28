"""L6 (PART2.md line 763 at 3ab83656): L3, and the same contact in one column (384 layers, 110 and 27.5 s, 2200 s): contact error and
transient at most 1 % larger than with the limit off. Limit-off arm TEST ONLY, never a scored arm of its own.
The runs on 8 columns are L3's own: pass l3.py's two directories to --judge as well.
usage: PYTHONPATH=<build> python l6.py --build N|T [--run --diff-read M --plan SHA:M --gaps M --out DIR]    python l6.py --judge L6_N L6_T L3_N L3_T"""
import time

import numpy as np
import torch

import l3
from ltest import GAS, T0, Block, col, column, cons, config, effective, failure, finite, lowest, main, march, missing, prim, stop

CASES = {f"L6-one-dt{dt:g}-s{s}": dict(kind="one", dt=dt, seed=s) for dt in (110.0, 27.5) for s in (1, 2, 3)}
CASES.update({f"L6-transient8-dt{dt:g}-start{i}": dict(kind="transient", nc=8, n=48, dt=dt, i=i) for dt in (110.0, 250.0) for i in range(12)})
CASES.update({f"L6-transient1-dt{dt:g}-start{i}": dict(kind="transient", nc=1, n=384, dt=dt, i=i) for dt in (110.0, 27.5) for i in range(12)})
STARTS = ["random 100", "random 101", "random 102", "random 103", "equal 200", "equal 201", "T", "T alternating", "p", "p alternating", "v", "v alternating"]
SAME = {7: 6, 9: 8, 11: 10}  # in one column an alternating kick is the plain one: 9 of 12 starts are distinct
EPS, ITER = 1.0e-4, 50
CUT_SHORT = "window cut short"


def norm(u, base):
    w, T = prim(u)
    w0, T_ = prim(base)
    return max(abs(T - T_).max(), 348 * abs(w[4] / w0[4] - 1).max(), 0.348 * abs(w[1:4] - w0[1:4]).max())


def kick(base, i):
    """The 12 starts of two.py: 4 random in x1 and x2, 2 random and equal in all columns, one-variable kicks of T, p, v."""
    nc, n = base.shape[1:]
    w0 = prim(base)[0]
    if i < 6:
        g = np.random.default_rng(100 + i if i < 4 else 200 + i - 4)
        comps, wide = (2, nc) if i < 4 else (1, 1)
        d = np.zeros_like(base)
        d[1 : 1 + comps] = g.standard_normal((comps, wide, n)) * w0[0]
        return d
    row, alternate = divmod(i - 6, 2)
    e = np.zeros((nc, n))
    e[:, n // 2 - 1 : n // 2 + 1] = EPS * (1 / 348.0, 1 / 348.0, 1 / 0.348)[row]
    if alternate:
        e *= (-1.0) ** np.arange(nc)[:, None]
    w = w0.copy()
    if row == 0:
        w[0] = w0[0] / (1 + e)
    elif row == 1:
        w[4], w[0] = w0[4] * (1 + e), w0[0] * (1 + e)
    else:
        w[1] = w0[1] + e
    return cons(w) - base


def rest(spec):
    """Contact at rest without L3's noise. 8 columns as in L3 (filter on), one column as in L6's own case (filter off)."""
    nc, n = spec["nc"], spec["n"]
    cfg = config(n, False, nc, -10.0, filt=nc > 1, dx=1200.0 * spec["dt"] if nc > 1 else None)
    return cfg, np.repeat(column(n, 0.80, 0.0, -10.0)[0][:, None], nc, 1)


def transient(name, cfg, w, dt, i):
    """two.py growth(): d <- step(u0 + d) - step(u0), scaled back to 1e-4 K each step; transient = the largest running product
    of the factors in the first 50 steps."""
    t = time.time()
    b, base = Block(cfg, w), cons(w)
    low, ended, log, error = 1.0, "all steps taken", [], {}

    def phi(u):
        nonlocal low
        b.load(prim(u)[0])
        start, us, _, _, redo, floors = b.step(dt)
        if floors["counts"].sum() and not redo:
            log.append(dict(attempt=b.count.attempts, **{q: v.tolist() for q, v in floors.items()}))
        low = float(np.min([low, *lowest(start, us)]))  # np.min keeps a NaN
        bad = not finite(us)
        b.count.rejected += bad and not redo
        return us[-1], redo, bad

    d, h = kick(base, i), []
    try:
        P, redo0, bad0 = phi(base)
    except Exception as e:
        P, redo0, bad0, (ended, error) = base, 1, False, failure("the undisturbed step", e)
    d *= EPS / norm(base + d, base)
    for k in range(ITER):
        if redo0 or bad0:
            ended = ended if ended.startswith("error") else stop("the undisturbed step", redo0, bad0)
            break
        try:
            x, redo, bad = phi(base + d)
            x = x - P
            e = norm(base + x, base)
        except Exception as err:
            ended, error = failure(f"step {k + 1}", err)
            break
        if redo or bad or not np.isfinite(e):
            b.count.rejected += not (redo or bad)  # finite states whose size is not
            ended = stop(f"step {k + 1}", redo, bad or not np.isfinite(e))
            break
        h.append(e / EPS)
        if e < 1e-8 * EPS or abs(np.prod(h)) < 1e-9:
            ended = f"ended early after {len(h)} of {ITER} factors: the disturbance died out" if len(h) < ITER else ended
            break
        d = x * EPS / e
        if k + 1 < ITER and abs(d[GAS] / prim(base)[0][0]).max() > 0.02:
            ended = f"{CUT_SHORT} at step {k + 1}: a gas departs by more than 2 % of the density"
            break
    return dict(case=name, dt=dt, ended=ended, seconds=round(time.time() - t, 1), factors=h, transient=float(np.cumprod(h).max()) if h else None, low=low, floor_log=log, **b.count.report(), **error)


def run_one(name, spec, load_only=False):
    if spec["kind"] == "transient":
        cfg, w = rest(spec)
        if not load_only:
            return transient(name, cfg, w, spec["dt"], spec["i"])
        kick(cons(w), spec["i"])
    else:  # cases.py nz:.8:0:5:dt:seed
        cfg, w = config(384, False, filt=False), column(384, 0.80, 0.0, -10.0)[0][:, None]
        w[1, 0] += 5.0 * (2 * torch.rand(384, dtype=torch.float64, generator=torch.Generator().manual_seed(spec["seed"])).numpy() - 1)
    if load_only:
        return effective(cfg, Block(cfg, w))
    return march(name, cfg, w, spec["dt"], round(2200 / spec["dt"]))


def full(run):
    """All steps taken, or a transient that ended early because its disturbance died out (point 12 of CRITERIA.md)."""
    return run["ended"] == "all steps taken" or run["ended"].startswith("ended early")


def pair(n, t):
    """Draft rule line 206 at 15c78f89: limit-on stops where limit-off finishes: miss; limit-off stops, or both: undecided.
    A window cut short in either arm: undecided (point 12)."""
    return "undecided" if not full(t) or n["ended"].startswith(CUT_SHORT) else "miss" if not full(n) else None


def judge(got):
    if missing([*CASES, *l3.CASES], got):
        return 4
    verdict, above = {"contact error": [], "transient": []}, []

    def put(kind, text, on, off, stop, mark):
        v = stop or ("miss" if not on <= 1.01 * off else "marked" if mark else "pass")
        verdict[kind].append(v)
        print(f"{text}: on {on:.6g}, off {off:.6g}, difference {on - off:+.2e}" + (f" ({100 * (on / off - 1):+.3f} %)" if off else "") + f": {v}")

    for c in [*l3.CASES, *(k for k, q in CASES.items() if q["kind"] == "one")]:
        n, t = got["N"][c], got["T"][c]
        stop, mark = pair(n, t), bool(n["floor_log"] or t["floor_log"])
        print(f"{c}: net-flux cuts {n['cuts_total']:.0f} in {n['attempts']} attempts ({n['attempts_rejected']} rejected)" + (f"; on: {n['ended']}, off: {t['ended']}" if stop else "")
              + (f"; floors in accepted steps: on {len(n['floor_log'])}, off {len(t['floor_log'])}" if mark else ""))
        if not (n["rows"] and t["rows"]):
            verdict["contact error"].append(stop)
            print(f"  no step to compare: {stop}")
            continue
        put("contact error", "  peak, K", col(n, "peak32").max(), col(t, "peak32").max(), stop, mark)
        put("contact error", "  last, K", col(n, "peak32")[-1], col(t, "peak32")[-1], stop, mark)
    for nc, dt in ((8, 110.0), (8, 250.0), (1, 110.0), (1, 27.5)):
        keys = [k for k, q in CASES.items() if q["kind"] == "transient" and (q["nc"], q["dt"]) == (nc, dt)]
        on, off = ([got[b][k] for k in keys] for b in "NT")
        for k, n, t in zip(keys, on, off):
            i, r = CASES[k]["i"], n["transient"] / t["transient"] if n["transient"] and t["transient"] else float("nan")
            above += [k] if r > 1.01 else []
            fn, ft = len(n["factors"]), len(t["factors"])
            print(f"{k} ({STARTS[i]}" + (f"; the same start as {SAME[i]}" if nc == 1 and i in SAME else "") + f"): on {n['transient']}, off {t['transient']}, on/off {r:.6f}; cuts {n['cuts_total']:.0f}"
                  + (f"; {pair(n, t)}" if pair(n, t) else "")
                  + (f"; factors on {fn}, off {ft}, of {ITER}; on: {n['ended']}, off: {t['ended']}" if pair(n, t) or min(fn, ft) < ITER else ""))
        stops = [pair(n, t) for n, t in zip(on, off)]
        top = [max((r["transient"] for r in x if r["transient"] is not None), default=float("nan")) for x in (on, off)]
        put("transient", f"{nc} column{'s' * (nc > 1)}, {dt:g} s, largest of 12 starts" + (" (9 distinct)" if nc == 1 else ""), *top, "miss" if "miss" in stops else "undecided" if "undecided" in stops else None, any(r["floor_log"] for r in on + off))
        floors = [(k, arm, len(r["floor_log"])) for k, n, t in zip(keys, on, off) for arm, r in (("on", n), ("off", t)) if r["floor_log"]]
        if floors:
            print("  runs with a floor in accepted steps: " + ", ".join(f"{k} limit {arm} ({x} step{'s' * (x > 1)})" for k, arm, x in floors))
    print("single starts above 1.01: " + (", ".join(above) or "none") + "; one such start does not fail the test by itself")
    for kind, v in verdict.items():
        print(f"L6, {kind}: " + ("missed" if "miss" in v else "undecided" if "undecided" in v else "marked" if "marked" in v else "passed") + "; " + ", ".join(f"{x} {v.count(x)}" for x in ("pass", "miss", "undecided", "marked")))
    return 0 if all(x == "pass" for v in verdict.values() for x in v) else 1


if __name__ == "__main__":
    main("L6", CASES, run_one, judge, __doc__)
