# Horizontally implicit acoustic solver for snapy: design note

**DRAFT, version for review** by Sihe, Linfeng and Jiachen, then Xi. It replaces all earlier versions. Discussion only: no solver code was written, and nothing was built or run for this note.

## Executive summary

1. **Recommendation: do not build the solver now.** Approve only a short series of cheap tests (section 6, about 6 GPU-hours), stopping at the first failure.
2. **Rule:** go only if the whole implicit step costs C ≤ 0.5 × (dt/dt_control)/2.48 control steps, which means at least 2x less wall time than the #446 filter. On Earth that allows 3.4-3.8 at advective Courant 1.0, 2.4-2.7 at 0.7 and 1.7-1.9 at 0.5.
3. **Cost:** the 12-07 prototype, solved to 1e-8, took 5.2 of its own control steps, or about 6.9 Earth control steps. That fails every cap. Xi's scaling to 1e-3 gives about 2.4 Earth steps without setup, which passes at 1.0, is borderline at 0.7 and fails at 0.5. (My stricter count gives 2.9, which fails at 0.7 too.) With setup it is 5.2 and fails everywhere, so **setup must be reused across steps or moved to the GPU**. The scaling is not a measurement.
4. **Only Earth has measured room.** Moist and hot Jupiter miss even break-even at this cost. Venus, Saturn, the ice giants and brown dwarfs have no snapy limit measurement, so nothing here supports relaxing the factor of 2.
5. **If it is built:** one 3-D stage solve that includes the vertical implicit terms, GMRES on the model's own high-order acoustic flux, and setup moved to the GPU. Start from the 12-07 line preconditioner and add a global mode solve only if iterations grow. The filter is off in that mode.

## Sources and conventions

**Labels.** [M] measured, [S] read from source, [D] derived here, [E] estimate, [T] stated in this thread only, [X12] the 12-07 run as reported by Xi (message Ev0CUSPZAX0B), [S12] its settings as confirmed by Sihe (message Ev0CUTP865AR), [XS] Xi's rough scaling, not a measurement (message Ev0D0DDJA796), [S13] measured in A12/A13 and confirmed by Sihe against the setups (message Ev0CUHGMAVN3), [H] untested hypothesis.

| Source | Pin |
|---|---|
| snapy main; every `path:line` below refers to it | `899c6d70e8f02446a47e56688a22d42b55929ae8` |
| #446 filter: **moved and merged** since `e016c95408c1325dacee32b0325f4d4a272c5c26` | head `963f6dd3bbbfb90345b60cc49953bf1bdcf3b36b`, merge `132836b082e8566563f510400d9d518ddbdf0b21` |
| #450, open: limits a low-Mach stress in filtered runs | head `5d6581df1af41a867574c430759a9165fd0cfd1e` |
| A12/A13 limit data (`figs/advlim`, `figs/jw06earth`) | `b3962fb8ce26730163c4bf24856657899ac0799b` |
| Jiachen's horizontal-implicit seed | `0c3c6e90c68e1deef6b8507422f5454d161a5344` |
| Later design draft, r7 (`docs/horizontal-implicit-design-draft-r7.md`) | `57f033a895e1a7a94e0c83522306662e2d05670f` |
| 12-07 prototype build, cshsgy/snapy (`tools/lane_b/`); cited below as **P:** | `ab649c1b08fb62fa5b74c101f2d301b43aa6c0ce`; record build `cc4f900aeb67984ccd5910887cc2092674257ac8` |
| 12-20 merged note, including Zoey's cost check | sha256 `a969695911e21c427d1cf222c2d3d95c80a71f0ad3f71fb6ac613269d6c243b2` |

**Symbols.** Co is the horizontal acoustic Courant number at the narrowest cell, and Co_adv the same for wind. **C is the cost of one whole implicit step**, everything included, in units of one A13 control step (three-stage RK3, cfl 0.5) unless stated. G is the step size divided by the filter's.

### Earth baseline (JW06 C48)

| Courant-1 limit, per cell [S13] | Day 9 | Day 10 |
|---|---:|---:|
| Horizontal acoustic, min(T_a2, T_a3) | 412.5-419.4 s | 412.5-420.2 s |
| Horizontal advective | 3585-3915 s | 3501-3642 s |
| Ratio | 8.6-9.4x | 8.3-8.8x |

The vertical advective limit is 22-44 ks and does not bind. The vertical acoustic limit is 3.3 s, which is why the column must be implicit.

| A13 run from day 9 [S13] | Mean dt | Per step | Wall per model day | Retries |
|---|---:|---:|---:|---:|
| Control, cfl 0.5 | 208.4 s | 0.102 s | 42.3 s | 0 |
| #446 filter, cfl 1.5 | 623.8 s | 0.123 s | 17.0 s | 0 |

- **The filter gains 2.48x in wall time,** at 1.20x the cost per step. The cfl values and the limits share one reference step, 420.6 s at the restart.
- **Use the ratios, not the seconds.** The wall times were taken at a host load of 15-20.
- **Room left in step size** at advective Courant 1 is 5.7-6.3x on day 9 and 5.6-5.8x on day 10 [D].

### The go/no-go rule

Xi's rule (message Ev0CUSMELETD) is a limit on the **whole** implicit step:

