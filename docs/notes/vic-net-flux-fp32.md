# `vic-net-flux: donor` in FP32 with the perturbation form

Branch `design-a-fp32`, from `design-a-combined` at `aaf89fe2020710a5414498218bc02ee8c43a8fd6` (code `293c76c7f5818285b75785065aac6b9bdea37fe5`). CPU only. FP32 means `dynamics/precision: float32` with `dynamics/perturbation: true`.

This part, with the pass limits, was written before any run.

## Perturbations and totals

`ref` is the FP64 reference column of `dynamics/reference-column`. A prime is a departure from it.

| Quantity | Form | Type | Formed in |
|---|---|---|---|
| Stored state: dry density, species, energy | departure | FP32 | `finalize_initialization`, from FP64 totals |
| Stored momentum | total | FP32 | the same |
| Primitives `w`: density, velocity, p, mass fractions | total | FP32 | the EOS, at the start of a stage |
| Cell `rho'`, `p'` | departure | FP32 | `IdealMoistImpl::perturbations` |
| x1 face `u`, `p'`, mass fractions | total, departure, total | FP32 | reconstruction |
| **x1 closure: cell and face p, density, T; cell mass fractions** | **total** | **FP64** | `HydroImpl::_close_perturbation_faces`, only there |
| x1 face density given to the Riemann solver | total | FP32 | rounded once from the closure's FP64 value |
| Explicit x1 transfers | total mass, enthalpy, tangential momentum | FP32, then FP64 | `set_explicit_x1` widens them before the step and the energy offsets enter |
| Explicit increment | change in one step | FP32, then FP64 | `_solve_increment` |
| Column solve: coefficients, matrix, net transfers, solved increment | totals and changes | FP64 | `forward_net_flux_` |
| Solved increment added to the state | change | FP32 | `_solve_increment`, rounded once |

## Provisional choices

Open to objection by Cheng and Xi. Each is in one place.

| Choice | Where |
|---|---|
| The closure takes FP64 totals and is today's closure | `HydroImpl::_close_perturbation_faces` |
| The solve is FP64: `implicit-precision: auto` means `float64` | `MeshBlockImpl::_reset_policy` |
| The closure's threshold is still 1e-14; no FP32 value is settled | `ReconstructOptions::test_only_closure_threshold`, no deck key |
| Rule D's almost-no-flux limit is still 1e-10 | `vic_net_flux_impl.h`, not touched |

## Pass limits, set before the runs

"Scale" is the largest density, density times sound speed, and energy of the state. P32 and P64 are the perturbation form in FP32 and FP64.

| Check | Limit |
|---|---|
| P64, each stage against the independent solve | 1e-11 of the scale |
| P32, each stage against the independent solve from the same explicit input | 1e-6 of the scale |
| P32 against P64, one step | 1e-5 of the scale |
| P32 against P64, 10 steps | 1e-4 of the scale |
| P32 at rest, 40 steps of 250 s from 5e-5 m/s noise | temperature 1e-2 K, wind 1e-2 m/s |
| P32 mass of every species and E + P, 20 steps, with outflow cut | 1e-6 of the total |
| P64, the same | 1e-13 |
| P32 lowest species share | not below -5e-7 |
| Sphere, second solve at cfl 1.5, P32: horizontal momentum against X2 + S(N2) | 5 % of the largest metric source S; without S, and with the first solve's S, more than 20 % |
| Schemes 1 and 9 in P32 | bitwise equal |
| FP64 decks, key on and off, and FP32 decks with the key off, against `293c76c7` | bitwise equal |
