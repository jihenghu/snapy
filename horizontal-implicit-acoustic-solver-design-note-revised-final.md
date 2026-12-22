# Horizontally implicit acoustic solver for snapy: design note

**DRAFT for Xi, revised after review.** It replaces the version at commit `a215326e1733919d64ae1484f6b75997ee31518b`. Sihe and Linfeng have reviewed it and agree with the recommendation. Jiachen has not commented yet, and any comments can follow as an addendum. Discussion only: no solver code was written, and nothing was built or run for this note.

## Executive summary

1. **Recommendation: do not build the solver now.** Approve only a short series of tests (section 6, about 3.0 GPU-hours, plus 3 more if they pass), stopping at the first failure.
2. **Rule:** go only if the whole implicit step costs C ≤ 0.5 × (dt/dt_control)/2.48 control steps, which means at least 2x less wall time than the #446 filter. On Earth that allows 3.4-3.8 at advective Courant 1.0, 2.4-2.7 at 0.7 and 1.7-1.9 at 0.5.
3. **Cost:** the 12-07 prototype took 5.2 of its own control steps, or about 6.9 Earth control steps, which fails every cap. Loosening the tolerance might bring it to a conditional 2.4-2.8 without setup. That is scaled from a Jupiter run and holds only if the tolerance is redefined, because today's is not relative to the right-hand side. A separate, also conditional latency estimate for the Earth grid gives 3.0-6.2, so the cost there is open until it is timed.
4. **Only Earth has measured room.** Moist and hot Jupiter miss even break-even at this cost. Venus, Saturn, the ice giants and brown dwarfs have no snapy limit measurement, so nothing here supports relaxing the factor of 2.
5. **If it is built:** one 3-D stage solve that includes the vertical implicit terms, GMRES on the model's own high-order acoustic flux, and setup done on the GPU. Start from the 12-07 line preconditioner, and add a global mode solve only if iterations grow.

## Sources and conventions

**Labels.** [M] measured, [S] read from source, [D] derived here, [E] estimate, [H] untested hypothesis, [T] stated in this thread only. Named messages: [X12] Xi on the 12-07 run (Ev0CUSPZAX0B), [XS] Xi's scaling (Ev0D0DDJA796), [S12] Sihe on its settings and record (Ev0CUTP865AR, Ev0CUYTGA2JW), [R12] raw fields of the 12-07 record file as posted by Sihe (Ev0CUHPS1Q1M); I have not opened the file, [S13] Sihe on A12/A13 (Ev0CUHGMAVN3), [L] Linfeng's review (Ev0CUSU9UK9R, Ev0CUHPULFT9).

| Source | Pin |
|---|---|
| snapy main; every bare `path:line` refers to it | `899c6d70e8f02446a47e56688a22d42b55929ae8` |
| #446 filter, merged | head `963f6dd3bbbfb90345b60cc49953bf1bdcf3b36b`, merge `132836b082e8566563f510400d9d518ddbdf0b21` |
| #450, open: limits a low-Mach stress in filtered runs | head `5d6581df1af41a867574c430759a9165fd0cfd1e` |
| A12 limit data (`figs/advlim`, `figs/jw06earth`) | `b3962fb8ce26730163c4bf24856657899ac0799b` |
| Jiachen's horizontal-implicit seed | `0c3c6e90c68e1deef6b8507422f5454d161a5344` |
| Design draft r7 (`docs/horizontal-implicit-design-draft-r7.md`) | `57f033a895e1a7a94e0c83522306662e2d05670f` |
| 12-07 prototype, cshsgy/snapy, `tools/lane_b/`; cited as **P:** | `ab649c1b08fb62fa5b74c101f2d301b43aa6c0ce`; record build `cc4f900aeb67984ccd5910887cc2092674257ac8` |
| 12-20 merged note, with Zoey's cost check | sha256 `a969695911e21c427d1cf222c2d3d95c80a71f0ad3f71fb6ac613269d6c243b2` |

**Symbols.** Co is the horizontal acoustic Courant number at the narrowest cell, and Co_adv the same for wind. **C is the cost of one whole implicit step**, everything included, in A13 control steps (three-stage RK3, cfl 0.5) unless stated. k is the mean number of GMRES iterations per solve. G is the step size divided by the filter's.

### Earth baseline (JW06 C48) [S13]

| Courant-1 limit, per cell | Day 9 | Day 10 |
|---|---:|---:|
| Horizontal acoustic, min(T_a2, T_a3) | 412.5-419.4 s | 412.5-420.2 s |
| Horizontal advective | 3585-3915 s | 3501-3642 s |
| Ratio | 8.6-9.4x | 8.3-8.8x |

| A13 run from day 9 | Mean dt | Per step | Wall per model day | Retries |
|---|---:|---:|---:|---:|
| Control, cfl 0.5 | 208.4 s | 0.102 s | 42.3 s | 0 |
| #446 filter, cfl 1.5 | 623.8 s | 0.123 s | 17.0 s | 0 |

- **The filter gains 2.48x in wall time,** at 1.20x the cost per step. Use the ratios, not the seconds: the times were taken at a host load of 15-20.
- **Room left in step size** at Co_adv = 1 is 5.7-6.3x on day 9 and 5.6-5.8x on day 10 [D].
- **Vertical limits.** The advective one, 22-44 ks, does not bind. The acoustic one is 3.3 s, which is why the column must be implicit.

