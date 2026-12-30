# `vic-net-flux: donor` with clouds on the cubed sphere

CPU, FP64. Prototype for the #454 study; this branch is not a pull request. **The Jupiter case was not run, and nothing here is a score.**

| | Commit |
|---|---|
| Clouds | `3684658dff7e0b8f50bc6b6d02236a712b72293c` (code `5b16ba120288f0c4ed3fa5a37a8c9fb50c028de3`) |
| Cubed sphere | `df7c0baef476e6d80557332a235d8d7c07a6a69a` (code `839dd87832f603b8506c61b9240882cacff68a60`) |
| Base of both | `7c6c4151f24e34de0f196ce87bff03f2b14a2bbc` |
| Merge | `2d832797920f3905ae465144f35ee5450211b204` |
| **Code of this note** | `293c76c7f5818285b75785065aac6b9bdea37fe5` |

**Design A now runs with clouds on six panels, and matches an independent solve of all five rows to 1.2e-14 of the state.** The merge needed no change to the solve. Each source branch's own decks are bitwise unchanged.

The equations are in `vic-net-flux-clouds.md` and `vic-net-flux-cubed-sphere-derivation.md`. Those two notes and `vic-net-flux-cubed-sphere.md` describe their own branch, so where they say that clouds or the sphere are refused, this note replaces them.

## The merge

| File | Resolution |
|---|---|
| `docs/api/implicit.rst`, the grid and species | "x1 grid" from the sphere branch, "species" (not "gas species") from the cloud branch |
| `docs/api/implicit.rst`, the ends and the refusals | custom panel edges and the longer refusal list from the sphere branch, the condensate text from the cloud branch, now "on either grid" |
| `tests/CMakeLists.txt` | the tests of both |
| `tests/test_vic_net_flux_sphere.py` | **not flagged by git:** it still expected a cloud to be refused on the sphere. That row is removed |

`vic_net_flux.cpp` merged without a conflict and `vic_net_flux_impl.h` is the sphere branch's file. I read both in full for clouds on the sphere:

- **Refusals:** condensates need `donor`, and so does the sphere. All other refusals are still there.
- **Area and volume factors:** the divergence, the outflow limit, the withheld momentum and the gravity work apply them inside loops over all species, so a cloud gets them like a gas.
- **Energy offsets:** clouds have large ones. The sphere's second solve adds the change to `_nf_first`, which is stored without offsets, as the solve expects.
- **Metric source:** `X1Momentum::after_solve` sums dry gas and every species row, clouds included.

The density term and the species limit are unchanged.

## Tests

New: `tests/test_vic_net_flux_sphere_clouds.py`, 8 tests in two ctest entries. The reference of the sphere test now takes other species, their energy offsets, and the filter's documented floor for a vanishing share. With vapour only it still gives the sphere branch's numbers.

**All eight fail on each source branch:** the cloud branch refuses the grid, the sphere branch refuses the condensates.

| Check | Merge |
|---|---|
| Five rows, 3 stages, columns at corners, edges and centres; schemes 1 and 9; limit 1e-11 | at most 3.4e-15 |
| The same with cloud outflow cut, scheme 9: water set and ten species, 1 and 123 cloud cuts in the columns checked | 1.2e-14 and 9.3e-15 |
| Second solve at cfl 1.5 with clouds in the filter's exchange, schemes 1 and 9 | 9.4e-16 |
| &nbsp;&nbsp;the same without the metric source | misses by 5.3e-7 |
| &nbsp;&nbsp;the same with the first solve's metric source | misses by 1.3e-7 |
| 20 steps with outflow cut and cloud crossing every panel's edges: water set, scheme 1, no filter | drift of each species and of E + P below 1e-16 |
| The same: ten species, scheme 9, filter at cfl 1.5 | species 3.1e-16, E + P below 1e-16; no species below zero |
| Clouds at rest at Earth's radius, 40 steps of 250 s, 5e-5 m/s noise | at most 7.2e-8 K, 5.0e-6 m/s |
| Schemes 1 and 9, ten species: 10 steps at cfl 1.5 with the filter, 5 at cfl 0.7 without | bitwise equal, no redo |
| Rows of empty clouds against the vapour deck, filter off and on | bitwise equal |
| Saturation adjustment, 10 steps, filter at cfl 1.5 | total water, H2, He, E + P to 1.8e-16; cloud forms |
| Seven refusals and chemistry on a sphere cloud deck | each names its setting |

