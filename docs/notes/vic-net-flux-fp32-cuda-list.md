# `vic-net-flux: donor`: what FP32 with the perturbation form, and then CUDA, would change

**Both parts have been done since:** `vic-net-flux-fp32.md` and `vic-net-flux-cuda.md`. The list below is kept as it was written.

From reading the code at `293c76c7f5818285b75785065aac6b9bdea37fe5` only. **Nothing here was coded, built or run.** Line numbers are at that commit. Points marked *hypothesis* need a test.

"FP32" means `dynamics/precision: float32` with `dynamics/perturbation: true`, the form of the Jupiter case in #496: state, primitives and fluxes are stored in FP32 as departures from an FP64 reference column.

## Summary

- **The column solve itself needs little for FP32.** `HydroImpl::_solve_increment` can already hand an FP64 increment to a solve inside an FP32 stage. Kept in FP64, the kernel stays as it is.
- **The large FP32 item is outside the solve:** design A requires the consistent-temperature closure, and the closure has no perturbation form. Its equations have to be chosen first.
- **CUDA is mostly mechanical:** a device kernel without `std::vector`, and no host reads. The memory for each column is the main thing to plan.

## FP32 with the perturbation form

### Must change

| # | Where | What |
|---|---|---|
| 1 | `src/hydro/hydro.cpp:67-70`, `:78-80` | refuse the closure with `perturbation` and with FP32. Design A requires the closure (`src/implicit/vic_net_flux.cpp:202`), so the two rules exclude each other today |
| 2 | `src/hydro/hydro_forward.cpp:656-700` | the perturbation faces: `rho'`, `u`, `p'` are reconstructed here and no closure is called. The closure's perturbation form goes here |
| 3 | `src/recon/reconstruct.cpp:350`, `:370`, `:379` | `consistent_faces` takes the cell and face temperature from total pressure and total density, and acts where a species differs by more than 1e-14. The perturbation faces hold `p'`, and 1e-14 is far below FP32 round-off, so the closure would act almost everywhere |
| 4 | `src/recon/well_balanced_x1.cpp:243` | skips the closure for narrowed input and for the split path. Only needed if a non-perturbation FP32 form is wanted too |
| 5 | `src/implicit/vic_net_flux.cpp:108-114` | lifts the refusals of FP32, `perturbation` and `anomaly`, for the tested combination only |
| 6 | `src/implicit/vic_net_flux.cpp:110` with `src/mesh/precision_policy.hpp:45-49` | `implicit-precision: auto` means an FP32 solve in an FP32 block, and `src/hydro/hydro.cpp:650-654` refuses that on the sphere. Require `float64`, or make `auto` mean FP64 for design A |
| 7 | `src/implicit/vic_net_flux.cpp:223`, `:279-287` | the kept explicit transfers are FP32. The kernel reads them through `data_ptr<double>` (`:417`), so they must be converted to FP64. Do it **before** multiplying by dt and taking out the energy offsets, which are large for clouds |
| 8 | `src/implicit/vic_net_flux.cpp:238-240` | the check that `w` and `du` are FP64. It already passes when item 6 gives an FP64 solve, because `hydro.cpp:656` and `:674` convert both. The message should say so |
| 9 | `tests/test_vic_net_flux.py`, `test_vic_net_flux_sphere.py`, `test_vic_net_flux_sphere_clouds.py` | the FP32 and perturbation refusals become tests of the accepted combination, and the references need an FP32 tolerance |

### Must be checked, may need no change

| Where | Why |
|---|---|
| `src/implicit/vic_net_flux_impl.h:139`, `:145`, `:326-327` | the solve adds the explicit transfers back to the explicit increment. In FP32 the increment was rounded separately, so the two no longer cancel to 1e-16. An emptied cell can then look slightly short. *Hypothesis:* the error stays at FP32 round-off of the density |
| `src/implicit/vic_net_flux_impl.h:157` | "almost no flux" is `1e-10 h (Z_L + Z_R)`. At rest, FP32 noise in the mass flux can exceed this, so rule D would keep a ratio of two noise values, `G_A / A`. *Hypothesis:* a limit near 1e-6 is needed |
| `src/implicit/vic_net_flux_impl.h:241-247` | the solve's wall is `dp* = dp -/+ Z dw`. The perturbation walls continue `rho'` linearly and `p'` hydrostatically (`hydro_forward.cpp:663-692`). Rest at the walls must be tested again |
| `src/implicit/vic_net_flux.cpp:502-507`, `:522-533` with `src/hydro/flux_register.cpp:569` | the FP64 transfers are added to an FP32 register, so the reported flux and the state agree to FP32 only |
| `src/hydro/hydro.cpp:626-630` | the metric source of the second solve is a difference of two FP32 transfers |