### The go/no-go rule

```
break-even    C <  (dt/dt_control) / 2.48
GO            C ≤  0.5 × (dt/dt_control) / 2.48        (Xi, message Ev0CUSMELETD)
```

This caps the **whole** step. The 12-20 wording capped only the solve, so this rule is stricter.

| Day | Co_adv | dt | Co | Break-even C | **Max C (GO)** | Left for solve and setup |
|---|---:|---:|---:|---:|---:|---:|
| 9 | 1.0 | 3585-3915 s | 8.5-9.5 | 6.9-7.6 | **3.5-3.8** | 2.5-2.8 |
| 9 | 0.7 | 2510-2740 s | 6.0-6.6 | 4.9-5.3 | **2.43-2.65** | 1.4-1.7 |
| 9 | 0.5 | 1792-1958 s | 4.3-4.7 | 3.5-3.8 | **1.7-1.9** | 0.7-0.9 |
| 10 | 1.0 | 3501-3642 s | 8.3-8.8 | 6.8-7.0 | **3.4-3.5** | 2.4-2.5 |
| 10 | 0.7 | 2451-2549 s | 5.8-6.2 | 4.7-4.9 | **2.4-2.5** | 1.4-1.5 |
| 10 | 0.5 | 1750-1821 s | 4.2-4.4 | 3.4-3.5 | **1.7-1.8** | 0.7-0.8 |

- **The last column assumes the rest of the step costs one control step. That is untested.** ARK3 has four explicit stages against RK3's three, so by stage count the rest would cost 4/3 and leave 0.33 less.
- **Co_adv = 1 is not shown to be usable.** The filtered A13 run reached only about 0.17 [D]. A 1-D linear model gives limits near 1.44 for RK3 and 1.86 for ARK3's explicit part [r7 draft, line 260], without oblique flow, limiters or seams.

**The explicit rival can improve. These cases show the effect; they do not change the rule.**

| Sensitivity case [E] | Max C at Co_adv 1.0 / 0.7 / 0.5 | Condition |
|---|---:|---|
| Rule, measured 2.48x | 3.4-3.8 / 2.4-2.7 / 1.7-1.9 | None |
| Filter at cfl 1.8 | 2.8-3.2 / 2.0-2.2 / 1.4-1.6 | It must run clean, at the same cost per step |
| Filter at cfl 1.5 with graph replay | 2.3-2.6 / 1.6-1.8 / 1.1-1.3 | The 1.48x speed-up (`docs/user_guide/acoustic_filter.rst:1024`) carries over, and the implicit step stays eager |

The 1.48x was measured at C48 in FP32, at cfl 1.8, over 240 s of model time on a different GPU [M]. The stored Earth deck is FP64 and eager. **A further rival is unfiltered rk3s4 at cfl 1.4,** if it runs clean on this state. At 4/3 the cost per step it gains 2.1x, less than the filter. It beats the filter only if its step costs less than 1.13 control steps [D].

## 1. Formulation

Linearize about a column at rest, ρ₀(z), p₀(z), c²(z), with horizontal momentum **M** and vertical momentum W. S holds the slow terms: advection, Coriolis, metric terms and physics.

```
∂t ρ' + ∇h·M + ∂z W                      = Sρ
∂t M  + ∇h p'                            = SM
∂t W  + ∂z p' + g ρ'                     = SW
∂t p' + c² (∇h·M + ∂z W) + (c² N²/g) W   = Sp
```

With τ = γΔt, where γ is the stage's implicit weight, eliminating δM = R_M − τ∇h δp gives for X = (δρ, δW, δp):

```
[ A_v − τ² E ∇h² ] X = R − τ E ∇h·R_M ,        E δp = (δp, 0, c² δp)
( I − τ² K ∇h² ) δp = r ,                      K = P A_v⁻¹ E
( 1 − τ² c_n² ∇h² ) q_n = r_n                  per vertical mode n
```

A_v is the vertical column matrix, a linear and centred counterpart of what the vertical implicit solve (VIC) inverts now, and P selects δp. The external (Lamb) mode has c₀ ≈ c. For JW06 the first internal mode is at most 160 m/s against 340 m/s [D, 12-20 note].

- **3-D, not level by level.** Solving each level with the full c treats every mode as a Lamb wave. At Co = 4.5 and a wavelength of 16 cells, a mode with c_n = 0.2c should keep 98% of its pressure tendency but keeps 63% [D]. That slows the internal gravity waves that carry the adjustment.
- **One solve with VIC, not two in sequence.** VIC now runs once per stage on the finished increment (`src/hydro/hydro_forward.cpp:1536`, `:1557`). A horizontal solve after it leaves a splitting error of order τ⁴, and the vertical acoustic Courant number is about 580 at Δt = 1900 s [D]. VIC should become the column part of the preconditioner.
- **An outer iteration is still needed** for horizontal temperature variation, terrain, non-orthogonal metrics and the high-order flux. The GMRES loop provides it.
- **The operator must match the explicit flux.** In Sihe's 1-D model, a compact operator under ARK3 is stable only to Co ≈ 3.4. The high-order one is stable through Co = 6, the highest value reported [M, r7 draft]. The compact Helmholtz operator can therefore be the preconditioner only.
- **The needed Co is at that edge.** Even at the conditional 1e-3 costs in section 2, the rule needs dt of about 2,450-2,920 s, or Co of about 6-7 [D].
- **Jiachen's seed is a starting point, not the full solver.** Its line solves are Cartesian and lag the flux at block ends. Used as the solver itself, lagged ends were unstable above Co = 2 in my earlier eigenvalue study [M]. Inside GMRES they affect only the iteration count.