```
implicit wall time / control wall time  =  C × dt_control/dt
filter wall time / control wall time    =  1/2.48
break-even                              C <  (dt/dt_control) / 2.48
GO                                      C ≤  0.5 × (dt/dt_control) / 2.48
```

**How it differs from the 12-20 wording.** That note said a preconditioned *solve* may cost at most half the step gain. Read literally, it leaves the rest of the step uncounted. The new rule counts everything and compares wall time, so it is stricter.

| Day | Co_adv | dt | Co | Break-even C | **Max C (GO)** | Left for the solve |
|---|---:|---:|---:|---:|---:|---:|
| 9 | 1.0 | 3585-3915 s | 8.5-9.5 | 6.9-7.6 | **3.5-3.8** | 2.5-2.8 |
| 9 | 0.7 | 2510-2740 s | 6.0-6.6 | 4.9-5.3 | **2.43-2.65** | 1.4-1.7 |
| 9 | 0.5 | 1792-1958 s | 4.3-4.7 | 3.5-3.8 | **1.7-1.9** | 0.7-0.9 |
| 10 | 1.0 | 3501-3642 s | 8.3-8.8 | 6.8-7.0 | **3.4-3.5** | 2.4-2.5 |
| 10 | 0.7 | 2451-2549 s | 5.8-6.2 | 4.7-4.9 | **2.4-2.5** | 1.4-1.5 |
| 10 | 0.5 | 1750-1821 s | 4.2-4.4 | 3.4-3.5 | **1.7-1.8** | 0.7-0.8 |

All values are derived from [S13].
- **"Left for the solve" assumes the rest of the step costs one control step. That is untested.** The ARK3 scheme recommended below has four explicit stages against RK3's three. By stage count its rest would cost 4/3, which takes another 0.33 off that column.
- **Advective Courant 1 is not shown to be usable.** Nothing in A13 tested the explicit RK3 slow part there: the filter run reached only about 0.17 [D]. A 1-D linear model gives limits of about 1.44 for RK3 and 1.86 for ARK3's explicit part [reviewer-reported, r7 draft line 260], without oblique flow, limiters or seams. Experiment E1 tests the real state.
- **The target can move.** #446 allows cfl 1.8 (`src/hydro/acoustic_filter.cpp:347`). At the same cost per step the filter would gain about 3.0x over the control, and every allowed C would drop by a sixth [E].

## 1. Formulation

Linearize about a column at rest, ρ₀(z), p₀(z), c²(z), with horizontal momentum **M** and vertical momentum W:

```
∂t ρ' + ∇h·M + ∂z W                          = Sρ
∂t M  + ∇h p'                                = SM
∂t W  + ∂z p' + g ρ'                         = SW
∂t p' + c² (∇h·M + ∂z W) + (c² N²/g) W       = Sp
```

S holds the slow terms: advection, Coriolis, metric terms and physics. With τ = γΔt, where γ is the implicit weight of the stage, the stage increments satisfy δM = R_M − τ∇h δp. Eliminating δM gives, for X = (δρ, δW, δp):

```
[ A_v − τ² E ∇h² ] X = R − τ E ∇h·R_M ,     E δp = (δp, 0, c² δp)
```

A_v is the vertical column matrix, a linear and centred counterpart of what the vertical implicit solve (VIC) inverts now. Let K = P A_v⁻¹ E, where P selects δp. The pressure equation is then

```
( I − τ² K ∇h² ) δp = r            and per vertical mode n:   ( 1 − τ² c_n² ∇h² ) q_n = r_n
```

The external (Lamb) mode has c₀ ≈ c. Internal modes are slower. For JW06 the first is at most 160 m/s against 340 m/s, by isothermal theory [D, 12-20 note].

**3-D or level by level: 3-D.** Solving each level with the full c and then the column treats every mode as a Lamb wave. At Co = 4.5 and a wavelength of 16 cells, a mode with c_n = 0.2c should keep 98% of its pressure tendency but keeps only 63% [D]. That slows the internal gravity waves that carry the adjustment.

**Nesting with VIC: one solve, not two in sequence.** Today VIC runs once per stage on the finished increment, using the stage weight (`src/hydro/hydro_forward.cpp:1536`, `:1557`). Adding a horizontal solve after it leaves a splitting error of order τ⁴. The vertical acoustic Courant number is about 580 at Δt = 1900 s [D, from a 3.27 s vertical crossing time], so that error is not small. VIC should become the column part of the preconditioner. An outer iteration is still needed for horizontal temperature variation, terrain, non-orthogonal panel metrics and the high-order flux.

**Operator choice sets the cost.** The implicit operator must match the acoustic part of the explicit flux.
- In Sihe's 1-D model, a compact operator under ARK3 is stable only to Co ≈ 3.4 and amplifies 2.36x per step at Co = 4. The high-order operator is stable through Co = 6, the highest value reported [M, 1-D model, r7 draft].
- Earth would run at Co = 4.2-4.7 at Co_adv = 0.5 and 8.3-9.5 at 1.0 [D]. The compact Helmholtz operator can therefore be the preconditioner, but not the operator being solved.
- At a tolerance of 1e-3 and with free setup, the rule needs a step of about 2,460-3,020 s, or Co of about 6-7 (section 2). That is at or beyond the highest value tested in the 1-D model.

