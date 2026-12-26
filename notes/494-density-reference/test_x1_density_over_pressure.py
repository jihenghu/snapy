"""Proposed regression for snapy#494, uniform composition: a temperature jump carried through a column with gravity.

At uniform composition and wind, no cell may leave the range of the two starting temperatures. With the x1 density reference
built from each cell's own rho/p, the jump sits in the reference, passes the limiter unseen, and cells miss by 12-28 K.
Second check: a composition contact at rest must stay at rest (the property the reference protects).
Explicit scheme, CPU, FP64, about 10 s.    usage: python test_x1_temperature_jump.py [--without-key]
With the key density-over-reference-pressure by default; --without-key runs today's reference, which must fail.
"""
import sys
import tempfile

import torch
import yaml
import snapy

DECK = """
reference-state: {Tref: 0., Pref: 100000.}
species:
- {name: H2, composition: {H: 2}, cv_R: 2.5, phase: gas}
- {name: He, composition: {He: 1}, cv_R: 1.5, phase: gas}
- {name: H2O, composition: {H: 2, O: 1}, cv_R: 3., phase: gas}
geometry:
  type: cartesian
  bounds: {x1min: 0., x1max: 192000., x2min: 0., x2max: 6400000., x3min: 0., x3max: 1.}
  cells: {nx1: 384, nx2: 1, nx3: 1, nghost: 3}
distribute: {layout: slab, backend: gloo, nb2: 1, nb3: 1, blocks_per_process: 1}
dynamics:
  precision: float64
  equation-of-state: {type: ideal-moist, density-floor: 1.e-10, pressure-floor: 1.e-10, limiter: true}
  reconstruct:
    vertical: {type: weno5, scale: true, shock: true}
    horizontal: {type: weno5, scale: true, shock: true}
  riemann-solver: {type: hllc}
boundary-condition:
  external: {x1-inner: reflecting, x1-outer: reflecting, x2-inner: periodic, x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
integration: {type: rk3, cfl: 0.3, implicit-scheme: 0, nlim: -1, tlim: 1.e9, ncycle_out: 0, execution: eager}
forcing: {const-gravity: {grav1: 0.}}
outputs: []
"""
RU = 8.314462618
MU = torch.tensor([.002016, .004002602, .018015], dtype=torch.float64)
LIMIT_MOVING = 0.1  # K; 0.02 K measured with the key
LIMIT_REST = 0.02  # K and 1e-3 m/s after 320 steps


def run(g, t_low, t_high, y_low, y_high, wind, steps, n=384, dz=500., dt=.3125):
    cfg = yaml.safe_load(DECK)
    cfg["forcing"]["const-gravity"]["grav1"] = g
    if "--without-key" not in sys.argv:
        cfg["dynamics"]["reconstruct"]["vertical"]["density-over-reference-pressure"] = True
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
        yaml.safe_dump(cfg, f)
        f.flush()
        mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
    block = mesh.blocks[0]
    block.to(torch.device("cpu"))
    inner = tuple(block.part((0, 0, 0), False))
    eos = block.module("hydro.eos")
    h = n // 2
    t0 = torch.full((n,), t_high, dtype=torch.float64)
    t0[:h] = t_low
    w = torch.zeros(7, 1, 1, n, dtype=torch.float64)
    w[6] = y_high
    w[6, ..., :h] = y_low
    w[5] = (1 - w[6]) * (.15 * MU[1] / (.85 * MU[0] + .15 * MU[1]))
    r = (RU / MU * torch.stack((1 - w[5] - w[6], w[5], w[6]), -1)).sum(-1)[0, 0]
    p = 1e5 * torch.exp(torch.cumsum(g * dz / (r * t0), 0))
    w[4, 0, 0], w[0, 0, 0] = p, p / (r * t0)
    w = snapy.balance_column(w, torch.full((n,), dz, dtype=torch.float64), -g, rtol=1e-12, max_iter=4000)[0]
    w[1] = wind
    s = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (3, 3, 0, 0, 0, 0), mode="replicate")}])[0]
    peak = speed = 0.
    for k in range(steps):
        mesh.set_cycle(k + 1)
        for stage in range(3):
            mesh.forward(s, dt, stage)
        assert not mesh.check_redo(s)
        prim = eos.compute("U->W", (s[0]["hydro_u"].clone(),))
        t = eos.compute("W->T", (prim,))[inner[1:]][0, 0, h - 16:h + 16]
        assert bool(torch.isfinite(t).all())
        peak = max(peak, float((t - max(t_low, t_high)).max()), float((min(t_low, t_high) - t).max()))
        speed = float((prim[1][inner[1:]] - wind).abs().max())
    return peak, speed


def main():
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    bad = 0
    for g in (-10., -1e-3):
        for low, high in ((250., 348.), (348., 250.)):
            peak, _ = run(g, low, high, .65, .65, -40., 80)
            ok = peak <= LIMIT_MOVING
            bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} moving jump {low:g}/{high:g} K, g {g:g}: {peak:.4g} K (limit {LIMIT_MOVING})", flush=True)
    # a strong jump at a high speed; the column-mean form of this fix left 0.19 K here (rule 3)
    peak, _ = run(-10., 200., 500., .30, .30, -80., 80)
    ok = peak <= LIMIT_MOVING
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} moving jump 200/500 K at -80 m/s, g -10: {peak:.4g} K (limit {LIMIT_MOVING})", flush=True)
    peak, speed = run(-10., 348., 348., .80, .05, 0., 320)
    ok = peak <= LIMIT_REST and speed <= 1e-3
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} contact at rest: {peak:.4g} K, {speed:.3g} m/s (limits {LIMIT_REST}, 0.001)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
