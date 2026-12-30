"""Condensates in the net-flux column solve on a cubed sphere.

The clouds of test_vic_net_flux_clouds.py on the six panels and with the
five-row reference of test_vic_net_flux_sphere.py. Clouds cover a part of the
columns, so that their edges cross the panel seams.

usage: python test_vic_net_flux_sphere_clouds.py [test name ...]
"""

import sys
import tempfile

import kintera
import numpy as np
import snapy
import torch
import yaml
from test_vic_net_flux import DECK, build, message
from test_vic_net_flux_clouds import ATOM, JUPITER, WATER
from test_vic_net_flux_clouds import clouds_at as flat_clouds_at
from test_vic_net_flux_clouds import cloudy as flat_cloudy
from test_vic_net_flux_solve import RK3, T0, Pair, balanced, contact
from test_vic_net_flux_sphere import FILTER, Sphere, atmosphere, run, some_columns, sphere_deck

SETS = {"water": WATER, "jupiter": JUPITER}
BOTH = (1, 9)


def species_block(species):
    return [{"name": n, "composition": c, "cv_R": cv, "u0_R": u0, "phase": p} for n, c, cv, u0, p in species]


def cloudy(species, **kw):
    """Six panels on one of the two species sets."""
    table = [(sum(ATOM[a] * m for a, m in c.items()) * 1e-3, cv, u0, p == "gas") for _, c, cv, u0, p in species]
    s = Sphere(table=table, species=species_block(species), **kw)
    s.cloud = np.array([4 + i for i, row in enumerate(species) if row[4] != "gas"])
    return s


