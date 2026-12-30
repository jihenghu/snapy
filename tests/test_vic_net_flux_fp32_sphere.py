"""integration/vic-net-flux donor with dynamics/perturbation on a cubed sphere,
in FP32 and FP64, with vapour and with clouds. The limits were set before the
first run, in docs/notes/vic-net-flux-fp32.md.

usage: python test_vic_net_flux_fp32_sphere.py [test name ...]
"""

import sys

import numpy as np
import test_vic_net_flux_sphere as sphere_tests
import torch
from test_vic_net_flux_clouds import ATOM, JUPITER, WATER
from test_vic_net_flux_fp32 import BOTH, KEPT, LOWEST, MISSED, OLD, ONE_STEP, REST, SOLVE, TEN_STEPS, closure_at, limit_of, round_start, rounding, split, totals_of
from test_vic_net_flux_solve import RK3, T0
from test_vic_net_flux_sphere import FILTER, G, Sphere, atmosphere, run, some_columns
from test_vic_net_flux_sphere_clouds import clouds_at, species_block

CLOUDS = {"lower": 0.6, "upper": 0.05}
STORM = {"noise": 5.0, "spin": 60.0, "shear": 100.0}


class SplitSphere(Sphere):
    """Six panels on the perturbation form about the column of `atmosphere`, or
    of `clouds_at` without its clouds. The solve's input is read back."""

    def __init__(self, precision, species=None, n=16, r0=1.0e6, dz=500.0, threshold=None, vapour=(0.6, 0.05), temperature=T0, closed=True, ramp=0.0, **kw):
        table = None
        if species is None:
            fractions = {"He": (0.2595 * 0.2, 0.2595 * 0.95), "H2O": (0.8, 0.05)}
        else:
            table = [(sum(ATOM[a] * m for a, m in c.items()) * 1e-3, cv, u0, p == "gas") for _, c, cv, u0, p in species]
            kw["species"] = species_block(species)
            fractions = {"He": (0.1, 0.1), "H2O": vapour} if species is WATER else {"H2O": vapour, "NH3": (0.02, 0.02), "H2S": (0.01, 0.01)}
        with closure_at(sphere_tests, threshold, closed, ramp):
            super().__init__(table=table, n=n, r0=r0, dz=dz, **dict(split(precision, n * dz, fractions, r0, temperature), **kw))
        self.cloud = np.array([4 + i for i, row in enumerate(species or ()) if row[4] != "gas"], dtype=int)

    def state(self, state, key="hydro_u"):
        return self.stack([totals_of(b, s[key]) for b, s in zip(self.mesh.blocks, state)])

    def explicit_input(self, dt):
        L = self.cells(self.mesh, "hydro.icorr.net_flux_du0")
        F = self.faces(self.mesh, "hydro.icorr.net_flux_total") * dt
        F[4] -= np.tensordot(self.u0, F[self.gas], 1)
        return L, F

    def start(self, **kw):
        return clouds_at(self, **dict(CLOUDS, **kw)) if len(self.cloud) else atmosphere(self, **kw)

    def cuts(self):
        return sum(float(t[2]) for t in self.buffer(self.mesh, "hydro.icorr.net_flux_stats"))


CASES = {
    # name: species, SplitSphere arguments, start, dt, what the case must show
    "gas": (None, {}, {"noise": 15.0, "spin": 60.0, "wind": 10.0}, 40.0, "reversed"),
    "ten species, wind up": (JUPITER, {}, dict(STORM, wind=20.0), 40.0, "reversed"),
    "heavy water cloud": (WATER, {}, {"noise": 15.0, "spin": -50.0, "amount": 0.3, "lower": 0.5}, 40.0, "reversed"),
    "cloud outflow cut": (WATER, {"n": 96}, dict(STORM, wind=100.0), 16.0, "cloud cut"),
}


