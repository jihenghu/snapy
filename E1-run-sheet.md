# E1 run sheet: usable advective Courant number on the Earth day-9 state

**Status: prepared, NOT RUN. The run list and limits below are fixed when this sheet is posted and do not change afterwards.** Owner: Jiheng. Runner: Sihe, on the E0 card (agreed, Ev0CV352GQ9J).

References: **M** = chengcli/snapy main `899c6d70e8f02446a47e56688a22d42b55929ae8` (v3.2.9). **N** = the frozen design note, jihenghu/snapy `0475a140d85e06c4bcaf48c5520a4f97af62d506`. **A12** = snapy commit `b3962fb8ce26730163c4bf24856657899ac0799b`, folder `figs/jw06earth`. Labels: [M] measured, [D] derived, [E] estimate, [P] proposal: a limit the note does not give.

## Read first

1. **The model as it stands cannot answer E1.** Explicit sound limits this state to about 419 s per unit Courant number, against 3,906 s for wind (A12, `jw06_limits_day9.json`, hour 216) [M]. The acoustic filter refuses cfl above 1.8 and anything but rk3 (M:`src/hydro/acoustic_filter.cpp:347-349`). The horizontal implicit bits drop the sound limit (M:`src/hydro/hydro.cpp:413-423`), but they change the solver. I searched M and found no frozen-wind mode.
2. **A small test driver can.** It is at the end of this sheet. It needs no change to snapy, and the transport it tests is snapy's own code.
3. **The tracer-error limit may decide the result before stability does.** In the synthetic check, runs stayed stable to 1.1 at C48, but the tracer error passed 1.5x between 0.8 and 0.9. That limit depends on how wide the test tracer is. The tracer is therefore fixed here, and a narrower one is recorded without being judged.
4. **E1 is necessary, not sufficient** (N:356). It tests dry mass and tracers only, with RK3. It says nothing about momentum, Coriolis, sound or the solver.

## Preconditions

E1 starts only if all of these hold:

- This sheet has been posted in the thread.
- **E0 has passed clearly** against its recomputed limit, and its result is posted. If E0's Jupiter-deck timing does not transfer to Earth's C48 x 26, that is **not a pass**: hold E1 and tell Xi.
- E0 and E1 together stay within **0.4 GPU-hours** on one L40S.

**Scope:** day-9 state and RK3 only. The note's E1 also lists the day-10 winds and ARK3's explicit part (N:345). Both are left out. An implicit solver built on ARK3 would still need that part tested.

## Method

**What is frozen.** The three wind components keep their day-9 values. After every RK stage the driver puts them back and sets one uniform pressure (1e5 Pa). Gravity and Coriolis are removed and the vertical implicit solve is off. With no pressure differences, the HLLC mass flux carries density with the wind, and sound no longer limits the step.

**Why gravity must go.** snapy's vertical reconstruction builds hydrostatic face pressures when gravity is on (M:`src/hydro/hydro_forward.cpp:616-627`). With gravity left on, the synthetic case blew up in the first step.

| Part | Whose code |
|---|---|
| WENO5 reconstruction, panel exchange, seam faces, HLLC dry-mass flux, tracer flux, divergence, RK3 | **snapy's**, through `Mesh.forward` (M:`src/mesh/mesh.cpp:412`) |
| Resetting wind and pressure, choosing dt, tracers, error norms, limits | the driver |

So the result represents snapy's real dry-mass and tracer transport, with one difference: the mass flux lacks the small part that pressure differences add in the full model.

**Mass and tracer consistency.** The driver does not build a mass flux itself. snapy's tracer module uses the dry-mass flux that the hydro step has just computed (M:`src/scalar/scalar.cpp:120-130`) and reconstructs tracer and density with the same weights (M:`src/scalar/scalar.cpp:41`). Density evolves with that same flux, so a uniform tracer stays uniform. The driver checks this at every step.

**Out and back.** Each run goes 2.5 days with the wind, then 2.5 days with the wind reversed: five days in all, as in the note. The exact answer is then the starting field, so no reference run is needed.

**Courant number.** Co_adv = dt / T_adv, with T_adv = min over all owned cells and both horizontal directions of (perpendicular cell width) / |wind component|. This is **per direction, not summed**, as in A12 and in the caps. The summed value, including the vertical, is also recorded. The driver computes T_adv from the state. A12 gives **3,906.2 s** at hour 216.035 [M]. The step is rounded down so that each leg is a whole number of steps.