def clouds_at(s, amount=0.05, lower=0.6, upper=0.05, T=T0, wind=0.0, spin=0.0, shear=0.0, noise=0.0, seed=1, cover="patches"):
    """An isothermal column in balance under solid-body rotation: vapour jumps
    at mid height, each cloud fills its own layer. With patches a third of the
    columns, drawn at random, have no cloud; "smooth" halves the amount from
    the equator to the poles; "even" is the same everywhere."""
    n, water = s.n, 6 if len(s.R) == 4 else 5
    rng = np.random.default_rng(seed)
    w = np.zeros((4 + len(s.R), 6, s.nc, s.nc, n))
    w[water] = upper
    w[water, ..., : n // 2] = lower
    if water == 6:
        w[5] = 0.1
    else:
        w[6], w[7] = 0.02, 0.01
    east = s.stack(s.buffer(s.mesh, "coord.aam_k_c"), radial=False)[1:]
    cos_lat = np.sqrt((east * s.lower(east)).sum(0))
    share = {"patches": rng.random((6, s.nc, s.nc, 1)) < 2 / 3, "smooth": 0.5 + 0.5 * cos_lat, "even": 1.0}[cover]
    for i, row in enumerate(s.cloud):
        first = (i * n) // (2 * len(s.cloud)) + n // 8
        w[row, ..., first : first + n // 3] = amount * share
    y = np.concatenate((1 - w[5:].sum(0, keepdims=True), w[5:]))
    Rm = np.tensordot(s.R, y, 1)
    w[4] = 1.0e5 * np.exp(np.cumsum(s.g * s.h / (Rm * T), -1))
    w[0] = w[4] / (Rm * T)
    w = balanced(w, s.h, s.g)
    w[2:4] = east * (spin + shear * np.arange(n) / (n - 1))
    w[1] = wind
    w[1:4] += noise * rng.standard_normal(w[1:4].shape)
    w[0] *= 1 + 1e-5 * noise * rng.standard_normal(w[0].shape)
    return s.cons(w)


def stats(s):
    return s.buffer(s.mesh, "hydro.icorr.net_flux_stats")


def test_helpers_start_in_balance():
    """No net force in the columns the four helpers build with gravity on: the
    explicit step's vertical momentum gain as a share of the cell's weight. An
    analytic pressure profile leaves about 30 percent at the contact."""
    flat, clouds = Pair("donor"), flat_cloudy(JUPITER)
    ball, cloud_ball = Sphere(twin=True), cloudy(JUPITER, twin=True)
    starts = {
        "contact": (flat, contact(flat)),
        "clouds_at": (clouds, flat_clouds_at(clouds)),
        "atmosphere": (ball, atmosphere(ball)),
        "clouds_at, sphere": (cloud_ball, clouds_at(cloud_ball, cover="even")),
    }
    worst = {}
    for name, (s, u) in starts.items():
        gain = s.explicit(s.load(s.mesh, u) if isinstance(s, Sphere) else u, 1.0)[0][1]
        worst[name] = (abs(gain) / (-s.g * u[s.gas].sum(0))).max()
    print("net force over weight: " + ", ".join(f"{name} {x:.1e}" for name, x in worst.items()))
    assert max(worst.values()) < 1e-8, worst


def test_clouds_match_five_rows():
    """Each of the three stages at corners, edges and centres of all panels, to
    1e-11 of the state's scale. Without the metric source it must miss."""
    storm = {"noise": 5.0, "spin": 60.0, "shear": 100.0}
    cases = {
        # species, Sphere arguments, clouds_at arguments, dt, what it must show
        "wind up, shear": (JUPITER, {}, dict(storm, wind=20.0), 40.0, "reversed"),
        "thin clouds, wind down": (JUPITER, {}, dict(storm, wind=-20.0, amount=1e-4), 40.0, "reversed"),
        "heavy water cloud": (WATER, {}, {"noise": 15.0, "spin": -50.0, "amount": 0.3, "lower": 0.5}, 40.0, "reversed"),
        "small radius": (JUPITER, {"r0": 1.0e5}, dict(storm, wind=10.0), 4.0, "reversed"),
        "cloud outflow cut": (WATER, {"n": 96}, dict(storm, wind=100.0), 16.0, "cloud cut"),
        "ten species, cut": (JUPITER, {"n": 96}, dict(storm, wind=-100.0), 16.0, "cloud cut"),
    }
    for name, (species, kw, start, dt, shows) in cases.items():
        for scheme in BOTH if kw.get("n", 16) < 96 else (9,):
            s = cloudy(species, twin=True, scheme=scheme, **kw)
            state = s.load(s.mesh, clouds_at(s, **start))
            u = s.state(state)
            assert (u[s.cloud] > 0).any() and (u[s.cloud] == 0).any()
            worst, metric, seen = 0.0, 0.0, 0
            pick = some_columns(s.nc)[:: 1 if s.n < 96 else 4]
            for stage, (w0, w1, w2) in enumerate(RK3):
                b = s.state(state)
                L, F1 = s.explicit(state, dt)
                s.mesh.forward(state, dt, stage)
                X, N = s.solve(b, L, F1, w2 * dt, dt, pick)
                S = s.source(N[s.gas].sum(0), s.prim(b)[2])
                X[2:4] += S
                miss = abs(s.state(state) - (w0 * u + w1 * b + w2 * s.whole(X))) / s.size(u)
                worst, seen = max(worst, np.nanmax(miss)), seen + s.info[shows]
                metric = max(metric, np.nanmax(abs(S)) / s.size(u)[2].max())
                gap = np.nanmax(abs(s.faces(s.mesh) * dt - N)[s.gas]) / (s.h[0] * s.size(u)[0].max())
                assert gap < 1e-11, (name, scheme, stage, gap)
            print(f"{name:24s} scheme {scheme}: difference {worst:.1e}, metric source {metric:.1e}, {shows} {seen}", flush=True)
            assert worst < 1e-11 and seen > 0, (name, scheme, worst, seen)
            assert metric > 1e4 * worst, (name, scheme, metric)


def test_second_solve_keeps_the_source():
    """The filter at cfl 1.5 with clouds in its exchange: X2 + S(N2), X2 =
    solve(L + filter(X1 + S(N1))). Leaving S out, or taking it from the first
    solve's transfers, must miss."""
    for scheme in BOTH:
        s = cloudy(JUPITER, twin=True, scheme=scheme, n=12, nc=11, cfl=1.5, **FILTER)
        state = s.load(s.mesh, clouds_at(s, noise=5.0, spin=80.0, shear=60.0, wind=10.0))
        u, dt = s.state(state), 30.0
        inner = [(b, k, j) for b in (0, 2, 5) for k in range(s.nc) for j in range(s.nc) if abs(k - 5) + abs(j - 5) <= 4]
        centre = [(b, 5, 5) for b in (0, 2, 5)]
        worst, without, stale, moved = 0.0, 0.0, 0.0, 0.0
        for stage, (w0, w1, w2) in enumerate(RK3):
            b = s.state(state)
            L, F1 = s.explicit(state, dt)
            s.mesh.forward(state, dt, stage)
            L = L + s.eased(dt)
            low = s.prim(b)[2]
            first, N1 = s.solve(b, L, F1, w2 * dt, dt, inner)
            S1 = s.source(N1[s.gas].sum(0), low)
            first[2:4] += S1
            change = s.filtered(b, first, 1.5)
            X, N = s.solve(b, L + change, F1, w2 * dt, dt, centre)
            S = s.source(N[s.gas].sum(0), low)
            miss = {}
            for tag, source in (("kept", S), ("without", 0 * S), ("stale", S1)):
                Y = X.copy()
                Y[2:4] += source
                miss[tag] = np.nanmax(abs(s.state(state) - (w0 * u + w1 * b + w2 * s.whole(Y))) / s.size(u))
            worst, without, stale = max(worst, miss["kept"]), max(without, miss["without"]), max(stale, miss["stale"])
            moved = max(moved, np.nanmax(abs(change[s.cloud])) / s.size(u)[0].max())
        print(f"second solve at cfl 1.5, scheme {scheme}: difference {worst:.1e}, without the metric source {without:.1e}, with the first solve's {stale:.1e}, cloud moved by the filter {moved:.1e}", flush=True)
        assert worst < 1e-11 and without > 1e4 * worst and stale > 1e2 * worst and moved > 1e-8, (worst, without, stale, moved)


def test_conservation():
    """Every species and E + P over the six panels, 20 steps with cloud outflow
    cut and clouds crossing the seams; no species below zero. The cloud amount
    varies smoothly between columns: the step is 3.2 times snapy's own limit for
    this updraught, and at that length one-column holes are rejected. Key off,
    the smooth cloud is rejected too, at the vapour jump."""
    for species, scheme, kw in ((WATER, 1, {}), (JUPITER, 9, {"cfl": 1.5, **FILTER})):
        s = cloudy(species, n=48, scheme=scheme, **kw)
        state = s.load(s.mesh, clouds_at(s, wind=100.0, noise=2.0, spin=50.0, shear=100.0, cover="smooth"))
        first = s.state(state)
        before, scale = s.totals(first)
        low, cut = 0.0, 0.0
        for _ in range(20):
            run(s, state, 16.0, 1)
            now = s.state(state)
            low = min(low, (now[s.gas] / now[s.gas].sum(0)).min())
            cut += sum(float(t[2]) for t in stats(s))
        drift = abs(s.totals(now)[0] - before) / scale
        panel = lambda u: (s.omega * s.V * u[s.cloud].sum(0)).sum((1, 2, 3))
        crossed = abs(panel(now) / panel(first) - 1).min()
        print(f"{len(s.R)} species, filter {bool(kw)}: drift of species {drift[:-1].max():.1e}, E + P {drift[-1]:.1e}, lowest share {low:.1e}, cut {cut:.0f}, cloud over the seams, least panel {crossed:.1e}", flush=True)
        assert np.isfinite(now).all() and drift.max() < 1e-13, drift
        assert low > -1e-14 and cut > 0 and crossed > 1e-6, (low, cut, crossed)


def test_clouds_at_rest_stay():
    """40 steps of 250 s at Earth's radius from 5e-5 m/s noise, clouds the same
    in every column."""
    for species, scheme, kw in ((WATER, 1, {}), (JUPITER, 9, {}), (JUPITER, 9, {"cfl": 1.5, **FILTER})):
        s = cloudy(species, n=24, r0=6.4e6, scheme=scheme, **kw)
        u = clouds_at(s, cover="even")
        r, _, _, _, p = s.prim(u)
        w = torch.from_numpy(np.concatenate((r.sum(0, keepdims=True), 0 * u[1:4], p[None], r[1:] / r.sum(0))))
        one = snapy.balance_column(w[:, 0, :1, :1].clone(), torch.from_numpy(s.h), -s.g)[0]
        w = one[:, None].expand(w.shape).clone()
        w[1] = 5.0e-5 * torch.randn(w[1].shape, dtype=w.dtype, generator=torch.manual_seed(1))
        state = s.load(s.mesh, s.cons(w.numpy()))
        run(s, state, 250.0, 40)
        _, v, _, T, _ = s.prim(s.state(state))
        print(f"rest, {len(s.R)} species, filter {bool(kw)}: temperature moves {abs(T - T0).max():.1e} K, wind {abs(v).max():.1e} m/s", flush=True)
        assert abs(T - T0).max() < 1e-3 and abs(v).max() < 1e-3


def test_schemes_1_and_9_run():
    """Ten species, steps of the block's own size: finite, no redo, schemes 1
    and 9 bitwise the same."""
    for filt, cfl, steps in ((FILTER, 1.5, 10), ({}, 0.7, 5)):
        ends = []
        for scheme in BOTH:
            s = cloudy(JUPITER, n=16, r0=2.0e5, scheme=scheme, cfl=cfl, **filt)
            state = s.load(s.mesh, clouds_at(s, noise=1.0, spin=30.0, shear=20.0, lower=0.3, amount=0.01))
            for _ in range(steps):
                dt = s.mesh.max_time_step(state)
                run(s, state, dt, 1)
            assert all(float(t[0]) > 0 for t in stats(s))
            ends.append((s.state(state), s.faces(s.mesh)))
        assert np.isfinite(ends[0][0]).all()
        assert all(np.array_equal(a, b) for a, b in zip(*ends)), (bool(filt), cfl)
        print(f"filter {bool(filt)}, cfl {cfl}: {steps} steps, the last {dt:.1f} s, schemes 1 and 9 bitwise equal", flush=True)


def test_empty_clouds_change_nothing():
    """A species row for a cloud that holds nothing: bitwise the vapour deck."""
    for kw in ({}, {"cfl": 1.5, **FILTER}):
        plain, empty = Sphere(**kw), cloudy(WATER, **kw)
        u = atmosphere(plain, noise=5.0, spin=60.0, shear=50.0, wind=10.0)
        states = [plain.load(plain.mesh, u)]
        states.append(empty.mesh.initialize([{"hydro_w": torch.cat((q["hydro_w"], 0 * q["hydro_w"][:1]))} for q in states[0]])[0])
        for _ in range(3):
            ends = []
            for s, state in zip((plain, empty), states):
                run(s, state, 30.0, 1)
                ends.append((s.state(state), s.faces(s.mesh)))
            for a, b in zip(*ends):
                assert np.isfinite(a).all() and np.array_equal(a, b[:7]) and not b[7].any()
        print(f"filter {bool(kw)}: empty cloud rows, 3 steps, bitwise equal", flush=True)


def test_saturation_adjustment():
    """Cloud made and removed at the end of a step on the sphere, filter at cfl
    1.5: total water and E + P are kept, nothing is redone."""
    rx = [{"equation": "H2O <=> H2O(l)", "type": "nucleation", "rate-constant": {"formula": "h2o_ideal"}}]
    s = cloudy(WATER, n=24, cfl=1.5, reactions=rx, **FILTER)
    state = s.load(s.mesh, clouds_at(s, amount=0.0, lower=0.12, upper=0.01, T=280.0, noise=1.0, spin=20.0))
    before, scale = s.totals(s.state(state))
    most = 0.0
    for _ in range(10):
        run(s, state, 30.0, 1)
        now = s.state(state)
        most = max(most, now[7].max())
    after = s.totals(now)[0]
    water = abs(after[2:4].sum() - before[2:4].sum()) / before[2:4].sum()
    rest = abs(after - before)[[0, 1, -1]] / scale[[0, 1, -1]]
    print(f"adjustment on the sphere: water {water:.1e}, H2 and He {rest[:2].max():.1e}, E + P {rest[-1]:.1e}, most cloud {most:.1e} kg/m3")
    assert water < 1e-12 and rest.max() < 1e-12 and most > 1e-4 and (now[s.gas] > -1e-14).all()


def test_refusals_hold_with_clouds():
    """What is refused on the sphere stays refused on a cloud deck, by name."""
    ten = {"species": species_block(JUPITER)}
    mesh = build(sphere_deck(**ten))
    for setting, entries in {
        "gnomonic-equiangle with flux-recon": {"scheme": 1, "integration__vic-net-flux": "flux-recon"},
        "gnomonic-equiangle with recon": {"scheme": 1, "integration__vic-net-flux": "recon"},
        "no forcing/coriolis": {"forcing__coriolis": {"omega1": 1.0e-4}},
        "uniform x1 spacing": {"geometry__cells__x1rat": 1.05},
        "dynamics/precision float64": {"dynamics__precision": "float32"},
        "no passive scalars": {"scalar": {"nvar": 1}},
        "no sedimentation block": {"sedimentation": {"radius": {"H2O(l,p)": 1.0e-5}, "density": {"H2O(l,p)": 1.0e3}, "const-vsed": {"H2O(l,p)": -10.0}}},
    }.items():
        said = message(build, sphere_deck(**ten, **entries))
        assert "integration/vic-net-flux requires" in said and setting in said, (setting, said)
        print("refused ", setting)
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
        yaml.safe_dump({k: yaml.safe_load(DECK)[k] for k in ("reference-state", "species")}, f)
        f.flush()
        kinetics = kintera.KineticsOptions.from_yaml(f.name)
    said = message(mesh.blocks[0].set_chemistry, kinetics)
    assert "integration/vic-net-flux requires no chemistry" in said, said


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
