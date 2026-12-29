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
| Full CPU suite | 328 passed, 0 failed, 27 skipped, 9 disabled | 322 passed, 6 did not pass (see below), 27 skipped, 9 disabled |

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
| `test_axial_momentum_flux_form` | over its 1200 s | **not finished after 38 min** | not run |
| `test_shallow_xy_decomp` | over its 1200 s | **not finished** | not run |

- A second ctest run of the first four, with their limits: the Gloo test passed, the other three timed out again.
- None of the six turns the net-flux key on. In the base record they take 36, 97, 6, 3, 255 and 230 s.
- `test_gloo_invalid_interface` expects both ranks to report an error. In the failed run only one had done so when `torchrun` ended the other.
- **So the last two are open, and there is no single run in which all 328 pass on this branch.** Machine load is the likely cause, not a proven one. Repeat the suite on a quiet machine.

## Scheme 9 before and after, with shear

A vapour contact (H2O mass fraction 0.65 below, 0.05 above) that moves down at the speed `w`, with a 100 m/s jump of horizontal wind on it. 192 layers of 500 m, no gravity, driver-filled ends, 25 s. T should stay at 348 K. The wind is compared with an explicit run at 0.3125 s. Mean and largest over all layers.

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

- The two rows differ in the solve **and** in the consistent-temperature closure, which snapy refuses with the key off. The gain is not split between them.
- `donor` still has a larger error than the explicit run, and it grows with the step. Its cause is open.
- This is one case, not a general accuracy statement.

## Not covered

- Still refused: clouds, the cubed sphere and other curved grids, FP32 and the perturbation form, CUDA. `test_every_refusal_holds_for_scheme_9` runs all refusals with scheme 9.
- Not run: several blocks in x2 or x3 with the key on, strong diagonal wind at cfl 1.5 over many steps (#486), vertical Courant numbers above 1, the Jupiter case of #496.
