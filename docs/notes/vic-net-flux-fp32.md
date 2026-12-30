# `vic-net-flux: donor` in FP32 with the perturbation form

Branch `design-a-fp32`, from `design-a-combined` at `aaf89fe2020710a5414498218bc02ee8c43a8fd6` (code `293c76c7f5818285b75785065aac6b9bdea37fe5`). CPU only. FP32 means `dynamics/precision: float32` with `dynamics/perturbation: true`.

This part, with the pass limits, was written before any run.

## Perturbations and totals

`ref` is the FP64 reference column of `dynamics/reference-column`. A prime is a departure from it.

| Quantity | Form | Type | Formed in |
|---|---|---|---|
| Stored state: dry density, species, energy | departure | FP32 | `finalize_initialization`, from FP64 totals |
| Stored momentum | total | FP32 | the same |
| Primitives `w`: density, velocity, p, mass fractions | total | FP32 | the EOS, at the start of a stage |
| Cell `rho'`, `p'` | departure | FP32 | `IdealMoistImpl::perturbations` |
| x1 face `u`, `p'`, mass fractions | total, departure, total | FP32 | reconstruction |
| **x1 closure: cell and face p, density, T; cell mass fractions** | **total** | **FP64** | `HydroImpl::_close_perturbation_faces`, only there |
| x1 face density given to the Riemann solver | total | FP32 | rounded once from the closure's FP64 value |
| Explicit x1 transfers | total mass, enthalpy, tangential momentum | FP32, then FP64 | `set_explicit_x1` widens them before the step and the energy offsets enter |
| Explicit increment | change in one step | FP32, then FP64 | `_solve_increment` |
| Column solve: coefficients, matrix, net transfers, solved increment | totals and changes | FP64 | `forward_net_flux_` |
| Solved increment added to the state | change | FP32 | `_solve_increment`, rounded once |

## Provisional choices

Open to objection by Cheng and Xi. Each is in one place.

| Choice | Where |
|---|---|
| The closure takes FP64 totals and is today's closure | `HydroImpl::_close_perturbation_faces` |
| The solve is FP64: `implicit-precision: auto` means `float64` | `MeshBlockImpl::_reset_policy` |
| The closure's threshold is 1e-14 in FP64 and, provisionally, 1e-6 in FP32 | `ReconstructImpl::closure_threshold`, no deck key |
| Rule D's almost-no-flux limit is still 1e-10 | `vic_net_flux_impl.h`, not touched |
| A face below 0.5 of its smaller cell takes the mean of its two cells (added later, decided) | `kFaceMeanBelow` in `hydro_forward.cpp` |

## Pass limits, set before the runs

"Scale" is the largest density, density times sound speed, and energy of the state. P32 and P64 are the perturbation form in FP32 and FP64.

| Check | Limit |
|---|---|
| P64, each stage against the independent solve | 1e-11 of the scale |
| P32, each stage against the independent solve from the same explicit input | 1e-6 of the scale |
| P32 against P64, one step | 1e-5 of the scale |
| P32 against P64, 10 steps | 1e-4 of the scale |
| P32 at rest, 40 steps of 250 s from 5e-5 m/s noise | temperature 1e-2 K, wind 1e-2 m/s |
| P32 mass of every species and E + P, 20 steps, with outflow cut | 1e-6 of the total |
| P64, the same | 1e-13 |
| P32 lowest species share | not below -5e-7 |
| Sphere, second solve at cfl 1.5, P32: horizontal momentum against X2 + S(N2) | 5 % of the largest metric source S; without S, and with the first solve's S, more than 20 % |
| Schemes 1 and 9 in P32 | bitwise equal |
| FP64 decks, key on and off, and FP32 decks with the key off, against `293c76c7` | bitwise equal |

# Results

Everything below was run on CPU after the part above was committed (`5c82aabb943fd11ddcb68396506bfd08125c52b9`). No Jupiter case and no contact case C1 to C7 was run or scored. "On" means `vic-net-flux: donor`.

## What the code does now

The saturation adjustment test was added after the first results, with the same limits.

