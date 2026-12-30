# `vic-net-flux: donor`: the two-cell mean and the filter's trace-species cutoff

Two changes, one commit each, on `design-a-fp32-cuda` from `ddf79734b077e2c0b049e4d8be868fe072c26a0a`. Both act only with `integration/vic-net-flux` on. The closure keeps its sharp switch in both precisions. No Jupiter case and no contact case C1 to C7.

P32 and P64 are the perturbation form in FP32 and FP64.

## Criteria, written before the runs

The limits are those of the earlier notes, unchanged.

| # | Criterion | Met if |
|---|---|---|
| 1a | Regression test of the mean | contact sent up at 40 m/s from the reference jump, 384 layers: fails on the base (step rejected), passes with commit 1, FP32 and FP64 |
| 1b | Regression test of the cutoff | ten species, second solve, start moved by one unit of round-off: gap above the limit on the base, inside it with commit 2 (1e-5 / 1e-4 of the scale after 1 / 10 steps in FP32, 1e-11 / 1e-10 in FP64) |
| 2a | Key off, CPU | every key-off deck of the 141 bitwise equal to the base |
| 2b | Key on, CPU decks | commit 1: all 141 bitwise equal (none has a trigger). Commit 2: decks without the filter bitwise equal; decks with the key and the filter may change, each listed with its size |
| 2c | CUDA cases of the combined trial | key off: bitwise equal to the base. Key on without the filter: bitwise equal |
| 3a | Contact up, 384 layers, 800 s, FP32 and FP64 | every step accepted |
| 3b | the same, drift of every gas and E + P | below 1e-13 (FP64), 1e-6 (FP32) |
| 3c | the same, triggers | counted; all within 3 faces of the reference jump |
| 3d | Contact at rest | 0 triggers, FP32 and FP64 |
| 4 | Ten species, second solve, CPU against CUDA, flat and six panels, 1 / 10 steps | at most 1e-11 / 1e-10 (FP64 with and without the perturbation form), 1e-5 / 1e-4 (FP32). A miss does not block the push |
| 5 | CPU tests | no failure that the base does not have. A test whose own reference model states the old cutoff is updated to the new rule with its limit unchanged, and is listed |

# 1. A face takes the mean of its two cells

**Rule** (`HydroImpl::_close_perturbation_faces`, `kFaceMeanBelow = 0.5`):

- *Where:* the x1 faces of the perturbation form. The form without a reference column has no static jump that a contact can leave.
- *When:* on either side of the face the total density, formed in FP64, is below 0.5 of the smaller of its two cells' densities, or is not a number.
- *Value:* density and every species' partial density are the mean of the two cells', with one weight for all, in FP64. Both sides take it. The closure then acts as on any other face. Velocities and pressure stay as reconstructed.
- `hydro.icorr.net_flux_face_means` counts the replaced faces of the owned columns by x1 index since the start of the step.

**Why:** a face's density is the reference column's mean plus a reconstructed departure. Where a contact has left a jump of the reference column, the departure there is as large as the reference, and the sum can be near zero or negative. The step is then rejected.

## Results

Contact 0.8 to 0.05 sent up at 40 m/s from the reference column's jump, 384 layers, 5 s steps, 800 s, CPU:

| | Base | FP64 | FP32 |
|---|---|---|---|
| Steps accepted | rejected at step 26, both precisions | 160 of 160 | 160 of 160 |
| Faces replaced, first at step | none | 225, 20 | 225, 20 |
| Where | | all on the jump's own face | the same |
| Drift of the gases / of E + P | | 3.1e-16 / 1.9e-16 | 1.0e-9 / 7.2e-10 |
| Lowest density, kg/m3 / lowest share | | 0.0152 / 0.050 | 0.0152 / 0.050 |

- The largest temperature error is 6.5 K. The base reaches the same value before its rejection, so the mean does not make it. This run is not scored.
- At rest no face is replaced: 0 in 20 steps of 250 s from 5e-5 m/s noise, FP32 and FP64, three gases and ten species, with the contact in the reference column and as a departure from it.
- All 141 comparison decks, key on and off, are bitwise equal to the base with this change alone.

**Side effect, from the earlier trial:** the averaged vapour can be more than the upper cell holds, and snapy's species limiter then cuts it. The totals are kept.

## Tests of this change

In `tests/test_vic_net_flux_fp32.py`. On the base `test_upward_contact_on_a_fine_grid` fails because step 26 is rejected, and `test_contact_leaves_the_reference_jump` because a downward step is. `test_face_mean_is_one_value` and `test_no_face_mean_at_rest` fail there only because the counter does not exist. All four pass here.

# 2. The filter's cutoff for trace species

