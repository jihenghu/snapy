"""TEST ONLY, UNSCORED. See TRIAL.md. usage: PYTHONPATH=<build> python trial.py N|T RUN OUTDIR"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "t"))
import numpy as np

import l6
import ltest as t

LOG = None
N = 32


def watch(b):
    """Logs every solver call of this block; puts 1000 into the counter before the first attempt."""
    forward, answer, state = b.mesh.forward, b.mesh.check_redo, dict(n=0, first=True)
    read = lambda: next(v for k, v in b.mesh.named_buffers() if k.endswith("icorr.net_flux_stats")).tolist()

    class Mesh:
        def __getattr__(self, k):
            return getattr(mesh, k)

        def forward(self, st, dt, s):
            if state["first"]:
                b.buf["hydro.icorr.net_flux_stats"].fill_(1000.0)
                state["first"] = False
            q = dict(call="stage", attempt=state["n"], stage=s, dt=dt, before=read())
            try:
                forward(st, dt, s)
            except Exception as e:
                LOG.write(json.dumps(dict(q, after=read(), threw=str(e).splitlines()[0][:150])) + "\n")
                state["n"] += 1
                raise
            LOG.write(json.dumps(dict(q, after=read(), state=t.digest(b.u()))) + "\n")

        def check_redo(self, st):
            r = answer(st)
            LOG.write(json.dumps(dict(call="answer", attempt=state["n"], redo=int(r), state=t.digest(b.u()))) + "\n")
            state["n"] += 1
            return r

    mesh, b.mesh = b.mesh, Mesh()


REAL = t.Block


class Watched(REAL):
    def __init__(self, *a):
        super().__init__(*a)
        watch(self)


def start(nc=1, special=True):
    w, _ = t.column(N, 0.50, 0.10, -5.0)
    if special:
        rgas = lambda: t.R[0] * (1 - w[5] - w[6]) + t.R[1] * w[5] + t.R[2] * w[6]
        w[6, 20] = 1e-6
        w[5, 20] = (1 - 1e-6) * (0.15 * t.MU[1] / (0.85 * t.MU[0] + 0.15 * t.MU[1]))
        w[0] = w[4] / (rgas() * t.T0)
        w[1, 20:23] = 60.0
    return np.repeat(w[:, None], nc, 1)


def jet(speed):
    w = start(special=False)
    for i in (10, 14, 18, 22):
        w[6, :, i] = 1e-6
        w[5, :, i] = (1 - 1e-6) * (0.15 * t.MU[1] / (0.85 * t.MU[0] + 0.15 * t.MU[1]))
    w[0] = w[4] / ((t.R[0] * (1 - w[5] - w[6]) + t.R[1] * w[5] + t.R[2] * w[6]) * t.T0)
    w[1, :, 8:25] = speed
    return w


def run(name):
    if name[0] in "AJ":
        w0, steps = start(), (20.0, 20.0, 2000.0, 20.0, 20000.0, 20.0)
        if name[0] == "J":
            w0, steps = jet(float(name[1:].split("-")[0])), (0.5, 20.0, 0.5, 100.0, 0.5)
        b = Watched(t.config(N, name.endswith("true"), g=-5.0), w0)
        out = []
        for dt in steps:
            u, tc = b.u(), (b.time, b.cycle)
            try:
                _, us, _, stats, redo, _ = b.step(dt)
            except RuntimeError as e:
                out.append(dict(dt=dt, error=str(e).splitlines()[0][:150]))
                break
            out.append(dict(dt=dt, redo=redo, returned=stats.tolist(), finite=bool(np.isfinite(us[-1]).all()), restored=bool((b.u() == u).all()) and (b.time, b.cycle) == tc))
            if redo < 0:
                break
        return dict(attempts_list=out, **b.count.report())
    if name[0] == "K":
        r = t.march(name, t.config(N, name == "K-true", g=-5.0), jet(3000.0), 0.5, 3)
    elif name == "M":
        r = t.march(name, t.config(N, False, g=-5.0), start(), 2000.0, 3)
    elif name == "B":
        w = start(4)
        w[1:3] += 3.0 * (2 * np.random.default_rng(7).random((2, 4, N)) - 1)
        r = t.march(name, t.config(N, False, 4, -5.0, filt=True, dx=1200.0 * 20), w, 20.0, 4)
    elif name == "W":
        W0, Rg = t.column(N, 0.50, 0.10, -5.0, -0.3, ghosts=3)
        r = t.march(name, t.config(N, True, 4, -5.0, dx=8.0e5, ends="custom"), np.repeat(W0[:, None, 3:-3], 4, 1), 15.0, 4, (W0, Rg, -0.3))
    elif name == "G":
        l6.ITER, l6.Block = 4, Watched
        r = l6.transient(name, t.config(N, False, 4, -5.0, dx=1200.0 * 20), start(4), 20.0, 0)
    return {k: v for k, v in r.items() if k not in ("transient", "factors")}


if __name__ == "__main__":
    build, name, out = sys.argv[1:]
    t.init(step=True)
    info = t.check_build(build)
    t.Block = Watched
    with open(f"{out}/{name}.{build}.log", "x") as LOG:
        r = run(name)
    json.dump(dict(mark="TEST ONLY, UNSCORED", run=name, **info, result=r), open(f"{out}/{name}.{build}.json", "x"), indent=1)
