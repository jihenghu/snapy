# Design A on the cubed sphere: derivation and column checks

2026-12-29. Derivation and small column checks, written before the code. What was then built and how it was tested is in `vic-net-flux-cubed-sphere.md`. This is the note with SHA-256 `cad64a887372808bc2ba14226f81b7007986209433adb6a0c5f7ede4de20da89`, less its work estimate and its list of scratch scripts. Code read: jihenghu/snapy `design-a-scheme9` at `7c6c4151f24e34de0f196ce87bff03f2b14a2bbc` (code commit `f199d42b16e0a493c9ec0e776355dfa60f2c8271`), confirmed with `git ls-remote`. `canoe246-prototype` is still at `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`.

All line numbers are at `7c6c4151`, under `src/`. KER = `implicit/vic_net_flux_impl.h`, VNF = `implicit/vic_net_flux.cpp`, IMP = `implicit/implicit_hydro.cpp`, ASM = `implicit/vic_assemble_impl.h`, GNO = `coord/gnomonic_equiangle.cpp`, FWD = `hydro/hydro_forward.cpp`, HYD = `hydro/hydro.cpp`.

## 1. Answer

**Yes, the 3x3 solve is enough on the cubed sphere. No 5x5 matrix is needed.** It is not enough to remove the refusal: the kernel needs the grid's areas and volumes, and the code around it needs a change of frame and a fix to the filter's second solve.

- **The horizontal rows still drop out exactly.** The angle between the two horizontal axes does not change with height, so one orthonormal frame serves a whole column. Against an independent 5x5 solve in covariant components, the largest relative difference is **7.3e-13** over 2520 random columns.
- **On a Cartesian grid nothing changes:** the kernel with the geometry added is bitwise the present kernel in 600 of 600 columns.
- **One thing would go wrong silently.** With the #480 filter on, the second solve replaces the first one's result. On the sphere that would erase the metric source `-rho w v / r`, which snapy adds between the two solves (section 5).
- **Two refusals block the sphere, not one:** the grid type (VNF:84-86), and the panel edges, which still carry a `custom` boundary (VNF:171-176).

## 2. How snapy stores and uses the fields (question 1)

| Item | What the code does | Where |
|---|---|---|
| Velocity in `w` | contravariant `v^2, v^3` on unit basis vectors; `v1` radial | GNO:572-573 lowers it with `c`; `eos/moist_base.cpp:117-121` raises momentum to get it |
| Momentum in `u`, `du` | covariant, `m_2 = rho (v^2 + c v^3)`, `m_3 = rho (v^3 + c v^2)` | `eos/equation_of_state.cpp:297-302`; `coord/coord_utils_impl.h:19-24` |
| `c` | cosine of the angle between the axes, one value per column, `-x y / (C D)` | GNO:101 |
| Kinetic energy | `K = (v1^2 + v^2 v_2 + v^3 v_3) / 2` | `eos/equation_of_state.cpp:247-260` |
| x1 fluxes | solved in a local orthonormal frame, stored covariant | `riemann/riemann.cpp:29-31, 47-48`; GNO:433-440, 511-523 |
| Radial face area | `A_f = r_f^2 Omega`, exact solid angle | GNO:283 |
| Cell volume | `V = Omega (r+^3 - r-^3) / 3`, exact | GNO:290-293 |
| Divergence | `(A_hi F_hi - A_lo F_lo) / V` | `coord/coordinate.cpp:739-748` |
| `x1v` | midpoint of the two faces, not the centroid of `r^2 dr` | `hydro/gravity_work.hpp:37, 125-136` |

Run on a small cubed sphere with the installed build of `f199d42b`: momentum matches to 1.8e-16, kinetic energy to 4.6e-15, area to 2.2e-16 and volume to 2.0e-13. `c` has no x1 dimension.

`Omega` cancels in every ratio, so the factors below depend on x1 only.

## 3. Do the horizontal rows still drop out? (question 2)

**Yes, exactly.** `v_t,f` is the face wind, fixed before the solve. In covariant components:

```
dm_t = L_t + div A_t - div(v_t,f F),      div q = (A_hi q_hi - A_lo q_lo) / V,   t = 2, 3
```

