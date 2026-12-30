"""Condensates in the net-flux column solve (integration/vic-net-flux donor).

A condensate that moves with the gas is one more species of the solve, with
gas constant 0: it has mass, heat capacity, momentum and weight, and no
pressure. The reference of test_vic_net_flux_solve.py is used with such
species, on two sets: water with one cloud, and the ten species of
examples/jupiter_gcm.yaml (three clouds and three kinds of precipitate).
Settling and kinetics stay refused (test_vic_net_flux.py).

usage: python test_vic_net_flux_clouds.py
"""

import sys

import numpy as np
import snapy
import torch
from test_vic_net_flux import begin
from test_vic_net_flux_solve import FILTER, G, NINE, RK3, T0, Pair, balanced, contact, filtered, matches_the_equations

ATOM = {"H": 1.008, "He": 4.002602, "N": 14.007, "O": 15.999, "S": 32.06}
WATER = [
    ("H2", {"H": 2}, 2.5, 0.0, "gas"),
    ("He", {"He": 1}, 1.5, 0.0, "gas"),
    ("H2O", {"H": 2, "O": 1}, 3.0, 0.0, "gas"),
    ("H2O(l)", {"H": 2, "O": 1}, 9.0, -3430.0, "liquid"),
]
JUPITER = [
    ("dry", {"H": 1.5, "He": 0.15}, 2.5, 0.0, "gas"),
    ("H2O", {"H": 2, "O": 1}, 2.5, 0.0, "gas"),
    ("NH3", {"N": 1, "H": 3}, 2.5, 0.0, "gas"),
    ("H2S", {"H": 2, "S": 1}, 2.5, 0.0, "gas"),
    ("H2O(l)", {"H": 2, "O": 1}, 9.0, -3430.0, "liquid"),
    ("H2O(l,p)", {"H": 2, "O": 1}, 9.0, -3430.0, "liquid"),
    ("NH3(s)", {"N": 1, "H": 3}, 9.0, -5520.0, "solid"),
    ("NH3(s,p)", {"N": 1, "H": 3}, 9.0, -5520.0, "solid"),
    ("NH4SH(s)", {"N": 1, "H": 5, "S": 1}, 9.0, -1.2e4, "solid"),
    ("NH4SH(s,p)", {"N": 1, "H": 5, "S": 1}, 9.0, -1.2e4, "solid"),
]
BOTH = (1, 9)
STORM = {"noise": 5.0, "shear": (100.0, -60.0), "jump": 50.0}


def cloudy(species, rule="donor", **kw):
    """A Pair on one of the two species sets."""
    table = [(sum(ATOM[a] * m for a, m in c.items()) * 1e-3, cv, u0, p == "gas") for _, c, cv, u0, p in species]
    deck = [{"name": n, "composition": c, "cv_R": cv, "u0_R": u0, "phase": p} for n, c, cv, u0, p in species]
    s = Pair(rule, table=table, species=deck, **kw)
    s.cloud = np.array([4 + i for i, row in enumerate(species) if row[4] != "gas"])
    return s


