# Rule 2: today's density reference against a jump-free one (#494)

Saved before any scored run. The first rule (SHA-256 34926072d545b02c9d775d88170d6e7aaceb4eb3ef3218c48b979ebaf07374b5) and its verdict,
undecided, stand unchanged.

## The two references (CPU, FP64, private switch, everything else the same)
- T, today's, unmodified.
- J, jump-free: c = mean over the interior cells of one column of rho/p. Cells: rho_ref = p_ref c. Faces, both sides: rho_ref = p_face c.
  p_ref and p_face are today's hydrostatic pressure reference.
Code: cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a for groups a to f. Group g needs #454's key, which that commit does not have:
27ee739dab9da0d711c320705b80c9af6f6faf0b (on #454 b495250d46ffa780a8ea830daa4243a84991971e) with src/recon of bede14e9.

## Already seen
- T: moving 250/348 K jumps at g = 0, -0.001 and -10; composition and temperature jumping together at -10; growth of contacts at rest is 1.000 with
  the column solve. The closure changes nothing in uniform vapour.
- A near relative of J (mean over interior and ghost cells), one run each without noise: the 250/348 K jumps at -10 (at most 0.015 K) and composition
  contacts at -10. Not seen: J at rest, in drift, in smooth columns, at -0.001, at other contrasts, upward, or with the column solve.
- With no density reference at all, contacts at rest grow with the column solve (1.50 and 8.50 per 110 s step). J may do the same.

## Cases. Seeds 41, 42, 43 (normal noise on the vertical wind, 5e-5 m/s), none used before
#494 script and deck, 500 m layers, one column, closed ends, RK3, WENO5, HLLC, no filter. T below/above; vapour below/above.
Groups a to f: explicit, 0.3125 s, 384 layers. a, b, e, f: 80 steps (25 s), wind 40 m/s.
- a: 250/348 and 348/250 K, vapour 0.05 and 0.65, g = 0, -0.001, -10, downward; closure off and on.
- b: 300/320 and 320/300 K downward, 250/348 and 348/250 K upward; vapour 0.65, g = 0 and -10; closure off and on.
- c: composition contact 0.80/0.05 and 0.90/0.05, 348 K, g = -10, at rest and at 0.1 m/s downward, 7040 steps (2200 s); closure off and on.
- d: smooth column, vapour 0.05, g = -10: isothermal 348 K, and 400 K at the bottom falling linearly to 250 K at the top.
  At rest 7040 steps, once without noise and with the seeds. Also the gradient column moving at 40 m/s downward, 80 steps.
- e: vapour 0.65/0.05 with 250/348 and with 348/250 K, downward, g = 0 and -10; closure off and on.
- f: uniform 250 K and 348 K, vapour 0.05 and 0.65, g = 0, -0.001, -10, downward; closure off.
- g: column solve, #454 key on, 48 layers, 0.80/0.05 and 0.90/0.05, 348 K, g = -10, closure off: at rest 110 s x 40 steps; 0.80/0.05 at 0.1 m/s
  downward 110 s x 20 steps.

## Error
Peak over all steps, and last step. a, b, e, f: largest amount by which a cell of the 32 middle layers leaves the range of the two starting
temperatures. c, g: largest |T - 348 K| there. d: largest |T - exact|, whole column at rest, 32 middle layers when moving.
u = largest |w - imposed wind| in the whole column. Growth = mean factor per step of u over the last 10 steps.

## Invalid
A run that stops, asks for a redo or is not finite; start temperature off by more than 1e-6 K; in a, b, e, f a wind more than 1 m/s off in the 32
layers. If J is invalid where T is valid, that is a MISS for J. If T is invalid the comparison is listed and not scored.

## Limits for J, every seed
- f: peak <= 0.01 K (for T as well).
- a, b, e: peak <= 1.1 x (T at g = 0, same case and seed) + 0.1 K.
- c: peak <= T + 0.05 K, and u at the last step <= 1.1 x T + 1e-5 m/s.
- d at rest without noise: peak <= 1e-5 K and largest u <= 1e-6 m/s. With noise: peak <= T + 0.001 K and last u <= 1.1 x T + 1e-6 m/s.
  Moving: peak <= T + 0.01 K.
- g at rest: growth <= 1.001 and peak <= T + 0.05 K. In drift: peak <= T + 0.05 K.

## Verdicts
1. CAUSE. Supported if, for every a and b case at g = -0.001 and -10 where T is at least 1 K above its g = 0 value, J meets its limit.
   Rejected if in all of them J keeps at least half of the excess. Otherwise undecided.
2. CANDIDATE. Passes if every limit in a to g is met. Any miss is a fail, listed by case. a to f and g are also given separately.
Anything else is exploratory.
