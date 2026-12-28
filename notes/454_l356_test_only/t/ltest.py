"""Limit-off arm TEST ONLY, never a scored arm of its own. Shared part of l3.py, l5.py and l6.py (#454 study, design A, limit on against limit off).

Without --run a script only loads: it checks the build, builds one mesh per deck and stops; Block.step then refuses to work.
CRITERIA.md has the definitions and limits.
N = prototype f3ced0af (limit on), T = canoe246-limit-off-test 03540090 (limit off).
"""
import argparse, functools, hashlib, importlib.metadata, json, math, os, re, sys, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import torch
import yaml

MARK = "LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN"
BUILDS = {"N": "f3ced0af4fbdfe593174af89bb7ae1f2b8123c47", "T": "035400903936f79ec3ab66840d4259c2657db6f6"}
LIBS = {  # SHA-256 of the two builds, each from a clean checkout of the commit above. check_build ties a run to these two hashes. A
    # rebuild elsewhere can give different hashes (cause still being checked): rebuild and enter your own (trial/TRIAL.md, "Running this elsewhere")
    "N": {"lib/libsnap_release.so": "d3860032c96c0e03317cbeec8c922426cf2ec063e0239bf9120ca0f5ad7a8918",
          "snapy.cpython-311-x86_64-linux-gnu.so": "ae24576380185233e327806a5bf82cfbdc150a1f5f4b07cdf148bc81fb34df99"},
    "T": {"lib/libsnap_release.so": "fbccc2b65e5aa131fc6fd23c4f488373c9837349c4770ab4c3ddbef3537f8c51",
          "snapy.cpython-311-x86_64-linux-gnu.so": "5445cd65079e6bb9157488aea6ffdbacc2a1004aabf2a115a8612bb287eab3ac"},
}
CUT, SHORT = 2, 3  # entries of hydro.icorr.net_flux_stats: vic_net_flux.cpp:409-412 at N
MAY_STEP = False  # set by main() only, after --run and its three answers
HERE = os.path.dirname(os.path.abspath(__file__))
NG, DZ, T0, GAS = 3, 500.0, 348.0, [0, 5, 6]
RU = 8.314462618  # as in two.py and the decks driver
MU = np.array([0.002016, 0.004002602, 0.018015])
R, CV = RU / MU, RU / MU * np.array([2.5, 1.5, 3.0])
RK3 = ((0.0, 1.0, 1.0), (0.75, 0.25, 0.25), (1 / 3, 2 / 3, 2 / 3))
DECK = """
reference-state: {Tref: 0., Pref: 100000.}
species:
- {name: H2, composition: {H: 2}, cv_R: 2.5, phase: gas}
- {name: He, composition: {He: 1}, cv_R: 1.5, phase: gas}
- {name: H2O, composition: {H: 2, O: 1}, cv_R: 3., phase: gas}
geometry:
  type: cartesian
  bounds: {x1min: 0., x1max: 24000., x2min: 0., x2max: 6400000., x3min: 0., x3max: 1.}
  cells: {nx1: 48, nx2: 1, nx3: 1, nghost: 3}
distribute: {layout: slab, backend: gloo, nb2: 1, nb3: 1, blocks_per_process: 1}
dynamics:
  precision: float64
  face-event-counts: true
  equation-of-state: {type: ideal-moist, density-floor: 1.e-10, pressure-floor: 1.e-10}
  reconstruct:
    vertical: {type: weno5, scale: true, shock: true, consistent-temperature: true, consistent-temperature-umin: 0.}
    horizontal: {type: weno5, scale: true, shock: true, consistent-temperature: true, consistent-temperature-umin: 0.}
  riemann-solver: {type: hllc}
boundary-condition:
  external: {x1-inner: reflecting, x1-outer: reflecting, x2-inner: periodic, x2-outer: periodic, x3-inner: periodic, x3-outer: periodic}
integration: {type: rk3, cfl: 0.3, implicit-scheme: 1, vic-net-flux: donor, nlim: -1, tlim: 1.e9, ncycle_out: 0, execution: eager}
forcing: {const-gravity: {grav1: -10.}}
outputs: []
"""


