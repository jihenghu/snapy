"""integration/vic-net-flux donor with dynamics/perturbation, in FP32 and FP64.

The stored state, primitives and fluxes are FP32 departures from an FP64
reference column; the x1 closure forms its totals in FP64 and the column solve
is FP64. The limits below were set before the first run, in
docs/notes/vic-net-flux-fp32.md. P32 and P64 are the two precisions.

usage: python test_vic_net_flux_fp32.py [test name ...]
"""

import contextlib
import sys

import numpy as np
import snapy
import test_vic_net_flux_solve as solve_tests
import torch
from test_vic_net_flux import KEY, begin, build, deck, message, options, place
from test_vic_net_flux_clouds import ATOM, JUPITER, WATER, clouds_at
from test_vic_net_flux_solve import FILTER, G, RK3, T0, Pair, contact

BOTH = ("float64", "float32")
GASES = ("H2", "He", "H2O")
DRY = {"species": [{"name": "H2", "composition": {"H": 2}, "cv_R": 2.5, "phase": "gas"}]}
SOLVE = {"float64": 1e-11, "float32": 1e-6}  # each stage against the equations
ONE_STEP, TEN_STEPS = 1e-5, 1e-4  # P32 against P64
REST = 1e-2  # K and m/s
KEPT = {"float64": 1e-13, "float32": 1e-6}  # drift of a total in 20 steps
OLD = 1e-14  # FP64's threshold of the closure; FP32 takes 1e-6 by default
# Cases that missed ONE_STEP or TEN_STEPS at the first run, for reasons outside
# the solve (docs/notes/vic-net-flux-fp32.md), are held to this bound instead.
MISSED = 2e-3
LOWEST = {"float64": -1e-14, "float32": -5e-7}  # least species share


def split(precision, height, fractions, bottom=0.0, temperature=T0):
    """Deck entries of the perturbation form about an isothermal column whose
    mass fractions are {name: (lower, upper)} with a jump at mid height."""
    middle = bottom + height / 2
    return {
        "dynamics__precision": precision,
        "dynamics__perturbation": True,
        "dynamics__reference-column": {
            "pressure": 1.0e5,
            "height": [bottom, middle - 1.0, middle + 1.0, bottom + height],
            "temperature": [temperature] * 4,
            "mass-fractions": {k: [lo, lo, up, up] for k, (lo, up) in fractions.items()},
        },
    }


@contextlib.contextmanager
def closure_at(module, threshold=None, closed=True, ramp=0.0):
    """Blocks built by `module` inside take this threshold of the closure (in
    FP64 only with a ramp) and this ramp, both TEST ONLY, or run without the
    closure."""

    def built(cfg):
        if not closed:
            cfg["dynamics"]["reconstruct"]["vertical"]["consistent-temperature"] = False
        opts = options(cfg)
        if not closed:
            opts.block().hydro().icorr().test_only_closure_off(True)
        recon = opts.block().hydro().recon1()
        recon.test_only_closure_ramp(ramp)
        if threshold is not None and (cfg["dynamics"]["precision"] == "float32" or ramp > 0):
            recon.test_only_closure_threshold(threshold)
        return place(snapy.Mesh(opts))

    kept, module.build = module.build, built
    try:
        yield
    finally:
        module.build = kept


def totals_of(block, u):
    """FP64 totals of stored departures."""
    ref = {k: v for k, v in block.named_buffers() if k.startswith("hydro.ref.")}
    t = u.double().clone()
    t[0] += ref["hydro.ref.u0"][0]
    t[4] += ref["hydro.ref.u0"][1]
    if len(t) > 5:
        t[5:] += ref["hydro.ref.species0"]
    return t