def clouds_at(s, amount=0.05, lower=0.6, upper=0.05, T=T0, wind=0.0, noise=0.0, seed=1, shear=(0.0, 0.0), jump=0.0):
    """An isothermal column in balance: vapour jumps at mid height, and each
    cloud fills its own layer, with sharp edges and no cloud outside."""
    n, nc = s.n, s.nc
    w = np.zeros((4 + s.ng, nc, n))
    water = 6 if s.ng == 4 else 5
    w[water] = upper
    w[water, :, : n // 2] = lower
    if s.ng == 4:
        w[5] = 0.1
    else:
        w[6], w[7] = 0.02, 0.01
    for i, row in enumerate(s.cloud):
        first = (i * n) // (2 * len(s.cloud)) + n // 8
        w[row, :, first : first + n // 3] = amount
    y = np.concatenate((1 - w[5:].sum(0, keepdims=True), w[5:]))
    Rm = np.tensordot(s.R, y, 1)
    p = 1.0e5 * np.exp(np.cumsum(s.g * s.dz / (Rm * T), -1))
    w[4], w[0] = p, p / (Rm * T)
    w = balanced(w, s.dz, s.g)
    rng = np.random.default_rng(seed)
    w[1] = wind + noise * rng.standard_normal((nc, n))
    for i in (0, 1):
        w[2 + i] = shear[i] * np.arange(n) / (n - 1)
    w[2, :, n // 2 :] += jump
    w[0] *= 1 + 1e-5 * noise * rng.standard_normal((nc, n))
    return s.cons(w)


def advance(s, state, dt, steps=1):
    for _ in range(steps):
        s.mesh.set_cycle(1)
        for stage in range(3):
            s.mesh.forward(state, dt, stage)


def stats(s):
    return s.buffer(s.mesh, "hydro.icorr.net_flux_stats")


CASES = {
    # name: species, Pair arguments, clouds_at arguments, dt, what it must show
    "clouds at rest": (JUPITER, {}, {}, 110.0, None),
    "thin clouds, wind up": (JUPITER, {}, {"wind": 20.0, "amount": 1e-4}, 20.0, None),
    "wind down, sheared": (JUPITER, {"n": 24}, dict(STORM, wind=-20.0), 20.0, None),
    "strong noise": (JUPITER, {"n": 24}, {"noise": 15.0, "shear": (100.0, -60.0)}, 60.0, "reversed"),
    "heavy water cloud": (WATER, {"n": 24}, {"noise": 15.0, "amount": 0.3, "lower": 0.5}, 60.0, "reversed"),
    "cloud outflow cut": (WATER, {"n": 96}, dict(STORM, wind=100.0), 16.0, "cut"),
    "driver-filled ends": (WATER, {"boundary-condition__external__x1-inner": "custom", "boundary-condition__external__x1-outer": "custom"}, {"wind": 5.0, "noise": 2.0}, 40.0, None),
}


def make(name, rule, **more):
    species, kw, start, dt, shows = CASES[name]
    s = cloudy(species, rule, **dict(kw, **more))
    return s, clouds_at(s, **start), dt, shows


def test_matches_the_equations():
    """Scheme 1, and scheme 9 against five rows a cell; limit 1e-11."""
    matches_the_equations(("donor",), CASES, make)
    matches_the_equations(("donor",), CASES, make, **NINE)


def test_empty_clouds_change_nothing():
    """Species rows for clouds that hold none: bitwise the deck without them."""
    for scheme in BOTH:
        for kw in ({}, {"nc": 8, **FILTER}, {"nc": 5, "n3": 4, **FILTER}):
            plain, empty = Pair("donor", n=32, scheme=scheme, **kw), cloudy(WATER, n=32, scheme=scheme, **kw)
            states = [plain.load(plain.mesh, contact(plain, wind=10.0, **STORM))]
            w = states[0][0]["hydro_w"]  # one primitive state for both
            states.append(empty.mesh.initialize([{"hydro_w": torch.cat((w, 0 * w[:1]))}])[0])
            assert torch.equal(states[0][0]["hydro_u"], states[1][0]["hydro_u"][:7])
            for _ in range(5):
                for s, state in zip((plain, empty), states):
                    advance(s, state, 30.0)
                a, b = [state[0]["hydro_u"] for state in states]
                assert a.isfinite().all() and torch.equal(a, b[:7]) and not b[7].any()
                f, g = [s.buffer(s.mesh, "hydro.F1") for s in (plain, empty)]
                assert torch.equal(f, g[:7]) and not g[7].any()
            assert stats(empty)[0] > 0 and torch.equal(stats(plain)[:2], stats(empty)[:2])


def test_schemes_1_and_9_are_one_solve():
    for kw in ({}, {"nc": 8, **FILTER}, {"nc": 5, "n3": 4, **FILTER}):
        pairs = [cloudy(JUPITER, n=32, scheme=scheme, **kw) for scheme in BOTH]
        states = [s.load(s.mesh, clouds_at(s, wind=10.0, **STORM)) for s in pairs]
        first = states[0][0]["hydro_u"].clone()
        for _ in range(5):
            for s, state in zip(pairs, states):
                advance(s, state, 30.0)
            a, b = [state[0]["hydro_u"] for state in states]
            assert a.isfinite().all() and torch.equal(a, b) and not torch.equal(a, first)
            assert torch.equal(*[s.buffer(s.mesh, "hydro.F1") for s in pairs])
        assert all(stats(s)[0] > 0 for s in pairs)


def test_closed_column():
    """Mass of every species, tangential momentum and E + P over 20 steps with
    cloud outflows cut; no species falls below zero."""
    for species, scheme, kw in (
        (WATER, 1, {}),
        (JUPITER, 9, {}),
        (JUPITER, 1, {"nc": 8, **FILTER}),
        (JUPITER, 9, {"nc": 4, "n3": 3, **FILTER}),
    ):
        s = cloudy(species, n=96, scheme=scheme, **kw)
        state = s.load(s.mesh, clouds_at(s, wind=100.0, **STORM))
        before, scale = s.totals(s.cells(state[0]["hydro_u"]))
        low, cut = 0.0, 0.0
        for _ in range(20):
            s.mesh.set_cycle(1)
            for stage in range(3):
                s.mesh.forward(state, 16.0, stage)
                now = s.cells(state[0]["hydro_u"])
                low = min(low, (now[s.gas] / now[s.gas].sum(0)).min())
            cut += float(stats(s)[2])
        drift = abs(s.totals(now)[0] - before) / scale
        print(f"{s.ng} species, scheme {scheme}, columns {s.n2}x{s.n3}: drift {drift.max():.1e} lowest {low:.1e} cut {cut:.0f}")
        assert np.isfinite(now).all() and drift.max() < 1e-13, drift
        assert low > -1e-14 and cut > 0, (low, cut)


def test_second_solve():
    """The filter at cfl 1.5: X = solve(L + filter(solve(L))), not the sum of
    two solves, with clouds in the filter's exchange."""
    for scheme in (1, 9):
        for kw in ({"nc": 8}, {"nc": 5, "n3": 4}):
            s = cloudy(JUPITER, n=16, scheme=scheme, full=scheme == 9, **kw, **FILTER)
            state = s.load(s.mesh, clouds_at(s, **dict(STORM, noise=10.0)))
            u = s.cells(state[0]["hydro_u"])
            errs, twice, moved = [], 0.0, 0.0
            for stage, (w0, w1, w2) in enumerate(RK3):
                b = s.cells(state[0]["hydro_u"])
                L, F1 = s.explicit(b, 60.0)
                s.mesh.forward(state, 60.0, stage)
                L = L + s.eased(60.0)
                first, _ = s.solve(b, L, F1, w2 * 60.0, 60.0)
                change = filtered(s, b, first, 1.5)
                X, N = s.solve(b, L + change, F1, w2 * 60.0, 60.0)
                for q in (first, X):
                    q[4] += np.tensordot(s.u0, q[s.gas], 1)
                got = s.cells(state[0]["hydro_u"])
                errs.append((abs(got - (w0 * u + w1 * b + w2 * X)) / s.size(u)).max())
                twice = max(twice, (abs(w2 * first) / s.size(u)).max())
                moved = max(moved, abs(change[s.cloud]).max() / s.size(u)[0].max())
                # the register holds one net transfer per face and species
                total = s.faces(s.buffer(s.mesh, "hydro.F1")) * 60.0
                gap = abs(total - N)[s.gas].max() / (s.dz * s.size(u)[0].max())
                assert gap < 1e-11, (scheme, stage, gap)
            print(f"scheme {scheme} columns {s.n2}x{s.n3}: second solve {max(errs):.1e}, adding the first again {twice:.1e}, cloud moved by the filter {moved:.1e}")
            assert max(errs) < 1e-11 and twice > 1e-5 and moved > 1e-8, (errs, twice, moved)


def test_clouds_at_rest_stay():
    """40 steps of 250 s from 5e-5 m/s noise."""
    for species, scheme in ((WATER, 1), (JUPITER, 9)):
        s = cloudy(species, n=48, scheme=scheme)
        w = s.load(s.mesh, clouds_at(s))[0]["hydro_w"][..., G:-G].cpu().clone()
        w = snapy.balance_column(w, torch.full((s.n,), s.dz, dtype=torch.float64), -s.g)[0]
        w[1] = 5.0e-5 * torch.randn(w[1].shape, dtype=w.dtype, generator=torch.manual_seed(1))
        state = begin(s.mesh, [{"hydro_w": torch.nn.functional.pad(w[:, 0], (G, G), mode="replicate")[:, None]}])
        for _ in range(40):
            advance(s, state, 250.0)
            assert int(s.mesh.check_redo(state)) == 0
        T = s.prim(s.cells(state[0]["hydro_u"]))[3]
        print(f"{s.ng} species at rest, largest temperature change {abs(T - T0).max():.1e} K")
        assert abs(T - T0).max() < 1e-3


def test_moving_cloud_edge():
    """A cloud of 1 % in uniform air, carried 1000 m: T stays, cloud does."""
    ends = {f"boundary-condition__external__x1-{side}": "custom" for side in ("inner", "outer")}
    s = cloudy(WATER, n=48, g=0.0, scheme=9, **ends)
    u = clouds_at(s, lower=0.02, upper=0.02, amount=0.01, wind=-40.0)
    state = s.load(s.mesh, u)
    for _ in range(20):
        s.mesh.set_cycle(1)
        for stage in range(3):
            s.fill(state)
            s.mesh.forward(state, 1.25, stage)
    now = s.cells(state[0]["hydro_u"])
    T = s.prim(now)[3]
    y, y0 = [(q[7] / q[s.gas].sum(0))[0] for q in (now, u)]
    print(f"moving cloud edge: largest temperature change {abs(T - T0).max():.1e} K, cloud fraction {y.min():.1e} to {y.max():.6f}")
    assert abs(T - T0).max() < 0.02 and y.min() > -1e-14 and y.max() < 0.0101
    # two cells down
    assert abs(y[:-2] - y0[2:]).max() < 0.006 < abs(y - y0).max()


def test_saturation_adjustment():
    """Cloud made and removed by the adjustment at the end of a step, with the
    filter at cfl 1.5: total water and E + P are kept, nothing is redone."""
    rx = [{"equation": "H2O <=> H2O(l)", "type": "nucleation", "rate-constant": {"formula": "h2o_ideal"}}]
    states = {}
    for scheme in BOTH:
        s = cloudy(WATER, n=32, nc=8, scheme=scheme, reactions=rx, **FILTER)
        state = s.load(s.mesh, clouds_at(s, amount=0.0, lower=0.12, upper=0.01, T=280.0, noise=1.0))
        before, scale = s.totals(s.cells(state[0]["hydro_u"]))
        most = 0.0
        for _ in range(20):
            advance(s, state, 30.0)
            assert int(s.mesh.check_redo(state)) == 0
            now = s.cells(state[0]["hydro_u"])
            most = max(most, now[7].max())
        after = s.totals(now)[0]
        gap = abs(after - before) / scale.clip(1e-300)
        water = abs(after[2:4].sum() - before[2:4].sum()) / before[2:4].sum()
        print(f"adjustment, scheme {scheme}: water {water:.1e}, H2 and He {gap[:2].max():.1e}, E + P {gap[-1]:.1e}, most cloud {most:.1e} kg/m3")
        assert water < 1e-12 and gap[:2].max() < 1e-12 and gap[-1] < 1e-12
        assert most > 1e-4 and (now[s.gas] > -1e-14).all()
        states[scheme] = state[0]["hydro_u"].clone()
    assert torch.equal(states[1], states[9])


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