- `donor` runs with `dynamics/perturbation` in FP32 **and in FP64**. FP64 was refused in this form before. It is accepted as the twin that FP32 is measured against.
- With one dry gas on a Cartesian grid, the FP32 path splits the reference enthalpy off the energy flux. The solve reads that flux, so the split is off with `donor`. The list in `vic-net-flux-fp32-cuda-list.md` did not have this item.
- Still refused: FP32 without `perturbation`, `flux-recon` and `recon` with `perturbation`, an FP32 column solve, `phase-precision: float32`, `anomaly`, `perturbation-flux`, the horizontal closure in this form, the closure in this form without `donor`, CUDA, and every earlier refusal.

## Against the limits

Numbers of code `eaa7ffe78a82530fb926b59a71244980e54cd725` with the balanced contact start.

| Check | P64 | P32 |
|---|---|---|
| Each stage against the independent solve, Cartesian, 7 cases | 4.4e-15 | 4.5e-7 |
| The same, six panels, 4 cases | 9.1e-15 | 6.2e-7 |
| Rest, 40 steps, Cartesian: temperature, wind | 3.1e-7 K, 2.0e-6 m/s | 3.1e-7 K, 1.9e-6 m/s |
| Rest, 40 steps, six panels | 4.1e-7 K, 2.5e-6 m/s | 4.1e-7 K, 2.5e-6 m/s |
| Drift of any species, 20 steps, outflow cut, Cartesian | 2.8e-16 | 3.0e-8 |
| Drift of E + P, the same | round-off | 1.5e-9 |
| Drift of any species and of E + P, six panels | 2.1e-16 | 8.0e-9, 1.1e-9 |
| Lowest species share | 0 | -2.6e-9 |
| Second solve at cfl 1.5: metric source kept to | 3.7e-12 of S | 7.0e-4 of S |
| The same without S; with the first solve's S | 1.0; 0.30 or more | 1.0; 0.30 or more |
| Saturation adjustment, six panels, filter at cfl 1.5, 10 steps: drift of water, H2, He and E + P | 2.6e-16 | 3.6e-11 |
| Cloud mass made there, P32 against P64 | | 9.1e-7 of it |
| Schemes 1 and 9 | | bitwise equal |
| Decks against `293c76c7` | 88 of 88 bitwise equal | 53 of 53 bitwise equal, key off |

The two paragraphs below were written for `bd4b1bc0`, with the start of that time and the threshold 1e-14 as the FP32 default.

**P32 against P64 missed its limits (1e-5 after one step, 1e-4 after 10) in some cases.** At the default threshold 1e-14 the gap reaches 2.4e-5 with strong noise and 3.5e-3 (1.8 K) in the sphere case with cut outflow. Two causes, both outside the solve:

1. *Which faces the closure acts on.* See the next section.
2. *The explicit FP32 stage.* With the key off, the first stage of plain snapy already differs from FP64 by 8.6e-5 (Cartesian, cloud outflow cut), 1.1e-4 (ten species, filter) and 2.7e-4 (sphere, ten species). With the key on: 1.1e-4, 1.6e-5 and 4.5e-6. The mechanism is now known: the species limiter's margin, see "Why the explicit FP32 stage leaves FP64".

With threshold 1e-6 every Cartesian case without cut outflow or filter meets both limits, at 2.6e-6 or less. The cut outflow and the filter cases reach at most 3.0e-4 on the Cartesian grid. On the sphere the cases other than the cut outflow reach 1.1e-5 to 7.9e-4. The tests hold these to 2e-3, a bound set after the runs. See "The 2e-3 limit".

## The closure's threshold in FP32

The closure acts on a face when a mass fraction varies by more than the threshold over its stencil. In FP32 a uniform mixture varies by round-off: median 2.4e-8, largest 5.7e-8, and it did not grow over 600 steps. At 1e-14 the closure is therefore on at almost every moving face.

Difference of P32 from P64 (P64 at 1e-14), largest temperature, in K. The contact falls at 40 m/s, 20 steps of 1.25 s, in 192 layers; "own column" has the contact in the reference column and runs 8 steps.