**The seed is not enough by itself.** Its line solves are Cartesian and lag the flux at block ends. My earlier scalar eigenvalue study found lagged block ends unstable above Co = 2, with amplification of about 4 at Co = 5 [M, numerical study]. A fully coupled line was stable at every Co tested. This concerns lines used as the solver itself; inside GMRES they only affect the iteration count.

**The #446 filter: off in implicit mode.** It already returns without acting when cfl is at or below its base (`src/hydro/acoustic_filter.cpp:349`), and it refuses cfl above 1.8. It stays as the explicit control and the default production route.

> **Recommendation 1.** A 3-D linear stage solve in increment form, with ARK3(2)4L[2]SA (three implicit solves per step), the high-order acoustic flux as operator, and a compact system as preconditioner: VIC for the column plus, to begin with, the 12-07 lines. Filter off.

## 2. Preconditioner and cost

### Why the count could stay constant

- **Resolution.** For a five-point Laplacian the 2-D condition number is about 1 + 8(γCo·c_n/c)². It depends on Co and not on Δx [D].
- **Courant number.** With γ = 0.436 it is 32 at Co = 4.5 and 124 at Co = 9 for the Lamb mode, but only 8 and 28 for the first internal mode [D]. Only about three modes should need a real 2-D solve [E].
- **Panel edges.** Cell non-orthogonality reaches |cos| = 0.484 at a C48 corner [D, 12-20 note]. Dropping the cross terms gives a condition number of at most 2.9, whatever Co or resolution [D]. The ghost interpolation (`src/options/coord.yaml:27`) makes the operator nonsymmetric there, so the solver must be GMRES-like, not CG.
- **Temperature variation.** A ±15% spread in c² raises the bound to about 3.9 [E].
- **Result.** Those two bounds give 4-7 iterations for a residual reduction of 1e-2 to 1e-3 with a mode-based preconditioner [E, CG-type bound].
- **What was measured.** Block-local lines alone needed 5-9 iterations per stage at a mean Co of 3.54 [X12], at a tolerance of 1e-8 [S12]. That is not like for like with the 4-7 above, which is for a much looser tolerance. Its growth with Co is unmeasured.
- **GPU count.** The count is independent of the partition only if the 2-D mode solve is global. Block-local lines lose this.

**Limits of the argument.** It covers the compact operator. The mismatch between the compact preconditioner and the high-order upwind flux is not bounded here, and it probably grows with Co [H]. Experiment E4 tests it.

| Candidate | Iterations as Co grows | Communication | Judgement |
|---|---|---|---|
| Column solve (VIC) only | Grow about as Co | 1 halo, 1 reduction per iteration | Necessary, not sufficient |
| **Block-local horizontal lines (12-07 design)** | 5-9 at Co 3.54 [X12]; growth with Co and block count expected [H] | No halo inside | **Start here**; no global coupling |
| Modes + Chebyshev | Constant outside; inner degree grows as Co | 9 halos at Co = 4.5, 17 at Co = 9, no reductions | Simplest mode-based test |
| Modes + 2-D multigrid | About constant | 9-12 halos per V-cycle, no reductions | Good above Co ≈ 5 |
| **Modes + gathered 2-D solve** | About constant | 1 all-gather, no inner halos | **Next step if line counts grow** |
| 3-D multigrid with column smoother | About constant | 9-12 halos of full 3-D fields | Fallback for strong terrain or variable T |
| Pipelined or s-step Krylov | Does not change the count | Hides or merges reductions | Add-on; s-step is risky in FP32 |

Chebyshev degrees are for a tenfold error reduction. Multigrid counts assume V(1,1) with two or three coarsenings [D].

**Gathered solve.** Three modes on C48 are 3 × 13,824 values, about 0.33 MB in FP64 [D]. Each GPU can gather them, solve the 2-D problems locally and keep its own part. At C96 it is 1.3 MB. This replaces many latency-bound halos with one message.

### Communication per step

| Scheme | Reductions | Halo exchanges |
|---|---:|---:|
| Unfiltered explicit | 1 for Δt, plus the retry flag | 3 |
| Filtered explicit, distributed | same | 9 (3 state + 6 filter) |
| Classical GMRES, Zoey's check | 15-162 | 18-30, plus preconditioner |
| 12-07 method, 3 solves × 5-9 iterations | about 15-27, plus norms and reorthogonalization | about 21-33 for the operator, plus 4 |
| Modes, 3 solves × 4-7 iterations, multigrid at Co = 4.5 | 12-21 | about 124-214 |
| Modes, gathered 2-D solve | 12-21, plus 12-21 all-gathers | about 16-25 |

The last three rows assume one fused reduction per iteration, as the 12-07 code does (P:`ark.cpp:70`). Its halo count uses the r7 estimate of 3k + 6 operator applications for k iterations per solve. The Δt reduction is at `src/mesh/meshblock_advance.cpp:79`, the retry flag at `src/mesh/meshblock_redo.cpp:221`. The filter uses two exchanges per stage when distributed (`docs/user_guide/acoustic_filter.rst:640-644`).

**Latency matters more than bandwidth.** The control takes 0.102 s per step [S13]. For 120-210 inner halos to cost under a quarter of a step, each must finish in 120-210 µs. If six GPUs cut the step sixfold, that becomes 20-35 µs [D]. Linfeng measured 15-35 µs for host staging alone on one GPU [M, r7 draft]. Multigrid with halos at every level would therefore probably lose at C48 on six GPUs [H].