**Rule** (`src/hydro/acoustic_filter.h`): a species with a mass fraction below the cutoff does not hold back its cell's exchange in the acoustic filter. With the key on the cutoff is 1e-6, `kNetFluxTraceShareFP32` and `kNetFluxTraceShareFP64`. With the key off it stays 2.2e-16, `kTraceShare`. The rest of the rule is unchanged.

**The FP64 value is conditional.** A control run with 1e-12 in FP64 is under way. If it shows a visible difference, `kNetFluxTraceShareFP64` becomes 1e-12, a change of that one line in the library. The tests' FP64 reference has the same number in `TRACE` (`tests/test_vic_net_flux_solve.py`). The FP32 value does not depend on it.

## Results

One unit of round-off in the start state, ten species with clouds and the second solve, CPU. Largest gap, of the state's scale:

| Case | Steps | Limit | Base | Now |
|---|---|---|---|---|
| P32, flat | 10 | 1e-4 | **3.1e-4** | 7.4e-7 |
| P32, six panels | 1 | 1e-5 | **2.8e-4** | 1.6e-7 |
| P64, flat | 10 | 1e-10 | 1.3e-13 | 1.4e-15 |
| P64, six panels | 10 | 1e-10 | 7.5e-11 | 4.3e-14 |

CPU against CUDA, the same case, sharp closure:

| Case | 1 step | Limit | 10 steps | Limit |
|---|---|---|---|---|
| P32, flat | 7.7e-8 | 1e-5 | 8.0e-7 | 1e-4 |
| P32, six panels | 1.2e-7 | 1e-5 | 4.3e-6 | 1e-4 |
| P64, flat | 8.0e-16 | 1e-11 | 1.3e-15 | 1e-10 |
| P64, six panels | 6.0e-15 | 1e-11 | 2.7e-14 | 1e-10 |
| FP64 without the perturbation form, six panels | 3.9e-15 | 1e-11 | 1.7e-14 | 1e-10 |

**Every limit is met.** With the old cutoff these cases missed (`vic-net-flux-cuda.md`), so their separate bounds are removed from `tests/test_vic_net_flux_cuda.py`.

Bitwise, both changes together:

- **Key off:** all 103 CPU decks equal the base. So do the four CUDA cases, at a quarter of the step.
- **Key on, no filter:** the 22 CPU decks and the CUDA cloud outflow cut equal the base
- **Key on with the filter:** of the 16 CPU decks the four with ten species differ, by 1.0e-5 and 2.7e-5 of the largest value of the state, and so do the three ten-species CUDA cases. The filtered decks with three gases do not change

A cloud with a share below 1e-6 no longer limits its cell. Its own transfer is reduced so that it stays nonnegative.

# Tests

**New, before and after.**

| Test | Base | Now |
|---|---|---|
| `test_upward_contact_on_a_fine_grid` | step 26 rejected | passes |
| `test_contact_leaves_the_reference_jump` | step rejected | passes |
| `test_trace_species_do_not_amplify_rounding`, flat | 3.1e-4 in P32, limit 1e-4 | passes |
| the same on six panels | 2.8e-4 in P32, limit 1e-5 | passes |
| `test_second_solve` with clouds, FP64, reference at the new cutoff | 1.4e-11, limit 1e-11 | 2.5e-15 |
| `test_vic_net_flux_cuda.py` without the ten-species bounds | P32 1.3e-4 flat, 1.7e-4 on six panels; P64 1.2e-10; FP64 1.9e-10 | passes |

In P64 the two rounding tests pass on the base too. The FP64 evidence is the last two rows.

**A changed reference.** The tests' own model of the filter stated the old cutoff, so `test_second_solve` with clouds failed at first with the new one. The model also left out two things that did not show at 2.2e-16: dry gas takes over the mass that a trace species does not give, and the energy offset that moves is that of the full shares. With both in the model the gap is 2.5e-15 instead of 1.8e-11. The limit of 1e-11 is unchanged, and so is the filter.

**A property of the filter's rule to know about:** because of the second point, the energy offset of a withheld trace species leaves its cell although the species stays. The total energy is kept. It affects shares below the cutoff only, so it was at round-off before and is up to 1e-6 of the mass moved now. Not changed here.

**CPU suite,** 373 tests registered: 337 pass, 27 skip themselves, 9 are disabled. These are the base's counts, and there is no new failure. The net-flux tests were run again after the reference was corrected.

**CUDA:** the four `test_vic_net_flux_fp32.py` tests of the mean pass, and so do ten of the eleven tests of `test_vic_net_flux_cuda.py`. `test_no_host_read_added` failed: its control adds two reads on purpose, and the profiler sometimes loses one or both of the copies. The base loses them too, in 2 of 12 controls under the same load. Without added reads the count was 0 in every run, on both builds.

# Not tested

The 1e-12 control in FP64 (a separate run); graph capture; several blocks in a column; clouds that settle; a moving contact with replaced faces on the sphere; long runs; the Jupiter case and the contact cases C1 to C7.
