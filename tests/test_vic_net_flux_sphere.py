"""The net-flux column solve (integration/vic-net-flux donor) on a cubed sphere.

Derived in docs/notes/vic-net-flux-cubed-sphere-derivation.md. The reference here is a
dense solve of all five rows of a cell in covariant momentum and contravariant
velocity, in area and volume form. It shares nothing with the C++ solve, which
eliminates the two tangential rows in an orthonormal frame.

Six panels in one process, constant gravity, three gases, the closure on. The
explicit increment L and transfers A come from a twin with implicit-scheme 0:
its first stage gives L, without S, the metric source of the vertical transfers,

  S_t(F) = -m1(F) v_t / r,
  m1(F) = [(r_hi^2 - r^2) A_hi F_hi + (r^2 - r_lo^2) A_lo F_lo] / (2 r V)

usage: python test_vic_net_flux_sphere.py [test name ...]
"""

import sys

import numpy as np
import snapy
import torch
from test_vic_net_flux import begin, build, deck, message
from test_vic_net_flux_solve import CVR, MU, RK3, RU, T0, TRACE, balanced

G = 3  # ghost cells
R, CV = RU / MU, CVR * RU / MU
GAS = [0, 5, 6]
FILTER = {"dynamics__acoustic-filter": True}


def sphere_deck(n=16, nc=6, r0=1.0e6, dz=500.0, g=-10.0, scheme=9, cfl=0.3, **entries):
    return deck(**{
        "geometry__type": "gnomonic-equiangle",
        "geometry__bounds": {"x1min": r0, "x1max": r0 + n * dz, "x2min_pi": -0.25, "x2max_pi": 0.25, "x3min_pi": -0.25, "x3max_pi": 0.25},
        "geometry__cells": {"nx1": n, "nx2": nc, "nx3": nc, "nghost": G},
        "distribute": {"layout": "cubed-sphere", "nb2": 1, "nb3": 1, "blocks_per_process": 6, "verbose": False},
        "boundary-condition__external": {"x1-inner": "reflecting", "x1-outer": "reflecting", "x2-inner": "custom", "x2-outer": "custom", "x3-inner": "custom", "x3-outer": "custom"},
        "integration__implicit-scheme": scheme,
        "integration__cfl": cfl,
        "forcing__const-gravity__grav1": g,
    }, **entries)


