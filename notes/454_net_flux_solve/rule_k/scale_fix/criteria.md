# Scale test of the net-flux column scripts: derivation and criteria

Saved before the first run. Scripts: jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9`, `notes/454_net_flux_solve/`.

## Derivation

RK3 stage: `u_new = w0 u + w1 b + w2 X`, w2 = 1, 1/4, 2/3. X is the increment at the FULL dt.
1. The change of state made by the solve is `w2 X`. Linearise: `X = dt f(b) + w2 dt f'(b) X`. So the matrix carries `h = w2 dt`; right-hand side and transfers carry dt.
2. snapy main `5c9370f02d5034fec7521b1c0c0f11aec6ca56de` does this: `src/hydro/hydro.cpp:519-532` (dt scaled by wght2 for the solve only) and `src/hydro/hydro_forward.cpp:1517-1533` ("Scale ONLY the dt handed to the correction. du, the flux divergence and the forcings stay at the full dt").
3. Scripts: explicit transfer `A = dt rho_d v` at every stage (`two.py:46`); solve called with h = w2 dt (`two.py:173`).
4. Net transfer, linear in X: `F = A + h (rho_d dS + v drho_d)`. Needed coefficient of drho_d: `h v = w2 A/rho_d`. Needed coefficient of dv_d in the momentum transfer: `w2 A`.
5. Scripts use `h S0 = A/rho_d` and `A1`. Predicted excess 1/w2: 1, 4, 1.5.
6. At rest A is as small as the disturbance, so both terms are second order. Prediction: at-rest results unchanged except through noise.

## Criteria

**C1 measured factor.** At each stage take the coefficients the solve really uses and divide by what is required, where the required values come from snapy's explicit transfer by finite differences (whole column's density, then speed, changed by a small amount), times w2. CONFIRMED if the ratio is 1, 4 and 1.5 within 1 % for both terms and is 1 within 1 % after the correction. REJECTED if it is 1 at all stages before any correction.

**C2 independent of the suspected lines.** Uniform composition, g = 0, uniform wind, small smooth temperature bump. To first order the net-flux solve and snapy's own column solve are then the same scheme. Whole steps with snapy itself as reference. CONFIRMED if the present scripts differ from snapy by at least 10 times more than the corrected ones do. REJECTED if the present ones are as close or closer.

**C3 error in time.** Same case, against snapy's explicit scheme with small steps on the same grid. Reported: error at three steps and the observed order. All three solves are first order in time by design, so the order alone cannot decide. Supports the claim if the corrected error equals that of today's solve within 5 % and the present one does not.

The claim is confirmed only if C1 and C2 both confirm.

## Reruns if confirmed

- The only change: the two coefficients get the factor w2 = h/dt. Same builds, seeds, settings, limits. Present scripts are rerun or read from the records; a sample must repeat the records exactly.
- Verdicts use the limits as written in PART2.md section 8, criteria_p.md, criteria_pb.md, RULE4.md. No limit is changed.
- Order: controls at rest; T3; T4 (drift); L9 (thin layer) with D, P, B, K; over-pressured layer; strong contacts at +40 m/s with D, P, B; lasting wind; smooth profiles; growth with the closure off.
- "Changed" means a verdict or a ranking changes. For two rules, a difference under 0.1 K in the layer runs is called a tie, as in criteria_p.md limit 1.