### Measured cost of family A: the 12-07 run

**What it was.** The design (r1 to r7) used GMRES with a block-local line preconditioner. The operator being solved is the frozen, linearized high-order acoustic flux. The compact acoustic operator appears only inside the preconditioner. Sihe ran it on one L40S from the developed checkpoint [X12, S12].

- **Solves:** three right-preconditioned GMRES solves per step, one for each ARK stage after the first [S12; S, P:`ark.cpp:157`].
- **Preconditioner: active in this run** [S12]. It uses compact upwind characteristic line factors per block, assembled once per attempt [S12; S, P:`mesh_ark.cpp:322`] and applied in every iteration [S, P:`ark.cpp:68`].
- **Setup:** the FP64 assembly is done on the host and uploaded once per attempt. This is the 3.1 s [S12; S, P:`README.md:67`].
- **Flags** [S12]: `--method ark3 --acoustic-c 4.0 --true-rtol 1e-8 --hard-clip-relative inf --blocks-per-process 6`.
- **"Floor-only"** refers to `--hard-clip-relative inf`, not to the preconditioner. That flag was added in the record build, one commit after `ab649c1b` [S].

| Quantity | Value | Label |
|---|---:|---|
| Mean achieved Co, against control cfl | 3.54 / 1.40 | [X12] |
| Implicit step, against control step | 7.7 s / 1.49 s | [X12] |
| Setup inside the implicit step | 3.1 s (40%) | [X12] |
| GMRES iterations per stage, at 1e-8 | 5-9; from 6, 6, 6 rising to 9, 8, 8 | [X12, S12] |
| Speed-up, (3.54/1.40)/(7.7/1.49) | **0.49x**; 0.82x without setup | [D, checked] |
| Whole step, in 12-07 control steps | **5.2**; 3.1 without setup; setup 2.1 | [D] |
| One iteration, in 12-07 control steps | **0.08-0.14** | [D, assumptions below] |

**Per iteration.** (3.09 − 1)/27 to (3.09 − 1)/15 = 0.08-0.14. This assumes 15-27 iterations per step, no rejected attempts, and a non-solve part of one control step. The last is reasonable here because ARK3 and that run's control both have four stages. The figure includes the extra operator calls outside the iterations. The two reported patterns are 18 and 25 iterations per step, which narrows it to 0.08-0.12.

### The two control steps are not the same unit

- The 12-07 control is **rk3s4, four stages** (P:`jupiter.cpp:425`). The A13 control, which sets Xi's caps, is **rk3, three stages** [S, stored A13 deck].
- If cost follows the stage count [H], one 12-07 control step is 4/3 A13 steps. If once-per-step work dominated, the factor would be nearer 1.

| Whole step | 12-07 control steps (rk3s4) | A13 control steps (rk3), at 4/3 [assumption] | Kind |
|---|---:|---:|---|
| 1e-8, with setup | 5.2 | **6.9** | Measured, then converted |
| 1e-8, without setup | 3.1 | **4.1** | Measured, then converted |
| 1e-3, without setup | 1.8 | **2.4** | Scaled [XS], then converted |
| 1e-3, with 2.1 for setup | 3.9 | **5.2** | Scaled [XS], then converted |

**The 5.2 and 3.1 are costs at 1e-8, not a floor for this family.** Xi's scaling assumes a steady convergence rate and one control step for the rest. Going from 1e-8 to 1e-3 then needs 3/8 of the iterations: about 2-4 per stage instead of 5-9. The solve drops from 2.09 to 0.78 steps.

**The 2.4 may be optimistic.** It shrinks the whole solve in proportion to iterations. The r7 design counts 3k + 6 operator applications for k iterations per solve, and the 6 do not shrink. Keeping them gives about 2.1-2.2 steps without setup, or **2.9 A13 steps** [E]. That still passes at Co_adv = 1.0 but fails at 0.7.

**Against the caps, in A13 control steps:**

| Co_adv | Max C (GO), day 9 / day 10 | 6.9: 1e-8, setup | 4.1: 1e-8, no setup | 5.2: 1e-3, setup | 2.4: 1e-3, no setup |
|---:|---:|---|---|---|---|
| 1.0 | 3.5-3.8 / 3.4-3.5 | Fails | Fails | Fails | **Passes** |
| 0.7 | 2.43-2.65 / 2.4-2.5 | Fails | Fails | Fails | **Borderline** |
| 0.5 | 1.7-1.9 / 1.7-1.8 | Fails | Fails | Fails | Fails |

Two limits belong with this table:
- **The run's mean Co was 3.54. Earth needs 4.2-9.5.** Iteration growth over that range is unmeasured.
- **Nobody has shown that the step is stable and accurate at 1e-3.**

Compared with the filter in wall time, 6.9 is 1.0-1.1x at Co_adv = 1.0, 5.2 is 1.3-1.5x and 2.4 is 2.8-3.2x [D]. The 4/3 matters: unconverted, 3.1 would pass at 1.0, and 1.8 would pass at 0.7 and be borderline at 0.5.

**Other limits of this extrapolation.**
- **Deck and hardware.** The run was on an L40S [X12] with the driver's default moist Jupiter deck, C48 with 100 levels [S], not dry Earth with 26. The driver supports eager execution only [S].
- **Horizontal only.** Vertical terms were handled by the existing VIC, outside the solve. The coupled solve recommended in section 1 would cost more per iteration.
- **Retries.** The step timer starts before the retry loop, so any rejected attempt is inside the 7.7 s [S, P:`jupiter.cpp:586`]. I have not seen the run log, so I do not know whether there were any.