| Threshold | Rest, own column | Rest, smooth column | Moving, 0.8 to 0.05, smooth column | Moving, own column | Moving, 0.051 to 0.05 | Uniform mixture, 1 m/s noise | Sphere, cut outflow, 1 step |
|---|---|---|---|---|---|---|---|
| 1e-14 | 1.5e-9 | 6.4e-5 | 1.9e-3 | 3.1e-4 | 1.1e-4 | 7.2e-3 | 1.8 |
| 1e-10 | 1.7e-9 | 6.4e-5 | 1.9e-3 | 3.1e-4 | 1.3e-4 | 7.2e-3 | 1.8 |
| 1e-8 | 1.5e-9 | 9.7e-5 | 1.8e-3 | 6.5e-4 | 1.8e-4 | 6.5e-3 | 1.3 |
| 1e-7 | 8.9e-10 | 6.6e-5 | 1.6e-3 | 3.2e-3 | 5.0e-4 | 6.2e-5 | 0.39 |
| 1e-6 | 9.5e-10 | 9.8e-5 | 3.7e-3 | 2.4e-3 | 6.1e-4 | 6.2e-5 | 0.92 |
| 1e-5 | 9.5e-10 | 9.8e-5 | 3.7e-3 | 3.3e-3 | 8.5e-4 | 6.2e-5 | 1.3 |
| 1e-4 | 9.5e-10 | 7.4e-5 | 3.7e-3 | 4.4e-3 | 9.9e-4 | 6.2e-5 | 1.3 |
| 1e-3 | 9.5e-10 | 7.4e-5 | 5.6e-3 | 4.9e-3 | 6.7e-3 | 6.2e-5 | 1.6 |
| 1e-2 | 9.5e-10 | 7.3e-5 | 3.1e-2 | 6.5e-3 | 6.8e-3 | 6.2e-5 | 2.8 |

The contact's own error is the same in P32 and P64 at every threshold: 0.49 K (smooth column) and 0.39 K (own column). Without the closure it is 6.8 K (smooth column).

**The switch itself is worth up to 1.8 K in one step.** On a noisy state the closure changes the density of a face even where the mixture is uniform. In the last column FP64 leaves uniform faces alone but acts in the contact's thin numerical tail, where shares vary by 1e-14 to 1e-6. No FP32 threshold selects the same faces. When the FP64 start is rounded to FP32, both precisions act everywhere and the gap falls from 1.8 K to 0.015 K (1.1e-4 of the scale), and is 9.3e-5 after 10 steps. FP64 itself moves by 1.8 K from that rounding; with the key and the closure off it moves by 6e-8 of the scale.

**Proposal: 1e-6 in FP32.** It is 17 times the largest round-off seen and below the 1e-3 where a weak contact begins to be missed. 1e-7 is closer to FP64 in the sphere case, but only twice the round-off. This is now the FP32 default, provisionally, until Cheng and Xi decide. The table above was made at `bd4b1bc0`, before the balanced contact start. For the jump at each threshold and for other forms see "Results for the four conditions".

## Rule D's almost-no-flux limit

1e-10 caused no problem in FP32 at rest. From 5e-5 m/s noise over 10 steps, 51 to 53 % of the resting faces lie below the limit and the rest above, in both precisions; the largest is 7.5e-8. The kept ratios stay good, because the HLLC mass, species and enthalpy transfers carry the same small factor: the enthalpy ratio is within 2.2e-5 of the donor cell's and the shares within 3.2e-7, the same as in P64. With no noise at all, all transfers are below 2e-16 and rule D does not keep their ratios. The hypothesis in the list, that a limit near 1e-6 is needed, is not supported. Not tested: rest on the sphere face by face, and rest with clouds present.

## Open problem: a contact that leaves its own jump in the reference column

**Solved since, on the branch `design-a-fp32-cuda`:** a face below half of its smaller cell takes the mean of its two cells, see `vic-net-flux-mean-and-cutoff.md`. The text below is kept as it was written.