**The #446 filter must not be configured in implicit mode.** It raises an error unless the integrator is `rk3` and cfl is at most 1.8 (`src/hydro/acoustic_filter.cpp:347-348`). That check comes before the early return for small cfl (`:349`), so the filter cannot simply be left on and bypassed. It stays as the default production route and the explicit rival.

> **Recommendation 1.** A 3-D linear stage solve in increment form, with ARK3(2)4L[2]SA (three implicit solves per step), the high-order acoustic flux as operator, and a compact preconditioner: VIC for the column plus, to begin with, the 12-07 lines. No filter.

## 2. Preconditioner and cost

### Can the iteration count stay constant?

**Hypothesis: 4-7 iterations** for a residual reduction of 1e-2 to 1e-3 with a mode-based preconditioner. It rests on two bounds for the compact operator:
- **Panel edges.** Non-orthogonality reaches |cos| = 0.484 at a C48 corner. Dropping the cross terms gives a condition number of at most 2.9, whatever Co or resolution [D].
- **Temperature.** A ±15% spread in c² raises that to about 3.9 [E].

**Reasons to doubt it.** Linfeng's idealized 2-D, one-block check at a true relative tolerance of 1e-3 gave 8-10 iterations at Co = 3.5 and 15-21 at Co = 9 [L]. It is a reported idealized result, not a measurement of this solver. My bound also leaves out the mismatch between the compact preconditioner and the high-order upwind flux, which probably grows with Co [H]. The seam interpolation makes the operator nonsymmetric, so GMRES is needed and a CG-type bound is only a guide.

**What was measured.** Block-local lines needed 5-9 iterations per solve at a mean Co of 3.54, to 1e-8 in the prototype's norm [R12]. Growth with Co is unmeasured. Without preconditioning, the 2-D condition number is 32 at Co = 4.5 and 124 at Co = 9 for the Lamb mode, but 8 and 28 for the first internal mode [D]. About three modes should need a real 2-D solve [E]. The count does not depend on the GPU count only if that solve is global.

| Candidate | Iterations as Co grows | Communication | Judgement |
|---|---|---|---|
| Column solve (VIC) only | Grow about as Co | 1 halo, 1 reduction per iteration | Necessary, not sufficient |
| **Block-local lines (12-07)** | 5-9 at Co 3.54; growth expected with Co and block count [H] | No halo inside | **Start here** |
| Modes + Chebyshev | Constant outside [H]; inner degree grows as Co | 9 halos at Co 4.5, 17 at Co 9, no reductions | Simplest mode test |
| Modes + 2-D multigrid | About constant [H] | 9-12 halos per V-cycle, no reductions | Out at C48 on one GPU; open on six |
| **Modes + gathered 2-D solve** | About constant [H] | 1 all-gather, about 0.33 MB for three C48 modes [D] | **Next, if line counts grow** |
| 3-D multigrid, column smoother | About constant [H] | 9-12 full 3-D halos | Fallback for terrain |
| Pipelined or s-step Krylov | Unchanged | Hides or merges reductions | Add-on; s-step is risky in FP32 |

### The 12-07 run

Sihe ran it on one L40S from the developed checkpoint: GMRES on the frozen, linearized high-order acoustic flux, right-preconditioned by compact upwind characteristic lines per block. The preconditioner was active [S12]. Precision was FP64, and vertical terms were handled by VIC outside the solve.

| Quantity, over the 7 timed steps | Value | Label |
|---|---:|---|
| `step_seconds`, against control step | 7.7197 s / 1.49 s | [R12] / [X12] |
| `action` (operator calls) | 19.0276 s / 171 calls: 24.4 per step, 0.111 s each | [R12], [D] |
| `rhs` (explicit stages) | 6.1529 s / 28 calls: 0.88 s per step | [R12], [D] |
| `setup` | 22.0154 s / 7 builds: 3.1 s per step, 41% | [R12], [D] |
| Everything else | 0.98 s per step | [D] |
| Iterations by stage | 51 + 47 + 45 = 143 over 21 solves; mean k = 6.8, range 5-9 | [R12] |
| Retries; relative tolerance | None; 1e-8 | [R12] |
| Mean achieved Co, against control cfl | 3.54 / 1.40 | [X12] |
| Speed-up | **0.49x**; 0.82x without setup | [D] |
| Whole step, in 12-07 control steps | **5.2**; 3.1 without setup | [D] |

- **Co fell short of the target 4.0 because of output times,** not retries. Both runs clip the step to a virtual output time [S12].
- **Operator calls per step are 3k + 4, as measured.** 171 − 143 = 28 extra calls, or 4 per step. The source shows what they are: one true residual per solve (P:`ark.cpp:126`) and one norm probe per step (P:`mesh_ark.cpp:429`).
- **The rest of the step costs 0.6-1.25 of a 12-07 control step.** The lower end is the explicit stages alone, the upper end adds everything else outside setup and operator calls [D]. That is 0.8-1.7 A13 steps at 4/3. The one step used in this note lies inside both ranges.
- **What setup contains.** The timer covers both the frozen operator's coefficients and the line factors (P:`mesh_ark.cpp:317-324`), so the 3.1 s cannot be assigned to either [L]. The operator's coefficients are assembled on the host and uploaded (P:`sphere.cpp:118-144`, `:168-186`). E4 times the two parts separately.

