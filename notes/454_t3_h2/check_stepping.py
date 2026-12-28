#!/usr/bin/env python
"""UNSCORED: continuous stepping of run_t3_h2.py against stepping with the state reloaded before every step or every stage.

The criterion is in RELOAD-CRITERIA.md, written before the first run. The error against 348 K is neither
computed nor printed. run_t3_h2.py is imported for its deck, start and formulas and is not changed.

  python check_stepping.py run DIR --g=-10 --filter on [--no-noise] [--every stage]     3 steps both ways; DIR: a new directory
  python check_stepping.py report TOP [DRIVER_TOP]                      TOP: the directories of the runs

What is reloaded, as load() of the recorded two.py:40-42: the interior hydro_u becomes primitives by the recorded
formula (two.py:39), is padded by 3 cells on each x1 and x2 side by copying the edge, and goes through mesh.initialize.
Different from the recorded script: there the column solve of design A runs outside snapy, and explicit() (two.py:45)
reloads before every STAGE (stage() at two.py:161, from the loop at :173). --every stage does that with the prototype's
own stage; without it the reload is before every STEP, as step() does for snapy's own solve (two.py:167-170).
"""
import argparse
import json
import os
import sys

import numpy as np
import torch

import run_t3_h2 as t3

STEPS, LIMIT_K = 3, 0.003


def load(mesh, u):
    r, rho, v, _, p = t3.prim(u)
    w = torch.from_numpy(np.concatenate((rho[None], v, p[None], r[1:] / rho)))[:, None]
    return mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (t3.NG,) * 4, mode="replicate")}])[0]


def first_state(mesh):
    return dict(mesh.blocks[0].named_buffers())["u0"]


@torch.no_grad()
def march(path, u0, reload, every="step"):
    import snapy

    mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(path))
    cells = tuple(mesh.blocks[0].part((0, 0, 0), False))
    state, saved, redo = load(mesh, u0), [], []
    get = lambda: state[0]["hydro_u"][cells][:, 0].numpy().copy()
    saved.append(get())
    for step in range(1, STEPS + 1):
        if reload and every == "step":
            state = load(mesh, u0 if step == 1 else saved[-1])
        mesh.set_cycle(1 if reload else step)
        for stage in range(3):
            if reload and every == "stage":
                kept = first_state(mesh).clone()
                state = load(mesh, get())
                assert stage == 0 or torch.equal(kept, first_state(mesh)), "the reload changed the copy of the step's start"
            mesh.forward(state, t3.FIXED["dt"], stage)
        redo.append(int(mesh.check_redo(state)))
        saved.append(get())
        if redo[-1] or not np.isfinite(saved[-1]).all():
            break
    return np.stack(saved), redo


def run(args):
    import yaml

    pack = t3.package()
    os.makedirs(args.dir)
    path = os.path.join(args.dir, "deck-used.yaml")
    with open(path, "w") as f:
        yaml.safe_dump(t3.deck("D", args.g, args.filter == "on"), f, sort_keys=False)
    u0, out, meta = t3.start(args.g, not args.no_noise), {}, dict(label="UNSCORED", g=args.g, filter=args.filter, reload_every=args.every, noise=not args.no_noise, packages=pack,
                                                                  driver_sha256=t3.sha256(t3.__file__), script_sha256=t3.sha256(__file__))
    for name, reload in (("continuous", False), ("reload", True)):
        out[name], meta["redo_" + name] = march(path, u0, reload, args.every)
    np.savez(os.path.join(args.dir, "states.npz"), **out)
    with open(os.path.join(args.dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)


def report(top, driver_top=None):
    get = lambda n: (dict(np.load(os.path.join(top, n, "states.npz"))), json.load(open(os.path.join(top, n, "meta.json"))))
    worst, valid = 0.0, True
    for g in ("g10", "g0.001"):
        for filt in ("off", "on"):
            z, m = get(f"{g}-{filt}")
            ok = all(m["redo_" + k] == [0] * STEPS and z[k].shape[0] == STEPS + 1 and np.isfinite(z[k]).all() for k in z)
            valid &= ok
            line = f"{g} filter {filt}: redo {m['redo_continuous']} {m['redo_reload']}, finite and complete {ok}"
            if ok:
                gap = np.stack([abs(t3.prim(a)[3] - t3.prim(b)[3]) for a, b in zip(z["continuous"], z["reload"])])[1:]
                worst = max(worst, gap.max())
                line += f"; |T(reload) - T(continuous)| at steps 1-3: {' '.join('%.3g' % q.max() for q in gap)} K; in layers {t3.WINDOW.start}-{t3.WINDOW.stop - 1}: {gap[:, :, t3.WINDOW].max():.3g} K; bitwise equal {np.array_equal(z['continuous'], z['reload'])}"
            print(line)
            if driver_top:
                d = np.load(os.path.join(driver_top, f"D-{g}-{filt}", "run.npz"))["u"]
                print("   control: continuous equals the driver's saved run bit for bit:", np.array_equal(d, z["continuous"]))
    print(f"largest {worst:.3g} K, limit {LIMIT_K} K:", ("negligible" if worst <= LIMIT_K else "ABOVE THE LIMIT") if valid else "a run is not valid")
    (a, ma), (b, mb) = get("nonoise-off"), get("nonoise-on")
    for k in ("continuous", "reload"):
        gap = abs(a[k] - b[k]).max() if a[k].shape == b[k].shape else float("nan")
        alike = all(np.array_equal(z[k], np.repeat(z[k][:, :, :1], z[k].shape[2], 2)) for z in (a, b))
        print(f"no noise, g10, {k}: redo {ma['redo_' + k]} {mb['redo_' + k]}, finite {bool(np.isfinite(a[k]).all() and np.isfinite(b[k]).all())}, filter off and on bitwise equal {np.array_equal(a[k], b[k])}, largest difference {gap:g}, columns equal {alike}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["report"]:
        report(*sys.argv[2:])
    else:
        p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
        p.add_argument("what", choices=("run",))
        p.add_argument("dir")
        p.add_argument("--g", type=float, choices=t3.GRAVITY, required=True)
        p.add_argument("--filter", choices=("on", "off"), required=True)
        p.add_argument("--no-noise", action="store_true")
        p.add_argument("--every", choices=("step", "stage"), default="step")
        torch.set_num_threads(1)
        run(p.parse_args())
