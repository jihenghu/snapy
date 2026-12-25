# Transport side of the widened #454 study: preparation notes

> **Input only.** The pass/fail rule for the explicit runs belongs to Xinyue. The cause, the fix and the literature for the explicit error belong to Sihe. Nothing here is a decision, and the rule in section 1 is only a suggestion.

Jiheng, 2026-12-25. **No solver was run for this file.** Code is read on main `5c9370f02d5034fec7521b1c0c0f11aec6ca56de` (live head checked, not moved). #454 is at `b495250d46ffa780a8ea830daa4243a84991971e` and changes only `src/implicit/implicit_hydro.*` among the solver sources, so its transport code is main's. Labels: *tested* (earlier runs, #494), *read* (code or paper), *formula* (interpolation formulas evaluated by a small script on a fixed profile, no time stepping), *hypothesis*.

## 1. Suggested pass/fail rule for the explicit separation runs (Xinyue decides)

**Explicit setting (read).** `integration/implicit-scheme: 0`. The parser then returns no solver (`src/implicit/implicit_hydro.cpp:91`), the module is only created when options exist (`src/hydro/hydro.cpp:195-197`), and the solve only runs when the module exists (`src/hydro/hydro_forward.cpp:1517`). Leave out the #454 key and the acoustic filter. Pass the step by hand; the deck's `cfl` then plays no part.

**Base.** Main at the SHA above, CPU, FP64, the gas and deck of the #494 script (H2/He/H2O, 348 K everywhere, WENO5, HLLC, RK3). Column-solve partners: `implicit-scheme: 1` on main, and #454 with the key on.

| | Moving contact | Contact at rest |
|---|---|---|
| Vapour | 0.65, 0.80, 0.90 over 0.05 | same |
| x1 gravity, m/s2 | 0, -1e-6, -1e-3, -10 | same |
| Wind | -40 and +40 m/s | 0, plus 5e-5 m/s noise |
| Column | 384 x 500 m, closed, 25 s; also 768 x 500 m, open ends, 250 s | 48 x 500 m, closed |
| Explicit step | 0.3125 s | 0.3125 s, sampled every 110 s for 40 intervals, 3 noise seeds |
| Column-solve step | 0.3125, 1.25, 12.5 s (12.5 s is advective CFL 1) | 40, 70, 110, 150, 200, 250 s; 12 seeds, 200 steps |

The 250 s run is needed because 25 s moves the contact by only two layers.

**Small enough step.** 0.3125 s is an acoustic CFL of 0.84 (sound 1303 m/s plus wind, 500 m). Repeat at 0.15625 and 0.078125 s. Accept a step when halving it changes the peak error by at most 2 % or 0.02 K, and growth by at most 0.002.

**Refinement.** 1000, 500, 250, 125 m, with the step proportional to the layer and the domain and end time fixed. The error *vanishes* if the peak falls by at least 1.5 times in each of the two finest halvings, and *persists* if it changes by less than 10 %. Also report the integral of |T - 348| over height, because a peak next to a jump can persist while the integral falls.

**Error reference.** T = 348 K. Pressure and composition: the starting profile moved with the wind. A balanced column carried bodily in uniform gravity is an exact solution away from the ends, so this holds at every gravity used. Error window: 8 km either side of the moving contact. At rest, subtract the unperturbed run, as before.

**Measured.** Peak temperature error; peak relative pressure error; growth per 110 s at rest (geometric mean of the last 20 intervals; last 100 steps for the column solve); vapour range; drift of mass, each species and energy; redo count.

**Decision.** X = explicit peak error at an accepted step. C = the column-solve peak **at the same step as X**. A larger column-solve step adds its own error, so the ratio would otherwise depend on the step chosen. Report the peaks at larger steps separately; what they add to C is a step-size effect of the column solve. At rest the explicit scheme cannot take 40-250 s steps, so compare growth over the same elapsed time (110 s) there.

| Outcome | Assigned to |
|---|---|
| X at most 0.1 K, C above 0.1 K | implicit coupling |
| X at least 0.8 C | transport/reconstruction |
| X at most 0.2 C | implicit coupling |
| X between 0.2 C and 0.8 C | shared: report X as transport and C - X as coupling; no single cause |
| Both at most 0.1 K | no error in this case |
| At rest: column grows, explicit does not | implicit coupling |
| At rest: both grow, and ln(growth) per 110 s of the explicit run is at least 0.8 of the column's | transport |
| At rest: both grow, smaller explicit share | shared |
| Void or inconclusive | step check fails; any redo; uniform-vapour control above 0.1 K; closed-column drift above 1e-12; growth between 1.005 and 1.02 |