### Where the cost can come down

**Setup must be reused across steps or moved to the GPU.** This is a requirement, not an optimization. At 2.1 of 5.2 steps it costs as much as all the iterations together. Paid every step, it fails every cap even at 1e-3. Building the factors on the GPU is the direct fix [H]. Reusing them over several steps may raise the iteration count [H].

**The tolerance must also be looser.** At 1e-8, the step fails every cap in A13 units even with free setup. The solve would have to become 12-26% cheaper at Co_adv = 1.0, 53-63% at 0.7 and 80-87% at 0.5 [D].

**Room for setup.** At 1e-3 and Co_adv = 1.0, between about 0.5 and 1.4 A13 steps remain for setup, against 2.8 now [D from the estimates above]. At 0.7 there is almost none.

**In iterations,** at 0.10-0.19 A13 steps each and with free setup, the GO limit allows [E]:

| Co_adv | Iterations per solve | Reductions per step |
|---:|---:|---:|
| 1.0 | 3-7 | 9-21 |
| 0.7 | 1-4 | 3-12 |
| 0.5 | 0-1 | 0-3 |

> **Recommendation 2.** Start from the 12-07 line preconditioner, because it is the only one with a measurement. Loosen the tolerance if E3 allows it, and move or reuse the setup. Then test iteration growth offline. Add the vertical-mode solve only if the count grows with Co or with GPU count.

## 3. Accuracy

For an oscillation of frequency ω, let ν = ωΔt. A trapezoidal scheme with off-centering θ gives

```
A = [1 − i(1−θ)ν] / [1 + iθν] ,   |A|² = [1 + (1−θ)²ν²] / [1 + θ²ν²] ,
phase ratio = [atan(θν) + atan((1−θ)ν)] / ν
```

For small ν, damping per step is about (θ − ½)ν² and the relative phase error is about −ν²/12 at θ = ½.

The table gives **amplitude left after one Earth day / phase-speed ratio** for a wavelength of 48 cells (about 10,000 km) at C48. It uses c = 340 m/s for the Lamb wave and 160 m/s for the first internal gravity mode [D, time discretization only].

| Wave, Co (Δt) | θ = 0.50 | θ = 0.55 | θ = 1.0 | VIC-style RK3, θ = 0.55 | ARK3 |
|---|---:|---:|---:|---:|---:|
| Lamb, 1.5 (630 s) | 1.00 / 0.998 | 0.88 / 0.998 | 0.29 / 0.994 | 0.41 / 0.998 | 1.00 / 1.000 |
| Lamb, 4.5 (1890 s) | 1.00 / 0.987 | 0.70 / 0.986 | 0.03 / 0.950 | 0.07 / 0.978 | 0.97 / 1.000 |
| Lamb, 9 (3780 s) | 1.00 / 0.950 | 0.53 / 0.949 | <0.01 / 0.841 | 0.01 / 0.912 | 0.82 / 0.995 |
| Gravity, 1.5 | 1.00 / 1.000 | 0.97 / 1.000 | 0.76 / 0.999 | 0.82 / 0.999 | 1.00 / 1.000 |
| Gravity, 4.5 | 1.00 / 0.997 | 0.92 / 0.997 | 0.45 / 0.988 | 0.55 / 0.995 | 1.00 / 1.000 |
| Gravity, 9 | 1.00 / 0.988 | 0.85 / 0.988 | 0.21 / 0.956 | 0.31 / 0.981 | 0.99 / 1.000 |

- **Copying VIC's stage pattern to the horizontal is the wrong choice.** It nearly removes a planetary Lamb wave in a day. In this scalar model θ = 0.55 is also unstable once ν exceeds about 4.9; θ = 0.75 is stable but damps more [D].
- **ARK3 keeps the large waves** and damps short ones. At 8 cells and Co = 4.5 its amplitude is 0.66 per step with a phase ratio of 0.77 [D]. Short acoustic and gravity waves are therefore not trustworthy.
- **Not in the table:** spatial error, Coriolis, the filter's own damping and any solver error.

**What this means for spin-up.** An exact steady state does not depend on how fast waves travel. A turbulent equilibrium can, because wave drag, geostrophic adjustment and the energy cycle respond to damping [H]. Physics also moves with Δt: in #450's 24-hour test, going from cfl 1.35 to 1.8 raised the water-vapor RMS error by 40% [M, PR body].

**How to judge it.**
1. Compare time-mean zonal wind, temperature, eddy kinetic energy, eddy heat flux and the axial angular momentum budget against the filtered *and* unfiltered explicit runs.
2. Require differences below the spread between explicit runs with perturbed starts.
3. Restart the explicit model from the implicit equilibrium. If the statistics drift, the implicit equilibrium was not the model's own.

> **Recommendation 3.** ARK3, not an off-centred RK3 correction. Use the implicit mode for spin-up only, and finish every production run with an explicit segment.

## 4. Where it pays

The ideal gain is about 1 + c/U, cut by whichever limit binds next.