- The right side has no unknown except F. Areas and volumes are only known coefficients.
- The metric enters the pressure row only as `sum_t v^t dm_t` and in K. Both have the same value in any basis of the horizontal plane. In the orthonormal frame they are plain sums, which is what KER already codes.
- The frame is the same for every cell of a column, because `c` is and the radial direction doesn't turn along the column. So a wind carried from one cell to the next needs no rotation.

**Extra terms of the sphere.** Neither forces a 5x5 matrix.

| Term | Today | Effect on the elimination |
|---|---|---|
| Metric source `-dt m1 v_t / r`, with m1 from the final x1 mass transfers | added after the solve: FWD:1582-1588, `forcing/x1_momentum.cpp:28-35, 57-64`, GNO:670-682 | none. It depends only on F and known winds, so it could also go into the solve |
| Centrifugal `rho v_t v^t / r` in the vertical row | explicit: GNO:581 | none if explicit. Its implicit part depends on drho and dm_t, so it can be eliminated too |

Both together, inside the solve, also match the 5x5 reference (table in section 7). **Recommendation: leave them outside**, as snapy does now. Adding them changes the vertical wind by at most 1.9e-6 m/s at Earth's radius and 1.8e-7 m/s at Jupiter's, for 100 m/s winds and steps up to 250 s.

## 4. Pressure, geometry and gravity on radial faces (question 3)

| Term | Explicit step | Today's scheme 9 | Design A on the sphere |
|---|---|---|---|
| Pressure force | plain gradient `(p_hi - p_lo) / dr` | area form `(A_hi p_hi - A_lo p_lo) / V` | plain gradient, as the explicit step |
| | GNO:582-593 | ASM:163-168; no geometric source in ASM:64-66 | |
| Momentum carried by F | area form | area form | area form |
| Centrifugal force | included | not in the matrix | explicit only |
| Gravity on momentum | `g rho` | `g drho` | `g drho` |
| Gravity work | `g [(r_hi - r_c) A_hi F_hi + (r_c - r_lo) A_lo F_lo] / V` | same weights, on the two-cell mean flux | same weights, on F |
| | FWD:1474-1483 | `hydro/gravity_work.hpp:332-335`; `implicit/vic_gravity_work_impl.h:30-35` | |
| Corrected potential energy | slope term plus centroid offset | in the matrix | in the matrix; the rows are already built for this grid |
| | FWD:1489-1506 | `hydro/gravity_work.hpp:356-384` | VNF:328-336 |

**Today's scheme 9 leaves out the geometric pressure source.** A uniform pressure increment `dp` at rest should give no force, but the solve gives `-h dp (A_hi - A_lo) / V`, about `-2 h dp / r`. On the small cubed sphere it gave `dm1 = -1.253234e-05`; the formula gives `-1.253231e-05`. The explicit step has the source, so this is an error of the implicit correction only. It is small on a planet: relative to the true gradient it is about 2 H / r, near 1e-3 for a 30 km scale height at Jupiter's radius (estimate).

**Design A should not copy it.** In my columns the area form changes the increments by up to 2.8e-3 at Earth's radius and 2.5e-4 at Jupiter's. In the test at rest neither form grows, so the reason is consistency with the explicit step, not stability.

## 5. The other parts (question 4)

- **Rule D: no change in form.** F, A and the near-zero test `1e-10 h (Z_L + Z_R)` are per unit face area. Only `v_t,f = A_t / A` and K must be in the orthonormal frame. Without the frame change the increments are wrong by 34 % (median over columns of the largest relative error) at an angle of 120 degrees.
- **Species limit: areas and volumes enter.**

```
Q_n = max(0, rho_n + L_n + div A_n)
O_n = [A_hi max(F_n,hi, 0) + A_lo max(-F_n,lo, 0)] / V
theta = min(1, Q_n / O_n)
```

- **Temperature closure: no change.** It sets the face density from face p, T and composition before the Riemann solver, with no metric and no matrix. It has not been run on the sphere, so that needs a test.
- **Filter's horizontal operator: no change.** It already exchanges between equal levels, scaled by the smaller of the two volumes (`hydro/acoustic_filter.h:126-129, 190-218`). It moves momentum in global Cartesian components and returns covariant rows (`hydro/acoustic_filter.cpp:418-421, 512-514`).
- **Filter's change has a radial part on the sphere,** because neighbouring columns point in different directions. The second solve takes it as part of `L_1`. A random change with a radial part matches the 5x5 reference to 3.0e-13.
- **Second solve: must be changed.** Order in a stage: first solve, metric source (FWD:1588), filter (FWD:1615-1616), second solve. VNF:429-433 returns `solved - (change + base)`, and HYD:616-618 adds it to `base + change`. The result is the second solution alone, so everything added after the first solve is lost. On a Cartesian grid nothing is added there. On the sphere the metric source is. Correct form:

