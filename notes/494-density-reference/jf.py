"""#494: today's density reference against a jump-free one. One JSON line ("RES {...}") per run.
usage: jf.py key=value ...   keys: g Tl Th (K below/above; Tl=grad: linear 400 K bottom to 250 K top) yl yh (vapour below/above) V (m/s, negative down)
ct (closure 0/1) seed noise n (layers of dz) dz dt steps scheme (0 explicit, 1 column solve) key454 (0/1, only with a build that has #454) every
Needs the #494 script (first argument-free python block of the issue) as $ISSUE. The reference is chosen by SNAP_DIAG_WB (0 today, 5 jump-free)."""
import importlib.util, json, math, os, sys, tempfile, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", os.environ.get("ISSUE", "issue/repro.py")); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
A = dict(g="-10", Tl="250", Th="348", yl=".65", yh=".65", V="-40", ct="0", seed="0", noise="5e-5", n="384", dz="500", dt="0.3125", steps="80", scheme="0", key454="-1", every="0", ref="", case="")
for a in sys.argv[1:]: k, v = a.split("="); assert k in A, k; A[k] = v
F = lambda k: float(A[k]); N = lambda k: int(A[k]); g, n, dz, V, dt, steps = F("g"), N("n"), F("dz"), F("V"), F("dt"), N("steps"); h = n // 2
torch.set_num_threads(1); torch.set_grad_enabled(False); MU, RU = I.MU, I.RU
cfg = yaml.safe_load(I.DECK); cfg["geometry"]["cells"]["nx1"] = n; cfg["geometry"]["bounds"]["x1max"] = n * dz
cfg["forcing"]["const-gravity"]["grav1"] = g; cfg["integration"]["implicit-scheme"] = N("scheme")
if N("key454") >= 0: cfg["integration"]["vic-cancel-counterflow"] = bool(N("key454"))
for d in ("vertical", "horizontal") if N("ct") else (): cfg["dynamics"]["reconstruct"][d]["consistent-temperature"] = True
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f: yaml.safe_dump(cfg, f); f.flush(); mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
b = mesh.blocks[0]; b.to(torch.device("cpu")); sl = tuple(b.part((0, 0, 0), False)); eos = b.module("hydro.eos"); D = torch.float64
grad = A["Tl"] == "grad"; z = (torch.arange(n, dtype=D) + .5) * dz; prof = lambda x: 400. - 150. * x / (n * dz)
T0 = prof(z) if grad else torch.where(torch.arange(n) < h, F("Tl"), F("Th")).to(D) if not grad else None
w = torch.zeros(7, 1, 1, n, dtype=D); w[6] = F("yh"); w[6, ..., :h] = F("yl")
w[5] = (1 - w[6]) * (.15 * MU[1] / (.85 * MU[0] + .15 * MU[1])); R = (RU / MU * torch.stack((1 - w[5] - w[6], w[5], w[6]), -1)).sum(-1)[0, 0]
w[4] = 1e5; w[0] = w[4] / (R * T0)
if g:
    p = 1e5 * torch.exp(torch.cumsum(g * dz / (R * T0), 0)); w[4, 0, 0] = p; w[0, 0, 0] = p / (R * T0)
    w = snapy.balance_column(w, torch.full((n,), dz, dtype=D), -g, rtol=1e-12, max_iter=4000)[0]
w[1] = V
if N("seed"): w[1] += F("noise") * torch.randn(1, 1, n, dtype=D, generator=torch.Generator().manual_seed(N("seed")))
s = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (3, 3, 0, 0, 0, 0), mode="replicate")}])[0]
prim = lambda: eos.compute("U->W", (s[0]["hydro_u"].clone(),)); temp = lambda W: eos.compute("W->T", (W,))[sl[1:]][0, 0]
Ti = temp(prim()); m = slice(h - 16, h + 16) if (V and not grad) or A["yl"] != A["yh"] else slice(0, n)
if grad and V: m = slice(h - 16, h + 16)
lo, hi = (None, None) if grad else (min(F("Tl"), F("Th")), max(F("Tl"), F("Th"))); st, rec = "ok", []
for k in range(steps):
    mesh.set_cycle(k + 1)
    for stage in range(3): mesh.forward(s, dt, stage)
    if mesh.check_redo(s) or not bool(torch.isfinite(s[0]["hydro_u"]).all()): st = "redo or nonfinite"; break
    W = prim(); T = temp(W); v = W[1][sl[1:]][0, 0]
    e = float((T - prof(z - V * (k + 1) * dt))[m].abs().max()) if grad else max(float((T[m] - hi).max()), float((lo - T[m]).max()), 0.)
    rec.append((e, float((v - V).abs().max()), float((v - V)[m].abs().max())))
e = [r[0] for r in rec] or [math.nan]; u = [r[1] for r in rec] or [math.nan]; q = min(10, len(u) - 1)
sh = V * steps * dt / dz; ish = round(sh)
ref = torch.cat((T0[-ish:], T0[-1:].expand(-ish))) if ish < 0 else torch.cat((T0[:1].expand(ish), T0[:n - ish])) if ish else T0
print("RES " + json.dumps(dict(A, wb=os.environ.get("SNAP_DIAG_WB", "0"), act=os.environ.get("SNAP_DIAG_ACT", "0"), c=os.environ.get("SNAP_DIAG_C", "1"), status=st, done=len(rec), init_err=float((Ti - T0).abs().max()),
    peak=max(e), last=e[-1], umax=max(u), ulast=u[-1], near=max(r[2] for r in rec) if rec else math.nan, growth=(u[-1] / u[-1 - q]) ** (1 / q) if q and u[-1 - q] else None,
    l1=float((temp(prim()) - ref)[h - 16:h + 16].abs().mean()) if not grad and abs(sh - ish) < 1e-9 else None, build=snapy.__file__.split("/")[-3])))