A face's density is the mean of its two reference cells plus a reconstructed departure. If the reference column itself holds a contact and the contact moves away, the departure at the old position is as large as the reference, and the sum can be zero or negative. Today's closure leaves such a face as it is, and the Riemann solver returns a NaN. The step is rejected, not accepted wrongly. It happens in P32 and P64 alike: contact 0.8 to 0.05 falling at 40 m/s, at step 12, after about 1.1 cells. It did not happen upward at 40 m/s in 20 steps, at 5 m/s in 60 steps, or with a smooth reference column.

This needs a change of the closure's fallback, so it is not in this branch. As a trial, a face density that is not positive was replaced by the mean of its two cells before the closure:

| Contact at 40 m/s down | This branch | With the trial |
|---|---|---|
| Own column, 8 steps | 0.39 K | 0.39 K |
| Own column, 20 steps | rejected | 0.49 K |
| Smooth column, 20 steps | 0.49 K | 0.49 K |

The trial numbers are the same in both precisions. **Recommendation:** adopt it if Cheng and Xi agree, since the closure then sets the density from pressure and temperature and does not use the replaced value. Until then use a reference column without a sharp jump in composition.

## A property of the perturbation form, not changed here

At a reflecting x1 end the ghost cells mirror the *departures* of the species. Where the mixture differs from the reference column, the ghost mixture is wrong (0.064 instead of 0.050 in a test with a very different column), in FP64 too, and the closure then acts at the wall. The reference column should have the right mixture near the ends.

## The five points of the list

| Point | Result |
|---|---|
| Explicit transfers added back to a separately rounded increment | lowest share -2.6e-9, drift 3.4e-8 at most |
| Rule D's limit | no problem at rest, see above |
| Rest at the perturbation form's walls | holds, see the table |
| Flux register in FP32 | transfers and state agree to 1.1e-7 of the scale |
| Metric source of the second solve | kept to 4.6e-4 |

## PR #498

This work does not need the form of chengcli/snapy#498 (density over reference pressure). That form changes the reconstruction of the well-balanced x1 path of the total state. The perturbation form does not use that path: it reconstructs departures from the static column, and with `donor` the closure sets the face density from pressure and temperature. FP32 with that form was not tried.

## Tests, and whether they can fail

`tests/test_vic_net_flux_fp32.py` (12 tests) and `tests/test_vic_net_flux_fp32_sphere.py` (7). The first 15 of them all fail on `293c76c7`: 14 because it refuses the combination, one because the threshold option does not exist there. Deliberate errors:

| Error | Caught by |
|---|---|
| The reference enthalpy split off the energy flux | the equations (dry gas), 9.3e-5 |
| No metric source after the second solve | the source test |
| The closure on departures of pressure | the moving contact, 21.6 K |
| Explicit transfers left in FP32 | the equations: the kernel refuses them |

## CPU suite

Before the work on the four conditions, at code `bd4b1bc04bacda736a6fe3d7858d062c73650c51`, 372 tests registered (the present counts are at the end of this note): 332 pass, 27 skip themselves, 9 are disabled (most need CUDA), 3 timed out and 1 failed.

- `test_eb_sphere_slope`, `test_axial_momentum_flux_form` and `test_shallow_xy_decomp` reached their time limits on a busy machine and pass without a limit (346 s, 2329 s, 1365 s).
- `test_gloo_invalid_interface` fails by chance: 2 of 4 runs here, and 6 of 10 with the test program of `293c76c7`. It wants an error message from both ranks, and one rank can be stopped before it prints.

## What remains for CUDA

**Done since, on the branch `design-a-fp32-cuda`: see `vic-net-flux-cuda.md`.** Graph capture stays refused. When this note was written, items 1 to 9 of the CUDA table in `vic-net-flux-fp32-cuda-list.md` were all open. New with this branch: `_close_perturbation_faces` allocates FP64 copies of the cells and faces and calls the EOS on them at every stage. Its cost on a device was not measured. The two decisions above, the threshold and the closure's fallback, are better made before the device kernel is tested.

## Not tested

CUDA; graph capture; restart and output files in this form; several blocks per panel; custom x1 ends in this form (the perturbation form refuses them); long runs; speed; the Jupiter case and the contact cases.

# Xi's four conditions