**Tracers** (mixing ratios, the same at every height):

- *uniform:* 1 everywhere.
- *bells* (**judged**): eight cosine-squared bells, peak 1, zero outside a 20-degree radius, at 45 N and 45 S and longitudes 0, 90, 180 and 270.
- *narrow* (recorded only): the same with a 10-degree radius.

**Error** = L2 norm of (final minus initial mixing ratio), weighted by cell volume and initial density, divided by the same norm of the initial field.

## What the runner needs

- **Build:** snapy at M with CUDA. `import snapy` must report 3.2.9.
- **Sihe's existing package from PR #462** (`f12da98d13f67b4da2fc073303801181acca02c3`) **is not accepted by this sheet unless Jiheng says so in the thread.** The agreed condition was a difference from M in compile flags only. That is not the case:
  - Library changes: `-ffp-contract=off` for `acoustic_filter.cpp` (`src/CMakeLists.txt:64-68`), plus a test hook declared in `src/hydro/hydro.hpp` and called inside the filter in `src/hydro/acoustic_filter.cpp`. The rest is CI and tests.
  - E1 never runs that code: `acoustic-filter` defaults to false (M:`src/options/hydro.yaml:59-62`) and the driver does not set it.
  - CPU builds of both commits gave identical driver results in every recorded number except timings (C24 x 8, synthetic winds, Co_adv 0.5, 0.8 and 1.0) [M]. CUDA builds were not compared.
  - The driver has no version check. It records the version, so either build runs.
- **Card and precision:** one L40S, FP64, one process, six blocks.
- **State:** the day-9 file `state_d09.pt`, sha256 `da2c281aa296b57347d1b3c11ff68d0358f6c6128a869343341f1708b293dd22` (A12 `state_sha256.txt`). Sihe holds it.
- **Deck:** `examples/jw06.yaml` at M. The driver changes these settings:

| Setting | A12 day-9 deck | E1 |
|---|---|---|
| `implicit-scheme` | 9 | 0 |
| `forcing` (gravity, Coriolis) | on | removed |
| `scalar` | none | three tracers, WENO5, upwind |
| rk3, FP64, HLLC, WENO5, limiter off, eager, C48 x 26 | same | same |

**Check before the first run.** The driver's first line must give t near 777,727 s, `T_adv` 3,906 s within 1%, `T_acoustic` 419.3 s within 1% and `T_vert` 27,290 s within 2% (all A12, hour 216.035). The tolerances are [P]. If any is off, stop: the state or the definition is wrong.

## Runs, in order

Steps and dt are [D] from T_adv = 3,906.2 s. Times are [E].

| Order | Co_adv | dt (s) | Steps | Achieved Co_adv | Acoustic Courant | Time on L40S (s) |
|---|---|---|---|---|---|---|
| 1 (reference) | 0.5 | 1,945.9 | 222 | 0.498 | 4.6 | 52-91 |
| 2 | 0.6 | 2,322.6 | 186 | 0.595 | 5.5 | 44-76 |
| 3 | 0.7 | 2,734.2 | 158 | 0.700 | 6.5 | 37-64 |
| 4 | 0.8 | 3,085.7 | 140 | 0.790 | 7.4 | 33-57 |
| 5 | 0.9 | 3,483.9 | 124 | 0.892 | 8.3 | 29-51 |
| 6 | 1.0 | 3,857.1 | 112 | 0.987 | 9.2 | 26-46 |
| 7 | 1.1 | 4,235.3 | 102 | 1.084 | 10.1 | 24-42 |
| **Sum** | | | **1,044** | | | **245-426** |

- **Total: about 0.10-0.15 GPU-hours** with a 120 s allowance for start-up. With the one permitted repeat below, at most about 0.2.
- **Basis:** 0.102 s per control step (N:340) times 2.3 to 4. The 2.3 is the CPU cost ratio of a driver step to a plain rk3 step at C24 x 26, without the vertical implicit solve [M]; 4 is a safety margin. The GPU ratio is unknown.
- **Hard cap: 900 s (0.25 GPU-hours)** from process start, set by `--wall-cap`. A run cut off by the cap is not judged. If E0 leaves less than 0.3 GPU-hours, set the cap to what is left in seconds, minus 60.
- **Cut order** if the budget shrinks: drop 1.1 first, then 0.6, 0.9 and 0.8. Keep 0.5, 0.7 and 1.0 (492 steps, about 0.07-0.09 GPU-hours).
- **The driver stops at the first value that fails.**