def test_matches_five_rows():
    """Each stage at corners, edges and centres of all panels, from the block's
    own explicit input, the metric source of the net transfers included."""
    for precision in BOTH:
        for name, (species, kw, start, dt, shows) in CASES.items():
            s = SplitSphere(precision, species, **kw)
            state = s.load(s.mesh, s.start(**start))
            assert str(state[0]["hydro_u"].dtype) == "torch." + precision
            u = s.state(state)
            pick = some_columns(s.nc)[:: 1 if s.n < 96 else 4]
            worst, seen = 0.0, 0
            for stage, (w0, w1, w2) in enumerate(RK3):
                b = s.state(state)
                s.mesh.forward(state, dt, stage)
                L, F1 = s.explicit_input(dt)
                X, N = s.solve(b, L, F1, w2 * dt, dt, pick)
                X[2:4] += s.source(N[s.gas].sum(0), s.prim(b)[2])
                worst = max(worst, np.nanmax(abs(s.state(state) - (w0 * u + w1 * b + w2 * s.whole(X))) / s.size(u)))
                seen += s.info[shows]
            print(f"{precision} {name:21s} difference {worst:.1e}, {shows} {seen}", flush=True)
            assert worst < SOLVE[precision] and seen > 0, (precision, name, worst, seen)


def test_second_solve_keeps_the_source():
    """The filter at cfl 1.5: X2 + S(N2), X2 = solve(L + filter(X1 + S(N1))),
    where the block's own sum is the solve's input. The horizontal momentum is
    measured against the largest S; without S, or with the first solve's S (a
    run without the filter), it must miss."""
    for precision in BOTH:
        for species in (None, JUPITER):
            kw = {"n": 12, "nc": 8, "r0": 1.0e5, "cfl": 1.5}
            start = dict(STORM, spin=100.0)  # a mean wind makes the two solves too alike to tell apart
            dt = 10.0
            s, plain = SplitSphere(precision, species, **kw, **FILTER), SplitSphere(precision, species, **kw)
            state = s.load(s.mesh, s.start(**start))
            u = s.state(state)
            other = plain.load(plain.mesh, plain.start(**start))
            assert np.array_equal(u, plain.state(other))
            plain.mesh.forward(other, dt, 0)
            s.mesh.forward(state, dt, 0)
            low = s.prim(u)[2]
            pick = some_columns(s.nc)
            L, F1 = s.explicit_input(dt)
            X, N = s.solve(u, L, F1, dt, dt, pick)
            S = s.source(N[s.gas].sum(0), low)
            first = s.source(plain.faces(plain.mesh)[s.gas].sum(0) * dt, low)
            miss = {}
            for tag, source in (("kept", S), ("without", 0 * S), ("the first solve's", first)):
                miss[tag] = np.nanmax(abs(s.state(state)[2:4] - (u + X)[2:4] - source)) / np.nanmax(abs(S))
            print(f"{precision} {len(s.R)} species, second solve at cfl 1.5: of the largest metric source, kept {miss['kept']:.1e}, without it {miss['without']:.1e}, with the first solve's {miss['the first solve' + chr(39) + 's']:.1e}", flush=True)
            assert miss["kept"] < 0.05 and miss["without"] > 0.2 and miss["the first solve's"] > 0.2, miss