```
correction = X2 - X1 - C         (X1, X2: first and second solution; C: the filter's change)
metric source += -dt (m1[F2] - m1[F1]) v_t / r
```

  In the column check the present formula loses the source completely, and the corrected one agrees with "solve plus source" to 2.5e-16. The filter acts above cfl 0.7 with two horizontal directions (`acoustic_filter.cpp:333, 365`), so it would affect every design A run on the sphere at cfl 1.5. **This was found by reading the code and checked with column arithmetic, not in a snapy run,** because the sphere is refused.

## 6. Equations and files (question 5)

### Equations

Per cell, with `s_hi = A_hi / V`, `s_lo = A_lo / V`:

```
F, dS, dP, A1        as now, per unit face area
(1) drho + s_hi F_hi - s_lo F_lo                          = L_rho + div A
(2) dm + h (dP_hi - dP_lo)/dr
       + div(v_d F' + (h/dt) A1 dv_d) - h g drho          = L_1               F' = F - A1
(3) dm_t = L_t + div A_t - div(v_t,f F)                     eliminated
(4) dp - k [dE - v dm - sum_t v_t dm_t + K drho] - sum_n c_n drho_n = 0
    dE = L_E - div(H_f F - G_A) + lift(F - A) + W[drho - L_rho]
    lift(F) = g [(r_hi - r_c) s_hi F_hi + (r_c - r_lo) s_lo F_lo]
walls: F = 0, dp* = dp -/+ Z dv, taken with 1/dr as now
```

Pressure response to one unit of F through a face, in the orthonormal frame (`s = +s_hi` for the cell below the face, `-s_lo` for the cell above; `q = r_hi - r_c` or `r_c - r_lo`):

```
k (g q |s| - s H_f) + k s sum_t v_t v_t,f - s sum_n c_n y_n,f
```

Frame change per column, `c` the cosine and `S = sqrt(1 - c^2)`:

```
contravariant v:   v_y = v^2 + c v^3,   v_z = S v^3
covariant m:       raise m, then as v
back:              m_2 = m_y,   m_3 = c m_y + S m_z
```

### Files

| File | Change |
|---|---|
| KER | per-cell arrays `dr`, `A_lo dr/V`, `A_hi dr/V`, `2 A_lo (r_c - r_lo)/V`, `2 A_hi (r_hi - r_c)/V`, all exactly 1 (or `dz`) on a Cartesian grid. Used at lines 119, 122, 210-215, 228-230, 316-318, 332-333, 339-341. The pressure part of the momentum flux gets `1/dr` instead of `A/V` at 202-218 |
| VNF:84-86 | accept `gnomonic-equiangle`, with `donor` only |
| VNF:171-176 | accept the panel edges' `custom` boundary when the layout is a cubed sphere (`mesh/meshblock.cpp:175` leaves it set there) |
| VNF:283-290 | copies of `w`, the increment and the explicit transfers in the orthonormal frame. `w` itself must not change |
| VNF:354-360 | pass the geometry arrays |
| VNF:426, 436-438 | horizontal increments and transfers back to covariant, before they are posted |
| VNF:429-433 | the corrected second-solve formula; keep the present one on Cartesian grids so they stay bitwise |
| VNF:455 | cell mass change with `A/V` instead of `1/dr` |
| `implicit/implicit_hydro.hpp` | keep the first solution |
| HYD:601-624 | add the metric source of the second solve's extra mass transfer |
| docs, `python/snapy/implicit.pyi` | the sphere is accepted with `donor` |

No change: `src/coord`, the filter, the closure, the Riemann solver, the gravity-work rows.

Refusals that stay: Coriolis, clouds, stretched layers, FP32 and the perturbation form, CUDA, embedded boundaries, conserve-axial-momentum, `flux-recon` and `recon` on the sphere. **Coriolis matters most for a planet run.** Its part that reads `rho w` is added at the same place as the metric source (FWD:1585-1586), so the second-solve fix must be in before it can be allowed.

