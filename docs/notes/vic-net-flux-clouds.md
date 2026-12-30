# `vic-net-flux: donor` with clouds

Base: `7c6c4151f24e34de0f196ce87bff03f2b14a2bbc` (code `f199d42b16e0a493c9ec0e776355dfa60f2c8271`). Code of this note: `5b16ba120288f0c4ed3fa5a37a8c9fb50c028de3`. CPU, FP64, Cartesian. Prototype for the #454 study; this branch is not a pull request. **The Jupiter case was not run, and no cloud result here is a score.**

## Answer

- **The present 3x3 solve is enough.** A cloud that moves with the gas is one more species with gas constant 0. Its row is eliminated exactly, like a vapour's.
- **The solver kernel is unchanged.** Only the refusal of condensates is lifted, and only for `donor`.
- **Settling and kinetics stay refused.** Tianhao's Jupiter runs have neither.

## What the Jupiter case carries

| Item | What is known | Source |
|---|---|---|
| Deck | `examples/jupiter_gcm.yaml`, 48 x 48 x 100 cells per panel, `implicit-scheme: 9`, FP32 with the perturbation key, HLLC, WENO5, RK3, limiter and redo on, CUDA | [#496](https://github.com/chengcli/snapy/issues/496) |
| Cloud processes | "Saturation adjustment only: no settling and no kinetics" | #496 |
| Gases | dry, H2O, NH3, H2S | the deck, `species` |
| Clouds | H2O(l), NH3(s), NH4SH(s) | the deck, `reactions`, type nucleation |
| Precipitate | H2O(l,p), NH3(s,p), NH4SH(s,p) are in the deck. Whether the runs kept these rows is **not stated**. No adjustment reaction makes them, so they would stay empty if they start empty | the deck; the starting state is **not stated** |
| How settling was turned off | **not stated.** The deck has a `sedimentation` block, which design A refuses. It must be removed | the deck |
| Driver | not public yet. `examples/run_hydro.cpp:153` registers kinetics, which design A refuses, so the driver must not | #496 |

snapy takes its species rows from the deck's reactions. With all reactions there are ten species, with the nucleation reactions alone seven. The tests use all ten.

So the clouds move with the gas in the explicit flux, in the column solve and in the filter's exchange. The adjustment changes vapour to cloud once per step, after the last stage. It is outside the solve, as in Cheng's note on the column solve.

## Equations

Notation as in the scheme 9 derivation. `L`, `R` are the cells below and above a face, `d` the net flux's donor, `dA` the explicit flux's. `A_n`, `A_t`, `G_A` are the explicit transfers of species n, horizontal momentum and energy over the full step dt, `L_*` the explicit increments, h = w2 dt with w2 = 1, 1/4, 2/3. `div q = (q_up - q_lo)/dz` over the inner faces. n runs over dry gas, vapours **and clouds**. Energies are without the constant offsets u0.

**Cell values**

```
rho   = sum_n rho_n                          clouds have mass
R_n   = 0 for a cloud                        and no pressure
p     = T sum_n R_n rho_n
k     = sum_n R_n rho_n / sum_n cv_n rho_n   clouds have heat capacity
Z     = sqrt((1 + k) p rho)                  sound impedance of the mixture, phases frozen
K     = (w^2 + v_y^2 + v_z^2)/2
H     = T sum_n (cv_n + R_n) rho_n / rho + K a cloud carries cv_n T, no p/rho
```

**Mass flux.** One net transfer F per face, clouds included:

```
A  = sum_n A_n
A1 = A if d = dA, else A rho_d / rho_dA
F  = A1 + h rho_d dS + (h/dt) A1 drho_d / rho_d
dS = (Z_L dw_L + Z_R dw_R + dp_L - dp_R)/(Z_L + Z_R)
dP = (Z_R dp_L + Z_L dp_R + Z_L Z_R (dw_L - dw_R))/(Z_L + Z_R)
F_n = y_n,f F      F_t = v_t,f F      G = H_f F
```

**Rule D for a cloud** is rule D for any species. *Keep* means d = dA and `|A| > 1e-10 h (Z_L + Z_R)`:

```
keep:                             y_n,f = A_n/A          H_f = G_A/A   v_t,f = A_t/A
reversed or almost no flux:       y_n,f = rho_n,d/rho_d  H_f = H_d     v_t,f = v_t,d
```

The test uses the total mass flux, so all species of a face switch together. Composition, heat and wind always come from the same place.

**The full system**

```
drho_n = L_n - div(y_n,f F - A_n)                                       every species
dm     = L_m - div(h dP + w_d (F - A1) + (h/dt) A1 dw_d) + h g drho     drho = sum_n drho_n
dm_t   = L_t - div(v_t,f F - A_t)
dE     = L_E - div(H_f F - G_A) + g mean(F - A) + W[drho - L_rho]
dp     = k (dE - w dm - sum_t v_t dm_t + K drho) + sum_n T (R_n - k cv_n) drho_n
```

- **Gravity work:** `g mean(F - A)` and the corrected potential energy's row W act on the total mass, so on the weight of the clouds too.
- **Pressure row:** for a cloud, `T (R_n - k cv_n)` becomes `-k cv_n T`. Bringing cloud into a cell at fixed energy cools the gas and lowers its pressure.

**Why 3x3.** `y_n,f`, `H_f` and `v_t,f` are fixed before the solve. The rows of `drho_n` and `dm_t` then contain only F, and go into the mass and pressure rows with no approximation. (drho, dm, dp) remain, for any number of clouds.

**Species limit,** per donor cell and species, clouds included, after the solve:

```
Q = max(0, rho_n + L_n + div A_n)     O = outflow of F_n / dz     theta = min(1, Q/O)
withheld q = (1 - theta) F_n leaves F_n and F, and takes with it
  q (cv_n T_d + R_n T_d + K_d) of energy,  q v_t,d,  q w_d
```

At fixed volume, withholding q changes the cell's temperature by about `-(q R_n T)/(sum_m cv_m rho_m)`. **For a cloud R_n = 0, so this direct effect is zero.** The withheld cloud still changes the mass flux and the weight.

**The filter's second solve replaces the first.** With C the filter's change, clouds included:

```
X1 = V(L; A)     X = V(L + C(X1); A)     stage result = X, not X1 + X
posted transfers = first solve's + (second's - first's)
```

A stays the explicit transfer, so Q counts a cell's cloud once.

**Saturation adjustment** runs after the last stage at fixed density and energy. The solve sees frozen phases: latent heat is not in k or Z, as without the key.

**Settling (derived only, not coded, refused).** With S_n the explicit settling transfer over dt:

```
a_n = A_n - S_n      use a_n, and the energy and momentum without settling's, for A, d, rule D and F
transfer = y_n,f F + S_n      L still contains S_n
```

Passing the sum `A_n + S_n` as the explicit flux would be wrong. Rule D would take the face's composition from rain that crosses the gas, and F would then rescale the rain. `HydroImpl` posts the settling flux before it hands the flux to the solve, so it would have to hand over the two parts. This follows the design text (`0910954f50e2e5050a5729560431cb4c04a921b9`, `PART2.md` line 654).

## Column checks, made before the code

The kernel header at the base, compiled alone and unchanged. Jupiter's ten species.

**Against a full solve.** Every species, three momenta, energy, pressure and every face flux are unknowns; nothing is eliminated. 200 random columns per row, 16 layers, wind up to about 300 m/s, half of the cloud cells empty. Largest relative difference of `drho_n, dm, dE, F_n, F_t, G`:

| Columns | Reversed / near-zero faces | Cuts: gas / cloud | Largest difference |
|---|---:|---:|---:|
| cloud up to 1e-2 | 1515 / 445 | 0 / 0 | 3.4e-13 |
| strong, cloud up to 0.1 per species | 1512 / 445 | 0 / 0 | 1.9e-13 |
| species limit acting | 1635 / 445 | 1686 / 4693 | 1.5e-13 |

- **Pressure row** against a complex-step derivative of the equation of state: 2.3e-14.
- **Conservation,** relative to the summed change: species 1.0e-16, clouds alone 2.2e-15, horizontal momentum 8.2e-17, E + P 1.5e-16.
- **Empty clouds** (ten rows against four): bitwise equal in 600 of 600 columns.

**At rest,** 40 steps of 250 s, g = -10, 48 layers, from 0 and 5e-5 m/s noise. Largest temperature change: 6.8e-9 K without cloud, 7.3e-9 K with 0.1 of cloud below. Speeds end below 1e-12 m/s.

**Moving contacts,** -40 m/s, 1.25 s steps, 25 s, 384 layers. Explicit stage of the base with the key off. Peak error of T in K; the explicit run uses 0.3125 s.

| Contact, below / above | g = -0.001 | g = -10 | explicit, g = -10 |
|---|---:|---:|---:|
| uniform air, cloud 0.01 / 0 | 0.0013 | 0.0017 | 0.0012 |
| uniform air, cloud 0.10 / 0 | 0.0158 | 0.0189 | 0.0133 |
| vapour 0.65 / 0.05, no cloud | 0.139 | 0.185 | 0.154 |
| the same, cloud 0.01 / 0 | 0.144 | 0.190 | 0.160 |
| the same, cloud 0.10 / 0 | 0.183 | 0.249 | 0.227 |
| vapour 0.02 / 0.002, cloud 0 / 0.002 (like Jupiter) | 0.0019 | 0.0024 | 0.0017 |

Conserved to 1.3e-15.

## Do clouds make the species limit's temperature error worse?

**At vertical Courant 0.8: no. At 1.0: sometimes, but through the gas it withholds, hardly through the cloud.**

Contact at +/- Courant c, 25 s steps, 768 layers, g = -0.001, steps 1 to 4, today's density term. Peak error of T in K, with the limit on every species, on the gases only, on the clouds only, and off:

| Contact | Courant | all | gases only | clouds only | off |
|---|---:|---:|---:|---:|---:|
| vapour 0.65 / 0.05, no cloud | -0.8 | 0.425 | 0.425 | - | 0.425 |
| vapour 0.65 / 0.05, no cloud | +0.8 | 0.768 | 0.768 | - | 0.768 |
| vapour 0.65 / 0.05, no cloud | -1.0 | 0.641 | 0.641 | - | 0.532 |
| vapour 0.65 / 0.05, no cloud | +1.0 | 1.958 | 1.958 | - | 1.436 |
| uniform air, cloud 0.10 / 0 | -0.8 | 0.081 | 0.081 | 0.081 | 0.081 |
| uniform air, cloud 0.10 / 0 | +0.8 | 0.104 | 0.104 | 0.104 | 0.104 |
| uniform air, cloud 0.10 / 0 | -1.0 | 0.095 | 0.095 | 0.095 | 0.095 |
| uniform air, cloud 0.10 / 0 | +1.0 | 0.136 | 0.136 | 0.136 | 0.136 |
| vapour 0.65 / 0.05, cloud 0.10 / 0 | -0.8 | 0.639 | 0.639 | 0.639 | 0.639 |
| vapour 0.65 / 0.05, cloud 0.10 / 0 | +0.8 | 1.370 | 1.370 | 1.370 | 1.370 |
| vapour 0.65 / 0.05, cloud 0.10 / 0 | -1.0 | 0.843 | 0.842 | 0.656 | 0.657 |
| vapour 0.65 / 0.05, cloud 0.10 / 0 | +1.0 | 2.318 | 2.321 | 2.328 | 2.329 |
| vapour 0.65 / 0.05, cloud 0 / 0.10 | -0.8 | 0.365 | 0.365 | 0.365 | 0.365 |
| vapour 0.65 / 0.05, cloud 0 / 0.10 | +0.8 | 0.634 | 0.634 | 0.634 | 0.634 |
| vapour 0.65 / 0.05, cloud 0 / 0.10 | -1.0 | 0.551 | 0.551 | 0.466 | 0.465 |
| vapour 0.65 / 0.05, cloud 0 / 0.10 | +1.0 | 1.736 | 1.803 | 1.014 | 0.974 |
| vapour 0.02 / 0.002, cloud 0 / 0.002 | -0.8 | 0.045 | 0.045 | 0.045 | 0.045 |
| vapour 0.02 / 0.002, cloud 0 / 0.002 | +0.8 | 0.057 | 0.057 | 0.057 | 0.057 |
| vapour 0.02 / 0.002, cloud 0 / 0.002 | -1.0 | 0.062 | 0.062 | 0.062 | 0.062 |
| vapour 0.02 / 0.002, cloud 0 / 0.002 | +1.0 | 0.077 | 0.077 | 0.077 | 0.077 |

- **At 0.8 the limit does not change these errors.** It cut nothing in the runs where cuts were counted; at 2.5 s steps its effect is at most 0.003 K. The error there, and its rise with a thick cloud (0.43 to 0.64 K down, 0.77 to 1.37 K up), is present with the limit off. *Hypothesis:* it is the known error of the density term; I did not test that with clouds.
- **At 1.0** the limit adds 0.11 K (down) and 0.52 K (up) without cloud. With cloud below it adds 0.19 and -0.01 K, with cloud above 0.09 and 0.76 K. Limiting only the clouds changes the 25 s results by at most 0.04 K.
- **At 2.5 s steps and Courant 1.0** limiting only the clouds changes the peak by up to 0.70 K, where the error is already 8 K.
- **With Jupiter-like amounts** all errors are at most 0.11 K, and the limit's part at most 0.04 K.
- Neither the density term nor the limit was changed.

## Code

| File | Change |
|---|---|
| `src/implicit/vic_net_flux.cpp` | condensates accepted with `donor`; still refused with `flux-recon` and `recon` |
| `docs/api/implicit.rst` | says so |
| `tests/test_vic_net_flux_clouds.py` | new, 8 tests |
| `tests/test_vic_net_flux.py` | condensates with the other two rules; sedimentation and chemistry refused on a cloud deck |
| `tests/test_vic_net_flux_solve.py` | the reference takes other species; its filter gains the documented floor for a vanishing share (below) |
| `tests/CMakeLists.txt` | the new test |

Nothing in the kernel, the geometry check or the cubed-sphere code is touched, so the branch should merge easily with `design-a-cubed-sphere`.

## Tests

"Before" is an install of the base code with the new test files.

| Check | Before | After |
|---|---|---|
| Solve against the equations written out again; schemes 1 and 9; 7 cloud cases, 3 stages each; limit 1e-11 | refused | at most 8.9e-15 |
| Filter's second solve at cfl 1.5, clouds in the exchange, schemes 1 and 9, one and two horizontal directions | refused | at most 3.3e-15; adding the first solve again would give 1.7e-2 or more |
| Rows of empty clouds against no rows, 5 steps, schemes 1 and 9, filter off and at cfl 1.5 | refused | bitwise equal |
| Schemes 1 and 9 with ten species | refused | bitwise equal |
| 20 steps with cut outflow: every species, horizontal momentum, E + P | refused | drift at most 2.5e-16; lowest fraction 0 |
| Clouds at rest, 40 x 250 s | refused | 3.5e-9 K |
| Cloud edge carried 1000 m | refused | 9.7e-4 K |
| Saturation adjustment, 20 steps, filter at cfl 1.5 | refused | water drift below 1e-16, E + P 1.3e-16, cloud forms |
| Condensates with `flux-recon` or `recon`; sedimentation; chemistry | general cloud refusal | each refused with its own message |
| Key off: 45 decks, 30 of them with clouds; schemes 0, 1, 9; filter off and at cfl 1.5 | reference | bitwise equal |
| Key on, gases only: 15 decks | reference | bitwise equal |

**A correction to the test reference.** The second solve first differed by 1.9e-4 in the third stage. The cause was the reference. snapy's filter does not let a species share below 2^-52 close a donor cell (`docs/user_guide/acoustic_filter.rst`), and the reference had no such floor. Sharp cloud edges reach such shares here. With the documented formula it agrees to 3.3e-15. The solve was not changed.

## Full CPU suite

At `5b16ba120288f0c4ed3fa5a37a8c9fb50c028de3`, Release build, on a busy machine at the lowest priority. 365 tests are registered. **Every one that ran has passed on this branch, but not all in a single run.**

- **In the suite (363 tests): 323 passed, 4 did not, 27 skipped, 9 disabled.**
- **Run by hand:** the two tests known to exceed their 1200 s limit under this load were left out of the suite and run without it. `test_axial_momentum_flux_form` passes in 3511 s and `test_shallow_xy_decomp` in 2072 s, with zero difference between block layouts.

The four, run again by hand without a time limit. "Base" is a build of `f199d42b16e0a493c9ec0e776355dfa60f2c8271`:

| Test | In the suite | Again, this branch | Again, base |
|---|---|---|---|
| `test_eb_sphere_slope` | over its 150 s | passes, 276 s | passes, 450 s |
| `test_eb_moist_gravity` | over its 300 s | passes, 236 s | not rerun; 576 s in the scheme 9 job |
| `test_diffusion_cubed_sphere` | over its 120 s | passes, 114 s | passes, 102 s |
| `test_gloo_invalid_interface` | failed | passes 2 of 3 | passes 1 of 3 |

The first two and the Gloo test also did not pass in the base's suite. `test_diffusion_cubed_sphere` is new to that list: it needs 102 to 114 s of its 120 s even alone. None of the four turns the net-flux key on.

**Build.** To save time, about 165 objects were copied from the scheme 9 build, after checking that their sources and compile flags are identical. The changed file was compiled from this commit.

## Open choices

None blocks the Jupiter case as #496 describes it.

1. **Settling.** Not needed for #496. If it is wanted later, I recommend the split above, on its own branch, with a falling-rain test.
2. **The density term and the species limit** are open for Cheng and Xi, as before. Clouds give no reason to decide them differently.

## What remains for the Jupiter case

- **The deck:** remove the `sedimentation` block; do not register kinetics in the driver; turn on the consistent-temperature closure with gate 0; `vic-net-flux: donor`.
- **The code:** the cubed sphere with its custom panel edges (branch `design-a-cubed-sphere`), FP32 with the perturbation form, and CUDA. All are still refused here.
- **Then** combine the two branches and run their tests together: a cloud on a sphere has not been tested.
- **Not tested:** vertical Courant above 1 with clouds, several blocks, #486's strong diagonal wind with clouds, long runs with the adjustment.
