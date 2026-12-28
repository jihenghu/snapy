"""#494: today's density reference against density / reference pressure (R, density-over-reference-pressure), explicit scheme. One "RES {json}" line per run.
usage: jr.py key=value ...   key (0 today, 1 R) ct (closure) g Tl Th (K below/above the middle; or Tl= grad: linear, tanh: smooth step over 4 km, sine: 24 km waves
about 300 K, from Tb bottom to Tt top) yl yh (vapour below/above; yl= grad: linear .60 to .05, sine: about .30) V (m/s, negative down) seed noise n dz dt steps
q (layer width ratio, 1 = uniform) nx2 amp (2-D: height of the jump varies by amp layers over x2) nb1 nb2 (blocks) scheme key454 (needs a build with #454) device (cpu; cuda:0 moves blocks and start state there, NOT RUN YET)
Two processes: RANK, WORLD_SIZE, MASTER_ADDR, MASTER_PORT set and nb1=2; each saves its part. Needs the #494 script as $ISSUE."""
import importlib.util, json, math, os, sys, tempfile, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", os.environ.get("ISSUE", "issue/repro.py")); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
A = dict(case="", key="0", ct="0", g="-10", Tl="280", Th="330", Tb="500", Tt="200", yl=".30", yh=".30", V="-80", seed="0", noise="5e-5", n="384", dz="500", dt="0.3125",
         steps="80", q="1", nx2="1", amp="0", nb1="1", nb2="1", scheme="0", save="", key454="-1", device="cpu")
