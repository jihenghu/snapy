"""L5 (PART2.md line 762 at 3ab83656): T1 to T5 (lines 703-707), where nothing runs short: bitwise equal with the limit on and off.
Limit-off arm TEST ONLY, never a scored arm of its own.
dynamics/equation-of-state/limiter is true in both arms (agreed; plan line 179 at 15c78f89).
usage: PYTHONPATH=<build> python l5.py --build N|T [--run --diff-read M --plan SHA:M --gaps M --out DIR]    python l5.py --judge DIR_N DIR_T"""
import math

import numpy as np
import torch

from ltest import Block, column, config, effective, main, march, missing

LIMITER = True
CASES = {}
for y in (0.65, 0.80, 0.90):
    for dt in (110.0, 150.0, 200.0, 250.0):
        for s in range(900, 904):
            for g in (0.0, -10.0):
                CASES[f"T1-{y:g}-g{g:g}-dt{dt:g}-s{s}"] = dict(t=1, y=y, g=g, dt=dt, seed=s, steps=40)
            CASES[f"T2-{y:g}-dt{dt:g}-s{s}"] = dict(t=2, y=y, g=-10.0, dt=dt, seed=s, steps=40)
for g in (0.0, -0.001, -10.0):
    CASES[f"T3-g{g:g}"] = dict(t=3, y=0.65, g=g, dt=1.25, steps=20)
for y in (0.80, 0.90):
    for v in (0.02, 0.1):
        for dt in (27.5, 110.0):
            for s in (21, 22, 23):
                CASES[f"T4-{y:g}-v{v:g}-dt{dt:g}-s{s}"] = dict(t=4, y=y, g=-10.0, v=v, dt=dt, seed=s, steps=round(2200 / dt))
for v in (0.1, 0.02, 0.005):
    for dt in (27.5, 44.0):
        for s in (12, 13, 14):
            CASES[f"T5-v{v:g}-dt{dt:g}-s{s}"] = dict(t=5, y=0.80, g=-10.0, v=v, dt=dt, seed=s, steps=math.ceil((5000.0 if v == 0.1 else 25000.0) / dt - 1e-9))


def start(q):
    if q["t"] in (1, 2):  # filt.py, fpart.py: normal noise of 5e-5 m/s in x1 and x2
        nc = 8 if q["t"] == 2 else 1
        w = np.repeat(column(48, q["y"], 0.05, q["g"])[0][:, None], nc, 1)
        w[1:3] += 5.0e-5 * np.random.default_rng(q["seed"]).standard_normal((2, nc, 48))
        return config(48, LIMITER, nc, q["g"], filt=nc > 1, dx=1200.0 * q["dt"], cfl=1.2), w, None
    if q["t"] in (3, 4):  # cases.py mov, gate0.py dr: 384 layers, closed ends
        w = column(384, q["y"], 0.05, q["g"], -40.0 if q["t"] == 3 else -q["v"])[0][:, None]
        if q["t"] == 4:
            w[1, 0] += 5.0e-5 * (2 * torch.rand(384, dtype=torch.float64, generator=torch.Generator().manual_seed(q["seed"])).numpy() - 1)
        return config(384, LIMITER, 1, q["g"]), w, None
    W0, Rg = column(48, q["y"], 0.05, q["g"], -q["v"], ghosts=3)  # wind.py
    w = np.repeat(W0[:, None, 3:-3], 8, 1)
    w[1:3] += 5.0e-5 * torch.randn((2, 1, 8, 48), dtype=torch.float64, generator=torch.Generator().manual_seed(q["seed"])).numpy()[:, 0]
    return config(48, LIMITER, 8, q["g"], dx=8.0e5, ends="custom"), w, (W0, Rg, -q["v"])


def run_one(name, spec, load_only=False):
    cfg, w, wind = start(spec)
    if load_only:
        return effective(cfg, Block(cfg, w, wind))
    return march(name, cfg, w, spec["dt"], spec["steps"], wind)


KINDS = ("pass", "miss", "undecided", "not covered", "marked")


def verdict(n, t):
    """Draft rule line 205 at 15c78f89. A pair with a cut is not covered. Without a cut: arms that differ, in state or in accept or
    reject, are a miss; equal arms that did not take all steps are undecided."""
    if n["cuts_total"] > 0:
        return "not covered"
    if n["marks"] != t["marks"] or n["ended"] != t["ended"]:
        return "miss"
    if n["ended"] != "all steps taken":
        return "undecided"
    return "marked" if n["floor_log"] or t["floor_log"] else "pass"


def judge(got):
    if missing(CASES, got):
        return 4
    count = {k: dict.fromkeys(KINDS, 0) for k in ("T1", "T2", "T3", "T4", "T5")}
    for c in CASES:
        n, t = got["N"][c], got["T"][c]
        v = verdict(n, t)
        count[c[:2]][v] += 1
        if v != "pass":
            first = next((i for i, (a, b) in enumerate(zip(n["marks"], t["marks"])) if a != b), None)  # 0 the start, then 3 stages and the step's end
            where = "none" if first is None else "in the start" if first == 0 else f"in step {(first - 1) // 4 + 1}, " + ("its end" if (first - 1) % 4 == 3 else f"stage {(first - 1) % 4 + 1}")
            print(f"{c}: {v}; net-flux cuts {n['cuts_total']:.0f}; first difference {where}; N {n['ended']}, T {t['ended']}"
                  + (f"; floors in accepted steps: N {len(n['floor_log'])}, T {len(t['floor_log'])}" if v == "not covered" and (n["floor_log"] or t["floor_log"]) else ""))
    result = {}
    for k, q in count.items():
        planned = sum(q.values())
        result[k] = "missed" if q["miss"] else "not covered" if q["not covered"] == planned else "undecided" if q["undecided"] else "marked" if q["marked"] else "passed"
        print(f"{k}: {result[k]}; planned pairs {planned}: " + ", ".join(f"{v} {q[v]}" for v in KINDS))
    worst = next(v for v in ("missed", "undecided", "marked", "not covered", "passed") if v in result.values())
    print(f"L5: {worst}; planned pairs {len(CASES)}: " + ", ".join(f"{v} {sum(q[v] for q in count.values())}" for v in KINDS)
          + " (compared: state, primitives, x1 flux after every stage, and the floor record of every attempt)")
    return 0 if worst == "passed" else 1


if __name__ == "__main__":
    main("L5", CASES, run_one, judge, __doc__)
