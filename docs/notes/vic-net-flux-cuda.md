# `vic-net-flux: donor` on CUDA, in FP32 and FP64

Branch `design-a-fp32-cuda`, from `design-a-fp32` at `e6332f19bc75ad1463558ce2f0615965bfe258fb`. P32 and P64 are the perturbation form (`dynamics/perturbation: true`) in FP32 and FP64. "Scale" is the largest density, density times sound speed, and energy of the state, as in `vic-net-flux-fp32.md`.

# Criteria

**This section was written and committed before any CUDA run of this work.** No Jupiter case and no contact case C1 to C7 is part of it.

A device adds and multiplies in another order than a CPU, so its results differ by round-off. The limits below allow for round-off and its growth, and nothing else.

| # | Check | Met if |
|---|---|---|
| 1 | CPU against CUDA, one step, same start, the code's own closure | P64 and FP64 without the perturbation form: 1e-11 of the scale. P32: 1e-5 |
| 2 | the same after 10 steps | FP64: 1e-10. P32: 1e-4 |
| 3 | 1 and 2 again with the closure on every moving face on both devices (test-only) | the same limits |
| 4 | Each stage on CUDA against the independent solve | the CPU's limits: 1e-11 in FP64, 1e-6 in P32 |
| 5 | Conservation on CUDA, 20 steps, outflow cut: every species and E + P | the CPU's limits: 1e-13 in FP64, 1e-6 in P32; lowest species share not below -1e-14 and -5e-7 |
| 6 | Rest on CUDA, 40 steps of 250 s from 5e-5 m/s noise, Cartesian and six panels | at most 1e-2 K and 1e-2 m/s, the CPU's limits; and the largest temperature change within 1e-3 K of the CPU's |
| 7 | One FP32 net flux for both cells, on CUDA | (a) each inner net transfer of species, energy and tangential momentum is an FP32 number in one array; (b) each cell's change is the difference of its two faces' numbers to 1e-12 of the scale |
| 8 | CPU results | the 141 comparison decks bitwise equal to the base; nothing in the CPU suite fails that passes on the base |
| 9 | No host read added | in a stage after the first, a CUDA run with `vic-net-flux: donor` reads no more numbers back to the host than the same run with the key off |

**Cases for 1 to 3:** every case of the FP32 tests on a Cartesian grid and on six panels (gas, ten species with clouds, heavy water cloud, cloud outflow cut), the second solve with the filter at cfl 1.5, and the saturation adjustment.

**What may break 1 and 2, stated beforehand.** The closure is a sharp switch, at 1e-14 in FP64 and 1e-6 in FP32. In `vic-net-flux-fp32.md` round-off alone moved one FP64 step by up to 1.8 K through this switch. If round-off differs between the devices, the switch can act on different faces. Check 3 separates the two causes: a case that misses 1 or 2 and meets 3 misses because of the switch, not the port. It still counts as missed.

# What was changed

Every item of the CUDA table in `vic-net-flux-fp32-cuda-list.md` is done, except graph capture (item 8), which stays refused.

- **The kernel** (`src/implicit/vic_net_flux_impl.h`) runs on both devices from one source. Its scratch is one buffer of the caller, and the donor sides already tried are kept as bits. No equation changed.
- **Dispatch** (`src/implicit/implicit_dispatch.{hpp,cpp,cu}`): one thread per column on CUDA, `parallel_for` on a CPU.
- **The stage** (`src/implicit/vic_net_flux.cpp`): the grid's factors, the wall terms and dz are read once per grid and kept. The counters are summed on the device.
- **Refusals:** a CUDA block is accepted. `execution: cuda-graph`, and `auto` with `execution-strict`, are still refused. Plain `auto` runs eager steps and gives the eager run's numbers bit for bit.
- **Not changed:** the closure defaults (FP64 1e-14, FP32 sharp 1e-6), the test-only ramp and always-on options, the species limiter's margin. The fallback for a face density that is not positive is not in this branch.

# Results

Library of `2417e449e0ab8762c1e5c3660fc37a1be7f2cef7`, built from source with CUDA for sm_61, PyTorch 2.10, GTX 1080 Ti. No library source changed after that commit.

## CPU against CUDA