**The prototype's tolerance is not relative to the right-hand side.** The code divides the residual by α × rate × |state|, where α = γΔt and rate is the probed operator norm (P:`ark.cpp:45-50`; confirmed by Sihe). The background dominates the state norm, so 1e-3 on this scale can be very loose. A solve that starts below the threshold returns with **zero iterations**, and that stage is then explicit. **In this note, a tolerance of 1e-3 means |residual| / |right-hand side|.** The prototype has not run that way, so every 1e-3 cost below is conditional.

### Cost against the caps

The 12-07 control is **rk3s4, four stages** (P:`jupiter.cpp:425`). The A13 control behind the caps is **rk3, three stages**. No measured cost ratio exists [S12], so **the 4/3 below is an assumption**.

| Whole step | 12-07 steps | A13 steps, at 4/3 | Co_adv 1.0 (cap 3.4-3.8) | 0.7 (2.4-2.7) | 0.5 (1.7-1.9) |
|---|---:|---:|---|---|---|
| 1e-8 with setup, measured | 5.2 | **6.9** | Fails | Fails | Fails |
| 1e-8 without setup, measured | 3.1 | **4.1** | **Unresolved** | Fails | Fails |
| 1e-3 with setup, conditional | 3.9-4.2 | **5.2-5.6** | Fails | Fails | Fails |
| 1e-3 without setup, conditional | 1.8-2.1 | **2.4-2.8** | Passes | Borderline to fails | Fails |

- **"Unresolved"** depends only on the 4/3: 3.1 would pass and 4.1 fails.
- **The 1e-3 range.** Cutting k to 3/8 leaves 11.7 calls per step. Scaling the solve by calls gives 2.0, or 2.7 A13 steps, in line with Linfeng's 2.6-2.7 [L]. The two ends of the rest-of-step range give 2.4 and 2.8 [E]. Xi's simpler scaling also gives 2.4 [XS].
- **It could be higher.** The 3/8 assumes that the 1e-8 solve started from a scaled residual of 1. If it started at 1e-2, reaching 1e-3 of the right-hand side takes half the iterations, and the conditional cost is about 2.9 A13 steps [E].
- **If Linfeng's 8-10 iterations held here,** a step would take 28-34 calls and cost a conditional 3.4-3.9 of the 12-07 control steps without setup, or 4.5-5.2 A13 steps at 4/3 [D]. That fails every cap. Without the 4/3 it would be borderline at Co_adv = 1.0 and still fail at 0.7 and 0.5. The count comes from an idealized 2-D check and does not predict this solver's.
- **Setup must move to the GPU or be reused.** At 2.1 of 5.2 steps it costs more than all the operator calls (1.8). At Co_adv = 1.0 the conditional costs leave 0.6-1.4 A13 steps for it, against 2.8 now [D].
- **The two routes need different tests** [L]. Assembly on the GPU keeps the operator current, so it is mainly a cost test. Reuse across steps changes the operator being solved, so it also needs stability and accuracy checks.

**Limits of the extrapolation.**
- The run's mean Co was 3.54; Earth needs 4.2-9.5.
- Nobody has shown the step to be stable and accurate at 1e-3.
- The deck was moist Jupiter with 1.38 million cells, against 0.36 million on Earth.
- **The cost is horizontal only.** A coupled vertical solve adds a vertical operator call to each of the 24.4 calls, and its own setup (P:`README.md:83`).
- All six panels were on one GPU, so the 7.72 s contains no communication between GPUs.

### Time per operator call on Earth

A small grid may not make the call proportionally faster. No call has been timed at or below about 350,000 cells [S12], so this is an **estimate** until E0. It uses two measurements from Sihe's X13 step timing of 12-20 on one L40S (`dt_ms`):
- **Full six-panel, three-ghost exchange: 4.7-5.3 ms** at every size from 38,000 to 1.38 million cells [M]. The estimate charges one per operator call.
- **Δt all-reduce: 2.6-3.1 ms** [M].

**The solver makes k + 4 reductions per solve, or 3k + 14 per step.** Each iteration makes one fused reduction (P:`ark.cpp:72`). The fixed 14 are four norms per solve (P:`ark.cpp:45`, `:47` twice, `:49`) and two sums for the operator-norm probe (P:`mesh_ark.cpp:430`) [S]. An iteration that reorthogonalizes adds two more (P:`ark.cpp:84`, `:88`).

| k | Reductions per step | Time per step [E] |
|---:|---:|---:|
| 2 | 20 | 52-62 ms |
| 3 | 23 | 60-71 ms |

The time is an estimate. It assumes that each solver reduction costs the same as the measured Δt all-reduce. A new solver might merge some of the fixed ones. The prototype also makes at least ten all-reduces per step outside the solves, for step size, scaling and positivity checks [S]. They belong to the rest of the step and are not counted here.

| Kernel time per call | Calls only, k = 2 / 3 | With exchange and reductions, k = 2 / 3 |
|---|---:|---:|
| 10 ms: 0.30 of an A13 stage, as in the 12-07 run | 1.0 / 1.3 control steps | **2.0-2.1 / 2.5-2.7** |
| 30 ms: **assumed** floor | 2.9 / 3.8 | **3.9-4.1 / 5.0-5.2** |

