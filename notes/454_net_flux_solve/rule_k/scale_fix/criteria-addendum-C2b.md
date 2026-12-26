# Addendum, saved after C1, C2 and C3 were seen and before C2b was run

C1: ratios 1.0000 / 4.0000 / 1.5000 before, 1.0000 at all stages after. Confirmed.
C2: **does not decide.** Its premise was wrong. Design A keeps the face's heat and composition at their old values during the solve, today's solve does not, so the two differ to first order even in uniform gas. That difference (1.6e-3 of the bump) hides the effect. C3 is undecided for the same reason; there the corrected scripts have the smaller error at every step.

**C2b replaces C2.** At the end of a stage the state is b + w2 X. For small changes the net mass transfer F of the solve must equal snapy's own explicit mass transfer evaluated at that state, A(b + w2 X), if the solve is the linearised implicit step it is meant to be. The same holds for the momentum transfer except its frozen impedance. snapy computes A; the suspected lines do not enter it. Donor-cell reconstruction, so that face states are cell states; uniform composition; g = 0; wind -40 m/s; 1.25 s; temperature bump of 0.01 and 1 K; interior faces.

    E = max|F - A(b + w2 X)| / max|A(b + w2 X) - A(b)|

CONFIRMED if the present scripts give E below 0.05 at stage 1 and above 0.3 at stages 2 and 3, and the corrected ones below 0.05 at all stages. Expected for the present ones from the derivation: about 3 and 0.5.
REJECTED if the present scripts are below 0.05 at all stages, or the corrected ones above 0.3 at any.
The claim is confirmed if C1 and C2b confirm.