Largest gap over the scale. **In each cell: the code's own closure / the closure on every moving face.** Bold misses the limit (1e-11 and 1e-10 in P64, 1e-5 and 1e-4 in P32).

| Case | P64, 1 step | P64, 10 steps | P32, 1 step | P32, 10 steps |
|---|---|---|---|---|
| Cartesian, gas, wind up | 6.1e-16 / 6.9e-16 | 2.8e-16 / 1.3e-15 | 2.3e-08 / 4.8e-08 | 3.4e-08 / 4.2e-08 |
| Cartesian, gas, strong noise | 1.3e-15 / 8.1e-16 | 6.6e-16 / 6.4e-16 | 1.3e-07 / 8.3e-08 | 1.7e-07 / 1.0e-07 |
| Cartesian, gas, jump as a departure | 5.7e-16 / 2.3e-16 | 4.2e-16 / 4.2e-16 | 5.7e-08 / 5.7e-08 | 1.7e-07 / 2.3e-07 |
| Cartesian, dry gas | 1.0e-15 / 1.0e-15 | 6.0e-16 / 6.0e-16 | 8.5e-08 / 8.5e-08 | 8.9e-08 / 8.9e-08 |
| Cartesian, ten species | 8.1e-16 / 2.1e-15 | 4.7e-16 / 1.6e-15 | 4.7e-08 / 4.1e-08 | 1.2e-07 / 8.3e-08 |
| Cartesian, heavy water cloud | 1.3e-15 / 7.2e-16 | 4.8e-16 / 8.3e-16 | 4.5e-08 / 1.3e-07 | 1.4e-07 / 1.6e-07 |
| Cartesian, cloud outflow cut | 6.8e-15 / 4.8e-15 | 1.9e-15 / 5.9e-16 | 1.8e-06 / 1.4e-06 | 7.2e-07 / 6.5e-07 |
| Cartesian, gas, strong noise, second solve | 3.0e-15 / 2.1e-15 | 3.0e-15 / 4.3e-15 | 3.0e-07 / 2.6e-07 | 2.6e-07 / 2.7e-07 |
| Cartesian, dry gas, second solve | 6.2e-15 / 6.2e-15 | 1.9e-15 / 1.9e-15 | 3.1e-07 / 3.1e-07 | 4.0e-07 / 4.0e-07 |
| Cartesian, ten species, second solve | 8.0e-16 / 1.4e-15 | 1.7e-15 / 2.6e-15 | 7.7e-08 / 6.2e-08 | **1.3e-04** / **2.8e-04** |
| Sphere, gas | 4.7e-15 / 4.2e-15 | 4.3e-15 / 4.7e-15 | 3.1e-07 / 3.1e-07 | 7.1e-06 / 2.9e-07 |
| Sphere, ten species, wind up | 6.9e-15 / 6.1e-15 | 1.6e-14 / 1.1e-14 | 1.0e-07 / 1.1e-07 | 2.4e-06 / 1.3e-05 |
| Sphere, heavy water cloud | 5.9e-15 / 3.4e-15 | 2.5e-14 / 1.0e-14 | 1.8e-07 / 1.4e-07 | 3.0e-06 / 1.3e-06 |
| Sphere, cloud outflow cut | 2.0e-14 / 2.5e-14 | **4.0e-06** / 3.7e-14 | **5.6e-04** / 4.7e-06 | **1.2e-04** / 1.3e-05 |
| Sphere, ten species, wind up, second solve | 6.0e-15 / 4.1e-15 | **1.2e-10** / 1.3e-11 | **7.7e-05** / **4.0e-04** | **1.7e-04** / **3.3e-04** |
| Sphere, saturation adjustment, second solve | 1.5e-14 / 1.5e-14 | 6.0e-11 / 4.8e-12 | 2.7e-08 / 3.2e-08 | 1.4e-06 / 7.8e-07 |

FP64 without the perturbation form, with the code's own closure (it has no other in this form). Cartesian, 20 cases: at most 4.5e-13 after one step and 1.4e-13 after ten, all met. Six panels:

| Case | FP64, 1 step | FP64, 10 steps |
|---|---|---|
| Sphere, gas, wind and noise | 4.7e-15 | **2.6e-09** |
| Sphere, ten species, wind up | 6.1e-15 | 1.9e-14 |
| Sphere, cloud outflow cut | 1.3e-14 | **3.0e-09** |
| Sphere, ten species, wind up, second solve | 4.4e-15 | **1.9e-10** |

