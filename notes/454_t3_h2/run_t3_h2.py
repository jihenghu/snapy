#!/usr/bin/env python
"""T3 of H2: the moving contact on 8 columns with the acoustic filter, on the design A prototype.

One run per call, CPU FP64. The settings are fixed: an option that repeats one is
accepted with the agreed value only. README.md gives the source of each setting.
A run with a floor that is not exempt is marked and is not a pass (F1-F3, rule-text-454.md:49-66 at cshsgy/snapy
272b87be6bb6137ce28731823648c3c8c08a05b5).

N = notes/454_net_flux_solve at jihenghu/snapy 3ab83656dab2479698166d341f8fc9bcfbdd134d
    T3: PART2.md:705, H2: PART2.md:775; recorded scripts: rule_k/cases.py, clos.py, two.py, filt.py

--rule sets the deck key integration/vic-net-flux, the source of the species and heat that the net flux carries through
a face. "Reversed": the net flux has the other sign than the explicit flux. All three are one build; the closure, the
limit on the net flux and the rest of the deck are the same. In rule_k/cases.py they are the environment variable RULE.

  rule  key value   ordinary faces             reversed and near-zero faces
  D     donor       the explicit flux's own    the donor cell's values
  P     flux-recon  the explicit flux's own    the reconstructed face state
  B     recon       the reconstructed state    the reconstructed face state

Source: prototype-plan-454-v2.md:98-104 at jihenghu/snapy bce276513c5b7e7e091d7e7ae89e55ce84e82fca; N PART2.md:112-114
and :129-134. rule-draft-454-v2.md:26 at bce27651: "The verdict of each line is D's while D is the working rule (O5);
P and B are reported beside it." So donor (D) decides T3 of H2; flux-recon (P) and recon (B) are reported beside it.

  python run_t3_h2.py --rule D --g=-10 --full --out DIR                the run of the test
  python run_t3_h2.py --rule D --g=-10 --full --filter off --out DIR   UNSCORED repeat, when: README.md, "Agreed readings"
  python run_t3_h2.py --rule D --g=-10 --steps 3 --out DIR             UNSCORED trial
exit: 0 all steps taken, not marked (pass or miss is in the output); 1 another snapy build, snapy holds other settings than asked, or any other error; 2 wrong options; 3 a step was rejected or a value is not finite, marked or not; 4 all steps taken, marked, not a pass
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform

import numpy as np
import torch
import yaml

PROTOTYPE = "f3ced0af4fbdfe593174af89bb7ae1f2b8123c47"
RULES = {"D": "donor", "P": "flux-recon", "B": "recon"}
GRAVITY = (-0.001, -10.0)
FIXED = {"dt": 1.25, "cfl": 1.2, "dx2": 1500.0, "columns": 8, "noise": 5.0e-5, "seed": 900}
LOWER, UPPER, WIND, T0, P0 = 0.65, 0.05, -40.0, 348.0, 1.0e5
LAYERS, DZ, STEPS, LIMIT, NG = 384, 500.0, 20, 0.3, 3
WINDOW = slice(LAYERS // 2 - 16, LAYERS // 2 + 16)  # N rule_k/cases.py:18

# the columns of snapy's floor record (EfStatus::floor_name) and F3's limit
FLOORS = ("nan", "density", "temperature", "species", "species_roundoff", "w_density", "w_pressure", "w_species",
          "forcing", "dry_clamp", "face_density", "face_pressure", "face_species", "species_clamp")
ROUND_OFF = 1e-13

# constants and formulas of N two.py:10 and :36-39, so that the error is the recorded one
RU = 8.314462618
MW = np.array([0.002016, 0.004002602, 0.018015])
R = RU / MW
CV = R * np.array([2.5, 1.5, 3.0])
GAS = [0, 5, 6]

DECK = """
reference-state: {Tref: 0., Pref: 100000.}
species:
- {name: H2, composition: {H: 2}, cv_R: 2.5, phase: gas}
- {name: He, composition: {He: 1}, cv_R: 1.5, phase: gas}
- {name: H2O, composition: {H: 2, O: 1}, cv_R: 3., phase: gas}
geometry:
  type: cartesian
  bounds: {x1min: 0., x1max: 192000., x2min: 0., x2max: 12000., x3min: 0., x3max: 1.}
  cells: {nx1: 384, nx2: 8, nx3: 1, nghost: 3}