Conditions set by Xi on the FP32 choices above. **The criteria in this section were written before any of its runs.** The base is `0f28f33f07ef05a46d8937e2f5286171714ba950` with the balanced contact start (`0419093ade69047dbf7f1e0a8a0038d6b43d19de`, tests only, no limit changed).

| # | Condition | Met if |
|---|---|---|
| 1 | The reference is subtracted in FP64 before rounding. A uniform resting column drifts no more with the closure on than off | (a) every stored departure is bitwise `float32(total - reference)` formed in FP64; (b) one mixture, isothermal, from 0 and from 5e-5 m/s noise, 1000 steps of 250 s: the largest temperature change and wind with the closure on are at most 1.05 times those with it off, plus 1e-6 K and 1e-6 m/s. Run with the column equal to the reference, and with another mixture than the reference's |
| 2 | Each face flux is rounded to FP32 once and both neighbouring cells use that value | (a) the transfers the cells are updated with are FP32 numbers, one array read by both cells; (b) each cell's change is the difference of that array's values to 1e-12 of the scale |
| 3 | The closure's threshold depends on precision; FP64 keeps 1e-14 and stays bitwise unchanged | the code takes the threshold from the precision; all FP64 decks are bitwise equal to `293c76c7`; the temperature jump is reported for 1e-14 to 1e-2 |
| 4 | Rule D's 1e-10 stays; donor flips at a resting contact | the flips and their temperature effect are counted over 2000 steps in both precisions. "Grows" means: the flips per step, or the largest temperature change, of the last quarter exceed 1.5 times those of the second quarter in FP32 and not in FP64 |

**How the jump is measured.** One step from one state, twice, with the closure's limits scaled by 1.1. That is the same as every mass-fraction variation growing by 10 %. The jump is the largest temperature difference. A sharp switch gives all of its effect at once.

**What a trial form must do to be recommended over the sharp switch.** A smaller largest jump over the same states; rest within 1e-2 K; the moving contact's temperature error at most 5 % larger; drift of every total below 1e-6; and no larger FP32 against FP64 gap.

# Results for the four conditions

Run after the criteria above were committed (`de61959d22798322daeaca5a9700837ced0b963a`), on code `eaa7ffe78a82530fb926b59a71244980e54cd725`. CPU only. No Jupiter case and no contact case C1 to C7.

| # | Result |
|---|---|
| 1 | **met** |
| 2 | **met** for every gas, the energy and the tangential momentum, after a code change. The vertical momentum has no stored net transfer |
| 3 | **met**: threshold by precision, FP64 bitwise unchanged, jumps reported. The form and value are still to be chosen |
| 4 | **met**: the flips do not grow. 1e-10 stays, no larger limit is proposed |

## 1. The reference, and a uniform column at rest

The reference is subtracted from the FP64 totals (`src/mesh/meshblock.cpp:597`) before they are stored in FP32 (`:599`). `test_departures_are_rounded_after_the_subtraction` finds the stored departures bitwise equal to `float32(total - reference)`. Rounding first would change practically all of them. The closure forms its totals in FP64 and rounds the face density once (`src/hydro/hydro_forward.cpp:732`).

The test holds the same rule over 100 steps in FP32 and FP64. 1000 steps of 250 s, FP32 only, one mixture; largest temperature change and wind of the last state:

| Column | Noise | Closure off | On, 1e-6 | On every moving face |
|---|---|---|---|---|
| the reference's mixture | none | 5.7e-14 K, 4.5e-16 m/s | the same | the same |
| the reference's mixture | 5e-5 m/s | 2.1e-9 K, 8.0e-12 m/s | 1.7e-9 K, 5.4e-12 m/s | 1.0e-9 K, 3.8e-12 m/s |
| another mixture | none | 1.7e-7 K, 5.3e-8 m/s | 2.0e-7 K, 7.1e-8 m/s | 2.2e-7 K, 6.1e-8 m/s |
| another mixture | 5e-5 m/s | 9.4e-7 K, 4.7e-8 m/s | 9.3e-7 K, 5.9e-8 m/s | 9.7e-7 K, 2.6e-8 m/s |