## Limits

**From the note**

- "Stable, no negative values, tracer error at most 1.5x that at 0.5, on both days. The largest passing value sets dt" (N:345). Here: day 9 only.
- Stop if "E1's usable Co_adv is below 0.7. [...] If the filter at cfl 1.8 becomes clean, the line rises to about 0.75-0.85. A result of 0.5 settles no-go only with E0's measured conversion." (N:333)

**As applied.** A value passes only if every line holds:

| Check | Limit | Source |
|---|---|---|
| Tracer error (*bells*) | at most 1.5x the 0.5 run | note |
| Density | above 0 in every cell, every step | note |
| Tracer (*bells*) | at least -1e-12 in every cell, every step | note; the rounding tolerance is [P] |
| Stable: finite | all values finite | [P] |
| Stable: no growth | *bells* never above 1.01 (starts at 1) | [P] |
| Stable: density returns | density error at most 1.5x the 0.5 run | [P] |
| Uniform tracer | within 1e-10 of 1 | [P] |
| Dry and tracer mass | conserved to 1e-10, relative | [P] |

**Usable Co_adv** = the largest value that passes, with every smaller tested value passing too.

**Rules fixed in advance [P]**

- **If the 0.5 run itself fails a check, E1 is inconclusive.** Stop, change nothing and tell Xi.
- **Frozen winds can pile up mass** where they converge. If the density in the 0.5 run leaves 0.2-5 times its starting value, the driver stops. Repeat the whole list once with `--leg-days 1` (422 steps) under the same limits and the same total cap. If it happens again, E1 is inconclusive.

**Record:** the driver's JSON file (T values, dt, steps, errors, minima, maxima, drifts, time per step), GPU model, snapy version, host load and total process time.

## What each result means

Max C is Xi's cap on the whole implicit step, in control steps, for day 9: 0.5 x (dt/208.4)/2.48 [D]. The ranges use T_adv from 3,585 to 3,915 s. Costs to compare, from the note: a conditional 2.4-2.8 without setup, and 3.0-6.2 from the Earth latency estimate.

| Usable Co_adv | Max C | Meaning |
|---|---|---|
| 1.0 or 1.1 | 3.5-3.8 (at 1.0) | The Co_adv = 1.0 cap stands. The option stays open; E3 and E4 decide. Use 1.0 even if 1.1 passes |
| 0.9 | 3.1-3.4 | Open, with less room |
| 0.8 | 2.8-3.0 | Tight: only the conditional no-setup cost fits |
| 0.7 | 2.4-2.65 | At the stop line. Only the lowest conditional cost (2.4) fits, with nothing left for setup |
| 0.6 | 2.1-2.3 | **Stop.** Below every cost in the note |
| 0.5 | 1.7-1.9 | **Stop.** Settles no-go only with E0's measured conversion (N:333) |

**If only the tracer-error check fails,** say so in the result. The step is then limited by accuracy for this tracer, not by stability. The verdict still follows the table. Any relaxation is Xi's decision. Nothing beyond E1 runs without a new decision from Xi.

## Checks done, and not done

**Done, on CPU with snapy built from M.** The winds were synthetic: a balanced jet plus a 5 m/s converging and diverging wave. These are **not E1 results**.

- C48 x 6, tracer error relative to 0.5: 0.99 at 0.7, 1.06 at 0.8, 1.70 at 0.9 and 3.68 at 1.0. For the narrow tracer: 1.02, 1.06, 1.35 and 2.00.
- The uniform tracer stayed within 2e-13 of 1 and mass within 4e-15, except in one run that blew up on purpose: C24 at Co_adv 2.0. So the driver can detect instability.
- Reading a state file in A12's format, the stop at first failure and the wall cap all work at small size.
- Changing the uniform pressure from 1e5 to 4e5 Pa changed no tracer error by more than 0.001% at C24, so that choice does not matter there.

**Not done**

- Nothing has run on a GPU, so the CUDA path and the time per step are untested.
- The real day-9 state has not been read. I do not have it.
- Whether day-9 winds converge enough to trigger the density rule is unknown.
- FP32, the positivity limiter, day 10 and ARK3 are not covered.

## Commands

The driver is `e1_driver.py`, next to this sheet and identical to the code below. Its sha256 must be `ab91135f3ac6746928c17c20534b384403a07b744366eb4864e14f265004a337`.

