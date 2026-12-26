"""DRAFT, unscored. Driver of cloud_strip.yaml: fixed time step, cloud mass against time.

python cloud_strip.py cloud_strip.yaml --dt 600 --hours 120 --out run.json
"""
import argparse
import json
import math
import os
import tempfile
import time

import torch
import yaml

os.environ.setdefault("DEVICE", "cpu")
import snapy  # noqa: E402


def svp(t):
    """Saturation pressure in Pa, kintera's h2o_ideal."""
    beta, gamma = (24.845, 4.986009) if t > 273.16 else (22.98, 0.52)
    r = t / 273.16
    return 611.7 * math.exp((1 - 1 / r) * beta - gamma * math.log(r))


def column(z, p):
    """Hydrostatic column at the heights z: adiabatic, saturated above the cloud base, no cloud."""
    cfg = p["problem"]
    grav = -p["forcing"]["const-gravity"]["grav1"]
    R, md, mv = 8.31446, 1.5 * 1.008e-3 + 0.15 * 4.002602e-3, 18.015e-3
    t, lnp, x = cfg["Ts"], math.log(cfg["Ps"]), cfg["xH2O"]
    out, h, n = [], 0.0, 20
    for zc in z:
        dz = (zc - h) / n
        for _ in range(n):
            pres = math.exp(lnp)
            mu = (1 - x) * md + x * mv
            dlnp = -mu * grav / (R * t) * dz
            if t > cfg["Tmin"]:
                xs = svp(t) / pres
                lat = 3430.0 + (3.5 - 9.0) * t  # L/R from the deck's u0_R and cv_R
                if x >= xs * (1 - 1e-9):
                    grad = (1 + xs * lat / t) / (3.5 + xs * (lat / t) ** 2)
                else:
                    grad = 1 / 3.5
                t = max(t * math.exp(grad * dlnp), cfg["Tmin"])
            lnp += dlnp
            x = min(x, svp(t) / math.exp(lnp))
        h = zc
        out.append((math.exp(lnp), t, x * mv / ((1 - x) * md + x * mv)))
    return torch.tensor(out, dtype=torch.float64).T


def main():
    a = argparse.ArgumentParser()
    a.add_argument("deck")
    a.add_argument("--dt", type=float, required=True)
    a.add_argument("--hours", type=float, required=True)
    a.add_argument("--every", type=float, default=6.0, help="hours between records")
    a.add_argument("--width", type=float, help="x2 cell width in m, in place of the deck's")
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--round", type=float, default=0.0, help="relative noise on the seed wind")
    a.add_argument("--out", required=True)
    o = a.parse_args()
    torch.set_num_threads(1)
    cfg = yaml.safe_load(open(o.deck))
    if o.width:
        cfg["geometry"]["bounds"]["x2max"] = o.width * cfg["geometry"]["cells"]["nx2"]
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
        yaml.safe_dump(cfg, f)
        f.flush()
        mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
    b = mesh.blocks[0]
    b.to(torch.device("cpu"))
    eos = b.module("hydro.eos")
    sl = tuple(b.part((0, 0, 0), False))
    w = torch.zeros_like(dict(b.named_buffers())["hydro.D"])[sl].contiguous()
    nz, nx = w.shape[-1], w.shape[-2]
    H = cfg["geometry"]["bounds"]["x1max"]
    z = (torch.arange(nz, dtype=torch.float64) + 0.5) * H / nz
    pres, temp, qv = column(z.tolist(), cfg)
    w[4], w[5] = pres, qv
    w[0] = 1.0
    w[0] = eos.compute("W->T", (w,)) / temp
    grav = -cfg["forcing"]["const-gravity"]["grav1"]
    w = snapy.balance_column(w, torch.full((nz,), H / nz, dtype=torch.float64), grav)[0]
    g = torch.Generator().manual_seed(o.seed)
    ph = 2 * math.pi * (torch.arange(nx, dtype=torch.float64) + 0.5) / nx
    u = torch.zeros(nx, nz, dtype=torch.float64)
    for m in range(1, cfg["problem"]["modes"] + 1):
        for k in (1, 2, 3):
            r = torch.rand(2, generator=g, dtype=torch.float64)
            u += r[0] * (m * ph + 2 * math.pi * r[1]).cos()[:, None] * (k * math.pi * z / H).cos()
    u *= cfg["problem"]["wind"] / u.abs().max()
    if o.round:
        u *= 1 + o.round * (2 * torch.rand(u.shape, generator=g, dtype=torch.float64) - 1)
    w[2] = u
    pad = torch.nn.functional.pad(w, (3, 3, 3, 3, 0, 0), mode="replicate")
    st = mesh.initialize([{"hydro_w": pad}])[0]

    dz, rec = H / nz, []

    def record(t):
        U = st[0]["hydro_u"][sl]
        col = U.sum(-1).mean((-1, -2)) * dz  # kg/m2, and J/m2 with rho g z added below
        rho = U[0] + U[5] + U[6]
        W = eos.compute("U->W", (st[0]["hydro_u"],))
        T = eos.compute("W->T", (W,))[sl[1:]]
        rec.append(dict(hour=t / 3600, dry=float(col[0]), vapour=float(col[5]), cloud=float(col[6]),
                        energy=float(col[4]) + float((rho * grav * z).sum(-1).mean()) * dz, wmax=float(W[sl][1].abs().max()),
                        umax=float(W[sl][2].abs().max()),
                        cloud_min=float(U[6].min()), vapour_min=float(U[5].min()),
                        cloud_profile=(U[6].mean((0, 1)) * dz).tolist(),
                        vapour_profile=(U[5].mean((0, 1)) * dz).tolist(),
                        temp_profile=T.mean((0, 1)).tolist()))

    record(0.0)
    steps, every = round(o.hours * 3600 / o.dt), round(o.every * 3600 / o.dt)
    assert abs(steps * o.dt - o.hours * 3600) < 1e-6 and every >= 1
    limit, stop, t0 = 1e9, "", time.time()
    for n in range(1, steps + 1):
        mesh.set_cycle(n)
        limit = min(limit, float(mesh.max_time_step(st)))
        for s in range(3):
            mesh.forward(st, o.dt, s)
        redo = int(mesh.check_redo(st))
        if redo or not bool(st[0]["hydro_u"][sl].isfinite().all()):
            stop = f"step {n}: redo {redo}"
            break
        if n % every == 0:
            record(n * o.dt)
    wall = time.time() - t0
    res = dict(args=vars(o), steps=n, stopped=stop, wall=wall, cfl1_step=limit,
               pressure=pres.tolist(), records=rec)
    json.dump(res, open(o.out, "w"))
    e = rec[-1]
    q0, q1 = rec[0]["vapour"] + rec[0]["cloud"], e["vapour"] + e["cloud"]
    print(f"dt {o.dt} steps {n} {stop} wall {wall:.0f}s cfl1 step {limit:.1f} hour {e['hour']:.1f} "
          f"cloud {e['cloud']:.5f} kg/m2 water drift {(q1 - q0) / q0:.1e} wmax {e['wmax']:.3f} umax {e['umax']:.1f}")


if __name__ == "__main__":
    main()