Scaling 0.111 s by cell count also gives about 29 ms, if the two GPUs are equally fast. Adding one control step for the rest gives the whole step, without setup:

| Whole-step estimate at 1e-3, no setup, conditional | A13 steps | Basis |
|---|---:|---|
| Xi's scaling | 2.4 | **Jupiter-derived**, at 4/3 |
| Scaling with 3k + 4 calls | 2.7 (2.4-2.8) | **Jupiter-derived**, at 4/3 |
| Earth latency estimate, k = 2-3 | **3.0-6.2** | Table above; the 30 ms floor is assumed |

**At a 30 ms kernel floor the step fails every cap,** at 4.9-6.2. This does not depend on the rest of the step: at k = 2 the calls, exchanges and reductions alone cost 3.9-4.1, above the highest cap of 3.8. Only if 30 ms already included the exchange and the reductions would the rest matter. Then k = 2 costs 3.9 with one control step for the rest and fails, but 3.74 with about 0.8 and just passes the 3.8 top, in line with Linfeng's 3.73 [L].

**At 10 ms and Co_adv = 1.0,** k = 2 passes (3.0-3.1) and k = 3 is borderline (3.5-3.7 against 3.4-3.8). Both fail at 0.7 and 0.5.

**Limits for E0 and E4, in ms per operator call.** Both tests use one definition:

```
time per call = (all operator calls, each with its seam exchange + all reductions) / number of operator calls
```

The preconditioner counts as part of the call. The rest of the step is taken as one control step. The range covers both days.

| Co_adv | Setup | k = 1 (7 calls) | k = 2 (10) | k = 3 (13) |
|---:|---|---:|---:|---:|
| 1.0 | None | 35-41 | 24-28 | 19-22 |
| 0.7 | None | 20-24 | 14-17 | 11-13 |
| 0.5 | None | 10-13 | 7-9 | 5-7 |
| 1.0 | 0.5 step | 27-33 | 19-23 | 15-18 |
| 0.7 | 0.5 step | 13-17 | 9-12 | 7-9 |

At k = 2 the reductions take 5.2-6.2 ms per call. A 28 ms limit therefore leaves about 22-23 ms for the call with its exchange, and a 25 ms limit about 19-20 ms [E]. If the rest costs 4/3, subtract 4.9, 3.4 and 2.6 ms at k = 1, 2 and 3 [D].

### Communication per step

| Scheme | Reductions | Halo exchanges |
|---|---:|---:|
| Unfiltered explicit | 1 for Δt, plus the retry flag | 3 |
| Filtered explicit, distributed | Same | 9 (3 state + 6 filter) |
| Classical GMRES, Zoey's check | 15-162 | 18-30, plus preconditioner |
| 12-07 method, as run | 3k + 14, about 34, plus reorthogonalization | At least 24-25 [S12], from 24.4 calls |
| Modes + multigrid, k = 4-7 / 8-10 | 26-35 / 38-44 | 124-277 / 244-394 |
| Modes + gathered solve, k = 4-7 / 8-10 | Same, plus one all-gather per iteration | 16-25 / 28-34 |

- **The 24-25 is a lower bound,** one exchange per operator call. In the source each call has three exchange phases: halo, face states and owner fluxes (P:`sphere.cpp:214`, `:241`, `:268`). Unmerged, that is about 73 [D].
- **Halo rows** use 3k + 4 operator calls. Multigrid adds 9-12 halos per iteration, three solves per step [D].
- **Reduction rows** use 3k + 14, sourced above. The mode rows assume the same fixed 14.
- **Multigrid is out at C48 on one GPU.** At the measured 4.7-5.3 ms per six-panel exchange, the 108-252 halos inside it at k = 4-7 cost 5-13 control steps by themselves [D]. On six GPUs the exchange time is unmeasured, so that case stays open until E5.

> **Recommendation 2.** Start from the 12-07 lines, the only preconditioner with a measurement. Redefine the tolerance, move setup to the GPU, and measure the call time at Earth size. Add the mode solve only if the count grows with Co or GPU count.

## 3. Accuracy

For an oscillation of frequency ω, let ν = ωΔt. A trapezoidal scheme with off-centering θ gives

```
|A|² = [1 + (1−θ)²ν²] / [1 + θ²ν²] ,     phase ratio = [atan(θν) + atan((1−θ)ν)] / ν
```

For small ν, damping per step is about (θ − ½)ν² and the relative phase error is about −ν²/12 at θ = ½. The table gives **amplitude left after one Earth day / phase-speed ratio** for a wavelength of 48 cells (about 10,000 km) at C48. It uses 340 m/s for the Lamb wave and 160 m/s for the first internal gravity mode [D, time discretization only].

