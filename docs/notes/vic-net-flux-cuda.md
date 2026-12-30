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