With another mixture and no noise the closure's value is 3e-8 K above the one without it. That is inside the allowance of 1e-6 K written beforehand, and far below one FP32 unit of the temperature (3e-5 K). The criterion is therefore met by its allowance there, not by the factor 1.05.

## 2. One FP32 value for each face

Before this change the explicit flux was one FP32 number per face, but the solve's net transfer stayed FP64: both cells used the same number, and it was never rounded. Now an FP32 stage rounds each net transfer once (`src/implicit/vic_net_flux_impl.h:353-364`), and both cells take their change from that one array (`change`, `:367`). FP64 stages do not enter this branch.

`test_one_fp32_transfer_per_face`: the inner transfers are FP32 numbers, and the change of each cell is the difference of its two faces' numbers to 2e-17 of the scale. Without the rounding the test fails. Drift over 20 steps with outflow cut: at most 9.6e-8 for a species and 1.5e-9 for E + P, against a limit of 1e-6.

The vertical momentum is different: its implicit part is the solution of the linear system, not the difference of stored face transfers. Its explicit flux is one FP32 number per face.

## 3. The switch

Largest temperature jump in K in one step, by the 10 % rule above. "Column" is a storm (5 m/s noise, 100 m/s shear, 20 m/s down) with a contact of exactly that size. "Sphere" is the cut-outflow storm, whose contact tails contain every size; it scans a factor of 1.8 above each threshold.

| Threshold | Column, FP64 | Column, FP32 | Sphere, FP64 | Sphere, FP32 |
|---|---|---|---|---|
| 1e-14 | 5.3e-3 | on already | 0 | on already |
| 1e-13 | 5.3e-3 | on already | 0 | 4.1e-4 |
| 1e-12 | 5.3e-3 | on already | 0.021 | on already |
| 1e-11 | 5.3e-3 | on already | 0.097 | 4.0e-3 |
| 1e-10 | 5.3e-3 | 7.0e-5 | 0.31 | 0.14 |
| 1e-9 | 5.3e-3 | 9.0e-5 | 0.20 | 0.13 |
| 1e-8 | 5.3e-3 | 1.4e-3 | 0.11 | 1.18 |
| 1e-7 | 5.3e-3 | 5.3e-3 | 0.35 | 0.35 |
| 1e-6 | 5.3e-3 | 5.3e-3 | 1.03 | 1.03 |
| 1e-5 | 5.3e-3 | 5.3e-3 | 0.52 | 0.52 |
| 1e-4 | 5.5e-3 | 5.5e-3 | 0.94 | 0.94 |
| 1e-3 | 0.018 | 0.018 | 0.60 | 0.60 |
| 1e-2 | 0.035 | 0.035 | 0.49 | 0.49 |

"On already": round-off makes a uniform FP32 mixture vary by more than this, so nothing is left to switch. FP64 at another threshold than 1e-14 is a diagnostic run only. **No threshold makes the sharp switch small.** On the column the jump does not depend on the threshold below 1e-4, because the closure changes the density of a noisy face even where the mixture is uniform.

Two other forms, behind `test_only_closure_ramp` (off, no deck key): a ramp whose weight rises with the logarithm of the variation from 0 at 1e-6 to 1 at an upper end, and a closure on every moving face.

| | Sharp, 1e-6 | Ramp to 1e-4 | Ramp to 1e-3 | Ramp to 1e-2 | Always on |
|---|---|---|---|---|---|
| Largest jump, column | 3.5e-2 | 1.2e-4 | 1.9e-4 | 2.6e-4 | none |
| Largest jump, sphere | 1.18 | 0.030 | 0.030 | 0.031 | none |
| Rest with a contact, 200 steps, K | 4.9e-6 | 4.9e-6 | 4.9e-6 | 4.9e-6 | 4.9e-6 |
| Moving contact's error, 0.8 to 0.05, K | 0.491 | 0.491 | 0.491 | 0.491 | 0.491 |
| the same, 0.051 to 0.05 | 0.486 | 0.486 | 0.486 | 0.486 | 0.486 |
| Largest species drift, 20 steps | 9.6e-8 | 6.5e-8 | 7.4e-8 | 1.0e-7 | 6.2e-8 |
| Largest drift of E + P | 1.6e-9 | 2.8e-9 | 3.4e-9 | 3.4e-9 | 5.2e-9 |
| P32 from FP64 as it is, Cartesian, 1 step, K | 5.7e-3 | 5.7e-3 | 5.7e-3 | 0.083 | 0.55 |
| P32 from FP64 as it is, sphere, 1 step | 0.95 | 1.2 | 1.2 | 1.2 | 1.7 |
| the same, 10 steps | 0.27 | 0.27 | 0.28 | 0.29 | 0.39 |
| P32 from FP64 in the same form, sphere, 1 step | 0.22 | 0.016 | 0.016 | 0.016 | 0.017 |
| the same, 10 steps | 0.078 | 0.063 | 0.022 | 0.033 | 0.10 |

