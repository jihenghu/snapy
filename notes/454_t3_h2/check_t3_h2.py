#!/usr/bin/env python
"""Unscored checks of run_t3_h2.py; the criteria are in TRIAL-CRITERIA.md.

  python check_t3_h2.py refusals TMP OTHER_BUILD     TMP: a new directory; OTHER_BUILD: a snapy that is not the prototype
  python check_t3_h2.py runs DIR TWO_PY CASES_PY     DIR: the trial directories; the recorded two.py and cases.py of N
  python check_t3_h2.py ends TMP                     TMP: a new directory; the end-of-run paths, on uniform gas
  python check_t3_h2.py floors TMP                   TMP: a new directory; F1-F3: real floor events on uniform gas, and made-up records

It prints no temperature error of a T3 case.
"""
import ast
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "run_t3_h2.py")
bad = 0


def report(name, ok, text=""):
    global bad
    bad += not ok
    print("ok  " if ok else "FAIL", name, text)


def refusals(tmp, other):
    os.makedirs(tmp)
    good = {"--rule": "D", "--g": "-10", "--steps": "3"}
    cases = [("g = 0", {"--g": "0"}, "--g 0"), ("another cfl", {"--cfl": "0.3"}, "--cfl"), ("another step", {"--dt": "0.3125"}, "--dt"),
             ("another width", {"--dx2": "800000"}, "--dx2"), ("one column", {"--columns": "1"}, "--columns"), ("another seed", {"--seed": "901"}, "--seed"),
             ("another noise", {"--noise": "0"}, "--noise"), ("unknown option", {"--limiter": "off"}, "--limiter"), ("shortened option", {"--filt": "off"}, "--filt"),
             ("unknown face rule", {"--rule": "K"}, "--rule"), ("no noise, full", {"--steps": None, "--full": "", "--no-noise": ""}, "--no-noise"),
             ("20 steps as a trial", {"--steps": "20"}, "--steps"), ("neither --full nor --steps", {"--steps": None}, "--full or --steps"),
             ("both --full and --steps", {"--full": ""}, "--full or --steps"), ("existing directory", {"--out": tmp}, "exists"), ("not the prototype", {}, "not a clean build")]
    for i, (name, change, word) in enumerate(cases):
        out = os.path.join(tmp, str(i))
        options = {**good, "--out": out, **change}
        argv = [k + ("=" + v if v else "") for k, v in options.items() if v is not None]
        env = dict(os.environ, **({"PYTHONPATH": other} if name == "not the prototype" else {}))
        r = subprocess.run([sys.executable, RUN, *argv], capture_output=True, text=True, env=env)
        last = (r.stderr.strip().splitlines() or [""])[-1]
        report(name, r.returncode != 0 and word in last and not os.path.exists(out), f"exit {r.returncode}: {last.replace(tmp, 'TMP')}")


def recorded(two, cases):
    """prim() and the constants of the recorded two.py, the window of the recorded cases.py, run as they are."""
    text = open(two).read()
    space = {"np": np}
    for line in text.splitlines():
        if line.startswith("RU="):
            exec(line, space)
    mesh = next(c for c in ast.parse(text).body if isinstance(c, ast.ClassDef) and c.name == "Mesh2")
    exec(ast.get_source_segment(text, next(f for f in mesh.body if getattr(f, "name", "") == "prim")), space)
    space["n"] = 384
    exec("w=" + open(cases).read().split("w=slice(")[1].split("\n")[0].join(("slice(", "")), space)
    return lambda u: space["prim"](None, u)[3] - 348.0, space["w"]


def runs(top, two, cases):
    load = lambda name: (dict(np.load(os.path.join(top, name, "run.npz"))), json.load(open(os.path.join(top, name, "meta.json"))))
    script = __import__("hashlib").sha256(open(RUN, "rb").read()).hexdigest()
    prim_T, window = recorded(two, cases)

    def sound(name, steps=3):
        z, m = load(name)
        ok = m["steps_accepted"] == steps and m["steps_rejected"] == 0 and all(np.isfinite(q).all() for k, q in z.items() if k != "floor_cell_totals")
        cell = z["floor_cell_totals"]  # its last two entries are the smallest scale among floored cells, inf where no floor acted
        ok &= np.isfinite(cell[..., :3]).all() and (np.isfinite(cell[..., 3:]).all(-1) | ((cell[..., :3] == 0).all(-1) & (z["floor_totals"] == 0))).all()
        ok &= "UNSCORED" in m["label"] and m["limit_K"] is None and "peak_K" not in m and m["script_sha256"] == script
        report(name, bool(ok), f"{m['steps_accepted']} accepted, {m['steps_rejected']} rejected, finite; acoustic CFL {m['acoustic_cfl_x2']:.4f}; floors acted {int(z['floor_totals'].sum())}; net_flux_stats {z['net_flux_stats'].sum(0).tolist()}")
        return z

    for g in ("g10", "g0.001"):
        on, off = sound(f"D-{g}-on"), sound(f"D-{g}-off")
        report(f"{g}: same start, on and off", np.array_equal(on["u"][0], off["u"][0]))
        report(f"{g}: on differs from off", not np.array_equal(on["u"][-1], off["u"][-1]),
               f"{int((on['u'][-1] != off['u'][-1]).sum())} of {on['u'][-1].size} values, most in rho v2 {abs(on['u'][-1] - off['u'][-1])[2].max():.1e} kg/m2/s")
        for rule in "PB":
            sound(f"{rule}-{g}-on")
        for z, name in ((on, "on"), (off, "off")):
            T = [abs(prim_T(q)) for q in z["u"][1:]]
            report(f"{g} {name}: error formula", all(t[:, window].max() == e[0] and t.max() == e[1] for t, e in zip(T, z["error_K"])), f"bit for bit, layers {window.start}-{window.stop - 1}")
    on, off = sound("nonoise-on"), sound("nonoise-off")
    gap = abs(on["u"] - off["u"])
    alike = all(np.array_equal(z["u"], np.repeat(z["u"][:, :, :1], z["u"].shape[2], 2)) for z in (on, off))
    print(f"info no noise: on and off bitwise equal {np.array_equal(on['u'], off['u'])}, largest difference {gap.max():g}; all columns equal {alike}")
    a, b = load("D-g10-on")[0], load("D-g10-on-again")[0]
    report("repeat", a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a), f"{len(a)} arrays bitwise equal")