At rest, *growth* means above 1.02 and *no growth* at most 1.005. Tiny gravity counts as equal to zero gravity only if peak errors agree within 1 %, and growth is on the same side of these limits.

**Reasons for the numbers.**
- 0.1 K (0.03 % of T): 1000 times the largest uniform-vapour error (below 0.0001 K), and 1/35 of the smallest known contact error.
- 0.03 % for pressure: the same relative size. Above it, the pressure is reported as disturbed.
- 0.8 / 0.2: leaves at most a fifth of the error to the other cause.
- 1.02 is the limit used in the earlier tests; 1.005 leaves a band for slow drift instead of forcing a verdict.
- 1e-12: 20 times the largest earlier drift (5e-14).
- Vapour outside its starting range by more than 0.001, or any species density below -1e-12 kg/m3, is flagged. WENO5 is not bound-preserving, so a flag does not decide the cause.

**Chosen knowing earlier results.** I knew the numbers below when I set the 0.1 K, 0.8/0.2 and 1.02 limits (0.65/0.05, -40 m/s, #454 key off, `b495250d46ffa780a8ea830daa4243a84991971e`, peak over 25 s).

| x1 gravity, m/s2 | Explicit, 0.3125 s | Column solve, 0.3125 s | Column solve, 1.25 s | Ratio at the same step |
|---|---|---|---|---|
| 0 | 3.5084 K | 4.4867 K | 8.955 K | 0.78 |
| -0.001 | 95.8674 K | 95.5400 K | 94.374 K | 1.00 |

At the same step the suggested rule reads *shared* at g = 0, just under the 0.8 limit, and *transport* at -0.001. Against the 1.25 s column solve the g = 0 ratio would be 0.39, which shows why the step must match. Those cases are therefore not blind tests. Not known: any explicit run at rest, 0.80 and 0.90 moving explicitly, any layer refinement with gravity, and the 250 s runs.

**Where 3.5 K and 95.9 K come from.** Both are in #494, "Ruled out": 3.51 and 95.9 K. They are my runs at `b495250d46ffa780a8ea830daa4243a84991971e`, key off, `implicit-scheme: 0`, 80 steps of 0.3125 s. The #494 script is the same contact, wind, column and error window, but on main with `implicit-scheme: 1` and 20 steps of 1.25 s. The script has no explicit option, so it does not reproduce these two figures as posted. Only one explicit step size was run, so 3.5 K has not been shown to be step-converged.

## 2. Literature (input for Sihe)

**Verdict: the general statement is supported, but it does not explain our contact as it stands.** Conservative schemes do disturb pressure at a moving contact between different gases. The papers I read add a condition: it does not happen when the temperature is the same on both sides. Our contact is 348 K on both sides.

| Source | What I read | What it says |
|---|---|---|
| Abgrall, *How to prevent pressure oscillations in multicomponent flow calculations: a quasi conservative approach*, [INRIA RR-2372, 1994](https://inria.hal.science/inria-00074304v1). Journal version: J. Comput. Phys. 125, 150-160 (1996), [doi](https://doi.org/10.1006/jcph.1996.0085), **not read** | Abstract, sections 1-3 (pp. 5-9) | Sec. 1: a conservative finite-volume step keeps the velocity but not the pressure, because the averaged gamma is not the one that would keep it. Sec. 2: density, momentum and energy keep the usual update; 1/kappa gets a non-conservative one, and mass fractions are recovered from it. Sec. 3: assumes that a stencil with one pressure and velocity gives face states with the same pressure and velocity |
| Johnson and Kercher, J. Comput. Phys. 423, 109826 (2020), [doi](https://doi.org/10.1016/j.jcp.2020.109826), read as [arXiv:2005.11376v2](https://arxiv.org/abs/2005.11376) | Abstract, sec. 1.1, sec. 4-4.1, appendix C | Appendix C: for a first-order conservative step, no pressure error if the temperature is continuous. Sec. 4.1: a constant-temperature species jump keeps pressure within 1e-7 atm. Sec. 1.1: schemes that give each variable its own weights lose this, because the variables no longer satisfy the gas law together |
| DeGrendele et al. (2025), [arXiv:2512.04450v1](https://arxiv.org/abs/2512.04450) | Abstract, sec. 1, part of the ideal-gas results | Fully conservative schemes that keep pressure uniform now exist. For ideal gas, the scheme of Fujiwara et al. and theirs hold pressure near 1e-12, and all schemes compared conserve energy |
| Ching, Johnson and Kercher (2025), [arXiv:2501.12532v1](https://arxiv.org/abs/2501.12532) | Abstract, sec. 1, remark 12 | Evolves pressure and restores total energy by a correction. Remark 12: with ordinary explicit Runge-Kutta, energy is not conserved exactly |
| Chamarthi (2026), [arXiv:2604.20036v2](https://arxiv.org/abs/2604.20036) | Abstract, sec. 1, the text around Fig. 2 | Reconstructing the conserved variables separately in physical space gives large pressure and velocity errors at interfaces |

**Gravity or well-balanced reconstruction.** I found no paper on a moving composition jump under a gravity-balanced reconstruction. That is the result of a limited search (Crossref and arXiv), not proof that none exists. I searched three open papers for composition, species and contacts and read only those passages: Varma and Chandrashekar, Comput. Fluids 181, 292-313 (2019), [arXiv:1803.04346](https://arxiv.org/abs/1803.04346), whose sec. 5.7 has a density jump under gravity that starts at rest, in one gas; [arXiv:2005.01811](https://arxiv.org/abs/2005.01811), which does not mention species; and Edelmann et al., [arXiv:2102.13111](https://arxiv.org/abs/2102.13111), whose passages on composition do not include such a test.

**Which remedies conserve total energy exactly?**
- *Yes:* consistent face states in a conservative scheme (Johnson and Kercher); the schemes of Fujiwara et al. and DeGrendele et al. (as reported in the latter). Abgrall's scheme also keeps the energy update conservative, but by my reading of sec. 2 it gives up exact conservation of each species' mass.
- *Only up to time-stepping error:* Ching et al. (2025).
- *No:* solving for pressure instead of energy (Karni's approach, as described in Abgrall sec. 1), and the double-flux method (Johnson and Kercher sec. 1.1).

**Could not open; bibliographic data checked on Crossref.**
- Karni, J. Comput. Phys. 112, 31-43 (1994), [doi](https://doi.org/10.1006/jcph.1994.1080)
- Abgrall (1996), journal version, as above
- Abgrall and Karni, J. Comput. Phys. 169, 594-623 (2001), [doi](https://doi.org/10.1006/jcph.2000.6685)
- Jenny, Mueller and Thomann, J. Comput. Phys. 132, 91-107 (1997), [doi](https://doi.org/10.1006/jcph.1996.5625). **The most useful one to get:** Johnson and Kercher credit it with the equal-temperature condition
- Shyue, J. Comput. Phys. 142, 208-242 (1998), [doi](https://doi.org/10.1006/jcph.1998.5930)
- Billet and Abgrall, Comput. Fluids 32, 1473-1495 (2003), [doi](https://doi.org/10.1016/S0045-7930(03)00004-5)
- Johnsen and Colonius, J. Comput. Phys. 219, 715-732 (2006), [doi](https://doi.org/10.1016/j.jcp.2006.04.018)
- Fujiwara, Tamaki and Kawai, J. Comput. Phys. 478, 111973 (2023), [doi](https://doi.org/10.1016/j.jcp.2023.111973)
- Terashima, Ly and Ihme, J. Comput. Phys. 524, 113701 (2024), [doi](https://doi.org/10.1016/j.jcp.2024.113701)

No abstract was available to me for these either, so nothing is claimed from them directly.

## 3. Causes by reading (input for Sihe)

**Shared background.**
- *Read:* HLLC takes the face energy from the face density, pressure and mass fractions (`src/riemann/riemann.cpp:340`). With equal pressure and velocity on both sides its flux is the plain upwind flux (`src/riemann/riemann_kernels.h:140-231`).
- *Formula:* for ideal gases with constant heat capacities, upwinding cell values at equal temperature keeps 348 K exactly (2e-13 K over 1000 random mixtures). So the error must enter through the face states or the column solve.

### (a) Zero gravity: "separate interpolation of density and vapour fraction"

- *Read:* density and mass fractions are interpolated by WENO5, row by row (`src/recon/reconstruct.cpp:239-243`: with `shock: true`, as in the #494 deck, this branch sends every row through the same WENO5 scheme; the branch at 248-256 runs only with `shock: false`), and each row computes its own nonlinear weights (`src/recon/recon_point.h:130-166`). Nothing ties the face density to the face mixture.
- *Formula:* a perfectly sharp jump gives a face error of about 1e-9 K. One partly mixed layer gives up to 23 K (0.65/0.05), 38 K (0.80) and 57 K (0.90). This agrees with the tested first-step error of 0.0001 K in the explicit run, which later grows to 3.51 K.
- *Hypothesis:* this mismatch is the 3.5 K explicit error. It does not cover the whole column-solve error. *Tested:* with first-order reconstruction (`dc`), which has no such mismatch, the column solve still gives 4.72 K at 1.25 s, so a coupling part remains.
- **Smallest run, no code change:** explicit, g = 0, -40 m/s, 0.65/0.05, 0.3125 s, 80 steps, `vertical: {type: dc}`. *Consistent* if the peak is at most 0.01 K; *refuted* if it is 1 K or more. `dc` also changes the numerical mixing, so confirmation needs a second run: WENO5 with the face density computed from interpolated pressure, temperature and mass fractions (private switch). *Confirmed* at 0.1 K or less.

### (b) With gravity: "nearly linear face density beside a sharp face vapour fraction"

- *Read:* any nonzero x1 gravity turns the balanced path on (`src/hydro/hydro_forward.cpp:626-627`). Inside the column, the cell density reference is reference pressure times the cell's own density/pressure ratio (`src/hydro/hydro_ref_x1_impl.h:107-114, 259`), so the difference left for WENO5 is close to zero, even at the jump. The face density is therefore almost all reference: a linear five-point (`cp5`) value if it lies between the two cells (`src/recon/x1_reference.cpp:203-228`), otherwise the mean density/pressure ratio of the two cells (`hydro_ref_x1_impl.h:249-260`). It is added back at `src/recon/well_balanced_x1.cpp:199-200`. Mass fractions still use WENO5.
- *Tested*, at `b495250d46ffa780a8ea830daa4243a84991971e` with the diagnostic switch printed in #494, 0.65/0.05, -40 m/s, g = -0.001 m/s2, peak over 25 s:

| Solver, step, #454 key | Unmodified | Density reference off | Pressure reference off |
|---|---|---|---|
| Column solve (`implicit-scheme: 1`), 1.25 s x 20, key on | 94.3249 K | 9.8665 K | 94.2949 K |
| Column solve, 1.25 s x 20, key off | 94.3737 K | 8.9784 K | 94.3465 K |
| Column solve, 0.3125 s x 80, key off | 95.5400 K | 4.4733 K | not run |
| Explicit (`implicit-scheme: 0`), 0.3125 s x 80, key off | 95.8674 K | 3.5084 K | not run |

  The "94.3 to 9.87 K" quoted elsewhere is the first row: column solve, 1.25 s, key on. In the explicit scheme the density reference accounts for all of the increase over g = 0 (3.5084 K). The size of gravity hardly matters, which fits a path that is switched on rather than a force.
- *Formula:* at the sharp 0.65/0.05 jump, the light-side face, which is upwind at -40 m/s, comes out 113 K too cold. For 0.80 and 0.90 it is 161 and 201 K.
- *Hypothesis:* too much mass crosses the face for the energy it carries, and that cools or heats the layers. The formula value is a face error, not a prediction of the 94 K peak. At +40 m/s the face error is +97 K, but the tested peak is only 34.4 K; I have not explained that.
- **Smallest run:** explicit, g = -0.001, -40 m/s, 0.3125 s, 80 steps, pressure reference kept, face density computed from face pressure, temperature and mass fractions (private switch). *Confirmed* if the peak is at most 1.1 times the g = 0 value with the same switch, or at most 0.1 K; *refuted* if at least half of the 92 K excess stays. A run without code changes helps first: `dc`, explicit, g = 0 against -0.001. The hypothesis predicts about zero against tens of kelvin, because the reference then uses the two-cell mean.

## 4. Candidate fixes and growth at rest (all hypotheses, none proposed)

| Candidate | Formula check: worst face error, one mixed layer | Conserves mass, species, energy | Risk of growth at rest |
|---|---|---|---|
| Interpolate p, T and mass fractions; compute face density | 2e-13 K | Yes, flux form is kept | **g = 0:** probably no change from 1.47 / 5.22, since the sharp-jump faces are already consistent. **With gravity: high** |
| Interpolate density and partial densities (as #455 does without gravity) | 2e-4 K for this two-gas profile; not exact in general | Yes | Same as above |
| Drop the density reference, keep the pressure reference | Leaves the mismatch in (a) | Yes | **Tested:** growth returns, 1.50 / 8.50 per 110 s step |

The main warning is this: the averaged face density that causes the 94 K error is also what stops growth at rest with gravity. Any fix that restores consistent face states probably removes that protection. So a transport fix for (b) would need the implicit fix from part 2 with it, and must pass the at-rest test at 0.80 and 0.90 before anyone relies on it.

## 5. Not checked

- No solver run, build or code change. Face temperatures inside snapy are still unmeasured; the formula values are my own evaluation of the interpolation formulas.
- Karni (1994) and the other papers in the list above.
- Cloud species, temperature jumps, other Riemann solvers, stretched layers, FP32, CUDA, several columns. A contact with *different* temperatures would add the classic Abgrall/Karni error, and none of our cases tests that.
- Cost of the explicit at-rest runs: 14,080 steps each. Time one before starting the set.