### Needs no change, by reading

- **Pressure force on the sphere.** `GnomonicEquiangleImpl::forward_perturbation` books the departure `p'` as a plain gradient, the form the kernel uses.
- **Gravity work on the sphere.** The perturbation path uses `gravity_work_from_face_mass` (`src/hydro/gravity_work.hpp:17-29`), which is algebraically the kernel's `lift`.
- **The coefficients.** `w` holds totals, so `T`, `Z`, `H` and the shares are formed as now.
- **The energy split** (`src/hydro/hydro.cpp:339-342`) is off on the cubed sphere and with species.

## CUDA, after FP32

| # | Where | What |
|---|---|---|
| 1 | `src/implicit/vic_net_flux_impl.h:57-64`, `:78-90`, `:305` | `NetFluxWork` is `std::vector`s that are resized and grown. Replace by one preallocated buffer with a fixed stride per column |
| 2 | `src/implicit/vic_net_flux_impl.h:72-73` | mark the kernel `DISPATCH_MACRO`. `ForwardSweep` already is (`forward_sweep_impl.h:68`) |
| 3 | `src/implicit/vic_net_flux.cpp:421-449` | the `at::parallel_for` loop becomes a dispatched kernel, declared in `implicit_dispatch.hpp` and registered in `implicit_dispatch.cpp` and `implicit_dispatch.cu`, one thread per column like `CudaColumns::columns` |
| 4 | `src/implicit/vic_net_flux.cpp:398`, `:444-447`, `:468-471` | the `std::atomic` counters and the host read of `_nf_stats` become per-column outputs reduced on the device |
| 5 | `src/implicit/vic_net_flux.cpp:370-371`, `:409` | host reads of the wall work factors and of dz at every solve. Cache them per grid |
| 6 | `src/implicit/vic_net_flux.cpp:361`, `:376`, `:397` | buffers created on the CPU |
| 7 | `src/implicit/vic_net_flux.cpp:96`, `:235`; `src/mesh/meshblock.cpp:60-66`, `:88` | the CUDA refusals |
| 8 | `src/implicit/vic_net_flux.cpp:75-80`, `:244`; `src/mesh/stage_executor.cpp:662` | graph capture and a device dt. They can stay refused in a first CUDA version, which then runs eagerly |
| 9 | tests | CPU against CUDA for every case of the four solve tests, and `test_refuses_cuda_block` changed |

**Memory, by arithmetic.** For #496's grid (48 x 48 columns on 6 panels = 13,824 columns, 100 layers, ten species) the scratch is about 7,700 doubles a column: 62 kB each, 0.85 GB for all panels on one device. The donor-side history adds 29 x 101 integers a column, 0.16 GB, or about 5 MB as single bits.

## Choices for Cheng and Xi

1. **The closure's perturbation form.** Options: (a) reconstruct T and set the face's total density from `p_ref + p'` and T; (b) reconstruct a temperature departure from the reference column; (c) form total pressure and density at the faces in FP64 and use today's closure. *My proposal: (c) first,* because it keeps the tested closure, with (a) if (c) is too slow. Rest must be shown again in each case.
2. **When the closure acts in FP32.** Today any species difference above 1e-14. Proposal: a limit tied to FP32 round-off, chosen by a test at rest and one with a moving contact.
3. **The precision of the solve.** Proposal: FP64 inside the FP32 stage, on CPU and CUDA. An FP32 solve would need its own study and has no FP64 retry (`src/implicit/implicit_hydro.cpp:381`).
4. **The "almost no flux" limit of rule D in FP32.** This is part of rule D, so I would not change it without their word.
5. **Coriolis.** `examples/jupiter_gcm.yaml` has none. If Tianhao's run has it, design A refuses it today.

The density term in the mass flux and the species limit stay open as before. Neither FP32 nor CUDA needs them decided first, but a later change would mean testing both again.