for a in sys.argv[1:]: k, v = a.split("="); assert k in A, k; A[k] = v
F = lambda k: float(A[k]); N = lambda k: int(A[k]); g, n, V, dt, steps, n2 = F("g"), N("n"), F("V"), F("dt"), N("steps"), N("nx2"); h = n // 2
torch.set_num_threads(1); torch.set_grad_enabled(False); MU, RU = I.MU, I.RU; D = torch.float64
q = F("q"); dx = F("dz") * q ** torch.arange(n, dtype=D); xf = torch.cat((torch.zeros(1, dtype=D), dx.cumsum(0))); z = (xf[1:] + xf[:-1]) / 2; top = float(xf[-1])
cfg = yaml.safe_load(I.DECK); G = cfg["geometry"]; G["cells"].update(nx1=n, nx2=n2); G["bounds"]["x1max"] = top
if n2 > 1: G["bounds"]["x2max"] = 500. * n2
if q != 1: G["cells"]["x1rat"] = q
cfg["forcing"]["const-gravity"]["grav1"] = g; cfg["integration"]["implicit-scheme"] = N("scheme"); nb1, nb2 = N("nb1"), N("nb2")
R1 = cfg["dynamics"]["reconstruct"]
if N("key"): R1["vertical"]["density-over-reference-pressure"] = True
if N("ct"): R1["vertical"]["consistent-temperature"] = R1["horizontal"]["consistent-temperature"] = True
if nb1 * nb2 > 1: cfg["distribute"] = dict(layout="cubed", backend="gloo", nb1=nb1, nb2=nb2, nb3=1, blocks_per_process=nb1 * nb2)
if N("key454") >= 0: cfg["integration"]["vic-cancel-counterflow"] = bool(N("key454"))
WS = int(os.environ.get("WORLD_SIZE", "1"))
if WS > 1: cfg["distribute"]["blocks_per_process"] = nb1 * nb2 // WS
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
    yaml.safe_dump(cfg, f); f.flush(); op = snapy.MeshOptions.from_yaml(f.name)
    if nb1 * nb2 > 1: op.blocks_per_process(nb1 * nb2 // WS)
    mesh = snapy.Mesh(op)
dev = torch.device(A["device"]); B = list(mesh.blocks); [b.to(dev) for b in B]
grad = A["Tl"] in ("grad", "tanh", "sine"); sine = A["Tl"] == "sine"; idx = torch.arange(n); w = torch.zeros(7, 1, n2, n, dtype=D); T0 = torch.zeros(n2, n, dtype=D)
rnd = torch.randn(1, 1, n, dtype=D, generator=torch.Generator().manual_seed(N("seed"))) * F("noise") if N("seed") else 0.
for j in range(n2):
    hj = h + round(F("amp") * math.sin(2 * math.pi * (j + .5) / n2)); c = torch.zeros(7, 1, 1, n, dtype=D)
    T = 300. + 30. * torch.sin(2 * math.pi * z / 24000.) if sine else F("Tb") + (F("Tt") - F("Tb")) * (.5 + .5 * torch.tanh((z - top / 2) / 2000.)) if A["Tl"] == "tanh" else F("Tb") + (F("Tt") - F("Tb")) * z / top if grad else torch.where(idx < hj, F("Tl"), F("Th")).to(D)
    c[6] = .60 - .55 * z / top if A["yl"] == "grad" else .30 + .10 * torch.cos(2 * math.pi * z / 24000.) if A["yl"] == "sine" else torch.where(idx < hj, F("yl"), F("yh")).to(D)
    c[5] = (1 - c[6]) * (.15 * MU[1] / (.85 * MU[0] + .15 * MU[1])); R = (RU / MU * torch.stack((1 - c[5] - c[6], c[5], c[6]), -1)).sum(-1)[0, 0]
    p = 1e5 * torch.exp(torch.cumsum(g * dx / (R * T), 0)); c[4, 0, 0] = p; c[0, 0, 0] = p / (R * T)
    if g: c = snapy.balance_column(c, dx.contiguous(), -g, rtol=1e-12, max_iter=6000, stretched=q != 1)[0]
    w[:, 0, j] = c[:, 0, 0]; T0[j] = T
w[1] = V + rnd; full = torch.nn.functional.pad(w, (3, 3, 0, 0, 0, 0), mode="replicate"); MV = []; wh = []
for b in B:
    s = tuple(b.part((0, 0, 0), False)); shp = dict(b.named_buffers())["hydro.D"].shape; co = b.module("coord")
    i0 = int((xf - float(co.buffer("x1f")[3])).abs().argmin()); j0 = round(float(co.buffer("x2v")[s[2]][0]) / 500. - .5) if n2 > 1 else 0
    wb = full[..., i0:i0 + shp[-1]]; jj = [(j0 + k - s[2].start) % n2 for k in range(shp[2])] if n2 > 1 else [0]
    if n2 > 1: assert s[2].start is not None
    MV.append({"hydro_w": wb[:, :, jj].contiguous().to(dev)}); wh.append((i0, j0, s))
MV = mesh.initialize(MV)[0]
def gather():
    W = torch.zeros(7, n2, n, dtype=D); T = torch.zeros(n2, n, dtype=D)
    for b, v, (i0, j0, s) in zip(B, MV, wh):
        e = b.module("hydro.eos"); P = e.compute("U->W", (v["hydro_u"].clone(),)); t = e.compute("W->T", (P,))[s[1:]][0].cpu(); P = P[s][:, 0].cpu()
        W[:, j0:j0 + t.shape[0], i0:i0 + t.shape[1]] = P; T[j0:j0 + t.shape[0], i0:i0 + t.shape[1]] = t
    return W, T
W0, Ti = gather(); m = slice(h - 16, h + 16) if (V or A["yl"] != A["yh"]) and not grad else slice(0, n); lo, hi = float(T0.min()), float(T0.max()); st, rec = "ok", []
for k in range(steps):
    mesh.set_cycle(k + 1)
    for stage in range(3): mesh.forward(MV, dt, stage)
    if mesh.check_redo(MV) or not all(bool(torch.isfinite(v["hydro_u"]).all()) for v in MV): st = "redo or nonfinite"; break
    W, T = gather(); v = W[1]
    e = float((T - T0)[:, m].abs().max()) if grad else max(float((T[:, m] - hi).max()), float((lo - T[:, m]).max()), 0.)
    rec.append((e, float((v - V).abs().max()), float((v - V)[:, m].abs().max())))
if A["save"]: torch.save(dict(w=W, T=T), A["save"] + (f".r{os.environ['RANK']}" if WS > 1 else ""))
if not rec: W, T = gather()
e = [r[0] for r in rec] or [math.nan]; u = [r[1] for r in rec] or [math.nan]
sm = {}
if sine:  # against the start profile moved by a whole number of layers, middle 64 km
    s = V * steps * dt / F("dz"); assert abs(s - round(s)) < 1e-9; s = round(s); c = slice(n // 3, n - n // 3); mv = lambda a: torch.roll(a, s, -1)
    for nm, a, b in (("T", T, Ti), ("rho", W[0], W0[0])): d = (a - mv(b))[..., c].abs(); sm[nm + "_l1"], sm[nm + "_max"] = float(d.mean()), float(d.max())
qt = [max(u[len(u) * i // 4:max(len(u) * (i + 1) // 4, len(u) * i // 4 + 1)] or [math.nan]) for i in range(4)]
A.pop("save"); A["device"] == "cpu" and A.pop("device"); print("RES " + json.dumps(dict(A, status=st, done=len(rec), init_err=float((Ti - T0).abs().max()), peak=max(e), last=e[-1], umax=max(u), uhalf=u[len(u) // 2], ulast=u[-1],
      near=max(r[2] for r in rec) if rec else math.nan, uq=qt, **sm, spread=float((T - T[:1]).abs().max()), build=snapy.__file__.split("/")[-3])))