"Sharp, 1e-6" gives the largest jump over all thresholds in the first two rows; at 1e-6 itself it is 5.3e-3 and 1.03. The gaps are the largest over the cases of the two FP32 test files; at 1e-14 in FP32 they are 0.55, 1.7 and 0.39 K.

**No form meets all five points written beforehand.** Every ramp makes the jump about 30 times smaller and passes rest, the moving contact and conservation, but its gap from FP64 *as FP64 is now* grows from 0.95 to 1.2 K in the sphere's storm. This gap is not FP32 round-off: with the same form in both precisions it is 0.016 K. It is there because FP64 switches at 1e-14.

**Recommendation:** the ramp from 1e-6 to 1e-3 in FP32. Its lower end is 17 times the largest round-off of a mass fraction, and its upper end is where a missed contact begins to cost accuracy. It has the smallest 10-step gap in the same form. Always on has no jump, but it also acts where the mixture is uniform. There it changes the storm by up to 1.7 K, and whether that is more or less accurate was not tested. If the gap itself matters, FP64 would need the same ramp, which gives up the bitwise rule for FP64 runs with the key on. That is for Cheng and Xi. The code keeps the sharp switch at 1e-6.

## 4. Donor flips at a resting contact

The reference column with its contact (0.8 to 0.05), 48 layers, 5e-5 m/s noise, 2000 steps of 250 s, three stages a step. "Effect" is the temperature difference from the same stage solved again with the contact's donor held on its other side, taken in every 25th step.

| Steps | Flips a step, 47 faces | At the contact | Limit crossed a step | One flip's effect, at most | Temperature moves, FP32 | FP64 |
|---|---|---|---|---|---|---|
| 1 to 500 | 138.1 | 2.97 | 4.2 | 9.3e-9 K | 4.9e-6 K | 4.9e-6 K |
| 501 to 1000 | 139.0 | 3.00 | 3.4 | 6.8e-11 K | 1.9e-7 K | 1.9e-7 K |
| 1001 to 1500 | 139.0 | 3.00 | 1.9 | 1.3e-10 K | 3.5e-7 K | 3.6e-7 K |
| 1501 to 2000 | 139.0 | 3.00 | 2.9 | 2.4e-10 K | 6.7e-7 K | 6.7e-7 K |

The counts and effects are the same in FP32 and FP64 to the digits shown. A face at rest changes its donor in nearly every stage, in both precisions, so there is no growth in the flips.

**Something does grow, but not because of the limit.** With a contact the temperature change doubles about every 500 steps, from 1.4e-7 K to 2.4e-6 K over 3000 steps. With one mixture it does not. The numbers are the same to two digits in FP32 and FP64, and with rule D's limit at 1e-10, 1e-6 and 1e-4. Without the closure the change is larger (9e-4 K after 3000 steps). So a larger limit would not help and none is proposed. The cause of this slow growth was not found.

## Why the explicit FP32 stage leaves FP64

With the key off, the first stage of plain snapy (scheme 1) differs by up to 2.7e-4 of the scale. The cause is the margin of the species limiters. They leave 4096 units of round-off of a cell's species behind (`src/hydro/flux_positivity.cpp:69`, `src/implicit/vic_redistribute_impl.h:196`). In FP64 this is 9.1e-13 of the species; in FP32 it is **4.9e-4**. A trial library with the FP64 margin in both places:

