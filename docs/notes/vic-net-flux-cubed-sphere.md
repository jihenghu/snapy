# `vic-net-flux: donor` on the cubed sphere

Base: `7c6c4151f24e34de0f196ce87bff03f2b14a2bbc`. Code: `839dd87832f603b8506c61b9240882cacff68a60`. CPU, FP64, vapour only. Prototype for the #454 study; this branch is not a pull request. The equations are in `vic-net-flux-cubed-sphere-derivation.md`, called "the derivation" here.

**The net-flux solve now runs on a six-panel cubed sphere and matches an independent solve of all five rows to 9e-13 of the state.** Cartesian results, and every result with the key off, are bitwise unchanged.

## Change

| File | Change |
|---|---|
| `src/implicit/vic_net_flux_impl.h` | face area and cell volume factors in the divergence, the outflow limit and the gravity work; the implicit pressure force stays a plain gradient |
| `src/implicit/vic_net_flux.cpp` | accepts the sphere; one orthonormal frame per column; the corrected second-solve formula |
| `src/implicit/implicit_hydro.hpp`, `.cpp` | keeps the first solution |
| `src/hydro/hydro.cpp` | the metric source takes the second solve's change of the mass transfer |
| `docs/`, `python/snapy/implicit.pyi` | the points below |
| `tests/test_vic_net_flux_sphere.py`, `tests/CMakeLists.txt` | new, two ctest entries |
| `tests/test_vic_net_flux.py` | the new wording of one refusal |

The density term in the mass flux is unchanged.

**Accepted:** `gnomonic-equiangle` with `layout: cubed-sphere`, `custom` panel edges and `donor`, scheme 1 or 9.

**Still refused:** `flux-recon` and `recon` on the sphere, a gnomonic panel on its own, spherical-polar grids, Coriolis, clouds, stretched layers, FP32 and the perturbation form, CUDA, embedded boundaries, `conserve-axial-momentum`, and everything else that was.

## Differences from the derivation

1. **No layer-thickness array in the kernel.** Unequal layers are refused, so it keeps its one `dz`, which also makes a smaller edit to merge.
2. **Two refusals are narrower than the derivation asks for.** A gnomonic grid needs the cubed-sphere layout, and its panel edges must be `custom`. The other combinations have no test.

## Tests

"Base" is the base commit. "Refusals lifted" is the base commit with only the two refusals removed.

| Check | Base | Refusals lifted | This branch |
|---|---|---|---|
| Five rows, 5 cases x 3 stages, columns at corners, edges and centres of all panels (limit 1e-11 of the state) | refused | 5.0e-3 | 9.0e-13 |
| Same solve with the pressure in area form (control) | - | - | misses by 1.8e-5 to 7.6e-3 |
| Filter at a strength of 1e-8: change of horizontal momentum, in units of the metric source | refused | 1.0 | 6.3e-6 |
| Second solve at cfl 1.5, against an independent filter and solve | refused | 7.8e-4 | 1.8e-15 |
| 20 steps, shear, limited outflow, flow across the seams: drift of each gas and of E + P | refused | step rejected | at most 1.5e-16 |
| One step against a Cartesian column, radius 1e7 / 1e8 / 1e9 m | refused | 8.2e-5 / 1.7e-5 / 1.1e-5 | 1.7e-5 / 1.7e-6 / 1.8e-7 |
| Rest at Earth's radius, 40 steps of 250 s, 5e-5 m/s noise: temperature / wind | refused | not run | 6.8e-8 K / 5.2e-6 m/s |
| Schemes 1 and 9, steps of the block's own size | refused | not run | bitwise equal |
| Other refusals on the sphere, 9 settings | refused for the grid | accepted | each names its setting |

- **Only the second-solve formula put back** to the base form: the filter check gives 1.0 again. The lost metric source predicted in section 5 of the derivation is real in snapy.
- **Kernel alone,** compiled from the committed header, against the derivation's 5x5 reference: 6.6e-13 over 1080 columns, 937 limited cells. Cartesian: bitwise equal to the base kernel in 600 of 600 columns.
- **Bitwise unchanged,** states and x1 fluxes after 6 steps: 35 Cartesian decks (15 with the key off, 20 with it on) and 5 cubed-sphere decks with the key off.

### With and without the filter

Radius 200 km, 8 x 8 columns a panel, 16 layers of 500 m, steps from `max_time_step`:

| Solve | Filter | cfl | Result |
|---|---|---:|---|
| net flux, schemes 1 and 9 | on | 1.5 | 10 steps, no redo |
| net flux, scheme 9 | off | 0.7 | 12 steps, no redo, vertical wind falls to 0.05 m/s |
| net flux, scheme 9 | off | 1.5 | redo at step 10 |
| key off, scheme 1 | off | 1.5 | redo at step 10 |
| key off, scheme 9 | off | 1.5 | redo at step 10 |

**Without the filter none of these solves holds cfl 1.5 here.** The horizontal step is then explicit, and the run ends at the same step with the key off. The filtered row and the bitwise comparison used 6 x 6 columns.

## CPU suite

At `839dd87832f603b8506c61b9240882cacff68a60`, on a loaded machine, in several parts: 366 tests registered. **Every test that can run here has a passing run on this commit; no failure is new.**

- 324 passed with their normal limits, 27 skipped and 9 disabled (the same two counts as the base).
- 6 passed only without a time limit or on a repeat, or were run by hand:

| Test | In the suite | Alone, no limit | Base |
|---|---|---|---|
| `test_eb_sphere_slope` | timeout at 150 s, twice | passed, 500 s | same timeout |
| `test_acoustic_filter_rest_band` | timeout at 900 s | passed, 925 s | passed in 671 s in the suite; 1077 s alone beside this run |
| `test_gloo_invalid_interface` | failed | passed 5 of 9 | intermittent, 4 of 9 |
| `test_eb_moist_gravity` | not run there | passed, 512 s | timeout |
| `test_axial_momentum_flux_form` | not run there | passed, 3827 s | timeout; 3825 s alone |
| `test_shallow_xy_decomp` | not run there | passed, 1928 s, zero difference between block layouts | timeout; 2434 s alone |

`test_uranus_cycle1_abort` failed once because the suite was started before its program was built; it passed when rerun.

"Base" is `f199d42b16e0a493c9ec0e776355dfa60f2c8271`, the code of the base commit.

## Not covered

- Runs of more than 40 steps, wind over many steps on the sphere (#486), several blocks per panel, the Jupiter case.
- The moving-contact error of the density term is not changed and was not measured on the sphere.
- With the key off, the metric source on the sphere still takes the first solve's mass transfer only, as `docs/user_guide/acoustic_filter.rst` says. That is snapy's present behaviour and was left alone.
