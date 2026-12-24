#!/usr/bin/env python3
"""The 340-run tracer scan used in the reviews of chengcli/snapy PR #488.

Each run takes one step from rest on the deck of tests/test_pert_sphere.py,
with a pressure pulse on one cell and one passive tracer that varies with
height. It records whether Mesh.check_redo accepts the step and the lowest
scalar_r. See README.md for the commands and the expected counts.
"""
import argparse
import csv
import itertools
import os
import sys

import torch

HERE = os.path.dirname(os.path.abspath(__file__))

# the fixed settings, on top of BASE in tests/test_pert_sphere.py (deck.yaml has both)
EDITS = {"dynamics/precision": "float32", "dynamics/acoustic-filter": False, "integration/cfl": 1.2,
         "integration/implicit-scheme": 9, "integration/execution": "eager",
         "integration/implicit-precision": "auto", "scalar": {"nvar": 1, "names": ["tracer"]}}

# tracer patterns: z is the level (0 at the bottom, ghosts outside 0..n-1), n the number of levels
P2 = {"step_up": lambda z, n: (z < n / 2) * 1. + 1e-3, "step_down": lambda z, n: (z >= n / 2) * 1. + 1e-3,
      "alt": lambda z, n: (z % 2 == 0) * 1. + 1e-3, "alt2": lambda z, n: (z % 2 == 1) * 1. + 1e-3}
for q in range(8):
    P2[f"lev{q}"] = (lambda q: lambda z, n: (z == q) * 1. + 1e-3)(q)
    P2[f"hole{q}"] = (lambda q: lambda z, n: (z != q) * 1. + 1e-3)(q)
for K in range(40):
    P2[f"rnd{K}"] = (lambda K: lambda z, n: torch.where(
        torch.rand(n + 6, generator=torch.Generator().manual_seed(K), dtype=torch.float64) > .5, 1.001, .001))(K)

# the five lists of the scan: patterns, pulses in Pa, steps in s
A = ["alt", "alt2", "step_up", "step_down", "hole7", "lev6"]
L = [f"lev{i}" for i in range(8)] + [f"hole{i}" for i in range(8)]
LISTS = [(A, [5., 20., 50., 100.], [300., 1000., 2500., 5215.]),
         (A, [110., 125., 150., 200., 400.], [1500., 2500., 3500., 4500.]),
         (L, [90.], [3500., 4500.]),
         (L, [200.], [2500., 3500.]),
         (["alt", "step_up", "step_down", "hole2", "hole3", "hole5", "lev4", "rnd1", "rnd2", "rnd3"],
          [70., 150., 200.], [4000., 5215.])]


def all_cases():
    """(run, list, pattern, pulse, dt), run counting from 1; 340 runs, 336 of them distinct"""
    rows = [(i + 1, *c) for i, g in enumerate(LISTS) for c in itertools.product(*g)]
    return [(k + 1, *r) for k, r in enumerate(rows)]


def run(P, prof, pulse, dt, device):
    from snapy import kIDN, kIPR
    cfg = P.deck(**EDITS)
    cols = P.column_of({k: v for k, v in cfg.items() if k != "scalar"}, device)
    mesh = P.build(cfg, device)
    st = []
    for n, b in enumerate(mesh.blocks):
        c = cols[n][0].double()
        w = P.buf(b, "hydro.D").double().clone().zero_()
        w[kIDN] = c[0].view(1, 1, -1)
        w[kIPR] = c[1].view(1, 1, -1)
        if n == 1:
            P.interior(b, w[kIPR])[0, 2, 4] += pulse
        r = torch.ones_like(P.buf(b, "scalar.D").double())
        z = torch.arange(r.size(-1), dtype=torch.float64) - 3
        st.append({"hydro_w": w, "scalar_r": r * P2[prof](z, r.size(-1) - 6).to(r.device)})
    st, _ = mesh.initialize(st)
    g = slice(3, -3)
    I = lambda x: x[..., g, g, g].double()  # noqa: E731,E741
    V = torch.stack([I(b.module("coord").cell_volume()).expand(8, 8, 8) for b in mesh.blocks])
    S = lambda: torch.stack([I(v["scalar_s"])[0] for v in st])  # noqa: E731
    R = lambda: torch.stack([I(v["scalar_r"])[0] for v in st])  # noqa: E731
    s0 = S()
    start_max = float(R().max())
    mesh.set_cycle(1)
    sm = []
    for k in range(3):
        mesh.forward(st, dt, k)
        sm.append(float(R().min()))
    r3 = R()  # the state check_redo judges; a rejected step is restored by it
    redo = mesh.check_redo(st)
    s, r = S(), R()
    where = lambda x: [int(v) for v in torch.unravel_index(x.argmin(), x.shape)]  # noqa: E731
    out = {"redo": redo, "start_max": f"{start_max:.6g}", "stage1_min": f"{sm[0]:+.3e}",
           "stage2_min": f"{sm[1]:+.3e}", "stage3_min": f"{sm[2]:+.3e}", "stage3_min_level": where(r3)[3]}
    if redo == 0:
        p = where(r)
        out.update(lowest_scalar_r=f"{float(r.min()):+.4e}", panel=p[0], x3=p[1], x2=p[2], level=p[3],
                   negative_cells=int((r < 0).sum()),
                   mass_error=f"{float((s * V).sum() / (s0 * V).sum() - 1):+.1e}")
    return out


