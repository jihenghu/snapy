"""Unscored, main only. Per-stage budget of cloud_strip.py: FP64 sums against extended-precision sums.
python k1_budget.py cloud_strip.py out.npz cloud_strip.yaml --dt 300 --hours 40 --every 40 --out run.json"""
import sys
import numpy as np
import torch
drv, npz = sys.argv[1:3]
sys.argv = [drv] + sys.argv[3:]
LD = np.longdouble
assert np.finfo(LD).eps < 1e-18
NAMES = ["dry", "vapour", "cloud", "water", "mass", "m2", "E", "E+rho g z", "E+P"]
tot, scale, plain, seq, perm, trip = [], [], [], [], [], []
rng = np.random.default_rng(0)

def slope(q, x):  # three-point slope of main's centroid_slope_stencil, uniform or stretched
    d = np.empty_like(q)
    hm, hp = x[1:-1] - x[:-2], x[2:] - x[1:-1]
    d[..., 1:-1] = -hp / (hm * (hm + hp)) * q[..., :-2] + (hp - hm) / (hm * hp) * q[..., 1:-1] + hm / (hp * (hm + hp)) * q[..., 2:]
    a, b = x[1] - x[0], x[2] - x[1]
    d[..., 0] = -(2 * a + b) / (a * (a + b)) * q[..., 0] + (a + b) / (a * b) * q[..., 1] - a / ((a + b) * b) * q[..., 2]
    c, e = x[-2] - x[-3], x[-1] - x[-2]
    d[..., -1] = e / (c * (c + e)) * q[..., -3] - (c + e) / (c * e) * q[..., -2] + (c + 2 * e) / ((c + e) * e) * q[..., -1]
    return d

def cells(U, z, g, h, T):
    U = U.astype(T); z = z.astype(T); g = T(g); h = T(h)
    rho = U[0] + U[5] + U[6]
    ez = U[4] + rho * g * z
    return [U[0], U[5], U[6], U[5] + U[6], rho, U[2], U[4], ez, ez + g * h * h / 12 * slope(rho, z)]

n_call = 0
import pyharp
_o = pyharp.IntegratorOptions(); _o.type("rk3"); INTG = pyharp.Integrator(_o)
W = [(LD(0), LD(1), LD(1)), (LD(3) / 4, LD(1) / 4, LD(1) / 4), (LD(1) / 3, LD(2) / 3, LD(2) / 3)]
ring, last, upd, now = [], [None] * 3, [], [0] * 3

def update_error(U, stage, z, g, h):
    """Round-off of main's own stage update on the real stage states: FP64 integrator against 80 bit.
    The increment is the one of the same stage one step earlier, so it does not carry this stage's rounding."""
    if stage == 0:
        now[:] = [ring[-1], ring[-1], None]
    u0, u1 = now[0], now[1]
    w0, w1, w2 = W[stage]
    if last[stage] is not None:
        du = last[stage]
        a, b, d = (torch.from_numpy(x.copy()) for x in (u0, u1, du))
        out = INTG.forward(stage, a, b, d).numpy()
        ex = w0 * u0.astype(LD) + w1 * u1.astype(LD) + w2 * du.astype(LD)
        e = [c.sum() for c in cells_ld(out.astype(LD) - ex, z, g, h)]
        upd.append(e)
    else:
        upd.append([LD(0)] * len(NAMES))
    last[stage] = ((U.astype(LD) - w0 * u0.astype(LD) - w1 * u1.astype(LD)) / w2).astype(np.float64)
    now[1] = U.copy()

def cells_ld(D, z, g, h):
    return cells(D, z, g, h, LD)
def hook(v, stage):
    global n_call
    U = v["st"][0]["hydro_u"][v["sl"]].numpy()
    if U.shape[0] == 5:  # no water in the deck
        U = np.concatenate([U, np.zeros((2,) + U.shape[1:])])
    z, g, h = v["z"].numpy(), v["grav"], v["dz"]
    if ring:
        update_error(U, stage, z, g, h)
    if stage == 2 or not ring:
        ring[:] = [U.copy()]
    L = cells(U, z, g, h, LD)
    tot.append([c.sum() for c in L]); scale.append([float(np.abs(c).sum()) for c in L])
    if stage != 2:
        return
    F = cells(U, z, g, h, np.float64)
    plain.append([float(torch.from_numpy(c.copy()).sum()) for c in F])
    seq.append([float(np.cumsum(c.ravel())[-1]) for c in F])
    n_call += 1
    if n_call % 10 == 1:
        ref = tot[-1]
        perm.append([[float((LD(np.cumsum(rng.permutation(c.ravel()))[-1]) - r) / s) if s else 0.0
                      for _ in range(20)] for c, r, s in zip(F, ref, scale[-1])])
        u = v["st"][0]["hydro_u"]; e = v["eos"]
        u2 = e.compute("W->U", (e.compute("U->W", (u.clone(),)),))[v["sl"]].numpy()
        if u2.shape[0] == 5:
            u2 = np.concatenate([u2, np.zeros((2,) + u2.shape[1:])])
        trip.append([float((a.sum() - r) / s) if s else 0.0 for a, r, s in zip(cells(u2, z, g, h, LD), ref, scale[-1])])

src = open(drv).read()
A = "        for s in range(3):\n            mesh.forward(st, o.dt, s)\n"
B = "    limit, stop, t0 = 1e9, \"\", time.time()\n"
assert src.count(A) == 1 and src.count(B) == 1
src = src.replace(A, "        for s in range(3):\n            mesh.forward(st, o.dt, s)\n            hook(locals(), s)\n")
src = src.replace(B, B + "    hook(locals(), 2)\n")
try:
    exec(compile(src, "cloud_strip", "exec"))
except ZeroDivisionError:  # the last print divides by the water mass, 0 in the dry deck
    print("no water in the deck")
t = np.array(tot, dtype=LD)
np.savez(npz, names=NAMES, hi=t.astype(np.float64), lo=(t - t.astype(np.float64)).astype(np.float64),
         scale=np.array(scale), plain=np.array(plain), seq=np.array(seq), perm=np.array(perm), trip=np.array(trip), upd=np.array(upd, dtype=LD).astype(np.float64))
S, c = t[0::3], np.array(scale)[0::3]
print("largest change in one step, total change, largest error of an FP64 total (torch.sum, running sum, random order)")
for i, q in enumerate(NAMES):
    if c[:, i].min() > 0:
        d = (np.diff(S[:, i]) / c[:-1, i]).astype(float)
        e = [np.abs((np.array(a)[:, i] - S[:, i]) / c[:, i]).max() for a in (plain, seq)]
        print(f"{q:10s} {abs(d).max():8.1e} {d.sum():+9.1e}   {float(e[0]):8.1e} {float(e[1]):8.1e} {np.abs(np.array(perm)[:, i]).max():8.1e}")
print("round-off of the stage update per step (last stage + 2/3 second + 1/6 first), and the residual: mean, rms, largest")
n = len(S) - 1
for i, q in enumerate(NAMES):
    if c[:, i].min() > 0:
        u = np.array(upd)[:, i].reshape(-1, 3)[1:]
        for lab, x in (("update", (u[:, 2] + LD(2) / 3 * u[:, 1] + u[:, 0] / 6) / c[1:-1, i]), ("residual", np.diff(S[:, i]) / c[:-1, i])):
            x = x.astype(float)
            print(f"{q:10s} {lab:8s} {x.mean():+9.1e} {np.sqrt((x**2).mean()):8.1e} {abs(x).max():8.1e}")
