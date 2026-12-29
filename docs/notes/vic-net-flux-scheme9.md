# `vic-net-flux: donor` with `implicit-scheme: 9`

Base: `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. CPU, FP64, Cartesian, vapour only. Prototype for the #454 study; this branch is not a pull request.

## Change

`implicit-scheme: 9` is now accepted with `integration/vic-net-flux: donor`. It runs the solve that scheme 1 already ran, so **with the key on, schemes 1 and 9 give the same result**. The solver kernel (`src/implicit/vic_net_flux_impl.h`) is unchanged.

| File | Change |
|---|---|
| `src/implicit/vic_net_flux.cpp` | accepts scheme 9 with `donor`; `flux-recon` and `recon` still need scheme 1 |
| `src/implicit/implicit_hydro.cpp`, `.hpp` | the message for no scheme; no kept factors with the key on, since the net-flux matrix depends on the donor sides and the second solve can change them |
| `docs/`, `python/snapy/implicit.pyi` | the points below |
| `tests/test_vic_net_flux.py`, `tests/test_vic_net_flux_solve.py` | see Tests |

## Why no 5x5 matrix

The net flux F of a face carries tangential momentum at a velocity `v_f` that is fixed before the solve. The tangential rows are then

```
dm_t = L_t + div A_t - div(v_f F)
```

L is the explicit increment, A the explicit transfer. The right side holds no unknown but F, so putting `dm_t` into the pressure row leaves the 3x3 system with no approximation. The tests solve all five rows as an independent reference.

**What it leaves out.** Scheme 9 with the key off also moves the horizontal wind with the mean vertical flow implicitly. Here that transport is explicit. In separate column tests it is stable to a vertical Courant number `|w| dt / dx1` of 1.43. The default `implicit-advection-cfl` of 1 stays below that. A larger setting is not refused.

**This choice is provisional** and open to objection.

## Tests

CPU, FP64, Release build. "Before" is an install of the base commit run with the new test files.

| Check | Before | After |
|---|---|---|
| Scheme 9 with `donor` loads and runs its own solve | refused | runs |
| Schemes 1 and 9: states, x1 fluxes and kept mass, 5 steps, vapour and wind shear; no filter, filter at cfl 1.5, the same with two horizontal directions | refused | bitwise equal |
| Scheme 9 against the five-row reference, 13 cases, 3 stages each, limit 1e-11 | refused | passes |
| Filter's second solve at cfl 1.5 with scheme 9, one / two horizontal directions, limit 1e-11 | refused | 2.8e-15 / 2.6e-15 |
| Conservation over 20 steps with shear and limited outflow: gas masses, tangential momentum, E + P | refused | drift at most 2.3e-16 |
| 200 m/s added to a sheared contact: change of temperature | refused | 7.8e-6 K |
| Every other refusal, with scheme 9 | scheme 9 refused first | each still fires with its own message |
| Key off: 15 decks (schemes 0, 1, 9; 1 to 3 dimensions; filter off and on), 6 steps | reference | bitwise equal |
| Key on, scheme 1, `donor` and `recon`: 10 decks | reference | bitwise equal |
| Full CPU suite | 328 passed, 0 failed, 27 skipped, 9 disabled | 322 passed, 6 did not pass under load (rerun by hand, see below), 27 skipped, 9 disabled |

The base commit fails 11 tests of the new files: 6 in `test_vic_net_flux.py` and 5 in `test_vic_net_flux_solve.py`, all because it refuses scheme 9 or names only scheme 1 in its message.

**One correction to the test reference.** At cfl 1.5 the reference first differed from the solve by 1.5e-4. The cause was the reference: above cfl 1.2, with the filter and a column solve on, snapy reduces the pressure of a horizontal velocity jump (`docs/user_guide/acoustic_filter.rst`, "Horizontal momentum at large CFL"), and the explicit twin of the test does not. The test now adds that explicit change, taken from the x2 and x3 fluxes, and agrees to 5e-15. The solve was not changed.

## Full CPU suite

Run at `f199d42b16e0a493c9ec0e776355dfa60f2c8271` (364 tests registered), on a busy machine at the lowest priority. Record at the base commit: 328 passed, 0 failed, 27 skipped, 9 disabled.

**This run: 322 passed, 6 did not pass, 27 skipped, 9 disabled.** Five of the six hit their time limit; one failed. They were run again by hand, without the time limit:

| Test | In the suite | Again, this branch | Again, base commit's build |
|---|---|---|---|
| `test_eb_sphere_slope` | over its 150 s | passes, 373 s | passes, 397 s |
| `test_eb_moist_gravity` | over its 300 s | passes, 576 s | passes, 425 s |
| `test_bryan_balance_ic` | over its 21 s | passes, 27 s | not run |
| `test_gloo_invalid_interface` | failed | passes 5 of 10 | passes 4 of 9 |
| `test_axial_momentum_flux_form` | over its 1200 s | **passes, 3825 s** | passes, 3753 s |
| `test_shallow_xy_decomp` | over its 1200 s | **passes, 2434 s** | passes, 2406 s |

- A second ctest run of the first four, with their limits: the Gloo test passed, the other three timed out again.
- None of the six turns the net-flux key on. In the base record they take 36, 97, 6, 3, 255 and 230 s.
- `test_gloo_invalid_interface` expects both ranks to report an error. In the failed run only one had done so when `torchrun` ended the other.
- **Five of the six now pass by hand without their time limits. The sixth, the Gloo test, fails on and off on both builds.** There is still no single run in which all 328 pass on this branch. The suite was not repeated, because the load had not dropped. Repeat it on a quiet machine.

**The last two tests, 2026-12-29.** One-minute load 38 to 47 on 32 cores (64 hardware threads), low priority (`nice 15`, idle I/O class), `OMP_NUM_THREADS=1`. The axial test also runs six mesh threads. The base commit's build ran at the same time, so both saw much the same load.

- **Axial momentum:** 3825 s on this branch and 3753 s on the base build (2 % apart), with the same 43 printed result lines. The long time is therefore not from this change. One part takes 16,000 very small steps handed between six threads; a short timing of a similar step gave 77 to 110 ms on this branch and 62 to 149 ms on the base build. The record is 255 s for the whole test.
- **Shallow water:** 2434 s on this branch and 2406 s on the base build (1 % apart). All 42 comparisons between the four block layouts are exactly 0, on both builds. The four output files of this branch are also equal, value for value, to those the base build saved on 12-26. The record is 230 s.

## Scheme 9 before and after, with shear

A vapour contact (H2O mass fraction 0.65 below, 0.05 above) that moves at the vertical speed `w`, with a 100 m/s jump of horizontal wind on it. T should stay at 348 K. 25 s, no gravity, driver-filled (open) ends, 500 m layers. **Every run in this table has 192 layers, a 96 km domain**, so the settings match from row to row; only `w`, the step and the solver change. The wind is compared with an explicit run at 0.3125 s. Mean and largest over all layers.

| w (m/s) | dt (s) | `abs(w) dt/dz` | Run | Peak T error (K) | Wind error, mean / largest (m/s) |
|---:|---:|---:|---|---:|---:|
| -40 | 0.3125 | 0.025 | explicit | 0.151 | reference |
| -40 | 1.25 | 0.10 | scheme 9, key off | 8.83 | 0.051 / 5.44 |
| | | | scheme 9, `donor` | **0.264** | 0.001 / 0.09 |
| -40 | 5 | 0.40 | scheme 9, key off | 25.3 | 0.189 / 15.6 |
| | | | scheme 9, `donor` | **0.706** | 0.008 / 1.28 |
| -200 | 0.3125 | 0.125 | explicit | 0.172 | reference |
| -200 | 1.25 | 0.50 | scheme 9, key off | 45.1 | 0.637 / 32.0 |
| | | | scheme 9, `donor` | **3.09** | 0.021 / 1.88 |

- The two scheme 9 rows differ in the solve **and** in the consistent-temperature closure, which snapy refuses with the key off. The gain is not split between them.
- This is one case, not a general accuracy statement.

### Controls: no wind jump, and a domain twice as high

Peak T error (K) over all layers, runs in snapy at `f199d42b`.

| w (m/s), dt (s) | Run | 192 layers (96 km), jump | 192 layers, no jump | 384 layers (192 km), jump | 384 layers, no jump |
|---|---|---:|---:|---:|---:|
| -40, 0.3125 | explicit | 0.1510 | 0.0000 | 0.1510 | 0.0000 |
| -40, 1.25 | key off | 8.8323 | 8.9551 | 8.8323 | 8.9551 |
| -40, 1.25 | `donor` | 0.2637 | 0.1370 | 0.2637 | 0.1370 |
| -40, 5 | key off | 25.2626 | 25.3543 | 25.2626 | 25.3543 |
| -40, 5 | `donor` | 0.7056 | 0.6852 | 0.7056 | 0.6852 |
| -200, 0.3125 | explicit | 0.1717 | 0.0000 | 0.1717 | 0.0000 |
| -200, 1.25 | key off | 45.0552 | 45.1611 | 45.0552 | 45.1611 |
| -200, 1.25 | `donor` | 3.0908 | 3.2051 | 3.0908 | 3.2051 |

- **The top wall is not in these numbers.** Doubling the height changes no digit shown, every peak is within 8 layers of the contact, and one gas mixture without a jump gives 0.0000 K in all eight run types at both heights.
- **Most of the `donor` error is not the wind jump.** At -40 m/s and 1.25 s, 0.137 K is there without a jump; at 5 s and at -200 m/s nearly all of it is.

### The wall effect, with closed walls

The earlier column runs had closed walls and gravity -10 m/s2. The same set-up in snapy, `donor`, 1.25 s, peak T error (K) in the middle 32 layers:

| Layers | w (m/s) | Contact, 100 m/s jump | Contact, no jump | One mixture, no jump |
|---:|---:|---:|---:|---:|
| 192 | -40 | 0.852 | 0.852 | 0.815 |
| 192 | -200 | 4.970 | 4.970 | 4.815 |
| 384 | -40 | **0.326** | 0.199 | 0.000 |
| 384 | -200 | 3.019 | 3.119 | 0.000 |

- At 192 layers a pressure wave from the wall reaches the middle of the column. The one-mixture values match the column scripts' 0.8150 and 4.8147 K.
- **At 384 layers and -40 m/s, snapy gives 0.326 K with the jump, above the recorded 0.3 K limit.** The column scripts gave 0.286 K. Explicit runs at 192 layers differ in the same direction (0.201 against 0.151 K). The reason for this difference is not known.

### Cause of the contact error

Corrected: **the wind jump is not the main cause**, as was first reported for the column runs (0.76 and 4.87 K). Three things were mixed there:

1. **The top wall**, in 192-layer runs with closed walls only.
2. **Design A's mass flux.** Its term `(h/dt) A1 drho_d/rho_d` (`src/implicit/vic_net_flux_impl.h:190`) follows density. At a moving contact density changes but pressure does not, so it moves extra mass at the old mixture and heat. In the column scripts, taking the term out cuts the error without a jump from 0.172 to 0.011 K. The snapy controls agree with this: the error is there without a jump, and the explicit run has none. The term was not changed in snapy, so there the cause is inferred.
3. **The wind's kinetic energy turning into heat** at the smeared jump. The explicit run has it too (0.151 K).

**A changed density term is column-tested only and not adopted.** It lowers the column error from 0.286 to 0.156 K with the jump, but at a vertical Courant number of 1 one early step is worse (1.05 against 0.71 K). This branch keeps the present term.

## Not covered

- Still refused: clouds, the cubed sphere and other curved grids, FP32 and the perturbation form, CUDA. `test_every_refusal_holds_for_scheme_9` runs all refusals with scheme 9.
- Not run: several blocks in x2 or x3 with the key on, strong diagonal wind at cfl 1.5 over many steps (#486), vertical Courant numbers above 1, the Jupiter case of #496.