| Wave, Co (Δt) | θ = 0.50 | θ = 0.55 | θ = 1.0 | VIC-style RK3, θ = 0.55 | ARK3 |
|---|---:|---:|---:|---:|---:|
| Lamb, 1.5 (630 s) | 1.00 / 0.998 | 0.88 / 0.998 | 0.29 / 0.994 | 0.41 / 0.998 | 1.00 / 1.000 |
| Lamb, 4.5 (1890 s) | 1.00 / 0.987 | 0.70 / 0.986 | 0.03 / 0.950 | 0.07 / 0.978 | 0.97 / 1.000 |
| Lamb, 9 (3780 s) | 1.00 / 0.950 | 0.53 / 0.949 | <0.01 / 0.841 | 0.01 / 0.912 | 0.82 / 0.995 |
| Gravity, 1.5 | 1.00 / 1.000 | 0.97 / 1.000 | 0.76 / 0.999 | 0.82 / 0.999 | 1.00 / 1.000 |
| Gravity, 4.5 | 1.00 / 0.997 | 0.92 / 0.997 | 0.45 / 0.988 | 0.55 / 0.995 | 1.00 / 1.000 |
| Gravity, 9 | 1.00 / 0.988 | 0.85 / 0.988 | 0.21 / 0.956 | 0.31 / 0.981 | 0.99 / 1.000 |

- **Do not copy VIC's stage pattern to the horizontal.** It nearly removes a planetary Lamb wave in a day. (Linfeng did not check this column.)
- **ARK3 keeps the large waves and damps short ones.** At 8 cells and Co = 4.5, its Lamb-wave amplitude is 0.66 per step with a phase ratio of 0.77 [D]. Short waves are not trustworthy.
- **Not covered:** spatial error, Coriolis, filter damping and solver error.

**Spin-up equilibrium.** An exact steady state does not depend on wave speed. A turbulent one can, because wave drag, geostrophic adjustment and the energy cycle respond to damping [H]. Physics also moves with Δt: in #450's 24-hour test, going from cfl 1.35 to 1.8 raised the water-vapor RMS error by 40% [M, PR body]. Judge it in three steps:
1. Compare time-mean zonal wind, temperature, eddy kinetic energy, eddy heat flux and angular momentum budget against filtered *and* unfiltered explicit runs.
2. Require differences below the spread between explicit runs with perturbed starts.
3. Restart the explicit model from the implicit equilibrium. If the statistics drift, that equilibrium was not the model's own.

> **Recommendation 3.** ARK3, not an off-centred RK3 correction. Use implicit mode for spin-up only, and finish every production run with an explicit segment.

## 4. Where it pays

The ideal gain is about 1 + c/U, cut by whichever limit binds next. Max C applies the rule at Co_adv = 1, with the filter at cfl 1.5 and a filtered step at 1.2 control steps [H outside Earth].

| Case | Ideal gain [D; inputs partly assumed] | Measured limit over acoustic | G at filter cfl 1.5 | Max C (GO) | Break-even C | Verdict |
|---|---:|---|---:|---:|---:|---|
| Earth JW06 C48 | 9.7x | 8.3-9.4x, horizontal wind [S13] | 5.6-6.3 | 3.4-3.8 | 6.8-7.6 | **Only candidate** |
| Earth, 100 m/s jet | 4.0x | None | 2.7 | 1.6 | 3.2 | Marginal at best |
| Moist Jupiter C48 | 11x; 9.1x with Coriolis | **1.4-1.9x, vertical wind** [M]; independent of cfl | 1.0-1.3 | 0.6-0.8 | 1.2-1.6 | **Does not pay** |
| Hot Jupiter C32 | 1.55x | About 2.1x, horizontal wind [T] | 1.4 | 0.8 | 1.7 | **Does not pay** |
| Venus | 4.1x | **Missing**, no deck | 2.7 | 1.7 | 3.3 | Unknown, marginal |
| Saturn | 4.5x | **Missing**, no deck | 3.0 | 1.8 | 3.6 | Unknown; vertical wind may bind [H] |
| Neptune | 3.8x | **Missing**, no global deck | 2.5 | 1.5 | 3.1 | Unknown, marginal; Uranus similar |
| Brown dwarf, implicit Coriolis | 6.9x; 3.8x if Coriolis is explicit | **Missing**, no deck | 4.6 | 2.8 | 5.6 | Unknown; best unmeasured case |

- **Jupiter's vertical limit does not move with cfl.** The x1 advective bound is scaled by cfl over its own advective cfl, so cfl cancels when the step is formed (`src/hydro/hydro.cpp:404-411`, `src/mesh/meshblock_advance.cpp:81`) [S]. A higher filter cfl does not lift it.
- **Minimum room.** At the conditional costs of 2.4-2.8, the rule needs G of about 3.9-4.7. With setup at 5.2-5.6 it needs about 8.6-9.3, which nothing reaches [D]. Only Earth JW06 has a measured G above 3.9.

**Is there a multi-planet case for relaxing the factor of 2? This note does not show one.** The two giants with a limit miss even break-even at the conditional 2.4, so relaxing the factor would not help them. The unmeasured cases cannot argue for it: horizontal wind alone suggested 11x on Jupiter, and the measured limit cut that to 1.4-1.9x. A case would need A12-style limits from at least two more decks, and those decks do not exist in snapy yet.

> **Recommendation 4.** Treat this as an Earth-class spin-up tool. For Jupiter, work on the vertical advective limit. For hot Jupiters, stay explicit.

## 5. GPU, FP32, moisture and tracers

| Part | Precision | Reason and cost |
|---|---|---|
| Krylov vectors (row-scaled), mode solves, flux action | FP32 | For the 2-D mode problems, rounding times a condition number of 32-124 gives a floor near 2e-6 to 7e-6 [D] |
| Dot products and norms | FP32 inputs, FP64 accumulation | Small [E]; a few numbers per reduction |
| Column factors and solves | FP64 | In a coupled solve they sit in every operator call: 10 or more per step at k ≥ 2, against 3 now, so **at least 3x the column work** [D]. The condition number can reach 3e5, a floor near 2e-2 in FP32 [D, worst case] |
| Residual restart | FP64, **only if FP32 stalls** | About one more operator call per affected solve [E] |