| Case | Ideal gain from U, c [D; many inputs assumed] | Measured limit over acoustic | Step-size room left after the filter at cfl 1.5 / 1.8, at Co_adv = 1 [D] | Verdict |
|---|---:|---|---:|---|
| Earth JW06 C48 | 9.7x | 8.6-9.4x (day 9), 8.3-8.8x (day 10), horizontal wind [S13] | 5.6-6.3x / 4.7-5.2x | **Only candidate** |
| Earth, 100 m/s jet | 4.0x | none | about 2.7x / 2.2x | Marginal at best |
| Moist Jupiter C48 | 11x; 9.1x with Coriolis | **1.4-1.9x, vertical wind** [M] | 1.0-1.3x / 0.8-1.1x | **Does not pay** |
| Hot Jupiter C32 | 1.55x | about 2.1x, horizontal wind [T] | 1.4x / 1.2x | **Does not pay**; cap is below the assumed rest of the step |
| Venus, global | 4.1x | none; no deck | 2.7x / 2.3x | Unknown, marginal |
| Saturn | 4.5x | none; no deck | 3.0x / 2.5x | Unknown; vertical wind may bind as on Jupiter [H] |
| Uranus, Neptune | 3.8x (Neptune) | none for a global deck | 2.5x / 2.1x | Unknown, marginal |
| Brown dwarf | 6.9x; 3.8x with explicit Coriolis | none; no deck | 2.5x / 2.1x | Unknown; needs implicit Coriolis first |

- **Jupiter.** Stored hourly minima give 1.44-1.94x, with a Courant-1 acoustic step of 914 s [M]. Horizontal wind alone would allow 11-14x, so the open problem there is fast vertical motion. Settling particles can bind earlier still.
- **Minimum room.** At 2.4 the rule needs G of about 3.9, and at 5.2 about 8.5, if a filtered step costs 1.2 control steps elsewhere too [H]. Only Earth JW06 has a measured G above 3.9, and nothing reaches 8.5.
- **Spin-up from rest** has more room while winds are weak, but only until jets form. Explicit Coriolis then limits Δt to √3/(2Ω): 11,900 s for Earth, 4,900 s for Jupiter [D]. No limit was measured for this phase.

### Is there a multi-planet case for relaxing the factor of 2?

Xi would relax the factor only for a clear gain on several planets that Earth alone does not capture. **This note does not show one.** The table applies the rule at Co_adv = 1, with the filter at cfl 1.5 and a filtered step at 1.2 control steps [H outside Earth]. In A13 steps, C is 6.9 as measured at 1e-8 and 2.4-5.2 when scaled to 1e-3, without and with setup.

| Case | Max C (GO) | Break-even C | Evidence | Would relaxing the factor help? |
|---|---:|---:|---|---|
| Earth JW06 | 3.4-3.8 | 6.8-7.6 | Measured limits | This is the reference case |
| Moist Jupiter | 0.6-0.8 | 1.2-1.6 | Measured limits | **No.** Even 2.4 misses break-even |
| Hot Jupiter | 0.8 | 1.7 | Limit from this thread only | **No.** Same reason |
| Venus | 1.7 | 3.3 | **Missing:** assumed winds, no deck | Unknown; 5.2 misses break-even, 2.4 would beat it |
| Saturn | 1.8 | 3.6 | **Missing:** assumed winds, no deck | Unknown; same |
| Neptune | 1.5 | 3.1 | **Missing:** no global deck | Unknown; same |
| Brown dwarf, implicit Coriolis | 2.8 | 5.6 | **Missing:** assumed winds, no deck | Unknown; the best unmeasured case, and 2.4 would pass |

- **The two measured giants argue against relaxing.** Their next limit is too close to the acoustic one, so no solver near this cost can win.
- **The unmeasured cases cannot argue for it.** Moist Jupiter shows why: horizontal wind alone suggested 11x, and the measured vertical wind limit cut it to 1.4-1.9x.
- **What would change this:** A12-style limits from at least two more decks that leave room at a usable Courant number. Those decks do not exist in snapy yet.

A cheaper alternative for spin-up is a reduced sound speed. My earlier slab prototype gave 1.39x and 1.88x at reductions of 2 and 4 [M, one GPU, 200 steps]. It alters the transient, so it needs the same equilibrium test.

> **Recommendation 4.** Treat this as an Earth-class spin-up tool. For Jupiter, work on the vertical advective limit. For hot Jupiters, stay explicit.

## 5. GPU, FP32, moisture and tracers

**Reachable tolerance.**
- For the 2-D mode problems, FP32 rounding (6e-8) times a condition number of 32-124 gives a floor near 2e-6 to 7e-6 [D]. A relative residual of 1e-3 to 1e-4 on the *increment* is reachable.
- The column part is different. With a vertical Courant number near 580, the condition number can reach about 3e5, giving an FP32 floor near 2e-2 [D, worst case]. Column solves should stay in FP64. The code already limits FP32 VIC to Cartesian ideal-moist runs (`src/hydro/hydro.cpp:531`).

**What needs FP64.**

| Part | Precision | Cost |
|---|---|---|
| Krylov vectors, mode solves, flux action | FP32 | Baseline |
| Dot products and norms | FP32 inputs, FP64 accumulation and reduction | Small [E]; a few numbers per reduction |
| Column factors and solves | FP64 | As VIC on the sphere now |
| Final residual check | One FP64 evaluation per solve | At most about one more iteration, 0.1-0.2 step per solve [E] |

