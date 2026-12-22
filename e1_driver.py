"""E1: advective Courant tolerance of snapy's RK3/WENO5 transport with frozen winds."""
import argparse, json, math, os, sys, tempfile, time
from pathlib import Path
import torch, yaml

G, NG = 1.4, 3                         # deck gamma, ghost cells
IN = (Ellipsis,) + (slice(NG, -NG),) * 3

p = argparse.ArgumentParser()
p.add_argument("--examples", required=True, help="snapy examples/ directory at 899c6d70")
p.add_argument("--state", help="A12 day-9 file state_d09.pt; omit for the synthetic smoke test")
p.add_argument("--device", default="cuda", choices=("cpu", "cuda"))
p.add_argument("--courant", type=float, nargs="+", default=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1])
p.add_argument("--leg-days", type=float, default=2.5)
p.add_argument("--wall-cap", type=float, default=900.0, help="seconds, from process start")
p.add_argument("--resolution", type=int, default=48)
p.add_argument("--levels", type=int, default=26)
p.add_argument("--synthetic-div", type=float, default=0.0, help="smoke test only: divergent wind, m/s")
p.add_argument("--keep-going", action="store_true", help="smoke test only: do not stop at the first failure")
p.add_argument("--out", default="e1.json")
a = p.parse_args()
T0 = time.perf_counter()
sys.path.insert(0, a.examples)
import snapy, jw06                     # noqa: E402
IDN, IPR, IV1, IV3 = snapy.kIDN, snapy.kIPR, snapy.kIV1, snapy.kIV3




def make():
    """The mesh of examples/jw06.py make(): same deck, plus a scalar block (implicit-scheme stays 0)."""
    os.environ.update(DEVICE=a.device, DEVICE_ID="0")
    cfg = yaml.safe_load((Path(a.examples) / "jw06.yaml").read_text())
    n = a.resolution
    cfg["geometry"]["bounds"]["x1min"] = jw06.A + jw06.bottom_height()
    cfg["geometry"]["cells"].update(nx1=a.levels, nx2=n, nx3=n)
    cfg["dynamics"].update({"precision": "float64", "anomaly": False, "perturbation-flux": False})
    cfg["integration"].update({"execution": "eager", "execution-strict": False})
    cfg.pop("forcing")                 # gravity's hydrostatic face states would undo the uniform pressure
    cfg["scalar"] = {"names": ["uniform", "bells", "narrow"],
                     "reconstruct": {"type": "weno5", "shock": False}, "riemann-solver": {"type": "upwind"}}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as deck:
        yaml.safe_dump(cfg, deck); deck.flush()
        opts = snapy.MeshOptions.from_yaml(deck.name)
        opts.blocks_per_process(6)
        opts.set_local_horizontal_cells(n, n)
        return snapy.Mesh(opts)


mesh = make()
for b in mesh.blocks:
    b.to(torch.device(a.device))