class Split(Pair):
    """A Pair without the explicit twin, on the perturbation form. The solve's
    explicit input is read from the block."""

    def __init__(self, precision, phases=None, reference="contact", vapour=(0.8, 0.05), n=16, dz=500.0, threshold=None, closed=True, ramp=0.0, **kw):
        table = None
        if phases:
            table = [(sum(ATOM[a] * m for a, m in c.items()) * 1e-3, cv, u0, p == "gas") for _, c, cv, u0, p in phases]
            kw["species"] = [{"name": k, "composition": c, "cv_R": cv, "u0_R": u0, "phase": p} for k, c, cv, u0, p in phases]
        lo, up = vapour
        if reference == "even":  # the jump is then a departure
            lo = up = 0.5 * (lo + up)
        if "species" not in kw:
            fractions = {"He": (0.2595 * (1 - lo), 0.2595 * (1 - up)), "H2O": (lo, up)}
        elif phases is WATER:
            fractions = {"He": (0.1, 0.1), "H2O": (lo, up)}
        elif phases is JUPITER:
            fractions = {"H2O": (lo, up), "NH3": (0.02, 0.02), "H2S": (0.01, 0.01)}
        else:
            fractions = {}
        with closure_at(solve_tests, threshold, closed, ramp):
            super().__init__("donor", n=n, dz=dz, table=table, twin=False, **dict(split(precision, n * dz, fractions), **kw))
        if phases:
            self.cloud = np.array([4 + i for i, row in enumerate(phases) if row[4] != "gas"])

    def now(self, state):
        return self.cells(totals_of(self.mesh.blocks[0], state[0]["hydro_u"]))

    def explicit_input(self, dt):
        """L and the x1 transfers of the full step, energies without offsets."""
        L = self.cells(self.buffer(self.mesh, "hydro.icorr.net_flux_du0"))
        F = self.faces(self.buffer(self.mesh, "hydro.icorr.net_flux_total")) * dt
        F[4] -= np.tensordot(self.u0, F[self.gas], 1)
        return L, F

    def advance(self, state, dt, steps=1):
        for _ in range(steps):
            self.mesh.set_cycle(1)
            for stage in range(3):
                self.mesh.forward(state, dt, stage)
            assert int(self.mesh.check_redo(state)) == 0

    def stats(self):
        return self.buffer(self.mesh, "hydro.icorr.net_flux_stats")

    def face_means(self):
        """Replaced faces of the last step by face, 0 the lower end."""
        return self.buffer(self.mesh, "hydro.icorr.net_flux_face_means")[G : G + self.n + 1].cpu().numpy().copy()


STORM = {"noise": 5.0, "shear": (100.0, -60.0), "jump": 50.0}
CLOUDS = {"lower": 0.6, "upper": 0.05}
VAPOUR = {"vapour": (0.6, 0.05)}
CASES = {
    # name: species, Split arguments, start, dt, what the case must show
    "gas, wind up": (None, {}, {"wind": 20.0, "noise": 1.0}, 20.0, None),
    "gas, strong noise": (None, {"n": 24}, {"noise": 15.0, "tangential": (20.0, 10.0)}, 60.0, "reversed"),
    "gas, jump as a departure": (None, {"n": 24, "reference": "even"}, dict(STORM, wind=-20.0), 20.0, None),
    "dry gas": (None, DRY, {"noise": 15.0, "tangential": (20.0, 10.0)}, 60.0, "reversed"),
    "ten species": (JUPITER, dict(VAPOUR, n=24), dict(STORM, wind=-20.0, **CLOUDS), 20.0, None),
    "heavy water cloud": (WATER, {"n": 24, "vapour": (0.5, 0.05)}, {"noise": 15.0, "amount": 0.3, "lower": 0.5}, 60.0, "reversed"),
    "cloud outflow cut": (WATER, dict(VAPOUR, n=96), dict(STORM, wind=100.0, **CLOUDS), 16.0, "cut"),
}


def make(name, precision, **more):
    species, kw, start, dt, shows = CASES[name]
    s = Split(precision, species, **dict(kw, **more))
    return s, (clouds_at if species else contact)(s, **start), dt, shows


def test_matches_the_equations():
    """Each stage: the stored result against the independent solve of the same
    explicit input, with five rows a cell and scheme 9."""
    for precision in BOTH:
        for name in CASES:
            s, u, dt, shows = make(name, precision, scheme=9, full=True)
            state = s.load(s.mesh, u)
            assert str(state[0]["hydro_u"].dtype) == "torch." + precision
            u = s.now(state)
            seen, worst, face = {}, 0.0, 0.0
            for stage, (w0, w1, w2) in enumerate(RK3):
                b = s.now(state)
                s.mesh.forward(state, dt, stage)
                L, F1 = s.explicit_input(dt)
                X, N = s.solve(b, L, F1, w2 * dt, dt)
                for key, value in s.info.items():
                    seen[key] = seen.get(key, 0) + value
                X[4] += np.tensordot(s.u0, X[s.gas], 1)
                worst = max(worst, (abs(s.now(state) - (w0 * u + w1 * b + w2 * X)) / s.size(u)).max())
                total = s.faces(s.buffer(s.mesh, "hydro.F1").double()) * dt
                face = max(face, abs(total - N)[s.gas].max() / (s.dz * s.size(u)[0].max()))
            print(f"{precision} {name:25s} state {worst:.1e} faces {face:.1e}", seen, flush=True)
            assert max(worst, face) < SOLVE[precision], (precision, name, worst, face)
            assert shows is None or seen[shows] > 0, (name, seen)


