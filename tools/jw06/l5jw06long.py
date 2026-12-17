#!/usr/bin/env python3
"""JW06 long run for the signed run table (case-specific driver).

  python l5jw06long.py ARM RES DAYS OUTDIR ESTIMATE_S_PER_SIM_H

ARM: stock (examples/jw06.py fp64 deck, key off; the PYTHONPATH install
decides the build), p64 / p32 (dynamics.perturbation, precision float64 /
float32, via l5jw06pert.py), storage (p64 arithmetic with hydro_u rounded to
FP32 at t = 0 and after every RK stage: tools/c138_repro/straka_c136_ceiling.py
at cshsgy/snapy 27c32d86, "arm B").

cuda-graph (strict), fixed dt 1.6357368 s for every arm and resolution, so
all arms share step counts and output times: a snapshot is written at the
first step at or past each 6-hour mark (t = 0, 6 h, ..., DAYS) with its exact
model time. Snapshots: per block, hydro_u as stored and the accepted
primitive state (jw06.final_primitive) in FP64, interior cells, on the host.

After 5 + 551 steps (about 15 sim-min) the measured rate and its projection
go to OUTDIR/rate15.json; above 1.5 x ESTIMATE the run saves a snapshot and
stops with exit code 3 (paused). The manifest goes to OUTDIR/manifest.json.
"""
import json
import math
import os
import subprocess
import sys
import time
from types import SimpleNamespace

import torch

arm, res, days, out, est = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5])
command = " ".join(["python"] + sys.argv)
DT = 1.6357368
NG = 3
os.makedirs(out, exist_ok=True)
sys.path.insert(0, "/data2/ai_workspace/worker1")
if arm == "stock":
    sys.path.insert(0, "/data2/ai_workspace/worker1/l5code/snapy/examples")
    import jw06 as j  # noqa: E402
else:
    sys.argv = [sys.argv[0], "--pert", "p32" if arm == "p32" else "p64"]
    import l5jw06pert as w  # noqa: E402
    j = w.jw06

mesh, states = j.make(SimpleNamespace(resolution=res, levels=26, subdivide=1, mode="fp64",
                                      execution="cuda-graph", device="cuda", balanced=False))
storage = arm == "storage"


def round_store():
    for s in states:
        u = s["hydro_u"]
        u.copy_(u.to(torch.float32).to(torch.float64))


def interior(t):
    return t[..., NG:-NG, NG:-NG, NG:-NG]


def snapshot(tag, step):
    blocks = []
    for b, s in zip(mesh.blocks, states):
        wp = j.final_primitive(b, s)
        assert s["hydro_u"].isfinite().all() and wp.isfinite().all(), f"nonfinite at {tag}"
        blocks.append({"hydro_u": interior(s["hydro_u"]).cpu(),
                       "prim": interior(wp).double().cpu()})
    torch.save({"arm": arm, "res": res, "step": step, "time": step * DT, "blocks": blocks},
               os.path.join(out, f"snap_{tag}.pt"))


# grid once: per block the interior centres and its panel
meta = []
for rank, b in enumerate(mesh.blocks):
    c = b.module("coord")
    meta.append({"panel": b.get_layout().loc_of(rank)[2],
                 "x1v": c.buffer("x1v")[NG:-NG].cpu(), "x2v": c.buffer("x2v")[NG:-NG].cpu(),
                 "x3v": c.buffer("x3v")[NG:-NG].cpu()})
torch.save(meta, os.path.join(out, "grid.pt"))

if storage:
    round_store()  # the t = 0 store, as the FP32 arm
snapshot("000h", 0)
marks = [h for h in range(6, int(round(days * 24)) + 1, 6)]
mark_steps = {math.ceil(h * 3600 / DT): h for h in marks}
nsteps = max(mark_steps)
t0 = time.perf_counter()
t15 = None
rate = None
for n in range(1, nsteps + 1):
    mesh.set_cycle(n)
    for st in range(3):
        mesh.forward(states, DT, st)
        if storage:
            round_store()
    if mesh.check_redo(states):
        raise RuntimeError(f"redo at step {n}")
    if n == 5:
        torch.cuda.synchronize()
        t15 = time.perf_counter()
    if n == 5 + 551:
        torch.cuda.synchronize()
        wall15 = time.perf_counter() - t15
        rate = wall15 * 3600 / (551 * DT)
        rep = dict(mesh.execution_report())
        proj = rate * days * 24 / 3600
        r15 = dict(arm=arm, res=res, days=days, s_per_sim_h=rate, estimate=est,
                   ratio=rate / est, projected_gpu_h=proj,
                   estimate_gpu_h=est * days * 24 / 3600, captures=rep["captures"],
                   replays=rep["replays"], eager=rep["eager"],
                   peak_gb=torch.cuda.max_memory_allocated() / 2**30)
        json.dump(r15, open(os.path.join(out, "rate15.json"), "w"), indent=1)
        print("RATE15", json.dumps(r15), flush=True)
        if rate > 1.5 * est:
            snapshot(f"paused_step{n}", n)
            print("PAUSED: rate above 1.5x the estimate", flush=True)
            sys.exit(3)
    if n in mark_steps:
        snapshot(f"{mark_steps[n]:03d}h", n)
torch.cuda.synchronize()
wall = time.perf_counter() - t0
rep = dict(mesh.execution_report())
man = dict(arm=arm, res=res, days=days, steps=nsteps, dt=DT, model_seconds=nsteps * DT,
           command=command, gpu=os.environ.get("CUDA_VISIBLE_DEVICES"),
           pythonpath=os.environ.get("PYTHONPATH"), sha=os.environ.get("L5_SHA"),
           wall_seconds=wall, s_per_sim_h_15min=rate,
           s_per_sim_h_total=wall * 3600 / (nsteps * DT), captures=rep["captures"],
           replays=rep["replays"], eager=rep["eager"],
           peak_gb=torch.cuda.max_memory_allocated() / 2**30,
           outputs=sorted(f for f in os.listdir(out) if f.endswith(".pt")))
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
print("DONE", json.dumps(man), flush=True)