An FP64 residual every iteration is not justified at a tolerance of 1e-3. If E9 shows that FP32 stalls, restart once from an FP64 residual. The 12-07 prototype ran in FP64, so its cost says nothing about FP32. One extra iteration on all three solves adds 0.3-0.6 control steps, against a solve budget of 2.4-2.8 at Co_adv = 1.0 and only 0.7-0.9 at 0.5.

**Perturbation form.** It fits well. The solve is for increments, so the large hydrostatic reference cancels before FP32 arithmetic starts. The reference stays FP64 (`src/mesh/precision_policy.hpp:29`). The solver's linearization column need not be the same column. It should be at least as warm as the flow, since a semi-implicit scheme can go unstable when the reference is colder (Simmons, Hoskins and Burridge 1978) [H for snapy].

**Conservation.** Do not add the solver's δp to the state. Use the solution to compute one face flux per face, owned by one side, and update from its divergence. Mass, tracers and total energy are then conserved to rounding at any solver tolerance. The tolerance affects accuracy, not the budget. Panel seams need one agreed flux for both sides.

**Moisture.**
- Freeze composition, the mixture heat-capacity ratio and c² during a solve. Use the frozen sound speed, as the explicit timestep does.
- Saturation adjustment and chemistry run once per step on the last stage (`src/mesh/meshblock_advance.cpp:433`, `:516`). Longer steps mean fewer, larger adjustments, and the 40% vapor error above is a warning. Physics may need its own shorter step.
- Settling stays explicit or vertically implicit, and it can limit Δt by itself.

**Tracers.** They must use the *final* dry-mass flux: explicit, plus the vertical implicit part, plus the new horizontal implicit part, with the same stage weights. Otherwise a uniform mixing ratio does not stay uniform. The filter already does this, exchanging tracers at the provisional mixing ratio on the same signed dry mass (`docs/user_guide/acoustic_filter.rst:466-480`). The corrected flux also needs the positivity limiter. The 12-07 run aimed at Co = 4 and achieved a mean of 3.54 [X12]. The 12-20 note attributes that to positivity. It is **below the 4.2-9.5 Earth would need**.

> **Recommendation 5.** FP32 Krylov on increments with FP64 dot products and FP64 columns, a tolerance of 1e-3 tightened only if tests demand it, and one shared corrected mass flux for all species.

## 6. Go/no-go rule and experiments

**GO only if the measured whole-step cost satisfies C ≤ 0.5 × (dt/dt_control)/2.48.** Here dt is the longest step that passes the accuracy and stability checks. If a better filtered run replaces cfl 1.5, its measured gain replaces 2.48.

| Usable Co_adv | Max C (GO), day 9 / day 10 | Break-even C, day 9 / day 10 | Outcome, in A13 control steps |
|---:|---:|---:|---|
| 1.0 | 3.5-3.8 / 3.4-3.5 | 6.9-7.6 / 6.8-7.0 | **No-go as measured** (6.9). Could pass at 1e-3 with setup reused or on the GPU (2.4-2.9) |
| 0.7 | 2.43-2.65 / 2.4-2.5 | 4.9-5.3 / 4.7-4.9 | **No-go as measured.** Borderline at best at 1e-3 with free setup (2.4); fails at 2.9 |
| 0.5 | 1.7-1.9 / 1.7-1.8 | 3.5-3.8 / 3.4-3.5 | **No-go.** Fails in every case, including 1e-3 with free setup |

Between the GO limit and break-even the solver beats the filter but is not a go. Report it to Xi with the maintenance cost.

A go also requires:
- Iterations rise by no more than 20% from C24 to C96, from 6 to 24 blocks, and from Co = 3 to the target Co.
- At most 25% of the step goes to communication on six GPUs.
- The equilibrium test in section 3 passes.

**Stop at once if** any of these holds:
- E1 finds that Co_adv = 0.5 is the most the explicit part tolerates.
- E1 gives a value below about 0.7. Even 1e-3 with free setup needs dt of about 2,460 s, which is 0.63-0.70 [D].
- E3 shows the step needs a tolerance near 1e-8. It then fails every cap in A13 units even with free setup.
- E4 shows setup cannot fall below about 0.5 control step, by reuse or on the GPU.
- The high-order operator is unstable at the target Co.
- Positivity still caps Co near 3.5. That is about 1,460 s and allows C of 1.4 [D].

**Against the unfiltered control,** break-even is C < dt/dt_control, or 17-19 at Co_adv = 1.0 [D]. The measured cost passes that easily, so beating the control is not evidence for a go.

### Experiments: all NOT RUN in this round

Costs use the A13 figures for C48: 0.102 s per control step, 42.3 s per control day and 17.0 s per filtered day [S13]. They will shift with host load. Implicit runs are costed at C = 5 [E]. Costs marked "allowance" are budgets, not derived.

**E1 comes first and can decide no-go before any preconditioner is written.**
- **Method.** Freeze the stored day-9 and day-10 winds. Carry dry mass and tracers with the model's own WENO5 fluxes for five days, once with RK3 and once with ARK3's explicit part, at Co_adv = 0.5, 0.6, 0.7, 0.8, 0.9, 1.0 and 1.1. Compare with a reference at the control step.
- **Why not the full model.** With explicit sound waves it cannot reach these steps. A pass is therefore necessary but not sufficient: momentum, Coriolis and the acoustic remainder are covered only by E2 and E7.
- **Needs a small driver script.** I found no frozen-wind mode in snapy.