```bash
sha256sum e1_driver.py state_d09.pt
python e1_driver.py --examples SNAPY_CHECKOUT/examples --state state_d09.pt --wall-cap 900 --out e1_day9.json

# only if E0 leaves too little time (example cap):
python e1_driver.py --examples SNAPY_CHECKOUT/examples --state state_d09.pt --courant 0.5 0.7 1.0 --wall-cap 400 --out e1_day9_short.json
```

```python
"""E1: advective Courant tolerance of snapy's RK3/WENO5 transport with frozen winds."""
import argparse, json, math, os, sys, tempfile, time
from pathlib import Path
import torch, yaml

G, NG = 1.4, 3                         # deck gamma, ghost cells
IN = (Ellipsis,) + (slice(NG, -NG),) * 3

p = argparse.ArgumentParser()
p.add_argument("--examples", required=True, help="snapy examples/ directory at 899c6d70")
p.add_argument("--state", help="A12 day-9 file state_d09.pt; omit for the synthetic smoke test")
p.add_argument("--device", default="cuda", choices=("cpu", "cuda"))
p.add_argument("--courant", type=float, nargs="+", default=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1])
p.add_argument("--leg-days", type=float, default=2.5)
p.add_argument("--wall-cap", type=float, default=900.0, help="seconds, from process start")
p.add_argument("--resolution", type=int, default=48)
p.add_argument("--levels", type=int, default=26)
p.add_argument("--synthetic-div", type=float, default=0.0, help="smoke test only: divergent wind, m/s")
p.add_argument("--keep-going", action="store_true", help="smoke test only: do not stop at the first failure")
p.add_argument("--out", default="e1.json")
a = p.parse_args()
T0 = time.perf_counter()
sys.path.insert(0, a.examples)
import snapy, jw06                     # noqa: E402
IDN, IPR, IV1, IV3 = snapy.kIDN, snapy.kIPR, snapy.kIV1, snapy.kIV3




def make():
    """The mesh of examples/jw06.py make(): same deck, plus a scalar block (implicit-scheme stays 0)."""
    os.environ.update(DEVICE=a.device, DEVICE_ID="0")
    cfg = yaml.safe_load((Path(a.examples) / "jw06.yaml").read_text())
    n = a.resolution
    cfg["geometry"]["bounds"]["x1min"] = jw06.A + jw06.bottom_height()
    cfg["geometry"]["cells"].update(nx1=a.levels, nx2=n, nx3=n)
    cfg["dynamics"].update({"precision": "float64", "anomaly": False, "perturbation-flux": False})
    cfg["integration"].update({"execution": "eager", "execution-strict": False})
    cfg.pop("forcing")                 # gravity's hydrostatic face states would undo the uniform pressure
    cfg["scalar"] = {"names": ["uniform", "bells", "narrow"],
                     "reconstruct": {"type": "weno5", "shock": False}, "riemann-solver": {"type": "upwind"}}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as deck:
        yaml.safe_dump(cfg, deck); deck.flush()
        opts = snapy.MeshOptions.from_yaml(deck.name)
        opts.blocks_per_process(6)
        opts.set_local_horizontal_cells(n, n)
        return snapy.Mesh(opts)


mesh = make()
for b in mesh.blocks:
    b.to(torch.device(a.device))
blocks, dev = mesh.blocks, torch.device(a.device)
eos = [b.module("hydro.eos") for b in blocks]
geo, w0, r0 = [], [], []
saved = torch.load(a.state, map_location=dev, weights_only=True) if a.state else None
for i, b in enumerate(blocks):
    c = b.module("coord")
    be, al = torch.meshgrid(c.buffer("x3v"), c.buffer("x2v"), indexing="ij")
    face = b.get_layout().loc_of(i)[2]
    lon, lat = snapy.coord.cs_ab_to_lonlat(snapy.coord.get_cs_face_name(face), al, be)
    X, Y, R = al.tan()[..., None], be.tan()[..., None], c.buffer("x1v")
    d2, da = 1 + X * X + Y * Y, (math.pi / 2) / a.resolution
    sth = (1 - (X * Y) ** 2 / ((1 + X * X) * (1 + Y * Y))).sqrt()
    # perpendicular widths, as widths() in A12's analyze_jw06.py
    geo.append(dict(w2=R * (1 + X * X) * (1 + Y * Y).sqrt() / d2 * da * sth,
                    w3=R * (1 + Y * Y) * (1 + X * X).sqrt() / d2 * da * sth,
                    dz=c.buffer("x1f").diff(), vol=c.cell_volume()))
    if saved:
        u = saved["states"][i]["hydro_u"].double()
        w = eos[i].compute("U->W", [u.clone(), torch.empty_like(u)]).clone()
    else:
        h = (R - jw06.A).clamp(jw06.bottom_height(), 30000)
        prs, rho, wind = jw06.initial_fields(lon[..., None], lat[..., None], h, True)
        wind = wind + (a.synthetic_div * (4 * lon).sin() * lat.cos() ** 2)[..., None]
        east = torch.zeros((3, *al.shape), dtype=torch.float64, device=dev); east[2] = 1
        snapy.coord.cs_sph_to_contra_(east, al, be, face)
        w = torch.zeros((5, *rho.shape), dtype=torch.float64, device=dev)
        w[IDN], w[IPR], w[IV1:IV3 + 1] = rho, prs, east[..., None] * wind
    w0.append(w)
    bell, narrow = torch.zeros_like(lon), torch.zeros_like(lon)
    for m in range(4):                 # cosine-squared bells at 45 N and 45 S, radius 20 degrees (judged) and 10 (recorded)
        for s in (1, -1):
            cosd = (s * math.sin(math.pi / 4) * lat.sin() + math.cos(math.pi / 4) * lat.cos()
                    * (lon - m * math.pi / 2).cos()).clamp(-1, 1)
            ang = cosd.acos()
            bell += torch.where(ang < math.pi / 9, (ang * 4.5).cos() ** 2, 0.0)
            narrow += torch.where(ang < math.pi / 18, (ang * 9).cos() ** 2, 0.0)
    r0.append(torch.stack([torch.ones_like(w[0]), bell[..., None].expand_as(w[0]), narrow[..., None].expand_as(w[0])]))


def fresh():
    st = [{"hydro_w": w.clone(), "scalar_r": r.clone()} for w, r in zip(w0, r0)]
    st, _ = mesh.initialize(st)
    return st


def freeze(st, sign):
    """Keep the transported density; put the wind back, with one uniform pressure so HLLC sees no sound."""
    for i, s in enumerate(st):
        w = w0[i].clone()
        w[IV1:IV3 + 1] *= sign
        w[IDN], w[IPR] = s["hydro_u"][IDN], 1.0e5
        s["hydro_u"].copy_(eos[i].compute("W->U", [w]))


def glob(fn, op):
    return op(torch.stack([fn(i) for i in range(len(blocks))]))


t_adv = glob(lambda i: torch.minimum((geo[i]["w2"] / w0[i][IV1 + 1].abs().clamp_min(1e-30))[IN].min(),
                                     (geo[i]["w3"] / w0[i][IV3].abs().clamp_min(1e-30))[IN].min()), torch.min).item()
t_ver = glob(lambda i: (geo[i]["dz"] / w0[i][IV1].abs().clamp_min(1e-30))[IN].min(), torch.min).item()
t_sum = glob(lambda i: (1 / (w0[i][IV1 + 1].abs() / geo[i]["w2"] + w0[i][IV3].abs() / geo[i]["w3"]
                             + w0[i][IV1].abs() / geo[i]["dz"]))[IN].min(), torch.min).item()
t_ac = glob(lambda i: torch.minimum(*[(geo[i][k] / (w0[i][v].abs() + (G * w0[i][IPR] / w0[i][IDN]).sqrt()))[IN].min()
                                      for k, v in (("w2", IV1 + 1), ("w3", IV3))]), torch.min).item()
res = dict(snapy=snapy.__version__, state=a.state and Path(a.state).name, t=saved and saved["t"], T_adv=t_adv, T_vert=t_ver,
           T_sum=t_sum, T_acoustic=t_ac, runs=[])
print(json.dumps(res), flush=True)


def sync():
    if a.device == "cuda":
        torch.cuda.synchronize()


def run(co):
    leg = a.leg_days * 86400
    n = math.ceil(leg / (co * t_adv) - 1e-9)
    dt = leg / n
    st = fresh()
    rho0 = [s["hydro_u"][IDN].clone() for s in st]
    m0 = [glob(lambda i: (geo[i]["vol"] * x(st[i]))[IN].sum(), torch.sum)
          for x in (lambda s: s["hydro_u"][IDN], lambda s: s["scalar_s"][1])]
    keep = torch.tensor([1e300, 1e300, -1e300, 0.0, 1e300, -1e300], dtype=torch.float64, device=dev)
    sync(); tic = time.perf_counter()
    done, why = 0, "ok"
    for k in range(2 * n):
        sign = 1.0 if k < n else -1.0
        if k in (0, n):
            freeze(st, sign)
        for stage in range(3):
            mesh.forward(st, dt, stage)
            freeze(st, sign)
        q = []
        for i, s in enumerate(st):
            rho = s["hydro_u"][IDN][IN]
            r = s["scalar_s"][IN] / rho
            q.append(torch.stack([rho.min(), r[1].min(), -r[1].max(), -(r[0] - 1).abs().max(),
                                  (rho / rho0[i][IN]).min(), -(rho / rho0[i][IN]).max()]))
        q = torch.stack(q).amin(0)     # signs make every entry a minimum
        q[[2, 3, 5]] *= -1
        keep = torch.stack([torch.minimum(keep[0], q[0]), torch.minimum(keep[1], q[1]), torch.maximum(keep[2], q[2]),
                            torch.maximum(keep[3], q[3]), torch.minimum(keep[4], q[4]), torch.maximum(keep[5], q[5])])
        done = k + 1
        if done % 10 == 0 or done == 2 * n:
            if not (keep.isfinite().all() and q.isfinite().all()) or keep[0] <= 0:
                why = "nonfinite or nonpositive density"; break
            if time.perf_counter() - T0 > a.wall_cap:
                why = "wall cap"; break
    sync(); wall = time.perf_counter() - tic

    def l2(x, ref):
        num = glob(lambda i: (geo[i]["vol"] * rho0[i] * (x(st[i]) - ref(i)) ** 2)[IN].sum(), torch.sum)
        den = glob(lambda i: (geo[i]["vol"] * rho0[i] * ref(i) ** 2)[IN].sum(), torch.sum)
        return (num / den).sqrt().item()
    m1 = [glob(lambda i: (geo[i]["vol"] * x(st[i]))[IN].sum(), torch.sum)
          for x in (lambda s: s["hydro_u"][IDN], lambda s: s["scalar_s"][1])]
    k = keep.tolist()
    return dict(courant=co, achieved=dt / t_adv, summed=dt / t_sum, acoustic=dt / t_ac, dt=dt, steps=2 * n, done=done, status=why,
                tracer_err=l2(lambda s: s["scalar_s"][1] / s["hydro_u"][IDN], lambda i: r0[i][1]),
                narrow_err=l2(lambda s: s["scalar_s"][2] / s["hydro_u"][IDN], lambda i: r0[i][2]),
                rho_err=l2(lambda s: s["hydro_u"][IDN], lambda i: rho0[i]),
                rho_min=k[0], r_min=k[1], r_max=k[2], uniform_dev=k[3], rho_ratio_min=k[4], rho_ratio_max=k[5],
                mass_drift=(m1[0] / m0[0] - 1).item(), tracer_drift=(m1[1] / m0[1] - 1).item(),
                wall=wall, sec_per_step=wall / done)


def judge(r, ref):
    """The limits fixed in the run sheet. Returns the list of failed checks."""
    bad = [] if r["status"] == "ok" else [r["status"]]
    if not r["rho_min"] > 0: bad.append("density")
    if not r["r_min"] >= -1e-12: bad.append("negative tracer")
    if not r["r_max"] <= 1.01: bad.append("overshoot")
    if not r["uniform_dev"] <= 1e-10: bad.append("uniform tracer")
    if not max(abs(r["mass_drift"]), abs(r["tracer_drift"])) <= 1e-10: bad.append("mass")
    if not r["rho_err"] <= 1.5 * ref["rho_err"]: bad.append("density error")
    if not r["tracer_err"] <= 1.5 * ref["tracer_err"]: bad.append("tracer error")
    return bad


for co in a.courant:
    if time.perf_counter() - T0 > a.wall_cap:
        break
    r = run(co)
    res["runs"].append(r)
    r["failed"] = ["NOT JUDGED: wall cap"] if r["status"] == "wall cap" else judge(r, res["runs"][0])
    r["err_ratio"] = r["tracer_err"] / res["runs"][0]["tracer_err"]
    res["process_seconds"] = time.perf_counter() - T0
    print(json.dumps(r), flush=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    if r["status"] == "wall cap" or (r["failed"] and not a.keep_going):
        break
    if co == a.courant[0] and not (0.2 <= r["rho_ratio_min"] and r["rho_ratio_max"] <= 5):
        print("REFERENCE INVALID: density left 0.2-5x; see the run sheet"); break
```
