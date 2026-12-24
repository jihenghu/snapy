# Support for the negative-tracer check in #488

**CPU only, at `ffd87671c867ca73f32f9374ab3e853e90835477`. Nothing was run on CUDA.** Runs on main are marked as such.

Rule: reject if min(scalar_r) < -1e-2 M, with M the tracer's largest value over the whole domain at the start of the step. The rule was applied outside the source, to accepted final states; the check itself did not exist yet.

## Threshold

| set | accepted runs | rejected by the rule | closest margin, min(scalar_r)/M |
|---|---:|---:|---|
| 340-run scan | 318 | 0 | +3.02e-4 (upper half high, +200 Pa, 5215 s) |
| wider search, 256 level patterns | 53 flows | 1 flow (14 patterns) | rejected: -3.08e-2 to -1.245; worst passing +7.4e-5 |
| wider search, random tracers | 53 flows | 0 | all positive |
| +300 Pa, 3500 s, tracer high on levels 0, 5, 6, 7 (float32) | 1 | 1 | rejected: -1.245 |
| the same (float64) | 1 | 1 | rejected: -1.245 |
| Linfeng's +150 Pa, 7000 s: case A of #489 (float32) | 1 | 0 | -2.653e-4 |
| Linfeng's +100 Pa, 7000 s: case B of #489 (float64) | 1 | 0 | -6.343e-5 |

The 14 patterns are in the +300 Pa, 3500 s flow. All have levels 5-7 high and level 4 low.
The 340-run values come from the saved scan log (M = 1.001); the others were rerun.

## Existing test that the rule will hit

`test_flux_positivity_cubedsphere_cov_off` (`tests/test_flux_positivity_cubedsphere.py --flux-covariance 0`). Its unlimited base arm asserts `check_redo == 0` (line 99). From cycle 4, 37 of its 40 accepted steps have the second tracer ("complement") below -1e-2 M; the lowest is -0.0482, at cycle 38, with M = 1.0. The arm with the limiter has none.
The minimum that the test prints is for the first tracer ("hat") only: -1.5e-10 in the base arm.
With `integration.redo: false` in the base arm only, the arm runs and prints the same numbers (checked in a local copy).

**Settled on 2026-12-24:** Xi agreed to `integration.redo: false` in the unlimited base arm only. The 1e-2 stays unchanged.

## M <= 0

**Correction.** An earlier version of this note said that no accepted step in the suite had a domain-wide starting maximum at or below zero, and that eight test commands had it in single blocks only. That is right for seven of them. In `test_eb_moist.py` the whole domain has M = 0.

Eight test commands have a block whose starting maximum is at or below zero. In every such row it is exactly 0.

| # | command | accepted steps | steps with a zero block | smallest domain-wide M in those steps |
|---:|---|---:|---:|---:|
| 1 | `test_flux_positivity_cubedsphere.py` | 80 | 10 | 1.0 |
| 2 | `test_flux_positivity_cubedsphere.py --flux-covariance 0` | 80 | 17 | 1.0 |
| 3 | `test_flux_positivity_cubedsphere.py --flux-covariance 1` | 80 | 10 | 1.0 |
| 4 | `test_flux_positivity_cubedsphere_moist.py` | 80 | 12 | 1.0 |
| 5 | `test_eb_sphere_transport.release` | 90 | 4 | 0.17 |
| 6 | `test_eb_sphere_transport.release --gtest_filter=SphereEmbeddedTransport.owner_graph_agrees_after_panel_subdivision` (run by `test_eb_sphere_decomp`) | 2 on one process, 1 on two | 2 and 1 | 0.17 |
| 7 | `test_eb_sphere_rotation.release` | 3 | 3 | 0.17 |
| 8 | `test_eb_moist.py` | 4 calls of `check_redo` | 2 | **0: the whole domain** |

- **Commands 1 to 7:** M must be reduced over all blocks and ranks. In the two-process run of command 6, each rank has one zero block of three.
- **Command 8:** `test_partial_and_fully_covered_blocks` uses one block per case. In the fully covered case every cell is inside the embedded boundary and the tracer is 0 everywhere, so M = 0. The skip for M <= 0 applies here. With M = 0 and a final minimum of 0, the strict `<` would also accept it.
- **NaN in command 8:** the test then sets the density of the covered cells to NaN and calls `check_redo` again, which must return 0. The final minimum of `scalar_r` over the block is NaN in both of those calls. A check written so that NaN counts as below the limit would reject them, so covered cells should have no vote.

**How this was read.** The log has one row per block and tracer for each accepted step, but no mark where one mesh ends. For commands 5 to 8 I assigned rows to meshes from their order and the block counts in the test source.

**Not covered:** the 27 skipped tests, tests that never call `check_redo`, and later steps of eight tests that failed only with the logging library loaded: `test_netcdf_cubed_lonlat`, `test_straka`, `test_restart_multiblock`, `test_restart_dt_change`, `test_restart_output_schedule`, `test_restart_key_collision`, `test_restart_inplace_reorder`, `test_netcdf_axis_attrs`. They pass without it.

## Retry

- `src/mesh/meshblock_redo.cpp:60` adds one to `current_redo`; `src/mesh/meshblock_advance.cpp:81` then returns 2^-current_redo x cfl x limit.
- Default budget 5 retries: pyharp 2.9.0 `integrator.hpp:58`. The sixth rejection returns -1 (`meshblock_redo.cpp:61-66`, `:88-94`).
- Restored: registers and meters (69-72), hydro_u and scalar_s (73-74, `state_store.hpp:64-67`), split sources (75), active set (76-79), hydro_w (80), scalar_r (81-83), limiter marks (87).
- Accepted step: `current_redo = 0` (99).

| dt (s) | float32 lowest scalar_r, level | float64 | rule |
|---:|---|---|---|
| 3500 | -1.24615, 6 | -1.24599, 6 | reject |
| 1840.53 (half the deck's own 3681.06) | +9.99998e-4, 3 | +9.99998e-4, 3 | accept |
| 1750 | +9.99998e-4, 3 | +9.99998e-4, 3 | accept |
| 875 | +1.00000e-3, 3 | +1.00000e-3, 3 | accept |

Further halvings to 109.375 s also end with no negative tracer, in both precisions.

float64 between 3400 and 2000 s: no negative tracer at any of ten steps.
On main `1c65bf95` the clamp rejects 3500 s; max_time_step goes from 3681.06 to 1840.53 and the retry is accepted (CPU, float32).

## Cause

See `issue489-part3.md`, also posted at https://github.com/chengcli/snapy/issues/489#issuecomment-8048131453
