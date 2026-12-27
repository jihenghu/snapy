# DRAFT for agreement: the implicit wall term in K1's vertical momentum (deck README, Q7)

Code: jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, design A key on (rules D, P, B). No K1 figure was computed on a contact deck.

## Formula

All amounts are per unit horizontal area of one column, x1 upward, SI units. For each stage s with weights w0, w1, w2:

- u_in = the state the stage starts from: the step's start for stage 1, `stage_u` of the stage before otherwise. u0 = the step's start.
- X = (u_out - w0 u0 - w1 u_in) / w2, u_out = `stage_u` of this stage. X is the stage's increment for the full step dt.
- h = w2 dt, the implicit step [s].

In the lowest cell (b) and the highest cell (t), from u_in: gas densities r_s, rho = sum r_s [kg/m3], velocity v = (v1, v2, v3) [m/s], kinetic energy K = |v|^2/2, gas constants R_s and heat capacities c_s [J/kg/K], T = (E - rho K)/sum(c_s r_s), p = T sum(R_s r_s) [Pa], k = sum(R_s r_s)/sum(c_s r_s), Z = sqrt((1+k) p rho) [kg/m2/s]. E is the energy without internal-energy offsets (the contact decks have none).

From X in the same cell: dr_s, drho = sum dr_s, dm = (dm1, dm2, dm3), dE:

    dv = (dm1 - v1 drho) / rho
    dp = k (dE - v.dm + K drho) + T sum_s (R_s - k c_s) dr_s

    W_b = + h (dp_b - Z_b dv_b)      impulse of the lower wall [Pa s = kg/m/s]
    W_t = - h (dp_t + Z_t dv_t)      impulse of the upper wall

## Balance of one step

    Q_s = dt (F_b - F_t)  +  g dz [dt sum_i rho_i + h sum_i drho_i]  +  W_b + W_t
    sum_i dz (m1_end - m1_start) = Q_1/6 + Q_2/6 + 2 Q_3/3

- F_b, F_t: row 1 of `stage_f1` at the first and last face [Pa]. It is the explicit flux only and contains the wall pressure.
- g is negative (grav1); rho_i is the stage input's total density. sum drho_i is zero to round-off with closed ends.
- 1/6, 1/6, 2/3 follow from S <- w1 S + w2 Q with (w1, w2) = (0, 1), (1/4, 1/4), (2/3, 2/3). They come on top of h = w2 dt inside W.
- K1's residual for m1 is the left side minus the right side, before the scale.

## Source lines

| Term | Line at the prototype |
|---|---|
| wall rows, both ends, "no transfer and dp* = dp -+ Z dv" | `src/implicit/vic_net_flux_impl.h:225-233` |
| gravity: explicit dt g rho; implicit h g drho | `src/forcing/const_gravity.cpp:39`; `vic_net_flux_impl.h:177` |
| k, T, Z, R - k c | `vic_net_flux_impl.h:98-99, 104` |
| pressure row, whose solved form gives dp | `vic_net_flux_impl.h:129-137, 178-181, 206-216` |
| increments belong to the full dt; h is the implicit step | `vic_net_flux_impl.h:21-23`, `vic_net_flux.cpp:351` |
| h = w2 dt | `src/hydro/hydro.cpp:553-556` |
| stage update w0, w1, w2 | `src/mesh/meshblock_advance.cpp:560` |
| S <- w1 S + w2 dt T for fluxes | `src/hydro/flux_register.cpp:858-864` |
| the solve posts no vertical momentum to the x1 flux | `vic_net_flux.cpp:457-474` |
| the limit moves momentum between two cells only | `vic_net_flux_impl.h:328-333` |

**The closure adds no term.** It changes the explicit fluxes and, with P and B, the face states. The wall rows use cell values only. The face rule does not enter either.

## Fields

- **Already saved by `run.py` at ea348c8f:** `start_u`, `u`, `stage_u`, `stage_f1`, `dt`. The step's start is `start_u`, or `u` after the last accepted attempt.
- **To add: `hydro.icorr.net_flux_stats` after each stage,** shape [K, 3, 4]. Entry 2 counts the outflows the transfer limit cut, summed from the start of the step.
- **Why:** if the limit cuts a transfer of an end cell, the final increments no longer give the solution's dp there, and the formula is wrong. The count does not say which cell. Proposed: where it rises in a stage, m1 of that step is "not determined". If that happens in the scored runs, the smallest extra record is W_b and W_t written by the solve, two numbers per column and stage.
- **A floor that changes an end cell** after a stage also breaks it. Such a run is marked by F2, or the change is below F3's 1e-13.

## Test

Separate column: 32 layers of 250 m, reflecting ends, vapour 0.50 under 0.10, 330 K, g = -5, -3 m/s with 0.5 m/s noise, tangential wind 10 and -5 m/s, 5 steps of 20 s. The solve's own values come from a private build with a recording patch. Tolerances were written before it was compiled (`TOLERANCE.md`, SHA-256 `fb60b8f7ba45c42d08e4c40bd1d254d94dd4dafa87780f8607bfa9ac1aafecb6`). P = (|F_b| + |F_t|) dt.

| Check, largest over 5 steps, 3 stages and 6 runs (D, P, B; closure on and off) | Limit | Result |
|---|---|---|
| T1 W_b, W_t against the solve | 1e-14 P (a tenth of K1's bar) | 9.1e-17 P, **pass** |
| T2 largest wall impulse | at least 1e-11 P | 1.9e-3 P, **pass** |
| T3 one step's balance | 1e-13 of its scale | 7.7e-17, **pass** |

Must fail, and did in all 6 runs (largest gap of each run; the smallest of the six is given):

| Change | Limit | Result |
|---|---|---|
| sign of Z dv reversed | 1e-14 P | 4.5e-3 P |
| h = dt | 1e-14 P | 2.1e-3 P |
| X not divided by w2 | 1e-14 P | 5.2e-4 P |
| step sum without stage weights | 1e-13 | 9.3e-4 |
| wall term left out | 1e-13 | 1.4e-3 |

**Limit at an end cell:** in a case built for it, rule B cut one outflow in stage 1 and one in stage 2. The formula missed the lower wall by 5.4e-6 P and 7.2e-5 P there and was right in stage 3. The count rose in exactly those two stages.

## Not checked

- Main (key off): its wall row is another one, and this formula is not derived for it.
- Driver-filled ends, the acoustic filter's second solve, more than one column, internal-energy offsets, CUDA.
- The contact decks: nothing was computed there, so whether the limit ever acts at their end cells is unknown.