These four sphere cases were added after the first runs, under the same limits.

In temperature, the largest gap is 0.25 K (P32, sphere, cloud outflow cut, one step). It is 2.3e-3 K with the closure on every moving face.

## Each criterion

| # | Result |
|---|---|
| 1 one step | FP64 and P64 **met** in every case. P32 **not met** in 2 of 16 cases: sphere, cloud outflow cut 5.6e-4; sphere, ten species with the second solve 7.7e-5 |
| 2 ten steps | FP64 without the perturbation form **not met** in 3 of 24, all on the sphere (2.6e-9, 3.0e-9, 1.9e-10). P64 **not met** in 2 of 16: 4.0e-6 and 1.2e-10, the same two cases as in 1. P32 **not met** in 3 of 16: these two (1.2e-4, 1.7e-4) and Cartesian, ten species with the second solve 1.3e-4 |
| 3 closure on every moving face | P64 **met** in every case. P32 **not met** in 2 of 16: ten species with the second solve, Cartesian (2.8e-4 after ten steps) and sphere (4.0e-4, 3.3e-4) |
| 4 each stage against the independent solve | **met**: P64 at most 9.7e-15; FP64 with the total state 3.6e-13 (outflow cut on the sphere); P32 at most 6.8e-7. The second solve on the sphere: 1.3e-15 in FP64 |
| 5 conservation, 20 steps | **met**: species at most 5.2e-16 in FP64 and 3.3e-8 in P32, E + P at most 2.5e-16 and 3.1e-9; lowest share -9.8e-21 and -2.6e-9. With clouds, on six panels, with the second solve and with the saturation adjustment |
| 6 rest, 40 x 250 s | **met**: at most 4.1e-7 K and 2.5e-6 m/s, the devices within 1e-8 K |
| 7 one FP32 net flux | **met**: (a) every inner net transfer is an FP32 number, in three cases with and without the second solve; (b) the cells' changes match the difference of the faces' numbers to 2.0e-17 of the scale |
| 8 CPU results | **met**: 141 of 141 decks bitwise equal; in the suite nothing fails that passes on the base |
| 9 host reads | **met**: none in a step, with the key on or off. Two reads added on purpose are counted |

## Why these cases miss

Every case that misses also misses with no CUDA in it: two CPU runs whose starts differ by one unit of round-off come out as far apart.

**Cloud outflow cut on the sphere: the closure's sharp switch.** With the closure on every moving face the gap falls from 4.0e-6 to 3.7e-14 in P64, and from 5.6e-4 to 4.7e-6 in P32. Moving the CPU's own start by one unit of round-off gives gaps of the same size with no CUDA in the comparison: 2.0e-7 to 5.0e-6 in P64 after two steps, 5.6e-4 to 7.5e-4 in P32 after one. In FP64 without the perturbation form, the CPU's own spread is 2.6e-9 for the gas case and 2.4e-9 to 1.9e-8 for the cloud outflow cut after ten steps, against 2.6e-9 and 3.0e-9 between the devices. *That the same switch causes these two is a hypothesis:* the always-on closure does not exist in this form.

**Ten species with the second solve: not the closure's switch.** What is known:

- One unit of round-off in the CPU's own start gives gaps of the same size: 1.4e-4 to 3.1e-4 (P32, Cartesian, ten steps), 2.7e-4 to 3.0e-4 (P32, sphere), 7.5e-11 to 1.2e-10 (P64, sphere). So the case amplifies round-off by itself, on either device.
- The gap appears within the first two steps, in the water vapour of the level where it falls from 0.15 to 0.009 of the scale, and does not grow after that.
- **It belongs to design A's second solve.** At a quarter of the step, so that the present scheme accepts it, the devices differ after ten steps by 2.7e-4 (P32) and 1.1e-9 (P64) with the key on, and by 9.7e-7 and 4.8e-14 with it off. Without the filter the key-on case meets every limit.
- **The cause is one rule of the filter.** A cell may give away at most `rho + d(rho_s)/y_s`, the least over its species (`src/hydro/acoustic_filter.h:85-103`). Only species with a share below 2.2e-16, FP64's round-off, are left out, in both precisions. At a cloud's edge, a cell that held none of a species can get a residue of it, with a share of 1e-18 to 1e-13. When a later first solve takes that residue away again, the rule holds the whole cell's exchange in the filter near zero. *Where the residue comes from is a hypothesis: rounding in the explicit fluxes at the sharp cloud edge.* An earlier version of this note said that design A's outflow cut drains the species; a later CPU check did not confirm that. In its flat P32 case, none of the 470 residues that appeared from exactly zero was in a cell cut in that stage. The cut often acts in the solve that removes a residue, but the P32 gap after ten steps is 3.1e-4 with the cut and without it.
- In a trial CPU library with 1e-6 in place of 2.2e-16, the same one-unit change gives at most 2.9e-7 after two and 1.3e-5 after ten steps in P32, and 5.0e-15 and 6.0e-14 in P64. In FP64 without the perturbation form it falls from 3.7e-10 to 1.9e-14 after ten steps. All are inside the limits.
- The species limiter's margin is not the cause: with a trial margin near zero the gaps are unchanged (1.7e-4 to 4.7e-4).

The filter is not changed here. 1e-6 was a test value, not a proposal: it decides which trace species may hold the filter back, in runs without design A too.

**Changed since, with the key on only:** the cutoff is 1e-6 in both precisions. The three ten-species cases with the second solve then meet every limit with the sharp switch, see `vic-net-flux-mean-and-cutoff.md`. Their separate bounds are gone from the test. The numbers in this note are those of the old cutoff.

The tests hold these cases to separate bounds (`KNOWN` in `tests/test_vic_net_flux_cuda.py`: 2e-3 in P32, 1e-5 to 1e-8 in P64 and FP64). **The bounds were set after the runs**, only so that a larger gap still fails. The cases count as missed.

## Tests, before and after

- New: `tests/test_vic_net_flux_cuda.py`, 11 tests. All eleven fail on the base built with CUDA and pass here.
- The seven existing files run on the device with `DEVICE=cuda` (`*_on_cuda` in ctest). On the base 116 of their 130 tests fail; the other 14 test refusals and settings that come first or need no such block. Here all pass. `test_refuses_cuda_block` became `test_refuses_other_devices`.

## Bitwise checks and the CPU suite

- **141 of 141 comparison decks are bitwise equal to the base** (30 and 45 Cartesian and 8 and 5 sphere decks in FP64, with the key on and off, and 53 FP32 decks), on a full CPU build.
- CPU suite: 373 tests registered. **337 pass, 27 skip themselves, 9 are disabled (most need CUDA)**, the base's own counts. Two of the 337 failed in the suite's run and pass in a run of their own:
  - `test_gloo_invalid_interface` fails by chance, as before: 2 of 5 repeats here and 1 of 5 with the base's build.
  - `test_shallow_xy_decomp` was cut off because a second copy of it was started in the same folder.
- `test_axial_momentum_flux_form`, `test_eb_moist_gravity` and `test_eb_sphere_slope` were run without their time limits, because the machine was busy.
- snapy's other CUDA tests in Python, 29 of them: all pass. The CUDA tests in C++ were not built.

# Choices for Cheng and Xi

1. **The closure's switch.** The sharp switch is what separates the devices in the sphere's cloud outflow cut, by up to 0.25 K in one P32 step. The ramp from 1e-6 to 1e-3 recommended in `vic-net-flux-fp32.md` was not run CPU against CUDA.
2. **The filter's rule for trace species.** *Decided since: 1e-6 with the key on, see `vic-net-flux-mean-and-cutoff.md`.* The Jupiter case has ten species, clouds and the second solve, so it can meet this. The choice is whether a trace species may hold back a whole cell, and below which share in FP32.
3. **The fallback for a face density that is not positive.** *Decided since: the mean of the two cells below 0.5 of the smaller one, see the same note.* When this note was written it was undecided and not in this branch.

# Not tested

Graph capture (refused); several devices, or several blocks per panel; a GPU of another architecture than sm_61; restart and output files; the ramp on CUDA; memory at the Jupiter case's size; speed, because the machine was shared; long runs; the Jupiter case and the contact cases C1 to C7.

