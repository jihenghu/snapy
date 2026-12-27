# Written before the instrumented build was compiled or any test was run (2026-12-26)

Separate column, not a C2, C3, C4 or C7 deck: 32 layers of 250 m, reflecting ends, vapour 0.50 under 0.10
(contact above layer 12), 330 K, 1e5 Pa at the bottom, g = -5 m/s2, vertical velocity -3 m/s + 0.5 m/s noise
(seed 7), tangential 10 and -5 m/s, 20 s steps, 5 steps of 3 stages. Rules D, P, B, closure on and off: 6 runs.

"Solve" = lower and upper wall impulse taken from the solution vector inside the solve (private patch).
"Formula" = the same from saved states only (stage_u, start of step, w2, dt).

T1  each wall, each stage: |formula - solve| <= 1e-14 x P, P = (p_bottom + p_top) dt, the explicit wall impulse.
    Reason: a tenth of K1's 1e-13 bar, on the main part of K1's vertical-momentum scale. Expected round-off:
    FP64 energy 2.5e5 J/m3 divided by the smallest stage weight 1/4 gives about 1e-10 Pa in dp, 1e-15 of 1e5 Pa.
T2  the test sees something: in every run the largest wall impulse is at least 1000 x the T1 tolerance.
T3  the step's vertical momentum: change of the column sum = explicit wall flux + gravity + implicit wall term,
    combined by the stage weights: residual <= 1e-13 x (sum |m| dz + P + |gravity impulse|), K1's own bar.
F   must FAIL T1 (F1, F2, F3) or T3 (F4, F5), in every run:
    F1 wrong sign of Z dv; F2 h = dt instead of w2 dt; F3 stage state not divided by w2;
    F4 step sum without the stage weights; F5 no implicit wall term.
L   a case where the transfer limit cuts the outflow of an end cell: expected NOT to be covered by the formula
    (the solution's dp is not the final state's); net_flux_stats[2] must then be above 0. Reported, no pass or fail.
