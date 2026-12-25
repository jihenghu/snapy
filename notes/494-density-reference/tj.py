"""Moving temperature jump (#494 set-up otherwise): explicit, one JSON line. T0 below / T1 above, vapour ylo below / yhi above.
usage: tj.py g ct Tlo Thi ylo yhi [seed(0=no noise)] [steps] [dt] [n]"""
import importlib.util, json, os, sys, tempfile, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", "issue/repro.py"); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
a = sys.argv[1:] + ["0", "80", "0.3125", "384"][len(sys.argv) - 7:]
g, ct, Tl, Th, yl, yh, seed, steps, dt, n = float(a[0]), int(a[1]), *map(float, a[2:6]), int(a[6]), int(a[7]), float(a[8]), int(a[9]); dz, V = 192000. / n, -40.
torch.set_num_threads(1); torch.set_grad_enabled(False); MU, RU = I.MU, I.RU
cfg = yaml.safe_load(I.DECK); cfg["geometry"]["cells"]["nx1"] = n; cfg["forcing"]["const-gravity"]["grav1"] = g; cfg["integration"]["implicit-scheme"] = 0
for d in ("vertical", "horizontal") if ct else (): cfg["dynamics"]["reconstruct"][d]["consistent-temperature"] = True
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f: yaml.safe_dump(cfg, f); f.flush(); mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
b = mesh.blocks[0]; b.to(torch.device("cpu")); sl = tuple(b.part((0, 0, 0), False)); h = n // 2
w = torch.zeros(7, 1, 1, n, dtype=torch.float64); w[6] = yh; w[6, ..., :h] = yl; T0 = torch.full((n,), Th, dtype=torch.float64); T0[:h] = Tl
w[5] = (1 - w[6]) * (.15 * MU[1] / (.85 * MU[0] + .15 * MU[1])); R = (RU / MU * torch.stack((1 - w[5] - w[6], w[5], w[6]), -1)).sum(-1)[0, 0]
w[4] = 1e5; w[0] = w[4] / (R * T0)
if g:
    p = 1e5 * torch.exp(torch.cumsum(g * dz / (R * T0), 0)); w[4, 0, 0] = p; w[0, 0, 0] = p / (R * T0)
    w = snapy.balance_column(w, torch.full((n,), dz, dtype=torch.float64), -g, rtol=1e-13, max_iter=4000)[0]
w[1] = V
if seed: w[1] += 5e-5 * torch.randn(1, 1, n, dtype=torch.float64, generator=torch.Generator().manual_seed(seed))
s = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (3, 3, 0, 0, 0, 0), mode="replicate")}])[0]; eos = b.module("hydro.eos")
prim = lambda: eos.compute("U->W", (s[0]["hydro_u"].clone(),)); temp = lambda W: eos.compute("W->T", (W,))[sl[1:]][0, 0]
Ti = temp(prim()); m = slice(h - 16, h + 16); lo, hi = min(Tl, Th), max(Tl, Th); st, rec = "ok", []; p0 = prim()[4][sl[1:]][0, 0]
for k in range(steps):
    mesh.set_cycle(k + 1)
    for stage in range(3): mesh.forward(s, dt, stage)
    if mesh.check_redo(s) or not bool(torch.isfinite(s[0]["hydro_u"]).all()): st = "redo or nonfinite"; break
    W = prim(); T = temp(W)[m]; v = W[1][sl[1:]][0, 0][m]
    rec.append(((k + 1) * dt, float((T - hi).clamp(min=0).max()), float((lo - T).clamp(min=0).max()), float(v.min()), float(v.max()), float((W[4][sl[1:]][0, 0][m] / p0[m]).sub(1).abs().max())))
sh = -V * steps * dt / dz; ish = int(round(sh)); ref = torch.cat((T0[ish:], T0[-1:].expand(ish))) if ish else T0
e = [max(r[1], r[2]) for r in rec] or [float("nan")]
print("RES " + json.dumps(dict(g=g, ct=ct, Tl=Tl, Th=Th, yl=yl, yh=yh, seed=seed, wb=os.environ.get("SNAP_DIAG_WB", "0"), act=os.environ.get("SNAP_DIAG_ACT", "0"), n=n, dt=dt, steps=len(rec), status=st, init_err=float((Ti - T0).abs().max()),
    peak=max(e), last=e[-1], over=max(r[1] for r in rec), under=max(r[2] for r in rec), l1=float((temp(prim())[m] - ref[m]).abs().mean()) if abs(sh - ish) < 1e-9 else None, vmin=min(r[3] for r in rec), vmax=max(r[4] for r in rec), dp=max(r[5] for r in rec), series=[float(f"{x:.5g}") for x in e], T=[float(f"{x:.6f}") for x in temp(prim())[m]], snapy=snapy.__file__.split("/")[-3])))