| First stage, key off | As it is | Limiter's margin of FP64 | Both margins of FP64 |
|---|---|---|---|
| Cloud outflow cut | 8.3e-5 | 3.6e-7 | 3.6e-7 |
| Ten species | 1.0e-5 | 1.2e-7 | 1.2e-7 |
| Ten species, filter | 1.1e-4 | 6.6e-5 | 2.8e-7 |
| Gas, wind up | 3.4e-5 | 3.4e-5 | 1.3e-7 |
| Sphere, ten species | 2.7e-4 | 8.9e-7 | 8.9e-7 |
| Sphere, cloud outflow cut | 1.7e-4 | 8.2e-7 | 8.2e-7 |

This is snapy's own choice, made to keep species from going below zero, and it is not changed here. A smaller margin in FP32 was not tested for safety.

## The 2e-3 limit

**The 2e-3 bound between FP32 and FP64 was set after the results were seen.** It can be justified independently only in part:

- *Where a limiter cuts:* the margin allows 4.9e-4 of a cell's species in each stage, so 1.5e-3 in a step of three stages. 2e-3 after one step follows from that. For 10 steps it does not.
- *Where neither a limiter cuts nor the closure switches:* round-off alone should decide, and the original 1e-5 and 1e-4 are the right limits. The trial above stays below 1e-6 for a stage.
- *Where the closure switches on different faces:* no limit follows from precision. The gap there is set by the switch's jump.

So 2e-3 is kept as a guard against regressions, not as evidence of accuracy.

## The balanced contact start

`0419093ade69047dbf7f1e0a8a0038d6b43d19de` is in, its patch unchanged, no pass limit changed. The two FP32 test files have no contact start of their own except two that are balanced already: the rest tests start from the reference column, and the moving contact from `balance_column`. Everything else takes the shared helpers.

**In the perturbation form the shared start is better, but not balanced.** `balance_column` balances the total form, and the perturbation form balances another discrete column. The largest net force, as a share of a cell's weight, falls from 20 to 54 % to 4 to 17 % in the cases with a contact, and is 1.6e-9 with one dry gas. The moving contact starts from the same kind of column, so part of its 0.49 K may come from this. FP32 and FP64 start alike, so their difference is not affected.

**The balanced start made two sphere cases fail, in FP64 and with the code before this work alike** (same digits). No limit was changed; one input of each case was:

| Case | With the balanced start | Changed |
|---|---|---|
| The second solve's metric source: with the first solve's source the result must miss by more than 0.2 | misses by 0.185 | the mean vertical wind of 20 m/s is left out; now 0.30 or more |
| Ten species with the filter at cfl 1.5 | FP64 asks for a redo of the first 40 s step because of the species limiter; FP32 accepts it | step 30 s, accepted in both |

In the second case FP32 is more lenient by design: the repair that asks for a redo starts at 4096 units of FP64 round-off (9.1e-13 of the density), but at 64 units in FP32 (7.6e-6). How this matters for long FP32 runs was not studied.

## CPU suite and bitwise checks, present code

Code `eaa7ffe78a82530fb926b59a71244980e54cd725`, tests of `4e6bdf924c95028c95054ae604a5fff35d710933`. 373 tests registered: **337 pass, 27 skip themselves, 9 are disabled (most need CUDA), none fails.** Four of the 337 ran without their time limit on the busy machine: `test_eb_moist_gravity` timed out at 300 s and then passed in 261 s; `test_eb_sphere_slope` (969 s), `test_shallow_xy_decomp` (2049 s) and `test_axial_momentum_flux_form` (2393 s) are known to exceed theirs and ran only without. The balance test `test_helpers_start_in_balance` passes through ctest with a net force of 2.8e-12 of a cell's weight, against a limit of 1e-8.

Against `293c76c7`: 88 of 88 FP64 decks bitwise equal, with the key on and off, and 53 of 53 FP32 decks with the key off.

Errors put in on purpose: without the FP32 rounding `test_one_fp32_transfer_per_face` fails, and on `bd4b1bc0`, where FP32 takes 1e-14, `test_threshold_is_fixed_in_fp64` fails.