class Sphere:
    """Six panels with the key on, and the explicit twin on request. Fields are
    [rows, panel, x3, x2, x1] without ghosts."""

    def __init__(self, twin=False, table=None, **kw):
        # table: the molar mass, cv/R, u0/R and phase (1 gas, 0 condensate) of the
        # deck's species, for decks other than H2, He, H2O
        cfg = sphere_deck(**kw)
        self.R, self.CV, self.u0 = R, CV, 0 * R
        if table is not None:
            mu, cvr, off, gas = np.array(table).T
            self.R, self.CV, self.u0 = RU / mu * gas, cvr * RU / mu, off * RU / mu
        self.gas = [0] + list(range(5, 4 + len(self.R)))
        self.cfg, self.g = cfg, cfg["forcing"]["const-gravity"]["grav1"]
        self.n, self.nc = cfg["geometry"]["cells"]["nx1"], cfg["geometry"]["cells"]["nx2"]
        self.mesh = build(cfg)
        if twin:
            cfg["integration"].update({"implicit-scheme": 0, "vic-net-flux": "off"})
            cfg["dynamics"]["acoustic-filter"] = False
            self.twin, self.ready = build(cfg), None
        self.cos = self.cells(self.mesh, "coord.cosine_cell_kj", radial=False)[0]
        rf = self.buffer(self.mesh, "coord.x1f")[0].cpu().numpy()[G:-G]
        self.rf, self.rc = rf, 0.5 * (rf[1:] + rf[:-1])
        self.h = np.diff(rf)
        self.A = rf**2  # per unit solid angle, as V
        self.V = self.h * (rf[1:] ** 2 + rf[1:] * rf[:-1] + rf[:-1] ** 2) / 3
        self.omega = self.cells(self.mesh, "coord.solid_angle_kj", radial=False)[0]
        self.W = self.potential_work()

    def potential_work(self):
        """The corrected potential energy's work of a density change: g <(r -
        r_c)^2> times the three-point slope, plus g (r_c - r) of the change."""
        n, x, h = self.n, self.rc, self.h
        s = np.zeros((n, n))
        for i in range(n):  # the parabola through three cells, its slope at i
            j = min(max(i, 1), n - 2)
            a, b, c = x[j - 1 : j + 2]
            s[i, j - 1 : j + 2] = (2 * x[i] - b - c) / ((a - b) * (a - c)), (2 * x[i] - a - c) / ((b - a) * (b - c)), (2 * x[i] - a - b) / ((c - a) * (c - b))
        vol = x * x * h + h**3 / 12
        off = x * h**3 / (6 * vol)
        var = (x * x * h**3 / 12 + h**5 / 80) / vol - off**2
        return self.g * (var[:, None] * s + np.diag(off))

    def buffer(self, mesh, name):
        return [dict(b.named_buffers())[name] for b in mesh.blocks]

    def cells(self, mesh, name, radial=True):
        return self.stack(self.buffer(mesh, name), radial)

    def stack(self, blocks, radial=True, faces=0):
        """The owned cells of every panel; faces=1 adds the last x1 face."""
        out = []
        for t in blocks:
            t = t[..., G : G + self.nc, G : G + self.nc, :]
            out.append((t[..., G : G + self.n + faces] if radial else t).cpu().numpy().copy())
        out = np.stack(out)
        return np.moveaxis(out, 0, -4) if out.ndim > 4 else out[None]

    def faces(self, mesh, name="hydro.F1"):
        return self.stack(self.buffer(mesh, name), faces=1)

    def lower(self, v):
        """Covariant from contravariant components, on unit basis vectors."""
        return np.stack((v[0] + self.cos * v[1], v[1] + self.cos * v[0]))

    def cons(self, w):
        y = np.concatenate((1 - w[5:].sum(0, keepdims=True), w[5:]))
        r = w[0] * y
        T = w[4] / np.tensordot(self.R, r, 1)
        u = np.zeros_like(w)
        low = self.lower(w[2:4])
        u[self.gas], u[1], u[2:4] = r, w[0] * w[1], w[0] * low
        u[4] = np.tensordot(self.CV, r, 1) * T + np.tensordot(self.u0, r, 1) + 0.5 * w[0] * (w[1] ** 2 + (w[2:4] * low).sum(0))
        return u

    def prim(self, u):
        """gas densities, velocity (contravariant), its covariant part, T, p"""
        r = u[self.gas]
        rho = r.sum(0)
        low = u[2:4] / rho
        s2 = 1 - self.cos**2
        v = np.stack((u[1] / rho, (low[0] - self.cos * low[1]) / s2, (low[1] - self.cos * low[0]) / s2))
        ke = 0.5 * (v[0] ** 2 + (v[1:] * low).sum(0))
        T = (u[4] - np.tensordot(self.u0, r, 1) - rho * ke) / np.tensordot(self.CV, r, 1)
        return r, v, low, T, T * np.tensordot(self.R, r, 1)

    def load(self, mesh, u):
        r, v, _, _, p = self.prim(u)
        rho = r.sum(0, keepdims=True)
        w = torch.from_numpy(np.concatenate((rho, v, p[None], r[1:] / rho)))
        pad = lambda t: torch.nn.functional.pad(t, (G,) * 6, mode="replicate")
        return begin(mesh, [{"hydro_w": pad(w[:, b])} for b in range(6)])

    def state(self, state, key="hydro_u"):
        return self.stack([s[key] for s in state])

    def source(self, F, low):
        """S(F): the metric source of net mass transfers F of the full step."""
        rf, rc = self.rf, self.rc
        m1 = ((rf[1:] ** 2 - rc**2) * self.A[1:] * F[..., 1:] + (rc**2 - rf[:-1] ** 2) * self.A[:-1] * F[..., :-1]) / (2 * rc * self.V)
        return -m1 * low / rc

    def explicit(self, state, dt):
        """L and the x1 transfers of the full step from the block's state, its
        ghost cells included. L is the twin's flux divergence with gravity
        written out, not a change of its state: the end of a stage would floor
        a state that the full step empties. Energies come without the species'
        offsets, as in the solve; whole() puts them back."""
        u = self.state(state)
        if not self.ready:
            self.ready = self.load(self.twin, u)
        copy = [{k: v.clone() if torch.is_tensor(v) else v for k, v in q.items()} for q in state]
        self.twin.forward(copy, dt, 0)
        F = self.faces(self.twin) * dt
        L = -dt * self.cells(self.twin, "hydro.D")
        rho, M = u[self.gas].sum(0), F[self.gas].sum(0)
        L[1] += dt * self.g * rho
        L[4] += self.g * ((self.rf[1:] - self.rc) * self.A[1:] * M[..., 1:] + (self.rc - self.rf[:-1]) * self.A[:-1] * M[..., :-1]) / self.V
        # the horizontal fluxes carry their own share of the potential energy
        L[4] -= (self.A[1:] * M[..., 1:] - self.A[:-1] * M[..., :-1]) / self.V @ self.W.T
        for q in (L, F):
            q[4] -= np.tensordot(self.u0, q[self.gas], 1)
        return L, F

    def whole(self, X):
        """An increment with the species' energy offsets in it again."""
        X = X.copy()
        X[4] += np.tensordot(self.u0, X[self.gas], 1)
        return X

    def eased(self, dt):
        """What the block's own horizontal fluxes add to L beyond the twin's
        (test_vic_net_flux_solve.Pair.eased), away from the panel edges."""
        add = 0.0
        for d, axis in ((2, -2), (3, -3)):
            flux = [a.narrow(axis, 0, x.size(axis)) * (x - y) for a, x, y in zip(self.buffer(self.mesh, f"coord.area{d}"), self.buffer(self.mesh, f"hydro.F{d}"), self.buffer(self.twin, f"hydro.F{d}"))]
            # faces one past the cells, where a field has them: a cell's upper face
            hi = [t.narrow(axis, 1, self.nc + 2 * G - 1) for t in flux]
            lo = [t.narrow(axis, 0, self.nc + 2 * G - 1) for t in flux]
            vol = [t.narrow(axis, 0, self.nc + 2 * G - 1) for t in self.buffer(self.mesh, "coord.volume")]
            add = add - dt * self.stack([(b - a) / v for a, b, v in zip(lo, hi, vol)])
        return add

    #### ---- the reference ---- ####

    def solve(self, u, L, F1, h, dt, where, area_form=False):
        """The increment and net transfers of the columns `where`; the others
        come back as nan."""
        X, F = np.full_like(L, np.nan), np.full_like(F1, np.nan)
        self.info = {"reversed": 0, "cut": 0, "cloud cut": 0}
        for c in where:
            at = (slice(None),) + tuple(c)
            X[at], F[at] = self.column(u[at], L[at], F1[at], self.cos[tuple(c)][0], h, dt, area_form)
        return X, F

    def column(self, u, L, F1, cos, h, dt, area_form):
        """Unknowns (drho, dm1, dm_2, dm_3, dp) of every cell, the tangential
        momenta covariant; no row is eliminated."""
        n, g, A, V, rf, rc, dz = self.n, self.g, self.A, self.V, self.rf, self.rc, self.h
        cp = self.CV + self.R
        r = u[self.gas]
        rho = r.sum(0)
        low = u[2:4] / rho
        v = u[1] / rho
        up = np.stack((low[0] - cos * low[1], low[1] - cos * low[0])) / (1 - cos**2)
        ke = 0.5 * (v**2 + (up * low).sum(0))
        T = (u[4] - self.u0 @ r - rho * ke) / (self.CV @ r)
        p, k = T * (self.R @ r), (self.R @ r) / (self.CV @ r)
        Z = np.sqrt((1 + k) * p * rho)
        H = cp @ r / rho * T + ke
        cn = T * (self.R[:, None] - k * self.CV[:, None])
        a, GA, At = F1[self.gas][:, 1:-1], F1[4][1:-1], F1[2:4][:, 1:-1]
        Am = a.sum(0)
        lo, hi = np.arange(n - 1), np.arange(1, n)
        ZL, ZR = Z[:-1], Z[1:]

        def walls(q):
            return np.pad(q, [(0, 0)] * (q.ndim - 1) + [(1, 1)])

        def div(q):  # q through the inner faces, per unit area
            f = walls(q)
            return (A[1:] * f[..., 1:] - A[:-1] * f[..., :-1]) / V

        def lift(q):
            f = walls(q)
            return g * ((rf[1:] - rc) * A[1:] * f[..., 1:] + (rc - rf[:-1]) * A[:-1] * f[..., :-1]) / V

        dA = np.where(Am > 0, lo, hi)
        d, tried = dA.copy(), []
        for _ in range(30):
            keep = (d == dA) & (abs(Am) > 1e-10 * h * (ZL + ZR))
            A0 = np.where(Am == 0, 1.0, Am)
            yf = np.where(keep, a / A0, r[:, d] / rho[d])
            Hf = np.where(keep, GA / A0, H[d])
            vf = np.where(keep, At / A0, low[:, d])
            A1 = np.where(d == dA, Am, Am * rho[d] / rho[dA])

            def net(x):
                dr, dm, dp = x[:, 0], x[:, 1], x[:, 4]
                dv = (dm - v * dr) / rho
                S = (ZL * dv[:, :-1] + ZR * dv[:, 1:] + dp[:, :-1] - dp[:, 1:]) / (ZL + ZR)
                ps = (ZR * dp[:, :-1] + ZL * dp[:, 1:] + ZL * ZR * (dv[:, :-1] - dv[:, 1:])) / (ZL + ZR)
                return A1 + h * rho[d] * S + h / dt * A1 * dr[:, d] / rho[d], ps, dv

            def balance(x):
                """The new (drho, dm1, dm_2, dm_3, dp) from the fluxes of x, for
                a stack of x of shape [vectors, 5, n]."""
                dr, dm, d2, d3, dp = np.moveaxis(x, 1, 0)
                F, ps, dv = net(x)
                ps = np.concatenate((dp[:, :1] - Z[0] * dv[:, :1], ps, dp[:, -1:] + Z[-1] * dv[:, -1:]), 1)
                force = (A[1:] * ps[:, 1:] - A[:-1] * ps[:, :-1]) / V if area_form else np.diff(ps) / dz
                m = L[1] - div(v[d] * (F - A1) + h / dt * A1 * dv[:, d]) - h * force + h * g * dr
                each = F[:, None]
                mt = L[2:4] - div(vf * each - At)
                E = L[4] - div(Hf * F - GA) + lift(F - Am) + (dr - L[self.gas].sum(0)) @ self.W.T
                pr = k * (E - v * dm - up[0] * d2 - up[1] * d3 + ke * dr) + (cn * (L[self.gas] - div(yf * each - a))).sum(1)
                return np.stack((L[self.gas].sum(0) - div(F - Am), m, mt[:, 0], mt[:, 1], pr), 1)

            size = np.concatenate((rho, Z, Z, Z, p))
            rhs = balance(np.zeros((1, 5, n))).reshape(-1)
            units = balance(np.diag(size).reshape(-1, 5, n)).reshape(5 * n, -1)
            M = np.eye(5 * n) - ((units - rhs) / size).T
            x = (np.linalg.solve(M, rhs / size) * size).reshape(1, 5, n)
            F = net(x)[0][0]
            new = np.where(F > 0, lo, hi)
            if (new == d).all() or any((new == t).all() for t in tried):
                break
            tried.append(d)
            d = new
        self.info["reversed"] += int((d != dA).sum())

        # one factor per donor cell and gas; what stays keeps its donor's state
        Fn, full = yf * F, walls(yf * F)
        held = np.maximum(r + L[self.gas] + div(a), 0)
        go = (A[1:] * np.maximum(full[:, 1:], 0) + A[:-1] * np.maximum(-full[:, :-1], 0)) / V
        th = np.where(go > held, held / np.where(go > 0, go, 1), 1.0)
        self.info["cut"] += int((go > held).sum())
        self.info["cloud cut"] += int((go > held)[self.R == 0].sum())
        dn = np.where(Fn > 0, lo, hi)
        stay = (1 - np.take_along_axis(th, dn, 1)) * Fn
        Fn = Fn - stay
        Gn = Hf * F - (stay * (cp[:, None] * T[dn] + ke[dn])).sum(0)
        Mt = vf * F - (stay * low[:, dn]).sum(1)

        X, N = L.copy(), F1.copy()
        X[self.gas] = L[self.gas] - div(Fn - a)
        X[1] = x[0, 1] + div((stay * v[dn]).sum(0))
        X[2:4] = L[2:4] - div(Mt - At)
        X[4] = L[4] - div(Gn - GA) + lift(F - stay.sum(0) - Am) + self.W @ (X[self.gas] - L[self.gas]).sum(0)
        N[np.ix_(self.gas, range(1, n))] = Fn
        N[2:4, 1:-1], N[4, 1:-1] = Mt, Gn
        return X, N

    def filtered(self, u, X, cfl):
        """The acoustic filter's change of the increment X, for columns four or
        more from a panel edge: momentum is exchanged as a Cartesian vector."""
        r, v, low, T, _ = self.prim(u)
        rho = r.sum(0)
        y = r / rho
        C, Rg = np.tensordot(self.CV, y, 1), np.tensordot(self.R, y, 1)
        d = X[self.gas]
        dr, cpT = d.sum(0), (C + Rg) * T
        K = 0.5 * (v[0] ** 2 + (v[1:] * low).sum(0))
        comp = T * (C / Rg * np.tensordot(self.R, d, 1) - np.tensordot(self.CV, d, 1))
        q = (X[4] - (v * X[1:4]).sum(0) + K * dr + comp) / cpT
        # a share below TRACE (a residue at a cloud's edge) must not close the donor
        # (docs/user_guide/acoustic_filter.rst); dry gas has no such floor
        least = np.where(np.arange(len(y)) > 0, TRACE, 0.0).reshape(-1, 1, 1, 1, 1)
        held = np.minimum(rho, np.where(y > 0, rho + d / np.where(y > 0, np.maximum(y, least), 1), rho).min(0)).clip(0)
        # such a species gives only what is left of it. The mass moved stays the
        # same: dry gas takes the rest, the energy offset is that of the full shares
        full = y
        y = np.where((y < least) & (d < 0), np.maximum(0, y + d / rho), y)
        y[0] += (full - y)[1:].sum(0)
        H = cpT + K + np.tensordot(self.u0, full - y, 1)
        # radial, x2 and x3 unit vectors in the panel's own Cartesian frame
        a = (np.arange(self.nc) + 0.5) / self.nc * np.pi / 2 - np.pi / 4
        x, z = np.tan(a)[None, :], np.tan(a)[:, None]
        one, no = np.ones((self.nc, self.nc)), np.zeros((self.nc, self.nc))
        unit = lambda *e: np.stack(e) / np.sqrt(sum(c**2 for c in e))
        up = np.stack((one, x * one, z * one)) / (1 + x**2 + z**2)
        basis = np.stack((unit(*up), unit(*(np.stack((no, one, no)) - x * up)), unit(*(np.stack((no, no, one)) - z * up))))
        vec = np.einsum("ipkjn,ickj->cpkjn", v, basis)
        vol = self.omega * self.V
        strength = (1 - (0.7 / cfl) ** 2) / (1 - (0.7 / 1.8) ** 2)
        near = [(1, -2), (-1, -2), (1, -3), (-1, -3)]
        q0 = q
        share = [np.minimum(vol, np.roll(vol, -s, ax)) / vol for s, ax in near]
        for _ in range(3):
            q = q0 + q + 9 / 64 * sum(part * (np.roll(q, -s, ax) - q) for part, (s, ax) in zip(share, near))
        out, push = np.zeros_like(X), 0.0
        for part, (s, ax) in zip(share, near):
            j = lambda f: np.roll(f, -s, ax)
            f = strength * 0.9 * 9 / 64 * part * np.clip(j(q) - q, -held, j(held))
            out[self.gas] += f * np.where(f > 0, j(y), y)
            push = push + 0.5 * f * (vec + j(vec))
            out[4] += f * np.where(f > 0, j(H), H)
        out[1:4] = np.einsum("cpkjn,ickj->ipkjn", push, basis)
        return out

    def size(self, u):
        r, _, _, _, p = self.prim(u)
        s = np.ones(len(u)) * r.sum(0).max()
        s[1:4] = np.sqrt(1.5 * p * r.sum(0)).max()
        s[4] = abs(u[4]).max()
        return s[:, None, None, None, None]

    def totals(self, u):
        """Mass of each species and E + P over the sphere, and their scales."""
        rho = u[self.gas].sum(0)
        E = u[4] - self.g * (self.rc - self.rf[0]) * rho - rho @ self.W.T
        vol = self.omega * self.V
        return np.array([(vol * q).sum() for q in (*u[self.gas], E)]), np.array([(vol * abs(q)).sum() for q in (*u[self.gas], u[4])])


