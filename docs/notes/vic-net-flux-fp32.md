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
| The closure's threshold is still 1e-14; no FP32 value is settled | `ReconstructOptions::test_only_closure_threshold`, no deck key |
| Rule D's almost-no-flux limit is still 1e-10 | `vic_net_flux_impl.h`, not touched |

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

| Check | P64 | P32 |
|---|---|---|
| Each stage against the independent solve, Cartesian, 7 cases | 9.3e-15 | 5.2e-7 |
| The same, six panels, 4 cases | 1.9e-14 | 7.4e-7 |
| Rest, 40 steps, Cartesian: temperature, wind | 3.1e-7 K, 2.0e-6 m/s | 3.0e-7 K, 2.0e-6 m/s |
| Rest, 40 steps, six panels | 4.1e-7 K, 2.5e-6 m/s | 4.1e-7 K, 2.4e-6 m/s |
| Drift of any species, 20 steps, outflow cut, Cartesian | 4.1e-16 | 3.4e-8 |
| Drift of E + P, the same | round-off | 3.2e-9 |
| Drift of any species and of E + P, six panels | 3.1e-16 | 4.8e-9, 9.9e-10 |
| Lowest species share | 0 | -2.6e-9 |
| Second solve at cfl 1.5: metric source kept to | 4.2e-12 of S | 4.6e-4 of S |
| The same without S; with the first solve's S | 1.0; 0.21 or more | 1.0; 0.21 or more |
| Saturation adjustment, six panels, filter at cfl 1.5, 10 steps: drift of water, H2, He and E + P | 3.9e-16 | 1.6e-10 |
| Cloud mass made there, P32 against P64 | | 9.8e-7 of it |
| Schemes 1 and 9 | | bitwise equal |
| Decks against `293c76c7` | 88 of 88 bitwise equal | 53 of 53 bitwise equal, key off |

**P32 against P64 missed its limits (1e-5 after one step, 1e-4 after 10) in some cases.** At the default threshold 1e-14 the gap reaches 2.4e-5 with strong noise and 3.5e-3 (1.8 K) in the sphere case with cut outflow. Two causes, both outside the solve:

1. *Which faces the closure acts on.* See the next section.
2. *The explicit FP32 stage.* With the key off, the first stage of plain snapy already differs from FP64 by 8.6e-5 (Cartesian, cloud outflow cut), 1.1e-4 (ten species, filter) and 2.7e-4 (sphere, ten species). With the key on: 1.1e-4, 1.6e-5 and 4.5e-6. The mechanism inside the explicit stage was not traced.

With threshold 1e-6 every Cartesian case without cut outflow or filter meets both limits, at 2.6e-6 or less. The cut outflow and the filter cases reach at most 3.0e-4 on the Cartesian grid. On the sphere the cases other than the cut outflow reach 1.1e-5 to 7.9e-4. The tests hold these to 2e-3, a bound set after the runs.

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

**Proposal: 1e-6 in FP32.** It is 17 times the largest round-off seen and below the 1e-3 where a weak contact begins to be missed. 1e-7 is closer to FP64 in the sphere case, but only twice the round-off. The default is unchanged, 1e-14, until Cheng and Xi decide. A second question for them: with 1e-6 in FP64 too, both precisions would act on nearly the same faces. That was not run, because FP64 keeps 1e-14.

## Rule D's almost-no-flux limit

1e-10 caused no problem in FP32 at rest. From 5e-5 m/s noise over 10 steps, 51 to 53 % of the resting faces lie below the limit and the rest above, in both precisions; the largest is 7.5e-8. The kept ratios stay good, because the HLLC mass, species and enthalpy transfers carry the same small factor: the enthalpy ratio is within 2.2e-5 of the donor cell's and the shares within 3.2e-7, the same as in P64. With no noise at all, all transfers are below 2e-16 and rule D does not keep their ratios. The hypothesis in the list, that a limit near 1e-6 is needed, is not supported. Not tested: rest on the sphere face by face, and rest with clouds present.

## Open problem: a contact that leaves its own jump in the reference column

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

`tests/test_vic_net_flux_fp32.py` (8 tests) and `tests/test_vic_net_flux_fp32_sphere.py` (7). All 15 fail on `293c76c7`: 14 because it refuses the combination, one because the threshold option does not exist there. Deliberate errors:

| Error | Caught by |
|---|---|
| The reference enthalpy split off the energy flux | the equations (dry gas), 9.3e-5 |
| No metric source after the second solve | the source test |
| The closure on departures of pressure | the moving contact, 21.6 K |
| Explicit transfers left in FP32 | the equations: the kernel refuses them |

## CPU suite

At code `bd4b1bc04bacda736a6fe3d7858d062c73650c51`, 372 tests registered: 332 pass, 27 skip themselves, 9 are disabled (most need CUDA), 3 timed out and 1 failed.

- `test_eb_sphere_slope`, `test_axial_momentum_flux_form` and `test_shallow_xy_decomp` reached their time limits on a busy machine and pass without a limit (346 s, 2329 s, 1365 s).
- `test_gloo_invalid_interface` fails by chance: 2 of 4 runs here, and 6 of 10 with the test program of `293c76c7`. It wants an error message from both ranks, and one rank can be stopped before it prints.

## What remains for CUDA

Items 1 to 9 of the CUDA table in `vic-net-flux-fp32-cuda-list.md` are all open. New with this branch: `_close_perturbation_faces` allocates FP64 copies of the cells and faces and calls the EOS on them at every stage. Its cost on a device was not measured. The two decisions above, the threshold and the closure's fallback, are better made before the device kernel is tested.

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