**Do the tests notice a wrong merge?** Three deliberate errors in the merged code, one at a time:

| Error | Result |
|---|---|
| second solve starts from `base` instead of `_nf_first` | second-solve test fails, 4.5e-7 |
| metric source ignores the second solve | second-solve test fails, 1.3e-7 |
| outflow limit without the area factors | five-row test fails in the cloud-cut case, 2.8e-4 |

**A start state whose step is too long.** The first conservation deck had one-column holes in the cloud under a 100 m/s updraught, with steps of 16 s. snapy rejected its first step, with the key on and off. *Corrected on 2026-12-30 after a trace; an earlier version of this note blamed the holes.* The step is 3.2 times snapy's own limit for this wind, 5.0 s (a layer of 500 m over 100 m/s). With the key off, the same start with a smooth cloud and no holes is rejected at 16 s too. The check that triggers first there is the clamp on dry gas at the sharp vapour jump, in every column, holes or not. With the key on, the smooth cloud is accepted at 16 s and the holes are not: there a cloud falls below zero at a hole column in the third stage. Steps of 5 and 6 s are accepted with the holes, key on, and on plain main `7ddb9ebdf75aac21648f09f9c62f1cfaa1d79880`. So this is no defect of the solve. The conservation test varies the cloud amount smoothly between columns. The five-row tests keep the holes.

## Bitwise comparisons

States and x1 fluxes after 6 steps, all equal:

| Decks | Compared with | Equal |
|---|---|---:|
| Cartesian, key on, schemes 1 and 9: vapour, ten species, saturation adjustment; filter off and on | clouds, `5b16ba12` | 30 of 30 |
| Cubed sphere, key on, vapour, schemes 1 and 9, two radii, filter off and on | cubed sphere, `839dd878` | 8 of 8 |
| Cartesian, key off, schemes 0, 1, 9, the same three kinds | base | 45 of 45 |
| Cubed sphere, key off, schemes 0, 1, 9, vapour | base | 5 of 5 |

## CPU suite

At `293c76c7f5818285b75785065aac6b9bdea37fe5`, Release, FP64, on a busy machine at low priority, in parts. 369 tests are registered. **Every test that can run here has a passing run on this commit. None failed; four ran over their time limits.**

- **In the suite (366):** 326 passed, 4 timed out, 27 skipped, 9 disabled. The last two counts are those of the base.
- **By hand, without a limit:** the 4 timeouts, and 3 tests known to exceed their limits under this load. All 7 pass.

| Test | In the suite | Without a limit | Seen before |
|---|---|---|---|
| `test_eb_sphere_slope` | over 150 s | passes, 414 s | same timeout on the base |
| `test_diffusion_cubed_sphere` | over 120 s | passes, 108 s | same timeout on the cloud branch |
| `test_bryan_balance_ic` | over 21 s | passes, 26 s | same timeout on the base |
| `test_acoustic_filter_rest_quiet` | over 900 s | passes, 903 s | 715 s on the base; the load was higher here |
| `test_eb_moist_gravity` | left out | passes, 349 s | timeout on the base |
| `test_axial_momentum_flux_form` | left out | passes, 3955 s | timeout on the base |
| `test_shallow_xy_decomp` | left out | passes, 2116 s, zero difference between block layouts | timeout on the base |

`test_gloo_invalid_interface`, which fails now and then on the base, passed. "Base" is `f199d42b16e0a493c9ec0e776355dfa60f2c8271`, the code of the base commit.

**Build.** 300 objects were copied from the cubed-sphere build after checking that its compile flags are the same. `vic_net_flux.cpp`, the only C++ source that differs, was compiled from the merge.

## Not covered

- Several blocks per panel, more than 40 steps, strong wind over many steps (#486), vertical Courant above 1 with clouds.
- FP32, the perturbation form and CUDA: refused. `vic-net-flux-fp32-cuda-list.md` lists what they need, and `vic-net-flux-fp32.md` describes the FP32 perturbation form that followed. CUDA runs since `vic-net-flux-cuda.md`.
- Settling, kinetics and Coriolis: refused.
