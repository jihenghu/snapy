# Rule: does the density reference cause the error at a moving temperature jump in uniform vapour? (#494)

Written before any run of this case by me. Code: cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a plus a private diagnostic switch
(off = unmodified, checked bitwise). CPU, FP64, explicit scheme. The earlier 7.7-11.5 K figure at g = -10 is known; its definition was not
found, so this is a new set-up, not a repeat. The earlier result for a *composition* contact is known too: with the density reference off,
its excess with gravity goes away.

## Set-up
Script and deck of #494 with implicit-scheme 0: 384 layers of 500 m, one column, closed ends, RK3, WENO5 (scale, shock), HLLC, no filter,
wind -40 m/s in every cell, 80 steps of 0.3125 s (25 s, the jump moves exactly 2 cells). The jump starts between layers 192 and 193.
Vapour is uniform (0.05 or 0.65). Start: 1e5 Pa at the bottom, balanced by snapy.balance_column; uniform 1e5 Pa at g = 0.
Jumps: 348 K below / 250 K above, and 250 K below / 348 K above. Exact answer: the column moves rigidly, each parcel keeps its temperature.

Scored cases: 2 jumps x 2 vapours x g = 0 and -10 x closure off and on, no noise. Gravity cases also with seeds 1, 2, 3 (normal velocity noise,
5e-5 m/s), closure off. Control: uniform 348 K and uniform 250 K, same vapours, g, closure and switches.

## Error measure
E = largest amount by which any cell leaves [250, 348] K in the 32 layers around the start position. Smearing between the two values does not
count. Reported: peak over all steps, last step. Also reported, not scored: mean |T - exact| of the 32 layers at the last step.

## Validity
A run is INVALID if it stops, asks for a redo or is not finite, if the start temperature is off by more than 1e-6 K, or if the wind in the
32 layers leaves -40 by more than 1 m/s. A control with E (departure from its uniform temperature) above 0.1 K makes its jump runs invalid.

## Switches (one at a time)
D: density reference set to zero in cells and faces. P: pressure reference set to zero. W: balanced reconstruction off.
All else the same. At g = 0 the balanced path is not used, so the switches must change nothing.

## Decision, closure off, no noise. X = E(g=-10) - E(g=0), unmodified
- Reproduced if X >= 1 K in at least one jump; only such cases are scored.
- SUPPORTED if in every scored case E with D <= 1.1 E(g=0) + 0.1 K and with P at least 80 % of X remains.
- REJECTED if in every scored case at least 50 % of X remains with D.
- Otherwise UNDECIDED. Seeds: the same outcome must hold for each seed, else UNDECIDED.
Anything else (face states, other switches, closure forced on, other gravities, composition contacts) is exploratory.