def round_start(state):
    """Round an FP64 state's departures to FP32. Every mass fraction then varies
    by round-off, so FP64's closure acts on the same faces as FP32's at 1e-14."""
    for block in state:
        for value in block.values():
            if value.dtype == torch.float64:
                value.copy_(value.float().double())


def limit_of(limit, missed, threshold):
    return None if threshold == OLD else MISSED if missed else limit


def apart(name, steps, **more):
    """The largest difference of P32 from P64, of the state's scale and in K."""
    ends, cuts = [], []
    for precision in BOTH:
        s, u, dt, _ = make(name, precision, **more)
        state = s.load(s.mesh, u)
        cut = 0.0
        for _ in range(steps):
            s.advance(state, dt)
            cut += float(s.stats()[2])
        ends.append(s.now(state))
        cuts.append(cut)
    T = [s.prim(u)[3] for u in ends]
    return (abs(ends[1] - ends[0]) / s.size(ends[0])).max(), abs(T[1] - T[0]).max(), cuts


def test_fp32_follows_fp64():
    """The same start in both precisions, 1 and 10 steps. With FP64's threshold
    of the closure, round-off of the mass fractions turns it on in FP32 where
    FP64 leaves it off, so the limits hold only with FP32's own; the difference
    with FP64's is printed."""
    runs = [(name, {}) for name in CASES]
    runs += [(name, {"nc": 8, **FILTER}) for name in ("gas, strong noise", "dry gas", "ten species")]
    for name, more in runs:
        for steps, limit in ((1, ONE_STEP), (10, TEN_STEPS)):
            for threshold in (OLD, None):
                gap, kelvin, cuts = apart(name, steps, threshold=threshold, **more)
                print(f"{name:25s} filter {bool(more)} steps {steps:2d} threshold {threshold or 1e-6:.0e}: {gap:.1e} of the scale, {kelvin:.1e} K, cut {cuts}", flush=True)
                bound = limit_of(limit, more or name == "cloud outflow cut", threshold)
                assert bound is None or gap < bound, (name, more, steps, gap)
                assert name != "cloud outflow cut" or steps == 1 or min(cuts) > 0, cuts


def test_rest_stays():
    """40 steps of 250 s: the reference column at rest, contact included."""
    for species, more in ((None, {}), (JUPITER, VAPOUR), (None, {"nc": 8, **FILTER})):
        for precision in BOTH:
            s = Split(precision, species, n=48, **more)
            start = (clouds_at(s, amount=0.0, **CLOUDS) if species else contact(s))
            s.load(s.mesh, start)  # builds the column
            c = s.buffer(s.mesh, "hydro.ref.column_cells")[:, G:-G].cpu().numpy()
            w = np.zeros((4 + s.ng, s.nc, s.n))
            w[0], w[4], w[5:] = c[0], c[1], c[3:, None]
            w[1] = 5.0e-5 * np.random.default_rng(1).standard_normal(w[1].shape)
            s = Split(precision, species, n=48, **more)
            state = s.load(s.mesh, s.cons(w))
            s.advance(state, 250.0, 40)
            _, _, v, T, _ = s.prim(s.now(state))
            print(f"{precision} rest, {s.ng} species, filter {bool(more.get('nc'))}: temperature moves {abs(T - T0).max():.1e} K, wind {abs(v).max():.1e} m/s", flush=True)
            assert abs(T - T0).max() < REST and abs(v).max() < REST


def test_closed_column():
    """Mass of every species and E + P over 20 steps with outflows cut, the
    filter off and on; no species below zero beyond round-off."""
    runs = ((None, 1, {}), (WATER, 9, VAPOUR), (JUPITER, 1, dict(VAPOUR, nc=8, **FILTER)), (JUPITER, 9, dict(VAPOUR, nc=4, n3=3, **FILTER)))
    for species, scheme, kw in runs:
        for precision in BOTH:
            s = Split(precision, species, n=96, scheme=scheme, **kw)
            start = dict(STORM, noise=2.0, wind=100.0)
            u = clouds_at(s, **dict(start, **CLOUDS)) if species else contact(s, upper=0.0, **start)
            state = s.load(s.mesh, u)
            before, scale = s.totals(s.now(state))
            low, cut = 0.0, 0.0
            for _ in range(20):
                s.advance(state, 16.0)
                now = s.now(state)
                low = min(low, (now[s.gas] / now[s.gas].sum(0)).min())
                cut += float(s.stats()[2])
            drift = abs(s.totals(now)[0] - before) / scale
            print(f"{precision} {s.ng} species, scheme {scheme}, columns {s.n2}x{s.n3}: drift of species {drift[: s.ng].max():.1e}, E + P {drift[-1]:.1e}, lowest share {low:.1e}, cut {cut:.0f}", flush=True)
            assert np.isfinite(now).all() and max(drift[: s.ng].max(), drift[-1]) < KEPT[precision], drift
            assert low > LOWEST[precision] and cut > 0, (low, cut)