def atmosphere(s, wind=0.0, spin=0.0, shear=0.0, noise=0.0, seed=1, lower=0.8, upper=0.05):
    """An isothermal vapour contact, the same in every column, in solid-body
    rotation about the polar axis: spin [m/s] at the equator, plus shear [m/s]
    from the bottom to the top. Noise [m/s] in all three components."""
    n = s.n
    w = np.zeros((7, 6, s.nc, s.nc, n))
    w[6] = upper
    w[6, ..., : n // 2] = lower
    w[5] = (1 - w[6]) * 0.2595
    y = np.concatenate((1 - w[5:].sum(0, keepdims=True), w[5:]))
    Rm = np.tensordot(R, y, 1)
    w[4] = 1.0e5 * np.exp(np.cumsum(s.g * s.h / (Rm * T0), -1))
    w[0] = w[4] / (Rm * T0)
    w = balanced(w, s.h, s.g)
    rng = np.random.default_rng(seed)
    east = s.stack(s.buffer(s.mesh, "coord.aam_k_c"), radial=False)[1:]
    w[2:4] = east * (spin + shear * np.arange(n) / (n - 1))
    w[1] = wind
    w[1:4] += noise * rng.standard_normal(w[1:4].shape)
    w[0] *= 1 + 1e-5 * noise * rng.standard_normal(w[0].shape)
    return s.cons(w)


def some_columns(nc):
    """On every panel a corner, an edge, one near the centre and one between."""
    return [(b, k, j) for b in range(6) for k, j in ((0, 0), (nc - 1, 0), (0, nc // 2), (nc // 2, nc // 2), (1, nc - 2))]


def run(s, state, dt, steps):
    for _ in range(steps):
        s.mesh.set_cycle(1)
        for stage in range(3):
            s.mesh.forward(state, dt, stage)
        assert int(s.mesh.check_redo(state)) == 0


def test_matches_five_rows():
    """Each of the three stages in columns at corners, edges and centres, to
    1e-11 of the state's scale. The same solve with the pressure in area form,
    which pushes on a uniform pressure change, must miss by far more."""
    cases = {
        "wind and noise": ({}, {"noise": 15.0, "spin": 60.0, "wind": 10.0}, 40.0, "reversed"),
        "shear, scheme 1": ({"scheme": 1}, {"noise": 5.0, "spin": -50.0, "shear": 200.0}, 40.0, "reversed"),
        "small radius": ({"r0": 1.0e5}, {"noise": 5.0, "spin": 60.0, "wind": -20.0}, 4.0, "reversed"),
        "no gravity": ({"g": 0.0}, {"noise": 15.0, "wind": 10.0, "spin": 50.0}, 40.0, "reversed"),
        "outflow cut": ({"n": 96}, {"wind": 100.0, "upper": 0.0, "noise": 2.0, "spin": 50.0, "shear": 100.0}, 16.0, "cut"),
    }
    for name, (kw, start, dt, shows) in cases.items():
        s = Sphere(twin=True, **kw)
        state = s.load(s.mesh, atmosphere(s, **start))
        u = s.state(state)
        worst, control, seen, metric = 0.0, 0.0, 0, 0.0
        pick = some_columns(s.nc)[:: 1 if s.n < 96 else 4]  # still every kind of column and every panel
        for stage, (w0, w1, w2) in enumerate(RK3):
            b = s.state(state)
            L, F1 = s.explicit(state, dt)
            s.mesh.forward(state, dt, stage)
            got = s.state(state)
            low = s.prim(b)[2]
            for area_form in (False, True) if stage == 0 else (False,):
                X, N = s.solve(b, L, F1, w2 * dt, dt, pick, area_form)
                S = s.source(N[GAS].sum(0), low)
                X[2:4] += S
                miss = np.nanmax(abs(got - (w0 * u + w1 * b + w2 * X)) / s.size(u))
                if area_form:
                    control = miss
                    continue
                worst, seen = max(worst, miss), seen + s.info[shows]
                metric = max(metric, np.nanmax(abs(S)) / s.size(u)[2].max())
                # the register's total holds the one net transfer of each face
                gap = np.nanmax(abs(s.faces(s.mesh) * dt - N)[GAS]) / (s.h[0] * s.size(u)[0].max())
                assert gap < 1e-11, (name, stage, gap)
        print(f"{name:16s} difference {worst:.1e}, area form {control:.1e}, metric source {metric:.1e}, {shows} {seen}")
        assert worst < 1e-11 and seen > 0, (name, worst, seen)
        assert control > 1e4 * worst and metric > 1e4 * worst, (name, control, metric)


def test_filter_keeps_the_metric_source():
    """At a CFL just above the filter's start its strength is 1e-8, so the
    second solve must give the unfiltered stage. Dropping what is added between
    the two solves loses the whole metric source."""
    end, source = [], 0.0
    for filt, cfl in (({}, 0.7), (FILTER, 0.7 * (1 + 4e-9))):
        s = Sphere(r0=1.0e6, cfl=cfl, **filt)
        state = s.load(s.mesh, atmosphere(s, noise=5.0, spin=100.0, wind=20.0))
        low = s.prim(s.state(state))[2]
        s.mesh.forward(state, 40.0, 0)
        end.append(s.state(state))
        source = s.source(s.faces(s.mesh)[GAS].sum(0) * 40.0, low)
    kept = [k for k, _ in s.mesh.blocks[0].named_buffers() if "vic" in k and "mass_total" in k]
    gap = abs(end[1] - end[0])[2:4].max() / abs(source).max()
    print(f"filter at 1e-8 strength: horizontal momentum moves by {gap:.1e} of the metric source")
    assert kept and gap < 1e-4, gap


def test_second_solve():
    """The filter at cfl 1.5: X2 + S(N2), X2 = solve(L + filter(X1 + S(N1)))."""
    s = Sphere(twin=True, n=12, nc=11, cfl=1.5, **FILTER)
    state = s.load(s.mesh, atmosphere(s, noise=5.0, spin=80.0, shear=60.0, wind=10.0))
    u, dt = s.state(state), 30.0
    inner = [(b, k, j) for b in (0, 2, 5) for k in range(s.nc) for j in range(s.nc) if abs(k - 5) + abs(j - 5) <= 4]
    centre = [(b, 5, 5) for b in (0, 2, 5)]
    worst, size = 0.0, 0.0
    for stage, (w0, w1, w2) in enumerate(RK3):
        b = s.state(state)
        L, F1 = s.explicit(state, dt)
        s.mesh.forward(state, dt, stage)
        L = L + s.eased(dt)
        low = s.prim(b)[2]
        first, N = s.solve(b, L, F1, w2 * dt, dt, inner)
        first[2:4] += s.source(N[GAS].sum(0), low)
        X, N = s.solve(b, L + s.filtered(b, first, 1.5), F1, w2 * dt, dt, centre)
        X[2:4] += s.source(N[GAS].sum(0), low)
        worst = max(worst, np.nanmax(abs(s.state(state) - (w0 * u + w1 * b + w2 * X)) / s.size(u)))
        size = max(size, np.nanmax(abs(X - first) / s.size(u)))
    print(f"second solve at cfl 1.5: difference {worst:.1e} of a change {size:.1e}")
    assert worst < 1e-11 and size > 1e-6, (worst, size)


def test_conservation():
    """Mass of each gas and E + P over the six panels, 20 steps, with shear, a
    limited outflow and flow across every seam; no gas below zero."""
    for kw in ({}, {"cfl": 1.5, **FILTER}):
        s = Sphere(n=48, **kw)
        state = s.load(s.mesh, atmosphere(s, wind=100.0, noise=2.0, upper=0.0, spin=50.0, shear=100.0))
        before, scale = s.totals(s.state(state))
        low, cut = 0.0, 0.0
        for _ in range(20):
            run(s, state, 16.0, 1)
            now = s.state(state)
            low = min(low, (now[GAS] / now[GAS].sum(0)).min())
            cut += sum(float(t[2]) for t in s.buffer(s.mesh, "hydro.icorr.net_flux_stats"))
        drift = abs(s.totals(now)[0] - before) / scale
        print(f"filter {bool(kw)}: drift of H2, He, H2O, E + P " + " ".join(f"{x:.1e}" for x in drift) + f", lowest {low:.1e}, cut {cut:.0f}")
        assert np.isfinite(now).all() and drift.max() < 1e-13, drift
        assert low > -1e-14 and cut > 0, (low, cut)


def test_rest_stays():
    """At rest with 5e-5 m/s noise, 40 steps of 250 s at Earth's radius: one
    mixture and a strong contact, the contact with and without the filter."""
    for lower, kws in ((0.05, [{}]), (0.8, [{}, {"cfl": 1.5, **FILTER}])):
        for kw in kws:
            s = Sphere(n=24, r0=6.4e6, **kw)
            u = atmosphere(s, lower=lower)
            r, _, _, _, p = s.prim(u)
            w = torch.from_numpy(np.concatenate((r.sum(0, keepdims=True), 0 * u[1:4], p[None], r[1:] / r.sum(0))))
            one = snapy.balance_column(w[:, 0, :1, :1].clone(), torch.from_numpy(s.h), -s.g)[0]
            w = one[:, None].expand(w.shape).clone()
            w[1] = 5.0e-5 * torch.randn(w[1].shape, dtype=w.dtype, generator=torch.manual_seed(1))
            state = s.load(s.mesh, s.cons(w.numpy()))
            run(s, state, 250.0, 40)
            _, v, _, T, _ = s.prim(s.state(state))
            print(f"rest, vapour {lower} below, filter {bool(kw)}: temperature moves {abs(T - T0).max():.1e} K, wind {abs(v).max():.1e} m/s")
            assert abs(T - T0).max() < 1e-3 and abs(v).max() < 1e-3


def test_schemes_1_and_9_run():
    """Steps of the block's own size: finite, no redo, schemes 1 and 9 bitwise
    the same. At cfl 1.5 only the filter's run is long: without it the explicit
    horizontal waves grow and end the run at step 10, with the key off too."""
    for filt, cfl, steps in ((FILTER, 1.5, 10), ({}, 1.5, 5), ({}, 0.7, 10)):
        ends = []
        for scheme in (1, 9):
            s = Sphere(n=16, r0=2.0e5, scheme=scheme, cfl=cfl, **filt)
            state = s.load(s.mesh, atmosphere(s, noise=1.0, spin=30.0, shear=20.0, lower=0.3))
            for _ in range(steps):
                dt = s.mesh.max_time_step(state)
                run(s, state, dt, 1)
            assert all(float(t[0]) > 0 for t in s.buffer(s.mesh, "hydro.icorr.net_flux_stats"))
            ends.append((s.state(state), s.faces(s.mesh)))
        assert np.isfinite(ends[0][0]).all()
        assert all(np.array_equal(a, b) for a, b in zip(*ends)), (bool(filt), cfl)
        print(f"filter {bool(filt)}, cfl {cfl}: {steps} steps, the last {dt:.1f} s, schemes 1 and 9 bitwise equal")


def test_large_radius_is_cartesian():
    """Solid-body rotation with shear: the change of one step nears a Cartesian
    column's as 1 / r."""
    from test_vic_net_flux_solve import Pair, contact

    flat = Pair("donor", n=16, scheme=9)
    u = contact(flat, wind=20.0)
    u0 = flat.cells(flat.load(flat.mesh, u)[0]["hydro_u"])
    state = flat.load(flat.mesh, u)
    for stage in range(3):
        flat.mesh.forward(state, 40.0, stage)
    # the vertical motion of the flat column does not feel the horizontal wind
    want = (flat.cells(state[0]["hydro_u"]) - u0)[:, 0]
    gaps = []
    for r0 in (1.0e7, 1.0e8, 1.0e9):
        s = Sphere(r0=r0)
        w = atmosphere(s, wind=20.0, spin=100.0, shear=50.0)
        state = s.load(s.mesh, w)
        before = s.state(state)
        run(s, state, 40.0, 1)
        got = s.state(state) - before
        rows = [0, 1, 5, 6]
        gaps.append((abs(got - want[:, None, None, None])[rows] / s.size(before)[rows]).max())
    print("one step against the Cartesian column, r 1e7, 1e8, 1e9 m: " + " ".join(f"{x:.1e}" for x in gaps))
    assert gaps[0] < 1e-2 and 8 < gaps[0] / gaps[1] < 12 and 8 < gaps[1] / gaps[2] < 12, gaps


def test_other_refusals_hold():
    """What the sphere still refuses, by name."""
    build(sphere_deck())
    for setting, entries in {
        "gnomonic-equiangle with flux-recon": {"scheme": 1, "integration__vic-net-flux": "flux-recon"},
        "gnomonic-equiangle with recon": {"scheme": 1, "integration__vic-net-flux": "recon"},
        "layout cubed-sphere": {"distribute__layout": "slab", "distribute__blocks_per_process": 1},
        "no forcing/coriolis": {"forcing__coriolis": {"omega1": 1.0e-4}},
        "uniform x1 spacing": {"geometry__cells__x1rat": 1.05},
        "dynamics/precision float64": {"dynamics__precision": "float32"},
        "conserve-axial-momentum off": {"dynamics__conserve-axial-momentum": "transport"},
        "x2-inner custom on a cubed sphere": {"boundary-condition__external__x2-inner": "reflecting"},
    }.items():
        said = message(build, sphere_deck(**entries))
        assert "integration/vic-net-flux requires" in said and setting in said, (setting, said)
        print("refused ", said)


if __name__ == "__main__":
    torch.set_num_threads(1)
    failed = []
    for name, test in list(globals().items()):
        if name.startswith("test_") and (len(sys.argv) < 2 or name in sys.argv[1:]):
            try:
                test()
                print("PASS", name, flush=True)
            except Exception as err:
                failed.append(name)
                print("FAIL", name, type(err).__name__, str(err).split("\n")[0][:400], flush=True)
    if failed:
        sys.exit("failed: " + ", ".join(failed))
    print("OK")