### Tests needed

1. Kernel on random columns against the 5x5 reference with sphere geometry; bitwise on Cartesian decks.
2. A stage on a six-panel sphere against that reference, in columns near a panel centre and a corner.
3. Filter at cfl 1.5 on the sphere: the metric source survives the second solve. Must fail with the present formula.
4. Uniform pressure increment at rest gives no force. Must fail with the area form.
5. Resting atmosphere on the sphere, with and without a composition contact, closure on.
6. Conservation of each gas and of E + P over 20 steps, with shear and limited outflow, including panel seams.
7. Schemes 1 and 9 bitwise equal; every other refusal still fires.
8. Solid-body rotation at a large radius against the Cartesian result.

## 7. Checks

FP64, CPU, one process at the lowest CPU and I/O priority.

**How the reference differs from the solve.** It keeps all five rows, in covariant and contravariant components, writes them in area and volume form, and solves a dense matrix. It shares no code with the kernel. The kernel side is a scratch copy of the header with the geometry added.

**C1. Reduced solve against the 5x5 reference.** 120 columns of 24 layers per case; 21 cases, 2520 columns. Angle cosines -0.5 to 0.49, winds to about 300 m/s, steps of 1.25 to 250 s, inner radius 2.5e3, 2.5e4 and 7e7 m with 500 m layers. Largest over all three radii:

| Case | Reversed faces | Limited cells | Largest relative difference |
|---|---:|---:|---:|
| moderate | 4073 | 0 | 3.3e-13 |
| strong shear and increments | 4063 | 0 | 3.1e-13 |
| nearly empty layers | 4069 | 937 | 4.8e-13 |
| strong, layers of unequal thickness | 4125 | 0 | 3.1e-13 |
| metric terms inside the solve (3 cases) | 12261 | 0 | 7.3e-13 |

The differences cover species, vertical and horizontal momentum, energy and all face transfers. The donor sides settled in every column.

**C2. Cartesian limit and controls**

| Check | Result |
|---|---|
| Equal areas, angle 90 degrees: scratch kernel against the unchanged one | bitwise equal, 600 of 600 |
| 5x5 reference against the unchanged kernel, Cartesian | 2.0e-13 |
| Same input, radius 7e5 / 7e7 / 7e9 m: difference from Cartesian | 2.2e-2 / 2.3e-4 / 2.3e-6, falling as 1/r |
| Control: no frame change, median / largest | 0.34 / 1.3 |
| Control: no area factors, radius 2.5e4 / 7e7 m, median | 0.13 / 5.5e-5 |
| Control: pressure in area form, radius 2.5e4 / 7e7 m, median | 0.12 / 4.8e-5 |

**C3. Conservation, volume-weighted column sums, C1's columns**

| Quantity | Largest relative drift |
|---|---:|
| mass of each gas | 2.9e-16 |
| covariant horizontal momentum, before the metric source | 7.2e-16 |
| energy plus corrected potential energy | 2.5e-16 |
| vertical momentum against gravity plus pressure differences | 1.1e-14 |

Vertical momentum is a balance, not a conserved sum: the plain pressure gradient does not telescope on a sphere, in the explicit step either. That row covers only columns without limited cells and without the metric terms in the solve.

**C4. Growth at rest.** 40 layers, RK3 stages, first-order explicit rate, 300 steps, one random start per case. One mixture and a 0.05/0.5 contact; radius 5e4 and 7e7 m; steps of 20 and 250 s; both pressure forms. Growth per step is 1.000000 in all 16 runs, and no disturbance ever exceeded its starting size.

**C5. Today's code on a small cubed sphere:** sections 2 and 4. **C6. Second solve:** section 5.

## 8. Failures and what is untested

- **Nothing was run inside snapy with design A on the sphere** at the time of these checks. The kernel changes existed only as a scratch copy.
- Not tested: moving disturbances or wind over many steps, WENO5 explicit fluxes, panel seams and corners, the closure on the sphere, the filter's own operator, clouds, Coriolis, FP32, CUDA, the Jupiter case.
- C4 has no wind and one start per case, so it is a spot check.
- The moving-contact error from the density term in the mass flux (`vic_net_flux_impl.h:190`) is unchanged here.