distribute: {layout: slab, backend: gloo, nb2: 1, nb3: 1, blocks_per_process: 1}
dynamics:
  precision: float64
  acoustic-filter: true
  face-event-counts: true
  equation-of-state: {type: ideal-moist, density-floor: 1.e-10, pressure-floor: 1.e-10, limiter: true}
  reconstruct:
    vertical: {type: weno5, scale: true, shock: true, consistent-temperature: true, consistent-temperature-umin: 0.}
    horizontal: {type: weno5, scale: true, shock: true, consistent-temperature: true, consistent-temperature-umin: 0.}
  riemann-solver: {type: hllc}
boundary-condition:
  external: {x1-inner: reflecting, x1-outer: reflecting, x2-inner: periodic, x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
integration: {type: rk3, cfl: 1.2, implicit-scheme: 1, vic-net-flux: donor, nlim: -1, tlim: 1.e9, ncycle_out: 0, execution: eager}
forcing: {const-gravity: {grav1: -10.}}
outputs: []
"""


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def cons(w):
    r = np.stack((w[0] * (1 - w[5] - w[6]), w[0] * w[5], w[0] * w[6]))
    u = np.zeros_like(w)
    u[GAS] = r
    u[1:4] = w[0] * w[1:4]
    u[4] = np.tensordot(CV, r, 1) * (w[4] / np.tensordot(R, r, 1)) + 0.5 * w[0] * (w[1:4] ** 2).sum(0)
    return u


def prim(u):
    r = u[GAS]
    rho = r.sum(0)
    v = u[1:4] / rho
    T = (u[4] - 0.5 * rho * (v**2).sum(0)) / np.tensordot(CV, r, 1)
    return r, rho, v, T, T * np.tensordot(R, r, 1)


def error(u):
    """|T - 348 K| at a step's end: (32 layers at the start contact, all layers), over all columns."""
    d = abs(prim(u)[3] - T0)
    return float(d[:, WINDOW].max()), float(d.max())


def floor_marks(rec):
    """F2 and F3 for the accepted steps: one entry per floor type that acted. An entry that is not exempt marks the run.

    rec: snapy's run tables without their prefix "floor_"; [0] of a table is the accepted steps."""
    counts, steps, together, amounts = (np.asarray(rec[k])[0] for k in ("totals", "step_totals", "partial_totals", "amount_totals"))
    (mass, _, pressure_volume), accepted = rec["reference"], int(rec["attempts"][0])
    if counts.shape[1] != len(FLOORS):
        raise RuntimeError(f"the floor record has {counts.shape[1]} columns, {len(FLOORS)} are known")

    def one(names):  # (ratio to F3's scale, cells without that scale) of the largest sum in one cell or face over a step
        if names[0] in ("w_density", "w_pressure", "face_density", "face_pressure"):  # the own value before the floor
            row = steps[FLOORS.index(names[0])]
            return row[2], row[4]
        if names[0] == "face_species":  # the face's total density
            row = steps[FLOORS.index(names[0])]
            return row[1], row[3]
        return together[1], together[2]  # the partial densities of a cell, added up: its total density

    # F3's floor types; the whole that the run total is compared with, None for a face
    types = {("density", "species", "species_roundoff", "w_species"): mass, ("w_density",): mass, ("w_pressure",): pressure_volume,
             ("face_density",): None, ("face_pressure",): None, ("face_species",): None}
    types.update({(name,): "never exempt" for name in ("nan", "temperature", "forcing", "dry_clamp", "species_clamp")})
    found = []
    for names, whole in types.items():
        columns = [FLOORS.index(n) for n in names]
        acted = {FLOORS[c]: counts[:, c].tolist() for c in columns if counts[:, c].any()}
        if not acted:
            continue
        entry, why = {"type": " + ".join(acted), "cells_input_stage1_2_3": acted}, []
        if whole == "never exempt":
            why.append(whole)
        else:
            ratio, unscaled = one(names)
            entry["largest_cell_sum_over_scale"] = float(ratio)
            if unscaled != 0:
                why.append("size not recorded" if unscaled < 0 else f"no scale in {int(unscaled)} cells")
            elif not 0 < ratio <= ROUND_OFF:  # a counted floor has a size above zero
                why.append(f"{ratio:.3g} of the scale in one cell" if ratio > 0 else "size not recorded")
            if whole is not None:
                total = float(amounts[:, columns].sum() / whole) if whole > 0 else np.inf
                entry["run_total_over_initial"] = total
                if not 0 <= total <= ROUND_OFF * accepted:
                    why.append(f"run total {total:.3g} of the initial, {accepted} steps")
        entry.update(exempt=not why, why="; ".join(why))
        found.append(entry)
    return found


def start(g, noise):
    """Interior conserved state [7, nx2, nx1]: N clos.py:11-16, then T2's noise, N filt.py:13."""
    import snapy

    w = torch.zeros(7, 1, 1, LAYERS, dtype=torch.float64)
    w[6] = UPPER
    w[6, ..., : LAYERS // 2] = LOWER
    w[5] = (1 - w[6]) * (0.15 * MW[1] / (0.85 * MW[0] + 0.15 * MW[1]))
    Rg = (torch.from_numpy(R) * torch.stack((1 - w[5] - w[6], w[5], w[6]), -1)).sum(-1)[0, 0]
    p = P0 * torch.exp(torch.cumsum(g * DZ / (Rg * T0), 0))
    w[4, 0, 0], w[0, 0, 0] = p, p / (Rg * T0)
    w = snapy.balance_column(w, torch.full((LAYERS,), DZ, dtype=torch.float64), -g, rtol=1e-13, max_iter=2000)[0]
    w[1] = WIND
    u = np.repeat(cons(w[:, 0].numpy().copy()), FIXED["columns"], axis=1)
    if noise:  # first all of x1 [nx2, nx1], then all of x2; density times velocity at fixed total energy
        q = np.random.default_rng(FIXED["seed"]).standard_normal((2, FIXED["columns"], LAYERS))
        u[1:3] += FIXED["noise"] * q * u[GAS].sum(0)
    return u


def deck(rule, g, acoustic_filter):
    cfg = yaml.safe_load(DECK)
    cfg["geometry"]["cells"].update(nx1=LAYERS, nx2=FIXED["columns"])
    cfg["geometry"]["bounds"].update(x1max=LAYERS * DZ, x2max=FIXED["columns"] * FIXED["dx2"])
    cfg["integration"].update({"cfl": FIXED["cfl"], "vic-net-flux": RULES[rule]})
    cfg["dynamics"]["acoustic-filter"] = acoustic_filter
    cfg["forcing"]["const-gravity"]["grav1"] = g
    return cfg


def package():
    """Versions of the installed packages; refuses any snapy but a clean build of the prototype."""
    import snapy

    version = importlib.metadata.version("snapy")
    local = version.partition("+")[2]
    if len(local) < 8 or local != "g" + PROTOTYPE[: len(local) - 1]:
        raise SystemExit(f"refused: snapy {version} is not a clean build of the prototype {PROTOTYPE}")
    root = os.path.dirname(snapy.__file__)
    libs = {}
    for top, _, names in os.walk(root):
        libs.update({os.path.relpath(os.path.join(top, n), root): sha256(os.path.join(top, n)) for n in names if ".so" in n})
    return dict(prototype=PROTOTYPE, snapy=version, kintera=importlib.metadata.version("kintera"), torch=torch.__version__,
                numpy=np.__version__, python=platform.python_version(), snapy_libraries_sha256=libs)


def effective(block):
    """What snapy itself holds after reading the deck."""
    h, c = block.options.hydro(), block.options.coord()
    out = dict(cfl=block.options.intg().cfl(), face_event_counts=h.face_event_counts(), integrator=block.options.intg().type(), implicit_scheme=h.icorr().scheme(),
               net_flux=h.icorr().net_flux(), acoustic_filter=h.acoustic_filter(), precision=h.precision(), grav1=h.grav().grav1(),
               nx1=c.nx1(), nx2=c.nx2(), dx1_m=(c.x1max() - c.x1min()) / c.nx1(), dx2_m=(c.x2max() - c.x2min()) / c.nx2(), riemann=h.riemann().type())
    for name, r in (("vertical", h.recon1()), ("horizontal", h.recon23())):
        out[f"closure_{name}"] = [r.consistent_temperature(), r.consistent_temperature_umin()]
    return out


@torch.no_grad()
def run(args):
    pack = package()
    import snapy

    os.makedirs(args.out)  # never into an existing directory
    used = os.path.join(args.out, "deck-used.yaml")
    with open(used, "w") as f:
        yaml.safe_dump(deck(args.rule, args.g, args.filter == "on"), f, sort_keys=False)
    mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(used))
    block = mesh.blocks[0]
    got = effective(block)
    want = dict(cfl=FIXED["cfl"], face_event_counts=True, implicit_scheme=1, net_flux=RULES[args.rule], acoustic_filter=args.filter == "on", grav1=args.g, nx1=LAYERS,
                nx2=FIXED["columns"], dx1_m=DZ, dx2_m=FIXED["dx2"], closure_vertical=[True, 0.0], closure_horizontal=[True, 0.0])
    wrong = {k: (got[k], v) for k, v in want.items() if got[k] != v}
    if wrong:
        raise SystemExit(f"refused: snapy holds other settings than asked (held, asked): {wrong}")
    u0 = start(args.g, not args.no_noise)
    r, rho, v, _, p = prim(u0)
    sound = np.sqrt((1 + np.tensordot(R, r, 1) / np.tensordot(CV, r, 1)) * p / rho).max()
    w = torch.from_numpy(np.concatenate((rho[None], v, p[None], r[1:] / rho)))[:, None]
    state = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (NG, NG, NG, NG), mode="replicate")}])[0]
    cells, buf = tuple(block.part((0, 0, 0), False)), dict(block.named_buffers())
    get = lambda: state[0]["hydro_u"][cells][:, 0].numpy().copy()
    saved, stats, errors, ended = [get()], [], [], "all steps taken"
    asked, rejected = STEPS if args.full else args.steps, 0
    for step in range(1, asked + 1):  # the step is FIXED["dt"]; mesh.max_time_step is never called
        mesh.set_cycle(step)
        for stage in range(3):
            mesh.forward(state, FIXED["dt"], stage)
        stats.append(buf["hydro.icorr.net_flux_stats"].numpy().copy())
        redo = int(mesh.check_redo(state))
        if redo:
            ended, rejected = f"step {step} rejected (check_redo {redo})", 1
            break
        saved.append(get())
        if not np.isfinite(saved[-1]).all():
            ended = f"not finite after step {step}"
            break
        errors.append(error(saved[-1]))
    floors = {k: q.numpy().copy() for k, q in buf.items() if k.startswith("floor_") and k.endswith(("totals", "reference", "attempts"))}
    marks = floor_marks({k[6:]: q for k, q in floors.items()})
    marked = any(not e["exempt"] for e in marks)
    rejected_floors = {n: floors["floor_totals"][1, :, i].tolist() for i, n in enumerate(FLOORS) if floors["floor_totals"][1, :, i].any()}
    np.savez(os.path.join(args.out, "run.npz"), u=np.stack(saved), start_given=u0, net_flux_stats=np.stack(stats), error_K=np.array(errors).reshape(-1, 2), **floors)
    scored = args.full and args.filter == "on"
    if args.filter == "off":
        label = "UNSCORED: filter off, used only after a scored run misses its limit"
    elif not args.full:
        label = f"UNSCORED: short trial of {asked} steps"
    else:
        label = "full T3 run with the filter: " + ("decides T3 of H2" if args.rule == "D" else "reported beside donor (D), does not decide")
    if args.no_noise:
        label += "; TEST ONLY: no starting noise"
    speed = float(sound)
    meta = dict(label=label, ended=ended, steps_accepted=len(errors), steps_rejected=rejected, steps_asked=asked, rule=args.rule, net_flux=RULES[args.rule], decides=scored and args.rule == "D", g=args.g, filter=args.filter,
                fixed_settings=dict(FIXED, noise="none, test only" if args.no_noise else FIXED["noise"]),
                contact=dict(vapour_below=LOWER, vapour_above=UPPER, wind_m_s=WIND, temperature_K=T0, layers=LAYERS, error_layers=[WINDOW.start, WINDOW.stop]),
                marked=marked, floors_accepted_steps=marks, floors_rejected_attempts=rejected_floors,
                held_by_snapy=got, sound_speed_max_m_s=speed, acoustic_cfl_x2=speed * FIXED["dt"] / FIXED["dx2"], acoustic_cfl_x1=(speed + abs(WIND)) * FIXED["dt"] / DZ,
                packages=pack, threads=torch.get_num_threads(), script_sha256=sha256(__file__), deck_used_sha256=sha256(used), limit_K=LIMIT if scored else None)
    if scored:  # the peak over the ends of all steps, as N rule_k/cases.py:33
        complete = ended == "all steps taken"
        if not complete:
            result = "not completed: not a pass" + (", marked" if marked else "")
        elif marked:
            result = "marked: not a pass"
        else:
            result = "pass" if max(e[0] for e in errors) <= LIMIT else "miss"
        meta.update(peak_K=max((e[0] for e in errors), default=None), last_K=errors[-1][0] if complete else None,
                    peak_all_layers_K=max((e[1] for e in errors), default=None), result=result)
    with open(os.path.join(args.out, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(f"T3 of H2, {RULES[args.rule]} ({args.rule}), g {args.g:g}, filter {args.filter}: {label}\n"
          f"  step {FIXED['dt']} s set by this driver, configured cfl {got['cfl']}, x2 width {got['dx2_m']} m, noise {meta['fixed_settings']['noise']}, seed {FIXED['seed']}\n"
          f"  actual acoustic CFL in x2: {speed:.1f} x {FIXED['dt']} / {FIXED['dx2']:g} = {meta['acoustic_cfl_x2']:.4f}\n"
          f"  snapy {pack['snapy']}, kintera {pack['kintera']}, prototype {PROTOTYPE}\n"
          f"  {ended}: {len(errors)} accepted, {rejected} rejected")
    print("  floors in accepted steps: " + ("MARKED, not a pass (F2)" if marked else "exempt as round-off (F3)" if marks else "none"))
    for e in marks:
        print(f"    {e['type']}: {'exempt' if e['exempt'] else e['why']}; cells in the input and stages 1-3: {e['cells_input_stage1_2_3']}")
    if rejected_floors:
        print(f"  floors in the rejected attempt, not marking: {rejected_floors}")
    if scored:
        print(f"  peak {meta['peak_K']} K, last {meta['last_K']} K, limit {LIMIT} K: {meta['result']}")
    return 3 if ended != "all steps taken" else 4 if marked else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    p.add_argument("--rule", choices=RULES, required=True, help="face rule; all three are the same build with another value of integration/vic-net-flux")
    p.add_argument("--g", type=float, required=True, help="grav1, m/s2: -0.001 or -10")
    p.add_argument("--filter", choices=("on", "off"), default="on", help="off: UNSCORED, all else the same")
    p.add_argument("--full", action="store_true", help="the test's 20 steps, 25 s")
    p.add_argument("--steps", type=int, help="1 to 19 steps, UNSCORED")
    p.add_argument("--no-noise", action="store_true", help="TEST ONLY, with --steps")
    p.add_argument("--out", required=True, help="a new directory")
    for key, value in FIXED.items():
        p.add_argument("--" + key, type=type(value), default=value, help=f"fixed: {value}")
    args = p.parse_args()
    if args.g not in GRAVITY:
        p.error(f"--g {args.g:g}: T3 of H2 runs at g = -0.001 and -10 only")
    for key, value in FIXED.items():
        if getattr(args, key) != value:
            p.error(f"--{key} {getattr(args, key)}: fixed at {value} in T3 of H2")
    if args.full == (args.steps is not None):
        p.error("give either --full or --steps N")
    if args.steps is not None and not 1 <= args.steps < STEPS:
        p.error(f"--steps {args.steps}: a trial has 1 to {STEPS - 1} steps")
    if args.no_noise and args.full:
        p.error("--no-noise is for short trials only")
    if os.path.exists(args.out):
        p.error(f"--out {args.out} exists")
    torch.set_num_threads(1)
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