FIELDS = ["run", "list", "pattern", "pulse_Pa", "dt_s", "redo", "result", "lowest_scalar_r", "panel", "x3", "x2",
          "level", "negative_cells", "mass_error", "stage1_min", "stage2_min", "stage3_min",
          "stage3_min_level", "start_max", "error"]


def summary(rows, name):
    acc = [r for r in rows if r["result"] == "accepted"]
    rej = [r for r in rows if r["result"] == "rejected"]
    neg = [r for r in acc if float(r["lowest_scalar_r"]) < 0]
    print(f"{name}: runs {len(rows)}, accepted {len(acc)}, rejected {len(rej)}, "
          f"other {len(rows) - len(acc) - len(rej)}, accepted with a negative tracer {len(neg)}")
    if acc:
        lo = min(acc, key=lambda r: float(r["lowest_scalar_r"]))
        print(f"  lowest accepted scalar_r {lo['lowest_scalar_r']}: run {lo['run']}, {lo['pattern']}, "
              f"{lo['pulse_Pa']} Pa, {lo['dt_s']} s")


def compare(rows, ref):
    """list runs whose result differs, and the largest difference in the lowest scalar_r"""
    old = {r["run"]: r for r in ref}
    diff, worst = [], (0., None)
    for r in rows:
        o = old[r["run"]]
        assert (r["pattern"], float(r["pulse_Pa"]), float(r["dt_s"])) == (
            o["pattern"], float(o["pulse_Pa"]), float(o["dt_s"])), f"run {r['run']} is another case"
        if r["result"] != o["result"]:
            diff.append(r)
        elif r["result"] == "accepted":
            d = abs(float(r["lowest_scalar_r"]) - float(o["lowest_scalar_r"]))
            worst = max(worst, (d, r["run"]), key=lambda x: x[0])
    summary([old[r["run"]] for r in rows], "saved, same runs")
    print(f"compared {len(rows)} runs: {len(diff)} with another result, "
          f"largest change of the lowest scalar_r {worst[0]:.1e} (run {worst[1]})")
    for r in diff:
        print(f"  run {r['run']} {r['pattern']} {r['pulse_Pa']} Pa {r['dt_s']} s: saved "
              f"{old[r['run']]['result']}, now {r['result']}, stage-3 minimum {r['stage3_min']}, "
              f"starting maximum {r['start_max']} {r['error']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", default="cpu", choices=("cpu", "cuda"))
    ap.add_argument("--tests", default=os.path.join(HERE, "..", "..", "tests"),
                    help="the tests directory of the snapy checkout under test")
    ap.add_argument("--part", default="0/1", help="i/n: every n-th run starting at i, to split the scan")
    ap.add_argument("--runs", help="comma-separated run numbers, instead of all")
    ap.add_argument("--out", help="CSV to write")
    ap.add_argument("--reference", default=os.path.join(HERE, "results_ffd87671_cpu.csv"))
    ap.add_argument("--summarize", nargs="+", metavar="CSV", help="run nothing: count and compare these CSVs")
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    if a.summarize:
        rows = [r for f in a.summarize for r in csv.DictReader(open(f))]
        rows.sort(key=lambda r: int(r["run"]))
        summary(rows, "these runs")
        return compare(rows, list(csv.DictReader(open(a.reference))))
    if not a.out:
        ap.error("--out is required to run")
    torch.set_num_threads(a.threads)
    if a.device == "cuda" and not torch.cuda.is_available():
        sys.exit("no CUDA device")
    sys.path.insert(0, a.tests)
    import test_pert_sphere as P
    cases = all_cases()
    if a.runs:
        cases = [cases[int(k) - 1] for k in a.runs.split(",")]
    i, n = map(int, a.part.split("/"))
    rows = []
    with open(a.out, "w", newline="") as f:
        out = csv.DictWriter(f, FIELDS, restval="", lineterminator="\n")
        out.writeheader()
        for no, lst, prof, pulse, dt in cases[i::n]:
            row = dict.fromkeys(FIELDS, "")
            row.update(run=str(no), list=lst, pattern=prof, pulse_Pa=f"{pulse:g}", dt_s=f"{dt:g}")
            try:
                row.update(run_result := run(P, prof, pulse, dt, a.device))
                row["result"] = {0: "accepted", 1: "rejected"}.get(run_result["redo"], "stopped")
            except Exception as x:
                row.update(result="error", error=repr(x)[:200])
            out.writerow(row)
            f.flush()
            rows.append(row)
            print("\nRUN", *(row[k] for k in ("run", "pattern", "pulse_Pa", "dt_s", "result", "lowest_scalar_r",
                                              "stage3_min", "start_max", "error")), flush=True)
    summary(rows, "these runs")
    if os.path.exists(a.reference):
        compare(rows, list(csv.DictReader(open(a.reference))))


if __name__ == "__main__":
    main()