def test_fp32_follows_fp64():
    """1 and 10 steps, the filter off, and on at cfl 1.5. Where outflow is cut
    the closure's switch alone moves the state by more than FP32 does, so that
    case is compared with the closure acting on the same faces: at FP64's
    threshold, FP64 started from the rounded state."""
    runs = [(name, {}) for name in CASES] + [("ten species, wind up", {"cfl": 1.5, **FILTER})]
    for name, more in runs:
        species, kw, start, dt, _ = CASES[name]
        dt = 30.0 if more else dt  # FP64's species limiter asks to redo a step of 40 s
        same_faces = name == "cloud outflow cut"
        for steps, limit in ((1, ONE_STEP), (10, TEN_STEPS)):
            for threshold in (OLD,) if same_faces else (OLD, None):
                ends, cuts = [], []
                for precision in BOTH:
                    s = SplitSphere(precision, species, threshold=threshold, **dict(kw, **more))
                    state = s.load(s.mesh, s.start(**dict(start, cover="smooth") if species else start))
                    if same_faces and precision == "float64":
                        round_start(state)
                    cuts.append(0.0)
                    for _ in range(steps):
                        run(s, state, dt, 1)
                        cuts[-1] += s.cuts()
                    ends.append(s.state(state))
                gap = (abs(ends[1] - ends[0]) / s.size(ends[0])).max()
                kelvin = abs(s.prim(ends[1])[3] - s.prim(ends[0])[3]).max()
                print(f"{name:21s} filter {bool(more)} steps {steps:2d} threshold {threshold or 1e-6:.0e}: {gap:.1e} of the scale, {kelvin:.1e} K, cut {cuts}", flush=True)
                bound = MISSED if same_faces else limit_of(limit, True, threshold)
                assert bound is None or gap < bound, (name, more, steps, gap)
                assert not same_faces or min(cuts) > 0, cuts


def test_trace_species_do_not_amplify_rounding():
    """As in test_vic_net_flux_fp32.py, on six panels: one step in FP32, ten in
    FP64. With the filter's cutoff at FP64's round-off FP32 gives 3e-4."""
    species, kw, start, _, _ = CASES["ten species, wind up"]
    missed = []
    for p, limit in (("float32", {1: ONE_STEP}), ("float64", {1: 1e-11, 10: 1e-10})):

        def begin():
            s = SplitSphere(p, species, **dict(kw, cfl=1.5, **FILTER))
            return s, s.load(s.mesh, s.start(**dict(start, cover="smooth")))

        gaps = rounding(begin, lambda s, q: run(s, q, 30.0, 1), lambda s, q: s.state(q), lambda s, u: s.size(u), tuple(limit), seeds=(1,))
        print(f"{p} six panels, ten species, second solve, start moved by one unit: " + ", ".join(f"{g:.1e} after {n}" for n, g in gaps.items()), flush=True)
        missed += [f"{p} after {n}: {g:.1e}" for n, g in gaps.items() if not g < limit[n]]
    assert not missed, missed


def test_conservation():
    """Every species and E + P over the six panels, 20 steps, outflow cut and
    flow across every seam."""
    for species, kw in ((None, {"n": 96}), (JUPITER, {"n": 48, "cfl": 1.5, **FILTER})):
        for precision in BOTH:
            s = SplitSphere(precision, species, **kw)
            start = {"wind": 100.0, "noise": 2.0, "spin": 50.0, "shear": 100.0}
            state = s.load(s.mesh, s.start(**dict(start, cover="smooth")) if species else s.start(upper=0.0, **start))
            before, scale = s.totals(s.state(state))
            low, cut = 0.0, 0.0
            for _ in range(20):
                run(s, state, 16.0, 1)
                now = s.state(state)
                low = min(low, (now[s.gas] / now[s.gas].sum(0)).min())
                cut += s.cuts()
            drift = abs(s.totals(now)[0] - before) / scale
            print(f"{precision} {len(s.R)} species, filter {'cfl' in kw}: drift of species {drift[:-1].max():.1e}, E + P {drift[-1]:.1e}, lowest share {low:.1e}, cut {cut:.0f}", flush=True)
            assert np.isfinite(now).all() and drift.max() < KEPT[precision], drift
            assert low > LOWEST[precision] and cut > 0, (low, cut)