- **Tolerance.** 1e-3 to 1e-4 of the right-hand side should be reachable in FP32 [E]. An FP64 residual every iteration is not justified at 1e-3. The 12-07 run was FP64, so it says nothing about FP32.
- **Keep the prototype's row-scaled conservative vectors** for the Krylov basis and the residual (P:`README.md:65`; scaling at P:`mesh_ark.cpp:308-310`). Without the scaling, the density rows are lost against energy in the norms and dot products.
- **Perturbation form fits well.** The solve is for increments, so the hydrostatic reference cancels before FP32 arithmetic starts. The reference stays FP64 (`src/mesh/precision_policy.hpp:29`). The linearization column should be at least as warm as the flow (Simmons, Hoskins and Burridge 1978) [H for snapy].
- **Conservation.** Do not add the solver's δp to the state. Compute one flux per face, owned by one side, and update from its divergence. Mass, tracers and total energy are then conserved to rounding at any tolerance.
- **Moisture.** Freeze composition, heat-capacity ratio and the frozen sound speed during a solve. Saturation and chemistry run once per step on the last stage (`src/mesh/meshblock_advance.cpp:433`, `:516`), so longer steps mean fewer, larger adjustments. Physics may need its own shorter step, and settling can limit Δt by itself.
- **Tracers must use the final dry-mass flux:** explicit, plus vertical implicit, plus horizontal implicit, with the same stage weights. Otherwise a uniform mixing ratio does not stay uniform. The filter already does this (`docs/user_guide/acoustic_filter.rst:466-480`).
- **ARK3 has a negative output weight, −0.595** on its second stage (P:`ark.cpp:15`). The step is not a positive average of its stages, so positive stages do not guarantee a positive result. The limiter must act on the combined flux, followed by a check of the final state.

> **Recommendation 5.** FP32 Krylov on increments with FP64 dot products and FP64 columns, a tolerance of 1e-3 relative to the right-hand side if tests allow it, and one shared corrected mass flux for all species.

## 6. Go/no-go rule and experiments

**GO only if the measured whole-step cost satisfies C ≤ 0.5 × (dt/dt_control)/2.48,** where dt is the longest step that passes the accuracy and stability checks. Between that and break-even, the solver beats the filter but is not a go.

**Outcome today:** no-go as measured (6.9) at every Co_adv. At the conditional 1e-3 cost with nearly free setup (2.4-2.8), it could pass at 1.0, is borderline at best at 0.7, and fails at 0.5 with the assumed 4/3. The Earth latency estimate, a conditional 3.0-6.2, passes only at its low end and only at 1.0.

A go also requires all of these:
- Iterations rise by no more than 20% from C24 to C96, from 6 to 24 blocks, and from Co = 3 to the target.
- Communication takes at most 25% of the step on six GPUs.
- The section 3 equilibrium test passes.

**Stop if** any of these holds:
- **E0's time per call exceeds 28 ms at k = 2.** Recompute the limit from E0's measured step conversion before applying it: (3.79 − rest of the step) × 102 / 10. It is about 25 ms if the rest costs 4/3 (2.45 × 102 / 10). Passing means only "not ruled out at Co_adv = 1.0". At 0.7 the limit is 14-17 ms.
- **E1's usable Co_adv is below 0.7.** The cheapest conditional estimate (2.4) needs 0.63-0.70. If the filter at cfl 1.8 becomes clean, the line rises to about 0.75-0.85. A result of 0.5 settles no-go only with E0's measured conversion.
- **E3 shows the step needs a tolerance near 1e-8,** and E0 confirms a conversion near 4/3.
- **E4's projected total cost exceeds the cap** at E1's Co_adv.
- **The high-order operator is unstable** at the target Co (E2).

### Experiments: all NOT RUN in this round

Costs use the A13 figures: 0.102 s per control step, 42.3 s per control day and 17.0 s per filtered day [S13]. "Allowance" marks a budget, not a derived cost.