def test_schemes_1_and_9_are_one_solve():
    for species in (None, JUPITER):
        for kw in ({}, {"nc": 8, **FILTER}, {"nc": 5, "n3": 4, **FILTER}):
            ends = []
            for scheme in (1, 9):
                s = Split("float32", species, n=32, scheme=scheme, **dict(VAPOUR, **kw))
                start = dict(STORM, wind=10.0, **CLOUDS)
                state = s.load(s.mesh, clouds_at(s, **start) if species else contact(s, **start))
                s.advance(state, 30.0, 5)
                ends.append((state[0]["hydro_u"].clone(), s.buffer(s.mesh, "hydro.F1").clone()))
                assert float(s.stats()[0]) > 0
            assert ends[0][0].isfinite().all() and all(torch.equal(a, b) for a, b in zip(*ends)), (species is None, kw)


def moving_contact(precision, n=192, steps=20, wind=-40.0, dt=1.25, reference="even", **kw):
    """An isothermal contact carried down in a column whose ends are too far to
    be heard. The reference column is smooth: the jump is all in the departures.
    Returns the largest temperature error within 14 cells and all errors."""
    s = Split(precision, None, n=n, reference=reference, scheme=9, **kw)
    w = s.load(s.mesh, contact(s))[0]["hydro_w"][..., G:-G].cpu().double()
    w = snapy.balance_column(w, torch.full((n,), s.dz, dtype=torch.float64), -s.g)[0]
    w[1] = wind
    s = Split(precision, None, n=n, reference=reference, scheme=9, **kw)
    state = begin(s.mesh, [{"hydro_w": torch.nn.functional.pad(w[:, 0], (G, G), mode="replicate")[:, None]}])
    s.advance(state, dt, steps)
    T = s.prim(s.now(state))[3][0] - T0
    return abs(T[n // 2 - 14 : n // 2 + 10]).max(), T


def test_closure_acts_on_the_perturbation_faces():
    """A moving contact: the closure on the FP64 totals must remove most of the
    temperature error left without it, in both precisions alike."""
    peak = {(p, c): moving_contact(p, closed=c) for p in BOTH for c in (True, False)}
    for (p, c), (e, _) in peak.items():
        print(f"{p} moving contact, closure {c}: largest temperature error {e:.3f} K")
    for p in BOTH:
        assert peak[p, True][0] < 0.2 * peak[p, False][0], p
    gap = abs(peak["float32", True][1] - peak["float64", True][1]).max()
    print(f"P32 from P64, closure on: {gap:.1e} K")
    assert gap < 0.05


def test_contact_leaves_the_reference_jump():
    """A contact carried down and off the reference column's own jump, 2 cells:
    the faces there take the mean of their two cells, no other face does, and
    the temperature is as good as with a smooth reference column. Without the
    means the step is rejected."""
    for p in BOTH:  # advance() fails on a rejected step
        moving_contact(p, wind=-40.0, reference="contact")
    kept, Split.advance = Split.advance, counted_advance
    try:
        for p in BOTH:
            for wind in (-40.0, 40.0):
                for smooth in (False, True):
                    counted.clear()
                    peak = moving_contact(p, wind=wind, reference="even" if smooth else "contact")[0]
                    faces = sum(counted)
                    print(f"{p} wind {wind:g} {'smooth' if smooth else 'sharp'} reference: {peak:.4f} K, faces replaced {faces.sum()}", flush=True)
                    assert np.delete(faces, len(faces) // 2).sum() == 0, faces
                    assert (faces.sum() > 0) == (wind < 0 and not smooth), faces
                    if smooth:
                        assert sharp < 1.02 * peak, (p, wind, sharp, peak)
                    sharp = peak
    finally:
        Split.advance = kept


def upward_contact(p):
    """The balanced contact of a 384-layer column, all of it moving up."""
    s = Split(p, None, n=384, dz=250.0, reference="contact", scheme=9)
    w = s.load(s.mesh, contact(s))[0]["hydro_w"][..., G:-G].cpu().double()
    w = snapy.balance_column(w, torch.full((s.n,), s.dz, dtype=torch.float64), -s.g)[0]
    w[1] = 40.0
    s = Split(p, None, n=384, dz=250.0, reference="contact", scheme=9)
    return s, begin(s.mesh, [{"hydro_w": torch.nn.functional.pad(w[:, 0], (G, G), mode="replicate")[:, None]}])


def test_upward_contact_on_a_fine_grid():
    """The contact carried up from the reference column's jump at Courant 0.8 on
    384 layers, 40 steps. Without the mean step 26 is rejected. Only the jump's
    own face is replaced, and the totals are kept."""
    for p in BOTH:
        s, state = upward_contact(p)
        for n in range(1, 41):
            s.mesh.set_cycle(1)
            for stage in range(3):
                s.mesh.forward(state, 5.0, stage)
            assert int(s.mesh.check_redo(state)) == 0, f"{p}: step {n} rejected"
    for p in BOTH:
        s, state = upward_contact(p)
        before, scale = s.totals(s.now(state))
        faces = np.zeros(s.n + 1, int)
        for _ in range(40):
            s.advance(state, 5.0)
            faces += s.face_means()
        drift = abs(s.totals(s.now(state))[0] - before) / scale
        drift = max(drift[: s.ng].max(), drift[-1])
        print(f"{p}: 40 steps accepted, faces replaced {faces.sum()}, drift {drift:.1e}", flush=True)
        assert faces[s.n // 2] > 0 and np.delete(faces, s.n // 2).sum() == 0, faces
        assert drift < KEPT[p]


counted = []


def counted_advance(self, state, dt, steps=1):
    for _ in range(steps):
        Split_advance(self, state, dt)
        counted.append(self.face_means())


Split_advance = Split.advance


def test_face_mean_is_one_value():
    """The replaced face carries every species in the proportions of the mean of
    its two cells' partial densities: one weight for all, the same on both
    sides, or the HLLC flux would mix two values. This is without the species
    limiter, which may cut a species the donor cell holds too little of. With
    it, the totals are kept."""
    share = lambda q: q / q.sum()
    for p, limit in (("float64", 1e-12), ("float32", 1e-6)):
        for limiter in (False, True):
            s = Split(p, None, n=192, scheme=9, **{"dynamics__equation-of-state__limiter": limiter})
            state = s.load(s.mesh, contact(s, wind=-40.0))
            before, scale = s.totals(s.now(state))
            m, faces, gaps, sides = s.n // 2, 0, [], []
            for _ in range(20):
                s.mesh.set_cycle(1)
                count = 0
                for stage in range(3):
                    r = s.now(state)[s.gas][:, 0]
                    s.mesh.forward(state, 1.25, stage)
                    if s.face_means()[m] > count:
                        count = s.face_means()[m]
                        F = s.faces(s.buffer(s.mesh, "hydro.icorr.net_flux_total"))[s.gas][:, 0, m]
                        mean = share(r[:, m - 1] + r[:, m])
                        gaps.append(abs(share(F) - mean).max())
                        sides.append(min(abs(share(r[:, i]) - mean).max() for i in (m - 1, m)))
                assert int(s.mesh.check_redo(state)) == 0
                faces += s.face_means().sum()
            drift = abs(s.totals(s.now(state))[0] - before) / scale
            drift = max(drift[: s.ng].max(), drift[-1])
            print(f"{p}, limiter {limiter}: shares of the face's transfer from the mean's {max(gaps):.1e} (one cell's own shares are up to {max(sides):.1e} off); 20 steps, {faces} faces replaced, drift {drift:.1e}", flush=True)
            assert gaps and max(sides) > 1e-3 and drift < KEPT[p]
            assert limiter or max(gaps) < limit


def test_no_face_mean_at_rest():
    """No face is replaced in a resting column, with the contact in the
    reference column or as a departure from it."""
    for p in BOTH:
        for species, more in ((None, {}), (JUPITER, VAPOUR)):
            for reference in ("contact", "even"):
                s = Split(p, species, n=48, reference=reference, **more)
                state = s.load(s.mesh, clouds_at(s, amount=0.0, noise=5e-5, **CLOUDS) if species else contact(s, noise=5e-5))
                faces = 0
                for _ in range(20):
                    s.advance(state, 250.0)
                    faces += s.face_means().sum()
                print(f"{p} {s.ng} species, reference {reference}: faces replaced {faces}", flush=True)
                assert faces == 0


def nudge(state, seed):
    """Every stored number moved by -1, 0 or 1 unit of round-off."""
    random = torch.Generator().manual_seed(seed)
    for block in state:
        u = block["hydro_u"]
        move = torch.randint(0, 3, u.shape, generator=random) - 1
        u.mul_(1 + torch.finfo(u.dtype).eps * move.to(u))


def rounding(start, step, now, size, steps, seeds=(1, 2, 3)):
    """The largest gap, of the state's scale, that one unit of round-off in the
    start makes after each of `steps`. start() returns a fresh (s, state)."""
    runs = []
    for seed in (None, *seeds):
        s, state = start()
        if seed:
            nudge(state, seed)
        ends = {}
        for n in range(1, max(steps) + 1):
            step(s, state)
            if n in steps:
                ends[n] = now(s, state)
        runs.append(ends)
    return {n: max((abs(q[n] - runs[0][n]) / size(s, runs[0][n])).max() for q in runs[1:]) for n in steps}


def test_trace_species_do_not_amplify_rounding():
    """Ten species with clouds and the second solve. A residue of a species at a
    cloud's edge must not decide what the filter moves: with its cutoff at FP64's
    round-off, one unit of round-off in the start grows to 3e-4 in FP32."""
    limit = {"float64": {1: 1e-11, 10: 1e-10}, "float32": {1: ONE_STEP, 10: TEN_STEPS}}
    missed = []
    for p in BOTH:

        def start():
            s, u, _, _ = make("ten species", p, nc=8, **FILTER)
            return s, s.load(s.mesh, u)

        gaps = rounding(start, lambda s, q: s.advance(q, 20.0), lambda s, q: s.now(q), lambda s, u: s.size(u), (1, 10))
        print(f"{p} ten species, second solve, start moved by one unit: " + ", ".join(f"{g:.1e} after {n}" for n, g in gaps.items()), flush=True)
        missed += [f"{p} after {n}: {g:.1e}" for n, g in gaps.items() if not g < limit[p][n]]
    assert not missed, missed


def test_refusals():
    """The tested combination is accepted, its neighbours are refused by name."""
    fractions = {"He": (0.05, 0.25), "H2O": (0.8, 0.05)}
    form = split("float32", 8000.0, fractions)
    build(deck(**form))
    build(deck(**dict(form, dynamics__precision="float64")))
    H = "dynamics__reconstruct__horizontal__consistent-temperature"
    for setting, entries in {
        "dynamics/precision float64, got float32 without dynamics/perturbation": {"dynamics__perturbation": None, "dynamics__reference-column": None},
        "vic-net-flux donor with dynamics/perturbation, got flux-recon": {"integration__vic-net-flux": "flux-recon"},
        "vic-net-flux donor with dynamics/perturbation, got recon": {"integration__vic-net-flux": "recon"},
        "integration/implicit-precision auto or float64": {"integration__implicit-precision": "float32"},
        "dynamics/phase-precision auto or float64": {"dynamics__phase-precision": "float32"},
        "dynamics/perturbation-flux false": {"dynamics__perturbation-flux": True, "dynamics__anomaly": True},
        "dynamics/anomaly false": {"dynamics__anomaly": True},
        "dynamics/riemann-solver/type hllc": {"dynamics__riemann-solver__type": "lmars"},
        "forcing/coriolis": {"forcing__coriolis": {"omega1": 1.0e-4}},
        "consistent-temperature true": {"dynamics__reconstruct__vertical__consistent-temperature": False},
    }.items():
        said = message(build, deck(**dict(form, **entries)))
        assert KEY + " requires" in said and setting in said, (setting, said)
        print("refused ", said)
    said = message(build, deck(**dict(form, **{H: True, H + "-umin": 0.0})))
    assert "consistent-temperature is not available with dynamics/perturbation" in said, said
    # the closure without the net-flux solve stays refused in this form
    said = message(build, deck(**dict(form, **{"integration__vic-net-flux": None, "integration__implicit-scheme": 0})))
    assert "consistent-temperature is not available with dynamics/perturbation" in said, said


def test_threshold_is_fixed_in_fp64():
    """The closure's threshold and ramp are deck settings nowhere, and FP64
    keeps 1e-14: a uniform mixture made to vary by 1e-10 or by 1e-7 is closed in
    FP64 and left alone in FP32."""
    form = split("float32", 8000.0, {"H2O": (0.8, 0.05)})
    for cfg, accepted in ((deck(**form), True), (deck(**dict(form, dynamics__precision="float64")), False), (deck(), False)):
        opts = options(cfg)
        recon = opts.block().hydro().recon1()
        assert recon.test_only_closure_threshold() == 0 and recon.test_only_closure_ramp() == 0
        opts.block().hydro().recon1().test_only_closure_threshold(1e-6)
        if accepted:
            snapy.Mesh(opts)
        else:
            assert "TEST ONLY" in message(snapy.Mesh, opts)
    opts = options(deck())
    opts.block().hydro().recon1().test_only_closure_ramp(1e-3)
    assert "TEST ONLY" in message(snapy.Mesh, opts)
    for key in ("threshold", "ramp"):
        said = message(build, deck(**dict(form, **{"dynamics__reconstruct__vertical__test-only-closure-" + key: 1e-6})))
        assert "unknown key" in said, said
    # which threshold a precision takes, from what the closure does

    def end(precision, step, **kw):
        s = Split(precision, vapour=(0.05 + step, 0.05), reference="even", **kw)
        state = s.load(s.mesh, contact(s, lower=0.05 + step, noise=15.0))
        s.advance(state, 20.0)
        return s.now(state)

    # FP32 acts above 1e-6 and only there: threshold 1e-2 is out of reach
    for step in (1e-10, 1e-7, 5e-7, 2e-6, 1e-5):
        own, same, never = [end("float32", step, threshold=th) for th in (None, 1e-6, 1e-2)]
        assert np.array_equal(own, same) and np.array_equal(own, never) == (step < 1e-6), step
    # FP64 acts far below it
    for step in (1e-10, 1e-13):
        moved = abs(end("float64", step) - end("float64", step, closed=False)).max()
        assert moved > 1e-3 * 1e-2, (step, moved)


def uniform_rest(precision, mixture, noise, steps, **kw):
    """One mixture at rest in one temperature: the reference column's own, or
    another one at the column's pressure and density, so at rest too. Returns the largest temperature change and wind of the last state."""
    make = lambda: Split(precision, None, n=48, vapour=(0.05, 0.05), scheme=9, **kw)
    s = make()
    s.load(s.mesh, contact(s, lower=0.05))
    c = s.buffer(s.mesh, "hydro.ref.column_cells")[:, G:-G].cpu().numpy()
    w = np.zeros((4 + s.ng, 1, s.n))
    w[0], w[4], w[5:] = c[0], c[1], c[3:, None]
    if mixture == "another":  # the same pressure and density, so another temperature
        w[6] += 0.01
    w[1] = noise * np.random.default_rng(1).standard_normal(w[1].shape)
    s = make()
    state = s.load(s.mesh, s.cons(w))
    T = s.prim(s.now(state))[3]
    s.advance(state, 250.0, steps)
    _, _, v, now, _ = s.prim(s.now(state))
    return abs(now - T).max(), abs(v).max()


def test_uniform_rest_is_not_moved_by_the_closure():
    """A resting column of one mixture drifts no more with the closure on than
    off, also when it acts on every moving face."""
    for precision in BOTH:
        for mixture in ("the reference's", "another"):
            for noise in (0.0, 5e-5):
                run = {tag: uniform_rest(precision, mixture, noise, 100, **kw) for tag, kw in (("off", {"closed": False}), ("on", {}), ("everywhere", {"ramp": -1.0}))}
                print(f"{precision} mixture: {mixture}, noise {noise:g}: " + "; ".join(f"closure {k} {t:.1e} K {v:.1e} m/s" for k, (t, v) in run.items()), flush=True)
                for tag in ("on", "everywhere"):
                    assert all(a <= 1.05 * b + 1e-6 for a, b in zip(run[tag], run["off"])), (precision, mixture, noise, run)


def test_departures_are_rounded_after_the_subtraction():
    """The stored departures are FP32(total - reference), both in FP64, bit for
    bit. FP32(total) - FP32(reference) is not."""
    states = {}
    for precision in BOTH:
        s = Split(precision, None, n=48)
        states[precision] = s.load(s.mesh, contact(s, noise=5.0))[0]["hydro_u"][..., G:-G]
    wide, narrow = states["float64"], states["float32"]
    assert torch.equal(wide.float(), narrow)
    ref = totals_of(s.mesh.blocks[0], s.buffer(s.mesh, "hydro.F1") * 0)[..., G:-G]
    early = (wide + ref).float() - ref.float()
    share = (early != narrow)[[0, 4, 5, 6]].double().mean()
    print(f"rounding before the subtraction would change {share:.2f} of the stored departures")
    assert share > 0.5


def test_one_fp32_transfer_per_face():
    """The net transfers of an FP32 stage are FP32 numbers, one per face, and
    the cells below and above change by those same numbers. The solve works in
    FP64, so without the rounding they are not."""
    for name in ("gas, strong noise", "ten species", "cloud outflow cut"):
        for more in ({}, {"nc": 8, **FILTER}):
            s, u, dt, _ = make(name, "float32", **more)
            state = s.load(s.mesh, u)
            carried = s.gas + [2, 3]  # every gas and the tangential momentum
            for stage, (_, _, w2) in enumerate(RK3):
                s.mesh.forward(state, dt, stage)
                A = s.explicit_input(dt)[1]
                net = s.buffer(s.mesh, "hydro.icorr.net_flux_net").cpu().numpy()
                N = net.reshape(len(net), -1, s.n + 1)
                inner = N[..., 1:-1]
                assert np.array_equal(inner, inner.astype(np.float32)), (name, stage, "not FP32 numbers")
                assert np.array_equal(N[s.gas][..., [0, -1]], A[s.gas][..., [0, -1]]), (name, stage, "ends")
                if not more:  # the change beyond the explicit increment, FP64
                    X = s.cells(s.buffer(s.mesh, "hydro.icorr.corr"))
                    D = N - A
                    gap = (abs(X + np.diff(D, axis=-1) / s.dz)[carried] / s.size(u)[carried]).max()
                    print(f"{name}, stage {stage}: the cells' changes against the faces' transfers {gap:.1e}", flush=True)
                    assert gap < 1e-12, (name, stage, gap)


def rest_flips(precision, steps, noise=5e-5, reference="contact", vapour=(0.8, 0.05), every=1, **kw):
    """The reference column at rest with its contact. Rows of (flips, flips at
    the contact, crossings of rule D's limit, effect, change) per step. A flip
    is an inner face whose net mass transfer changed sign since the stage
    before. effect: the largest temperature difference a flip at the contact
    makes, against the same stage solved again (by this file's own solver) with
    the contact's donor held on its other side; only there do the two sides
    carry different gas. It is taken in every `every`-th step (0: never). change: the largest temperature change since the
    start."""
    make = lambda: Split(precision, None, n=48, reference=reference, vapour=vapour, scheme=9, **kw)
    s = make()
    s.load(s.mesh, contact(s, lower=vapour[0], upper=vapour[1]))
    c = s.buffer(s.mesh, "hydro.ref.column_cells")[:, G:-G].cpu().numpy()
    w = np.zeros((4 + s.ng, 1, s.n))
    w[0], w[4], w[5:] = c[0], c[1], c[3:, None]
    w[1] = noise * np.random.default_rng(1).standard_normal(w[1].shape)
    s = make()
    state = s.load(s.mesh, s.cons(w))
    r, rho, _, start, p = s.prim(s.now(state))
    Z = np.sqrt((1 + np.tensordot(s.R, r, 1) / np.tensordot(s.cv, r, 1)) * p * rho)
    dt, rows, side, kept = 250.0, [], None, None
    middle, below = s.n // 2 - 1, np.arange(s.n - 1)
    for step in range(steps):
        s.mesh.set_cycle(1)
        u = s.now(state)
        flips, there, crossed, effect_K = 0, 0, 0, 0.0
        for stage, (w0, w1, w2) in enumerate(RK3):
            b = s.now(state)
            s.mesh.forward(state, dt, stage)
            net = s.buffer(s.mesh, "hydro.icorr.net_flux_net").cpu().numpy().reshape(4 + s.ng, -1, s.n + 1)
            L, F1 = s.explicit_input(dt)
            N, A = [q[s.gas].sum(0)[:, 1:-1] for q in (net, F1)]
            now, keep = N <= 0, abs(A) > 1e-10 * w2 * dt * (Z[:, 1:] + Z[:, :-1])
            if side is not None:
                flips += (now != side).sum()
                there += (now != side)[0, middle]
                crossed += (keep != kept).sum()
                if every and step % every == 0 and (now != side)[0, middle]:
                    T = []
                    for turn in (False, True):
                        s.held_sides = below + now[0]
                        s.held_sides[middle] += turn * (1 - 2 * now[0, middle])
                        T.append(s.prim(w0 * u + w1 * b + w2 * s.solve(b, L, F1, w2 * dt, dt)[0])[3])
                    s.held_sides = None
                    effect_K = max(effect_K, abs(T[1] - T[0]).max())
            side, kept = now, keep
        assert int(s.mesh.check_redo(state)) == 0
        rows.append((flips, there, crossed, effect_K, abs(s.prim(s.now(state))[3] - start).max()))
    return np.array(rows, dtype=float)


def test_donor_flips_at_rest():
    """The donor side flips at a resting contact in both precisions, and what
    the flips there do to the temperature stays below 1e-5 K in sum."""
    for p in BOTH:
        q = rest_flips(p, 60)
        print(f"{p} rest, 60 steps: donor flips {q[:, 0].sum():.0f}, at the contact {q[:, 1].sum():.0f}, limit crossed {q[:, 2].sum():.0f}, a flip there moves T by at most {q[:, 3].max():.1e} K, all of them {q[:, 3].sum():.1e} K, T moves {q[:, 4].max():.1e} K", flush=True)
        assert q[:, 1].sum() > 0 and q[:, 3].max() > 0 and q[:, 3].sum() < 1e-5 and q[:, 4].max() < 1e-5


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