blocks, dev = mesh.blocks, torch.device(a.device)
eos = [b.module("hydro.eos") for b in blocks]
geo, w0, r0 = [], [], []
saved = torch.load(a.state, map_location=dev, weights_only=True) if a.state else None
for i, b in enumerate(blocks):
    c = b.module("coord")
    be, al = torch.meshgrid(c.buffer("x3v"), c.buffer("x2v"), indexing="ij")
    face = b.get_layout().loc_of(i)[2]
    lon, lat = snapy.coord.cs_ab_to_lonlat(snapy.coord.get_cs_face_name(face), al, be)
    X, Y, R = al.tan()[..., None], be.tan()[..., None], c.buffer("x1v")
    d2, da = 1 + X * X + Y * Y, (math.pi / 2) / a.resolution
    sth = (1 - (X * Y) ** 2 / ((1 + X * X) * (1 + Y * Y))).sqrt()
    # perpendicular widths, as widths() in A12's analyze_jw06.py
    geo.append(dict(w2=R * (1 + X * X) * (1 + Y * Y).sqrt() / d2 * da * sth,
                    w3=R * (1 + Y * Y) * (1 + X * X).sqrt() / d2 * da * sth,
                    dz=c.buffer("x1f").diff(), vol=c.cell_volume()))
    if saved:
        u = saved["states"][i]["hydro_u"].double()
        w = eos[i].compute("U->W", [u.clone(), torch.empty_like(u)]).clone()
    else:
        h = (R - jw06.A).clamp(jw06.bottom_height(), 30000)
        prs, rho, wind = jw06.initial_fields(lon[..., None], lat[..., None], h, True)
        wind = wind + (a.synthetic_div * (4 * lon).sin() * lat.cos() ** 2)[..., None]
        east = torch.zeros((3, *al.shape), dtype=torch.float64, device=dev); east[2] = 1
        snapy.coord.cs_sph_to_contra_(east, al, be, face)
        w = torch.zeros((5, *rho.shape), dtype=torch.float64, device=dev)
        w[IDN], w[IPR], w[IV1:IV3 + 1] = rho, prs, east[..., None] * wind
    w0.append(w)
    bell, narrow = torch.zeros_like(lon), torch.zeros_like(lon)
    for m in range(4):                 # cosine-squared bells at 45 N and 45 S, radius 20 degrees (judged) and 10 (recorded)
        for s in (1, -1):
            cosd = (s * math.sin(math.pi / 4) * lat.sin() + math.cos(math.pi / 4) * lat.cos()
                    * (lon - m * math.pi / 2).cos()).clamp(-1, 1)
            ang = cosd.acos()
            bell += torch.where(ang < math.pi / 9, (ang * 4.5).cos() ** 2, 0.0)
            narrow += torch.where(ang < math.pi / 18, (ang * 9).cos() ** 2, 0.0)
    r0.append(torch.stack([torch.ones_like(w[0]), bell[..., None].expand_as(w[0]), narrow[..., None].expand_as(w[0])]))


def fresh():
    st = [{"hydro_w": w.clone(), "scalar_r": r.clone()} for w, r in zip(w0, r0)]
    st, _ = mesh.initialize(st)
    return st


def freeze(st, sign):
    """Keep the transported density; put the wind back, with one uniform pressure so HLLC sees no sound."""
    for i, s in enumerate(st):
        w = w0[i].clone()
        w[IV1:IV3 + 1] *= sign
        w[IDN], w[IPR] = s["hydro_u"][IDN], 1.0e5
        s["hydro_u"].copy_(eos[i].compute("W->U", [w]))


def glob(fn, op):
    return op(torch.stack([fn(i) for i in range(len(blocks))]))


t_adv = glob(lambda i: torch.minimum((geo[i]["w2"] / w0[i][IV1 + 1].abs().clamp_min(1e-30))[IN].min(),
                                     (geo[i]["w3"] / w0[i][IV3].abs().clamp_min(1e-30))[IN].min()), torch.min).item()
t_ver = glob(lambda i: (geo[i]["dz"] / w0[i][IV1].abs().clamp_min(1e-30))[IN].min(), torch.min).item()
t_sum = glob(lambda i: (1 / (w0[i][IV1 + 1].abs() / geo[i]["w2"] + w0[i][IV3].abs() / geo[i]["w3"]
                             + w0[i][IV1].abs() / geo[i]["dz"]))[IN].min(), torch.min).item()
t_ac = glob(lambda i: torch.minimum(*[(geo[i][k] / (w0[i][v].abs() + (G * w0[i][IPR] / w0[i][IDN]).sqrt()))[IN].min()
                                      for k, v in (("w2", IV1 + 1), ("w3", IV3))]), torch.min).item()
res = dict(snapy=snapy.__version__, state=a.state and Path(a.state).name, t=saved and saved["t"], T_adv=t_adv, T_vert=t_ver,
           T_sum=t_sum, T_acoustic=t_ac, runs=[])
print(json.dumps(res), flush=True)


def sync():
    if a.device == "cuda":
        torch.cuda.synchronize()


