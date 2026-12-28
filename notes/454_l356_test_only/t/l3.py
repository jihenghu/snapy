"""L3 (PART2.md line 760 at 3ab83656): 0.80 over dry gas, +-5 m/s noise, 8 columns with the filter and the second solve,
40 steps of 110 and 250 s, seeds 1-2. Limit-off arm TEST ONLY, never a scored arm of its own.
usage: PYTHONPATH=<build> python l3.py --build N|T [--run --diff-read M --plan SHA:M --gaps M --out DIR]    python l3.py --judge DIR_N DIR_T"""
import numpy as np

from ltest import Block, col, column, config, effective, main, march, missing

LIMIT = -1.0e-14
CASES = {f"L3-dt{dt:g}-s{s}": dict(dt=dt, seed=s) for dt in (110.0, 250.0) for s in (1, 2)}


def start(dt, seed, amp=5.0, n=48, nc=8):
    """filt2d.py: uniform noise in x1 and x2, numpy generator."""
    w, _ = column(n, 0.80, 0.0, -10.0)
    w = np.repeat(w[:, None], nc, 1)
    w[1:3] += amp * (2 * np.random.default_rng(seed).random((2, nc, n)) - 1)
    return config(n, False, nc, -10.0, filt=True, dx=1200.0 * dt), w


def run_one(name, spec, load_only=False):
    cfg, w = start(spec["dt"], spec["seed"])
    if load_only:
        return effective(cfg, Block(cfg, w))
    return march(name, cfg, w, spec["dt"], 40)


def judge(got):
    if missing(CASES, got):
        return 4
    ok, fails, marked = True, 0, []
    for c in CASES:
        for b in "NT":
            r = got[b][c]
            low, full = (np.minimum(col(r, "low_state").min(), col(r, "low_solve").min()) if r["rows"] else float("nan")), r["ended"] == "all steps taken"
            good = low >= LIMIT and full
            marked += [c] if b == "N" and r["floor_log"] else []
            ok, fails = ok and (good or b == "T"), fails + (b == "T" and low < LIMIT)
            print(f"{c} limit {'on ' if b == 'N' else 'off'}: lowest gas/density, state or solve {low:.2e};"
                  + (f" net-flux cuts {r['cuts_total']:.0f} in {r['attempts']} attempts ({r['attempts_rejected']} rejected);" if b == "N" else "") + f" floors in {len(r['floor_log'])} accepted steps; {r['ended']}: {'within' if good else 'NOT within'} the limit")
    print(f"L3, limit on: {'MISSED' if not ok else 'MARKED, not passed: ' + ', '.join(marked) if marked else 'MET'} (no gas below {LIMIT:g} of the density after any stage, all 40 steps taken)")
    if not sum(got["N"][c]["cuts_total"] for c in CASES):
        print("L3, limit on: THE LIMIT NEVER ACTED in any attempt")
    print(f"L3, limit off: {fails} of {len(CASES)} runs go below; " + ("the test sees the limit" if fails else "THE TEST DOES NOT SHOW THAT THE LIMIT IS NEEDED"))
    return 0 if ok and not marked else 1


if __name__ == "__main__":
    main("L3", CASES, run_one, judge, __doc__)