| # | Purpose and method | Pass / fail | Cost |
|---|---|---|---|
| **E0** | **First on the GPU: unit conversion and call time.** Time rk3 and rk3s4 on the day-9 state, 100 steps each, and check whether rk3s4 is clean at cfl 1.4. Time the operator call at about 350,000 cells, with its seam exchange included, and time the reductions separately. Combine them as defined in section 2. The prototype accepts only the Jupiter setup (P:`sphere.cpp:112-115`), so use that deck with fewer levels | **Stop if the time per call exceeds 28 ms at k = 2,** after recomputing that limit from the measured conversion (about 25 ms if the rest costs 4/3). Passing means only "not ruled out at Co_adv = 1.0"; at 0.7 the limit is 14-17 ms. Also replaces the 4/3 and the assumed 30 ms | About 0.1 GPU-h (about 24 s of steps, plus calls and start-up) |
| **E1** | **Which Co_adv does the explicit part tolerate on this Earth state?** Freeze the day-9 and day-10 winds. Carry dry mass and tracers with the model's WENO5 fluxes for five days, with RK3 and with ARK3's explicit part, at Co_adv 0.5 to 1.1 in steps of 0.1 | Stable, no negative values, tracer error at most 1.5x that at 0.5, on both days. The largest passing value sets dt | About 0.3 GPU-h (about 9,200 control-step equivalents) |
| E2 | Linear stability of ARK3 with high-order and compact operators, Co 3-10, with wind and a panel seam | Amplification at most 1 + 1e-6 at the target Co | 0 GPU-h; CPU, minutes to hours (allowance) |
| E3 | **Tolerance sweep** with the 12-07 prototype, target Co 4: 1e-8 to 1e-2 in decades, two model days each, plus a control. **First redefine the tolerance against the right-hand side.** Log the starting residual in both the prototype norm and the plain relative norm, plus iterations, zero-iteration solves, retries, clipped cells and error. **Repeat 1e-8 and 1e-3 with the floor clip at 1e-8** (`--hard-clip-relative 1e-8`); the 12-07 record used `inf`. These two repeats show whether the clip rule or the iteration count sets the usable tolerance | At 1e-3: k at most 4, no zero-iteration solves, no more retries or clipping than at 1e-8, and a difference from the 1e-8 run at most 10% of that run's difference from the control | About 1.1 GPU-h, upper bound (9 × about 53 steps × 7.7 s, plus about 135 × 1.49 s) |
| E4 | **Main decision.** Offline solves on JW06 day 8-10 states: C24/48/96, Co 3.5, 5, 7 and 9, at E3's tolerance. Lines first, then modes. Time operator coefficients and line factors **separately**. GPU assembly: test cost. Reuse across steps: also test **stability and accuracy** | **Projected total C within the cap at E1's Co_adv**, using the ms-per-call table. Iterations and setup are reported, not judged separately | 1 GPU-h (allowance) |
| E9 | FP32 against FP64 solves on the E4 states | Same k within one; residual reaches 1e-4 of the right-hand side; budgets at rounding | 0.5 GPU-h (allowance) |
| E5 | **Only if E4 passes.** Time the halo exchange, reduction and all-gather on six GPUs at real sizes. This also decides multigrid | Communication at most 25% of the step, **judged from the measured six-GPU exchange**, not from one-GPU values | 3 GPU-h (0.5 h × 6, allowance) |
| E6 | Lamb and gravity waves on the sphere against theory and explicit | Within 5% of section 3; no seam growth | 0.5 GPU-h (allowance) |
| E7 | JW06 for 12 days: explicit 0.5, filtered 1.5 and 1.8, implicit at two Co values | Whole-step C within the cap; no retries; surface pressure error at most twice the filtered run's. **Total mass and tracer mass conserved to rounding; a uniform tracer stays uniform to rounding** | About 0.4 GPU-h |
| E8 | 1,000-day Held-Suarez equilibrium: explicit, filtered, implicit and one perturbed explicit run | Differences within explicit spread; no drift after restart to explicit | About 35 GPU-h |

- **Order.** E0 comes first on the GPU, then E1, E3, E4 and E9: 0.1 + 0.3 + 1.1 + 1 + 0.5 = **3.0 GPU-hours**. E5 runs only if E4 passes and adds 3, for **6.0**. E2 needs no GPU and can go at any time. Nothing starts before Xi decides. E6-E8 need a working solver and come only after a go from Xi.
- **E1 is necessary, not sufficient.** It tests transport only. The full model cannot reach these steps with explicit sound waves, so momentum, Coriolis and the acoustic remainder wait for E2 and E7. It needs a small driver script.
- **E3 runs at Co 4 on Jupiter,** not on Earth. Its limit of k = 4 is looser than the cost estimate: k = 4 costs a conditional 3.1 control steps, above 2.4-2.8. E4's total-cost limit would catch that. Development time is the larger expense and is not estimated here.

> **Recommendation 6. No-go for implementation today.** Run the tests in order and return to Xi with measured numbers. If the usable Co_adv is below about 0.7, close this option unless a much cheaper solver can be argued.

## Not verified

- **Usable Co_adv** on this state, and stability of the high-order operator above Co = 6 or with wind, limiters and seams.
- **The 1e-3 costs,** including whether the step is stable and accurate there and where the residual starts.
- **The 4/3 conversion,** the cost of the rest of the step, and any operator-call time at Earth size.
- **The cost of a solver reduction.** It is taken equal to the measured Δt all-reduce. I quote both X13 timings from Sihe and have not opened that record.
- **Iteration growth** above a mean Co of 3.54, both sets of mode-based iteration counts, GPU setup time, the effect of setup reuse, and the cost of vertical coupling.
- **The 12-07 record file.** I quote Sihe's post of its fields and have not opened the file. How setup splits between coefficients and line factors is unmeasured.
- **The A13 timing logs.** I rely on Sihe. The stored A12 files reproduce the advective ranges and the binding acoustic limits.
- **Thread-only figures:** the hot Jupiter 2.1x, and split-explicit B reaching a quarter of the room.
- **Rivals:** whether the filter at cfl 1.8 or rk3s4 at cfl 1.4 runs clean on this state, and whether graph replay gives 1.48x in FP64. #450 leaves long-term stability of filtered runs open.
- **Real, positive modes** of K for snapy's discrete column, which the mode preconditioner assumes.
- **Planetary winds and temperatures** are partly assumed in the 12-20 note. The literature was not reopened.