def ends(tmp):
    """The end-of-run paths on gas of uniform composition, which is not a T3 case."""
    import run_t3_h2 as t

    os.makedirs(tmp)
    t.LOWER, t.STEPS = t.UPPER, 2
    for name, wind, code, word in (("complete", -40.0, 0, "pass"), ("stopped", -3000.0, 3, "not completed: not a pass")):
        t.WIND, out = wind, os.path.join(tmp, name)
        sys.argv = [RUN, "--rule", "D", "--g=-10", "--full", "--out", out]
        try:
            t.main()
        except SystemExit as e:
            m = json.load(open(os.path.join(out, "meta.json")))
            report(name, e.code == code and m["result"] == word, f"exit {e.code}, {m['ended']}, result '{m['result']}'")


def uniform_run(t, out, wrap=None):
    """One step of --full on uniform gas through the driver's main(); returns exit code and meta.json. Its output is kept in OUT.txt."""
    import contextlib
    import io

    import snapy

    real, text = snapy.Mesh, io.StringIO()
    sys.argv = [RUN, "--rule", "D", "--g=-10", "--full", "--out", out]
    if wrap:
        snapy.Mesh = lambda options: wrap(real(options))
    try:
        with contextlib.redirect_stdout(text):
            t.main()
    except SystemExit as e:
        code = e.code
    finally:
        snapy.Mesh = real
        with open(out + ".txt", "w") as f:
            f.write(text.getvalue())
    return code, json.load(open(os.path.join(out, "meta.json")))


class Deplete:
    """A mesh whose water in one cell is set to -depth times the cell's density after stage 1 of the first step."""

    def __init__(self, mesh, depth):
        self.mesh, self.depth, self.done = mesh, depth, False

    def __getattr__(self, name):
        return getattr(self.mesh, name)

    def forward(self, state, dt, stage):
        self.mesh.forward(state, dt, stage)
        if stage == 0 and not self.done:
            u = state[0]["hydro_u"][:, 0, 6, 200]
            u[6], self.done = -self.depth * (u[0] + u[5]), True