def test_rest_stays():
    """The reference column at rest at Earth's radius, its contact included, 40
    steps of 250 s from 5e-5 m/s noise, with and without the filter."""
    for species, kw in ((None, {}), (JUPITER, {"cfl": 1.5, **FILTER})):
        for precision in BOTH:
            args = dict(n=24, r0=6.4e6, **kw)
            s = SplitSphere(precision, species, **args)
            u = s.start(amount=0.0, cover="even") if species else s.start()
            s.load(s.mesh, u)  # builds the column
            c = s.buffer(s.mesh, "hydro.ref.column_cells")[0][:, G:-G].cpu().numpy()
            w = np.zeros_like(u)
            w[0], w[4], w[5:] = c[0], c[1], c[3:, None, None, None]
            w[1] = 5.0e-5 * np.random.default_rng(1).standard_normal(w[1].shape)
            s = SplitSphere(precision, species, **args)
            state = s.load(s.mesh, s.cons(w))
            run(s, state, 250.0, 40)
            _, v, _, T, _ = s.prim(s.state(state))
            print(f"{precision} rest, {len(s.R)} species, filter {bool(kw)}: temperature moves {abs(T - T0).max():.1e} K, wind {abs(v).max():.1e} m/s", flush=True)
            assert abs(T - T0).max() < REST and abs(v).max() < REST


def test_saturation_adjustment():
    """Cloud made and removed at the end of a step, the filter at cfl 1.5: total
    water, the other gases and E + P are kept, and FP32 makes FP64's cloud."""
    rx = [{"equation": "H2O <=> H2O(l)", "type": "nucleation", "rate-constant": {"formula": "h2o_ideal"}}]
    ends = []
    for precision in BOTH:
        kw = dict(n=24, cfl=1.5, reactions=rx, vapour=(0.12, 0.01), temperature=280.0, **FILTER)
        s = SplitSphere(precision, WATER, **kw)
        state = s.load(s.mesh, clouds_at(s, amount=0.0, lower=0.12, upper=0.01, T=280.0, noise=1.0, spin=20.0))
        before, scale = s.totals(s.state(state))
        most, low = 0.0, 0.0
        for _ in range(10):
            run(s, state, 30.0, 1)
            now = s.state(state)
            most = max(most, now[7].max())
            low = min(low, (now[s.gas] / now[s.gas].sum(0)).min())
        after = s.totals(now)[0]
        water = abs(after[2:4].sum() - before[2:4].sum()) / before[2:4].sum()
        rest = (abs(after - before) / scale)[[0, 1, -1]]
        print(f"{precision} adjustment: water {water:.1e}, H2 and He {rest[:2].max():.1e}, E + P {rest[-1]:.1e}, most cloud {most:.3e} kg/m3, cloud mass {after[3]:.6e}, lowest share {low:.1e}", flush=True)
        limit = 1e-12 if precision == "float64" else KEPT[precision]
        assert water < limit and rest.max() < limit and most > 1e-4 and low > LOWEST[precision]
        ends.append((now, after[3]))
    gap = (abs(ends[1][0] - ends[0][0]) / s.size(ends[0][0])).max()
    print(f"P32 from P64: {gap:.1e} of the scale, cloud mass {abs(ends[1][1] / ends[0][1] - 1):.1e}")
    assert gap < MISSED and abs(ends[1][1] / ends[0][1] - 1) < 0.01


def test_schemes_1_and_9_run():
    """FP32, steps of the block's own size: finite, no redo, schemes 1 and 9
    bitwise the same."""
    for species, filt, cfl, steps in ((JUPITER, FILTER, 1.5, 10), (None, FILTER, 1.5, 10), (JUPITER, {}, 0.7, 5)):
        ends = []
        for scheme in (1, 9):
            s = SplitSphere("float32", species, r0=2.0e5, scheme=scheme, cfl=cfl, **filt)
            state = s.load(s.mesh, s.start(noise=1.0, spin=30.0, shear=20.0, **({"amount": 0.01} if species else {})))
            for _ in range(steps):
                dt = s.mesh.max_time_step(state)
                run(s, state, dt, 1)
            assert all(float(t[0]) > 0 for t in s.buffer(s.mesh, "hydro.icorr.net_flux_stats"))
            ends.append((s.state(state), s.faces(s.mesh)))
        assert np.isfinite(ends[0][0]).all()
        assert all(np.array_equal(a, b) for a, b in zip(*ends)), (species is None, bool(filt), cfl)
        print(f"{len(s.R)} species, filter {bool(filt)}, cfl {cfl}: {steps} steps, the last {dt:.1f} s, schemes 1 and 9 bitwise equal", flush=True)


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
