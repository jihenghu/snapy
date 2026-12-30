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