def config(n, limiter, nc=1, g=-10.0, filt=False, dx=None, ends="reflecting", rule="donor", cfl=None):
    c = yaml.safe_load(DECK)
    if not isinstance(limiter, bool):
        raise ValueError("equation-of-state/limiter must be stated: true or false")
    c["dynamics"]["equation-of-state"]["limiter"] = limiter
    c["geometry"]["cells"].update(nx1=n, nx2=nc)
    c["geometry"]["bounds"]["x1max"] = n * DZ
    if dx:
        c["geometry"]["bounds"]["x2max"] = nc * dx
    c["forcing"]["const-gravity"]["grav1"] = g
    c["integration"]["vic-net-flux"] = rule
    c["dynamics"]["acoustic-filter"] = bool(filt)
    c["integration"]["cfl"] = cfl or (1.2 if filt else 0.3)  # as recorded; the step itself is set by the driver
    c["boundary-condition"]["external"].update({"x1-inner": ends, "x1-outer": ends})
    return c


def column(*args, **kw):
    w, Rg = _column(*args, **kw)
    return w.copy(), Rg.copy()


@functools.lru_cache(None)
def _column(n, lower, upper, g, wind=0.0, ghosts=0):
    """Balanced column at 348 K, contact at mid-column, [7, n + 2 ghosts], variables of hydro_w."""
    import snapy

    m = n + 2 * ghosts
    y = torch.full((m,), upper, dtype=torch.float64)
    y[: ghosts + n // 2] = lower
    he = (1 - y) * (0.15 * MU[1] / (0.85 * MU[0] + 0.15 * MU[1]))
    Rg = (torch.from_numpy(R) * torch.stack((1 - he - y, he, y), -1)).sum(-1)
    w = torch.zeros(7, 1, 1, m, dtype=torch.float64)
    w[5], w[6] = he, y
    w[4] = 1.0e5 * torch.exp(torch.cumsum(g * DZ / (Rg * T0), 0)) if g else 1.0e5
    w[0] = w[4] / (Rg * T0)
    if g:
        w = snapy.balance_column(w, torch.full((m,), DZ, dtype=torch.float64), -g, rtol=1e-13, max_iter=4000)[0]
    w[1] = wind
    return w[:, 0, 0].numpy().copy(), Rg.numpy()


def cons(w):
    r = w[0] * np.stack((1 - w[5] - w[6], w[5], w[6]))
    u = np.zeros_like(w)
    u[GAS], u[1:4] = r, w[0] * w[1:4]
    u[4] = np.tensordot(CV, r, 1) * w[4] / np.tensordot(R, r, 1) + 0.5 * w[0] * (w[1:4] ** 2).sum(0)
    return u


def prim(u):
    r = u[GAS]
    rho = r.sum(0)
    v = u[1:4] / rho
    T = (u[4] - 0.5 * rho * (v**2).sum(0)) / np.tensordot(CV, r, 1)
    return np.concatenate((rho[None], v, (T * np.tensordot(R, r, 1))[None], r[1:] / rho)), T


def digest(*arrays):
    h = hashlib.sha256()
    for q in arrays:
        h.update(np.ascontiguousarray(q).tobytes())
    return h.hexdigest()


class CutSum:
    """Sum of net_flux_stats over ALL step attempts. The solver adds within an attempt (stages, columns, both solves:
    vic_net_flux.cpp:411-412) and zeroes the buffer at stage 0 of every attempt (meshblock_advance.cpp:164, 208;
    implicit_hydro.cpp:311-315), so the value after the last stage is the attempt's own total. add() is called once per attempt,
    before the next one starts."""

    def __init__(self):
        self.cuts = self.short = 0.0
        self.attempts = self.rejected = 0

    def add(self, stats, rejected):
        self.cuts += float(stats[CUT])
        self.short += float(stats[SHORT])
        self.attempts += 1
        self.rejected += bool(rejected)

    def report(self):
        return dict(cuts_total=self.cuts, short_total=self.short, attempts=self.attempts, attempts_rejected=self.rejected)


class Block:
    """One snapy block, stepped with a fixed step. w0: [7, columns, layers]."""

    def __init__(self, cfg, w0, wind=None):
        import snapy

        with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
            yaml.safe_dump(cfg, f, sort_keys=False)
            f.flush()
            self.mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
        self.block = self.mesh.blocks[0]
        self.buf = dict(self.block.named_buffers())
        self.eos = self.block.module("hydro.eos")
        self.nc, self.n, self.wind, self.g = w0.shape[1], w0.shape[2], wind, cfg["forcing"]["const-gravity"]["grav1"]
        side = slice(NG, -NG) if self.nc > 1 else slice(None)
        self.sl = (slice(None), 0, side, slice(NG, NG + self.n))
        self.fl = (slice(None), 0, side, slice(NG, NG + self.n + 1))
        self.count = CutSum()
        self.load(w0)

    def load(self, w):
        side = NG if self.nc > 1 else 0
        full = self.ghosts(w, 0.0) if self.wind else np.pad(w, ((0, 0), (0, 0), (NG, NG)), mode="edge")
        full = np.pad(full, ((0, 0), (side, side), (0, 0)), mode="wrap")
        self.state = self.mesh.initialize([{"hydro_w": torch.from_numpy(full)[:, None].clone()}])[0]
        self.time, self.cycle = 0.0, 0

    def ghosts(self, w, t):
        """T5's driver-filled ends: the moving background plus the mirrored departure (sustained-wind-setup.md; wind.py)."""
        W0, Rg, V = self.wind
        out = np.empty(w.shape[:2] + (self.n + 2 * NG,))
        out[..., NG:-NG] = w
        for gh, inn, r in ((slice(0, NG), slice(0, NG), Rg[0]), (slice(-NG, None), slice(-NG, None), Rg[-1])):
            f = math.exp(-self.g * V * t / (r * T0))
            B = W0[:, None, NG:-NG][..., inn]
            d, G = w[..., inn] - B, np.repeat(W0[:, None, gh], w.shape[1], 1)
            for q in (0, 4):
                d[q], G[q] = w[q][..., inn] - f * B[q], f * G[q]
            d[1] = -d[1]
            out[..., gh] = G + d[..., ::-1]
        return out

    def u(self):
        return self.state[0]["hydro_u"][self.sl].numpy().copy()

    def cuts(self):
        return self.buf["hydro.icorr.net_flux_stats"].numpy().copy()

    def step(self, dt):
        """One attempt. Returns the states after the stages, digests of everything saved per stage, the solve's counters, redo."""
        if not MAY_STEP:
            raise RuntimeError("no step may be taken: --run was not given")
        start, us, marks = self.u(), [], []
        self.mesh.set_cycle(self.cycle + 1)
        try:
            for s in range(3):
                self.mesh.forward(self.state, dt, s)
                us.append(self.u())
                marks.append(digest(us[-1], self.state[0]["hydro_w"][self.sl].numpy(), self.buf["hydro.F1"][self.fl].numpy()))
                if self.wind:  # ends for the end time of the stage: 1, 1/2, 1 step
                    w = self.ghosts(prim(us[-1])[0], self.time + (1.0, 0.5, 1.0)[s] * dt)
                    full = torch.from_numpy(np.pad(w, ((0, 0), (NG, NG), (0, 0)), mode="wrap"))[:, None].clone()
                    for key, q in (("hydro_w", full), ("hydro_u", self.eos.compute("W->U", (full.clone(),)))):
                        for e in (slice(0, NG), slice(-NG, None)):
                            self.state[0][key][..., e] = q[..., e]
            stats = self.cuts()  # the whole attempt's count, read before the accept-or-reject answer
            redo = int(self.mesh.check_redo(self.state))
        except Exception:  # an attempt that broke off anywhere counts too, once
            self.count.add(self.cuts(), True)
            raise
        self.count.add(stats, redo)
        floors = {k: self.buf["floor_" + k].numpy().copy() for k in ("counts", "sizes", "amounts", "cells", "steps", "partial")}
        marks.append(digest(self.u(), *floors.values()))
        if redo == 0:
            self.cycle, self.time = self.cycle + 1, self.time + dt
        return start, us, marks, stats, redo, floors


def lowest(start, us):
    """Lowest gas / total density after a stage, two readings.
    state: the saved state after each stage. With limiter false nothing repairs it (equation_of_state.cpp:318 at N).
    solve: b + X as in the column model (filt2d.py), from the saved states: X = (u - w0 u0 - w1 b) / w2, b the stage's input."""
    b, state, solve = start, 1.0, 1.0
    for (w0, w1, w2), u in zip(RK3, us):
        x = (b + (u - w0 * start - w1 * b) / w2)[GAS]
        solve = float(np.minimum(solve, (x / x.sum(0)).min()))  # np.minimum keeps a NaN, min() drops it
        state = float(np.minimum(state, (u[GAS] / u[GAS].sum(0)).min()))
        b = u
    return state, solve


def finite(us):
    """Every value of the state after every stage is finite."""
    return all(np.isfinite(q).all() for q in us)


def stop(where, redo, bad):
    """How a run ended. The rule counts all of these as a rejected step (point 10 of CRITERIA.md); the record names each one."""
    if bad:
        return f"non-finite value at {where}" + (", also rejected by snapy" if redo else "")
    return f"rejected at {where}"


def failure(where, e):
    """The record of an exception: its type and first line in `ended`, without folder names, because L5 compares `ended` between the
    arms; the message without folder names; the traceback in its own field, with file names only."""
    message = re.sub(r"(?<![\w.])/(?:[^\s/:]+/)+", "", str(e))
    text = (message.splitlines() or ["no message"])[0][:200]
    trace = [f"{os.path.basename(q.filename)}:{q.lineno} in {q.name}: {q.line}" for q in traceback.extract_tb(e.__traceback__)]
    return f"error at {where}: {type(e).__name__}: {text}", dict(error_type=type(e).__name__, error_message=message[:2000], traceback=trace)


TOTALS = ["step", "H2", "He", "H2O", "mass", "m1", "m2", "m3", "energy", "P_potential", "P_slope"]


def totals(b, u, step):
    """One entry of `totals`, for L4: sums over the interior cells (b.u() has no ghosts) times the layer thickness DZ, so per area of
    one column, summed over the columns: kg/m2, momenta kg/(m s), energies J/m2. energy is u[4] (internal + kinetic). The two parts of
    P = sum [rho |g| z - g1 (DZ^2/12) d rho/dz] DZ, g1 = -|g|, as in K1 (R line 43); the slope is one-sided in the wall cells."""
    rho, z = u[GAS].sum(0), (np.arange(b.n) + 0.5) * DZ
    slope = -b.g * DZ**2 / 12 * np.gradient(rho, DZ, axis=-1, edge_order=2)
    return [step] + [float(q.sum() * DZ) for q in (*u[GAS], rho, *u[1:4], u[4], -b.g * rho * z, slope)]


def march(case, cfg, w0, dt, steps, wind=None):
    t = time.time()
    b = Block(cfg, w0, wind)
    m = slice(b.n // 2 - 16, b.n // 2 + 16)
    rows, marks, ended, log = [], [digest(b.u())], "all steps taken", []
    error, sums = {}, [totals(b, b.u(), 0)]  # step 0 is the start; then one entry per accepted step, none for a rejected attempt
    for k in range(steps):
        try:
            start, us, mark, stats, redo, floors = b.step(dt)
            u = us[-1]
            T = prim(u)[1] - T0
            low, sol = lowest(start, us)
            c = floors["counts"].sum(0)
            rows.append([k + 1, redo, abs(T[:, m]).max(), abs(T).max(), low, sol, stats[CUT], stats[SHORT], stats[1], c.sum()])
            marks += mark
            if c.sum() and not redo:  # R section 2b, F2; everything F3 needs is kept
                log.append(dict(step=k + 1, **{q: v.tolist() for q, v in floors.items()}))
            bad = not finite((*us, T))
            if redo or bad:
                b.count.rejected += not redo
                ended = stop(f"step {k + 1}", redo, bad)
                break
            sums.append(totals(b, u, k + 1))
        except Exception as e:
            ended, error = failure(f"step {k + 1}", e)
            break
    return dict(case=case, dt=dt, steps_asked=steps, ended=ended, seconds=round(time.time() - t, 1), rows=np.array(rows, float).tolist(), marks=marks, floor_log=log, totals=sums, **b.count.report(), **error)


ROW = ["step", "redo", "peak32", "peak_all", "low_state", "low_solve", "cuts", "short", "unsettled", "floors_all"]


#### ---- the build ---- ####
def libraries():
    import snapy

    root, out = os.path.dirname(snapy.__file__), {}
    for top, _, names in os.walk(root):
        for name in sorted(names):
            if ".so" in name:
                p = os.path.join(top, name)
                with open(p, "rb") as f:
                    out[os.path.relpath(p, root)] = hashlib.sha256(f.read()).hexdigest()
    return out


def refuse(text):
    print(f"REFUSED: {text}", flush=True)
    sys.exit(3)


def check_build(want):
    """Stops unless the loaded snapy is the wanted build. Takes no step. The version string holds only 7 digits of the commit, so
    the binaries are compared with the SHA-256 of the two builds made from clean checkouts of the full commits in BUILDS."""
    import snapy

    version = importlib.metadata.version("snapy")
    local = version.partition("+")[2]
    if not re.fullmatch(r"g[0-9a-f]{7,40}", local) or not BUILDS[want].startswith(local[1:]):
        refuse(f"snapy {version} is not a clean build of {want} = {BUILDS[want]}")
    root = os.path.dirname(snapy.__file__)
    dist = importlib.metadata.distribution("snapy").locate_file("snapy")
    if os.path.realpath(dist) != os.path.realpath(root):
        refuse("the package read for the version is not the package that was loaded")
    libs = libraries()
    if libs != LIBS[want]:
        refuse(f"the binaries are not those of {want} = {BUILDS[want]}")
    with open(os.path.join(root, "lib/libsnap_release.so"), "rb") as f:
        marked = b"TEST ONLY BUILD: the net-flux transfer limit is" in f.read()
    if marked != (want == "T"):
        refuse(f"the library {'has' if marked else 'lacks'} the limit-off mark, so it is not {want}")
    print(f"build {want} = {BUILDS[want]}: snapy {version}, binaries as recorded: accepted", flush=True)
    return dict(build=want, commit=BUILDS[want], snapy=version, kintera=importlib.metadata.version("kintera"), torch=torch.__version__,
                numpy=np.__version__, libraries_sha256=libs)


#### ---- the command line ---- ####
def safely(run_one, name, spec):
    """One case of --run. An exception outside the steps, for example while the deck is built, ends this case and not the others."""
    t = time.time()
    try:
        return run_one(name, spec)
    except Exception as e:
        ended, error = failure("the set-up or the evaluation", e)
        return dict(case=name, dt=spec["dt"], ended=ended, seconds=round(time.time() - t, 1), rows=[], marks=[], factors=[], transient=None, floor_log=[], **CutSum().report(), **error)


def checked(r):
    """A saved record as the judges use it: one that ends normally but holds a value that is not finite is treated like a run that
    stopped at such a value (point 10 of CRITERIA.md)."""
    values = [x for q in r.get("rows", ()) for x in q] + list(r.get("factors", ())) + [r[k] for k in ("transient", "low", "cuts_total", "short_total") if r.get(k) is not None]
    if np.isfinite(np.array(values, float)).all() or r["ended"].startswith(("error", "non-finite", "rejected")):
        return r
    return dict(r, ended=f"non-finite value in the saved record, which reads: {r['ended']}")


def init(step=False):
    global MAY_STEP
    MAY_STEP = step
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)


def fields(o):
    """All options of a snapy option object, nested ones included, as snapy holds them."""
    names = getattr(type(o), "_option_fields", None)
    if names is None:
        return {k: fields(v) for k, v in o.items()} if isinstance(o, dict) else [fields(v) for v in o] if isinstance(o, (list, tuple)) else repr(o)
    out = {}
    for k in names:
        try:
            out[k] = fields(getattr(o, k)())
        except TypeError as e:  # a type without a Python binding
            out[k] = "not readable from Python"
    return out


def effective(cfg, b):
    """What snapy itself holds after reading the deck: the options of the block and of each of its modules; and the starting state."""
    got = {"mesh": fields(b.mesh.options), "block": fields(b.block.options)}
    for name, m in b.block.named_modules():
        if name and hasattr(m, "options"):
            got[name] = fields(m.options)
    return dict(deck=cfg, options=got, limiter=b.eos.options.limiter(), start=digest(b.u()))


def main(test, cases, run_one, judge, doc):
    """cases: {name: spec}; run_one(name, spec) -> dict; judge({'N': {...}, 'T': {...}})."""
    p = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--build", choices=BUILDS, help="which build must be loaded")
    p.add_argument("--run", action="store_true", help="take the steps; without it no step is possible")
    p.add_argument("--diff-read", metavar="MESSAGE", help="with --run: the message in which Xinyue says the diff at 03540090 has been read")
    p.add_argument("--plan", metavar="SHA:MESSAGES", help="with --run: full SHA of the plan commit and the messages in which Sihe and Xinyue confirm it")
    p.add_argument("--gaps", metavar="MESSAGE", help="with --run: the message that settles points 8 to 14 in CRITERIA.md")
    p.add_argument("--settings", metavar="FILE", help="without --run: write the effective settings of every deck, to compare N with T")
    p.add_argument("--out", help="new directory for the results")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--judge", nargs="+", metavar="DIR", help="read saved results, N and T; needs no snapy")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    print(f"{test}: {MARK}", flush=True)
    init()
    if a.list:
        print("\n".join(cases), f"\n{len(cases)} runs in each build")
        return
    if a.judge:
        got, sets = {}, {}
        for d in a.judge:
            meta = json.load(open(os.path.join(d, "meta.json")))
            assert meta["mark"] == MARK and meta["commit"] == BUILDS[meta["build"]], d
            for r in map(json.loads, open(os.path.join(d, "runs.jsonl"))):
                if r["case"] in got.setdefault(meta["build"], {}):
                    refuse(f"{r['case']} is in two result sets of build {meta['build']}")
                got[meta["build"]][r["case"]] = checked(r)
            assert meta["libraries_sha256"] == LIBS[meta["build"]], d
            sets.setdefault(meta["test"], []).append(meta["script_sha256"])
        for t, q in sets.items():
            if any(x != q[0] for x in q):
                refuse(f"the {t} directories were made with different scripts")
        if any(r["cuts_total"] for r in got.get("T", {}).values()):
            refuse("a run of the limit-off build counts cuts")
        code = judge(got)  # 0 passed; 1 missed, undecided, not covered or marked; 4 incomplete (3: refused)
        print(f"{test}: {MARK}")
        sys.exit(code)
    if not a.build:
        p.error("--build N or --build T is needed")
    if a.run:
        lack = [k for k, v in (("--out", a.out), ("--diff-read", a.diff_read), ("--plan", a.plan), ("--gaps", a.gaps)) if not v]
        if lack or not re.match(r"[0-9a-f]{40}:.", a.plan):
            refuse(f"--run needs {', '.join(lack) or 'a full SHA and the messages in --plan'}")
    info = check_build(a.build)
    if not a.run:
        seen, every = {}, {}
        for name, spec in cases.items():  # one mesh per kind of deck, no step
            eff = run_one(name, spec, load_only=True)
            seen.setdefault(json.dumps(eff["deck"], sort_keys=True), name)
            every[name] = eff
        for name in seen.values():
            print("deck loads:", name)
        if a.settings:
            json.dump(dict(mark=MARK, test=test, **info, cases=every), open(a.settings, "x"), indent=1)
        print(f"{len(cases)} runs, {len(seen)} different decks load, every starting state built. NOT RUN: no step was taken.")
        return
    os.makedirs(a.out)
    json.dump(dict(mark=MARK, test=test, diff_read=a.diff_read, plan=a.plan, gaps=a.gaps, row=ROW, totals_row=TOTALS, script_sha256={f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()
              for f in ("ltest.py", "l3.py", "l5.py", "l6.py", "CRITERIA.md")}, **info), open(os.path.join(a.out, "meta.json"), "w"), indent=1)
    with ProcessPoolExecutor(a.jobs, mp_context=get_context("spawn"), initializer=init, initargs=(True,)) as ex, open(os.path.join(a.out, "runs.jsonl"), "w") as f:
        for r in ex.map(functools.partial(safely, run_one), cases, cases.values()):
            f.write(json.dumps(dict(mark=MARK, **r)) + "\n")
            f.flush()
            print("done", r["case"], r["ended"], f"{r['seconds']} s", flush=True)


def col(run, key):
    return np.array(run["rows"])[:, ROW.index(key)]


def missing(cases, got):
    gap = [(b, c) for b in "NT" for c in cases if c not in got.get(b, {})]
    if gap:
        print(f"INCOMPLETE: {len(gap)} runs missing, first {gap[0]}")
    return bool(gap)