def floors(tmp):
    import torch

    import run_t3_h2 as t

    os.makedirs(tmp)
    t.STEPS, deck = 1, t.DECK
    # a pressure floor that only stage 1 or 2 falls below: found with the floor idle
    import yaml

    import snapy

    t.LOWER = t.UPPER
    path = os.path.join(tmp, "idle.yaml")
    with open(path, "w") as f:
        yaml.safe_dump(t.deck("D", -10.0, True), f, sort_keys=False)
    with torch.no_grad():
        mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(path))
        r, rho, v, _, p = t.prim(t.start(-10.0, True))
        w = torch.from_numpy(np.concatenate((rho[None], v, p[None], r[1:] / rho)))[:, None]
        state = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (t.NG,) * 4, mode="replicate")}])[0]
        cells = tuple(mesh.blocks[0].part((0, 0, 0), False))
        low, get = [], lambda: float(state[0]["hydro_w"][cells][4].min())
        for stage in range(3):
            mesh.forward(state, t.FIXED["dt"], stage)
            low.append(get())
        assert int(mesh.check_redo(state)) == 0
        low.append(get())
    at = int(np.argmin(low))
    rest = min(q for i, q in enumerate(low) if i != at)
    level = 0.5 * (low[at] + rest)
    assert at in (1, 2) and 1.001 * level < low[3], ("no dip in an early stage", low)  # check_redo rejects within 0.1 % of the floor

    def real(name, marked, wrap=None, floor=None):
        t.DECK = deck if floor is None else deck.replace("pressure-floor: 1.e-10", f"pressure-floor: {floor!r}")
        assert floor is None or t.DECK != deck
        out = os.path.join(tmp, name.replace(" ", "-"))
        code, m = uniform_run(t, out, wrap)
        t.DECK = deck
        z = np.load(os.path.join(out, "run.npz"))
        hits = {str(i): z["floor_totals"][0, :, i].tolist() for i in np.flatnonzero(z["floor_totals"][0].sum(0))}
        wanted = m["result"] == "marked: not a pass" if marked else m["result"] in ("pass", "miss")
        report("driver, " + name, bool(wanted and m["ended"] == "all steps taken" and m.get("marked") is marked and code == (4 if marked else 0) and (bool(hits) == (name != "no floor"))),
               f"accepted {m['steps_accepted']}, exit {code}, result '{m['result']}', record columns {hits}")

    real("no floor", False)
    real("pressure floor in an early stage", True, floor=level)
    real("round-off repair 1e-17", False, lambda mesh: Deplete(mesh, 1e-17))
    real("species repair 1.5e-13", True, lambda mesh: Deplete(mesh, 1.5e-13))

    # made-up records
    judge = getattr(t, "floor_marks", None)
    if judge is None:
        report("made-up records", False, "the driver has no marking function")
        return
    names, inf, nan = t.FLOORS, np.inf, np.nan

    def record(events, partial=(0.0, 0.0, 0), steps=10, kept=0):
        """events: name -> (largest sum, by density, by before, no density, no before, amount)"""
        q = dict(totals=np.zeros((2, 4, 14), int), step_totals=np.zeros((2, 14, 5)), partial_totals=np.zeros((2, 3)), amount_totals=np.zeros((2, 4, 14)),
                 reference=np.array([100.0, 1e8, 5e7]), attempts=np.array([steps, 0]))
        for name, e in events.items():
            i = names.index(name)
            q["totals"][kept, 2, i], q["step_totals"][kept, i], q["amount_totals"][kept, 2, i] = 1, e[:5], e[5]
        q["partial_totals"][kept] = partial
        return q

    def made(name, marked, *args, **kw):
        got = judge(record(*args, **kw))
        report("made-up, " + name, any(not e["exempt"] for e in got) is marked and all(e["exempt"] or e["why"] for e in got), "; ".join(f"{e['type']}: {'exempt' if e['exempt'] else e['why']}" for e in got) or "no floor")

    small, big = 0.9e-13, 1.1e-13
    for name in ("w_density", "face_density"):
        made(name + " 0.9e-13", False, {name: (small, small, small, 0, 0, 1e-12)})
        made(name + " 1.1e-13", True, {name: (big, big, big, 0, 0, 1e-12)})
    for name in ("w_pressure", "face_pressure"):
        made(name + " 0.9e-13", False, {name: (small, nan, small, 0, 0, 1e-6)})
        made(name + " 1.1e-13", True, {name: (big, nan, big, 0, 0, 1e-6)})
    made("face_species 0.9e-13 of the face's density, own value no scale", False, {"face_species": (small, small, inf, 0, 1, 1.0)})
    made("face_species 1.1e-13", True, {"face_species": (big, big, inf, 0, 1, 0.0)})
    made("species 0.9e-13", False, {"species_roundoff": (small, small, inf, 0, 1, 1e-12)}, (small, small, 0))
    made("two partial densities, together 1.2e-13", True, {"density": (6e-14, 6e-14, 1.0, 0, 0, 1e-12), "w_species": (6e-14, 6e-14, 1.0, 0, 0, 1e-12)}, (1.2e-13, 1.2e-13, 0))
    made("species, density no scale", True, {"species": (small, inf, inf, 1, 1, 1e-12)}, (small, inf, 1))
    made("species, size not recorded", True, {"species": (inf, inf, inf, -1, -1, 1e-12)}, (inf, inf, -1))
    made("counted, but no size", True, {"w_density": (0.0, 0.0, 0.0, 0, 0, 0.0)})
    made("w_pressure, own value no scale", True, {"w_pressure": (small, nan, inf, 0, 1, 0.0)})
    made("run total 0.9e-12 in 10 steps", False, {"w_density": (small, small, small, 0, 0, 0.9e-10)})
    made("run total 1.1e-12 in 10 steps", True, {"w_density": (small, small, small, 0, 0, 1.1e-10)})
    made("run total of two partial densities", True, {"density": (small, small, small, 0, 0, 0.6e-10), "species": (small, small, small, 0, 0, 0.6e-10)}, (small, small, 0))
    made("run total against pressure x volume", True, {"w_pressure": (small, nan, small, 0, 0, 5.5e-5)})
    for name in ("nan", "temperature", "forcing", "dry_clamp", "species_clamp"):
        made(name + ", never exempt", True, {name: (1e-20, 1e-20, 1e-20, 0, 0, 1e-20)})
    made("a rejected attempt's floor", False, {"temperature": (1.0, nan, 1.0, 0, 0, 1.0)}, kept=1)


if __name__ == "__main__":
    {"refusals": refusals, "runs": runs, "ends": ends, "floors": floors}[sys.argv[1]](*sys.argv[2:])
    print("ALL OK" if not bad else f"{bad} FAILED")
    raise SystemExit(bool(bad))