| # | Purpose | Pass / fail | Cost |
|---|---|---|---|
| **E1** | **First: which advective Courant number does the explicit RK3 part tolerate on this Earth state?** Method above | Stable, no retries or negative values, and tracer error at most 1.5x that at 0.5, on both days. The largest passing value sets dt | about 0.3 GPU-h (about 9,200 control-step equivalents) |
| E2 | Linear stability of ARK3 with high-order and compact operators, Co = 3-10, with wind and a panel seam | Amplification at most 1 + 1e-6 at the target Co | 0 GPU-h; CPU, minutes to hours (allowance) |
| E3 | **Tolerance sweep** with the existing 12-07 prototype on its developed checkpoint, target Co 4: rtol 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3 and 1e-2. Two model days each, plus one explicit control. Record iterations, stability (retries, clipped cells, negative values) and error | At 1e-3: at most 4 iterations per stage, no more retries or clipping than at 1e-8, and a difference from the 1e-8 run at most 10% of that run's difference from the control | about 0.9 GPU-h, an upper bound (7 runs × about 53 steps × 7.7 s [X12], plus about 135 control steps × 1.49 s) |
| E4 | **Main decision.** Offline solves on frozen JW06 day 8-10 states: C24/48/96, Co = 3.5, 5, 7 and 9, at the loosest tolerance E3 passes. Start with the 12-07 lines, then the mode solve. Time setup on the GPU, and its reuse, separately | n at most 5; setup at most 0.5 control step; growth at most 20%; projected whole-step C within the GO limit at E1's Co_adv | 1 GPU-h (allowance; about 700 solves) |
| E5 | Six-GPU timing of halo, fused reduction and all-gather at the real sizes | Communication at most 25% of the measured six-GPU step | 3 GPU-h (0.5 h × 6, allowance) |
| E6 | Lamb and gravity waves on the sphere against theory and explicit | Within 5% of the section 3 amplitude and phase; no seam growth | 0.5 GPU-h (allowance) |
| E7 | JW06 for 12 days: explicit 0.5, filtered 1.5 and 1.8, implicit at two Co values | Whole-step C within the GO limit against the best filtered run; no retries; surface pressure error no more than twice the filtered run's | about 0.4 GPU-h (508 s control, 204 s and about 170 s filtered, about 420 s for implicit runs at 1,890 and 3,780 s) |
| E8 | 1,000-day Held-Suarez equilibrium: one run each of explicit, filtered and implicit, plus one perturbed explicit run | Differences within explicit spread; no drift after restart to explicit | about 35 GPU-h (11.75 × 2 control + 4.7 filtered + 6.5 implicit at 1,890 s) |
| E9 | FP32 against FP64 solves on the E4 states | Same n within one; residual reaches 1e-4; mass and tracer budgets at rounding | 0.5 GPU-h (allowance) |

**Order.** E1, E2, E3, then E4, E5 and E9: about 6 GPU-hours in total (0.3 + 0 + 0.9 + 1 + 3 + 0.5 = 5.7). E3 comes before E4 because it needs no new solver code and can stop the series cheaply. Its step count assumes the moist Jupiter acoustic step of 914 s, and its limit is that it runs at Co 4 on Jupiter, not on Earth. E6-E8 need a working solver, so they come only after a go from Xi. Their cost excludes development, which is the larger expense and is not estimated here.

> **Recommendation 6. No-go for implementation today.** Run E1 first. If the usable Co_adv is 0.5, close family A. Below about 0.7, close it unless a much cheaper solver can be argued. Otherwise run E2 and E3, then E4, E5 and E9, and return to Xi with measured numbers.

## Not verified

- **Usable advective Courant number** for the explicit part on this state. It can decide no-go and is untested.
- **The 12-07 timings and settings.** I rely on Xi's and Sihe's messages and have not seen the run log, including whether any attempts were rejected.
- **The 1e-3 costs.** They are scaled, not measured. Stability and accuracy at 1e-3 are unknown.
- **The unit conversion** between the two control steps (4/3 by stage count) and the cost of the rest of the step are assumptions.
- **Iteration growth** above a mean Co of 3.54, setup time on a GPU, and how long setup can be reused.
- **The A13 wall-time logs.** I rely on Sihe's confirmation. The stored A12 files reproduce the advective ranges for both days and the 412.5 s acoustic minimum. They also give the binding acoustic maxima, 419.4 and 420.2 s.
- **The hot Jupiter 2.1x**, and split-explicit B reaching a quarter of the room: thread only.
- **All costs for the mode-based preconditioner and the coupled vertical solve.** None has been measured.
- **Stability** of the high-order operator above Co = 6, or with wind, limiters and seams.
- **Whether the mode matrix K has real, positive modes** for snapy's discrete column. The preconditioner assumes it.
- **Filter behaviour beyond the published tests.** #446 reports 60-300 s of model time for its JW06 speed tests. #450 leaves long-term stability open.
- **Winds and temperatures** for Venus, Saturn, the ice giants, hot Jupiter and brown dwarfs are partly assumed in the 12-20 note.
- **Literature** was not reopened for this note.
- **Slack:** I worked from the thread text supplied to me, not the channel.