def run(co):
    leg = a.leg_days * 86400
    n = math.ceil(leg / (co * t_adv) - 1e-9)
    dt = leg / n
    st = fresh()
    rho0 = [s["hydro_u"][IDN].clone() for s in st]
    m0 = [glob(lambda i: (geo[i]["vol"] * x(st[i]))[IN].sum(), torch.sum)
          for x in (lambda s: s["hydro_u"][IDN], lambda s: s["scalar_s"][1])]
    keep = torch.tensor([1e300, 1e300, -1e300, 0.0, 1e300, -1e300], dtype=torch.float64, device=dev)
    sync(); tic = time.perf_counter()
    done, why = 0, "ok"
    for k in range(2 * n):
        sign = 1.0 if k < n else -1.0
        if k in (0, n):
            freeze(st, sign)
        for stage in range(3):
            mesh.forward(st, dt, stage)
            freeze(st, sign)
        q = []
        for i, s in enumerate(st):
            rho = s["hydro_u"][IDN][IN]
            r = s["scalar_s"][IN] / rho
            q.append(torch.stack([rho.min(), r[1].min(), -r[1].max(), -(r[0] - 1).abs().max(),
                                  (rho / rho0[i][IN]).min(), -(rho / rho0[i][IN]).max()]))
        q = torch.stack(q).amin(0)     # signs make every entry a minimum
        q[[2, 3, 5]] *= -1
        keep = torch.stack([torch.minimum(keep[0], q[0]), torch.minimum(keep[1], q[1]), torch.maximum(keep[2], q[2]),
                            torch.maximum(keep[3], q[3]), torch.minimum(keep[4], q[4]), torch.maximum(keep[5], q[5])])
        done = k + 1
        if done % 10 == 0 or done == 2 * n:
            if not (keep.isfinite().all() and q.isfinite().all()) or keep[0] <= 0:
                why = "nonfinite or nonpositive density"; break
            if time.perf_counter() - T0 > a.wall_cap:
                why = "wall cap"; break
    sync(); wall = time.perf_counter() - tic

    def l2(x, ref):
        num = glob(lambda i: (geo[i]["vol"] * rho0[i] * (x(st[i]) - ref(i)) ** 2)[IN].sum(), torch.sum)
        den = glob(lambda i: (geo[i]["vol"] * rho0[i] * ref(i) ** 2)[IN].sum(), torch.sum)
        return (num / den).sqrt().item()
    m1 = [glob(lambda i: (geo[i]["vol"] * x(st[i]))[IN].sum(), torch.sum)
          for x in (lambda s: s["hydro_u"][IDN], lambda s: s["scalar_s"][1])]
    k = keep.tolist()
    return dict(courant=co, achieved=dt / t_adv, summed=dt / t_sum, acoustic=dt / t_ac, dt=dt, steps=2 * n, done=done, status=why,
                tracer_err=l2(lambda s: s["scalar_s"][1] / s["hydro_u"][IDN], lambda i: r0[i][1]),
                narrow_err=l2(lambda s: s["scalar_s"][2] / s["hydro_u"][IDN], lambda i: r0[i][2]),
                rho_err=l2(lambda s: s["hydro_u"][IDN], lambda i: rho0[i]),
                rho_min=k[0], r_min=k[1], r_max=k[2], uniform_dev=k[3], rho_ratio_min=k[4], rho_ratio_max=k[5],
                mass_drift=(m1[0] / m0[0] - 1).item(), tracer_drift=(m1[1] / m0[1] - 1).item(),
                wall=wall, sec_per_step=wall / done)


def judge(r, ref):
    """The limits fixed in the run sheet. Returns the list of failed checks."""
    bad = [] if r["status"] == "ok" else [r["status"]]
    if not r["rho_min"] > 0: bad.append("density")
    if not r["r_min"] >= -1e-12: bad.append("negative tracer")
    if not r["r_max"] <= 1.01: bad.append("overshoot")
    if not r["uniform_dev"] <= 1e-10: bad.append("uniform tracer")
    if not max(abs(r["mass_drift"]), abs(r["tracer_drift"])) <= 1e-10: bad.append("mass")
    if not r["rho_err"] <= 1.5 * ref["rho_err"]: bad.append("density error")
    if not r["tracer_err"] <= 1.5 * ref["tracer_err"]: bad.append("tracer error")
    return bad


for co in a.courant:
    if time.perf_counter() - T0 > a.wall_cap:
        break
    r = run(co)
    res["runs"].append(r)
    r["failed"] = ["NOT JUDGED: wall cap"] if r["status"] == "wall cap" else judge(r, res["runs"][0])
    r["err_ratio"] = r["tracer_err"] / res["runs"][0]["tracer_err"]
    res["process_seconds"] = time.perf_counter() - T0
    print(json.dumps(r), flush=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    if r["status"] == "wall cap" or (r["failed"] and not a.keep_going):
        break
    if co == a.courant[0] and not (0.2 <= r["rho_ratio_min"] and r["rho_ratio_max"] <= 5):
        print("REFERENCE INVALID: density left 0.2-5x; see the run sheet"); break
