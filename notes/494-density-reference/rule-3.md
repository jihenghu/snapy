# Rule 3: the jump-free density reference behind a key, explicit scheme only (#494)

Saved before any scored run. Rules 1 (SHA-256 34926072d545b02c9d775d88170d6e7aaceb4eb3ef3218c48b979ebaf07374b5, undecided) and 2
(19c8c4bc20afb0aa9ef706265c40208cb700509b01968901667a13ffdd4d3efc, cause supported, general replacement failed) and their verdicts stand unchanged.

**This option was chosen after the rule 2 results:** the jump-free reference met every explicit limit there and missed all nine column-solve cases.
Leaving the column solve out is therefore not a prediction. Only the cases below are new evidence.

## Compared (CPU, FP64, explicit, cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a plus the private key)
- T: key off. J: `dynamics/reconstruct/vertical/column-density-reference: true`: rho_ref = p_ref c in cells, p_face c at faces, c = mean of rho/p over
  the column's cells. One private build for both; key off is checked bitwise against the unmodified commit separately.

## Already seen
- Rule 2, explicit: jumps 250/348 and 300/320 K at 40 m/s, vapour 0.05 and 0.65; contacts 0.80/0.05 and 0.90/0.05 at 348 K at rest and at 0.1 m/s;
  0.65/0.05 with 250/348 K; columns at 348 K and 400 to 250 K.
- Driver tests with the key off, 4 steps, no seed or seed 51 on a 64-layer column: a stretched, a 2-D, a split and a gradient column. The 2-D column at rest gave 0.12 K.
- Not seen with the key on: everything in the table below.

## Cases. Seeds 51, 52, 53 (normal noise on the vertical wind, 5e-5 m/s), not used in rules 1 or 2
#494 script deck: 384 layers of 500 m, closed ends, RK3, WENO5, HLLC, 0.3125 s, one column. T and vapour are below/above the middle.

| Group | Case | Wind, m/s | g | Closure | Steps |
|---|---|---|---|---|---|
| a | uniform vapour 0.30; 280/330, 330/280, 200/500, 500/200 K | -80 and +20 | 0, -10 | off, on | 80 |
| b | contact 0.70/0.10 and 0.95/0.05 at 300 K | 0 and -0.2 | -10 | off, on | 7040 |
| c | vapour 0.70/0.10 with 280/330, 330/280 and 500/200 K | -80 | 0, -10 | off, on | 80 |
| d | smooth columns: 300 K with vapour 0.30; 500 to 200 K linear with vapour 0.30; the same with vapour 0.60 to 0.05 linear | 0 | -10 | off | 7040, also without noise |
| ea | a, 280/330 and 330/280 K, stretched | -80 | 0, -10 | off, on | 160 |
| eb | b, 0.70/0.10, stretched | 0, -0.2 | -10 | off, on | 7040 |
| ed | d, 500 to 200 K with vapour 0.60 to 0.05, stretched | 0 | -10 | off | 7040, also without noise |
| f | 2-D, 32 columns of 500 m, periodic; 280/330 and 330/280 K, vapour 0.30; height of the jump varies as a sine of 2 layers | -80 | 0, -10 | off, on | 80 |
| f0 | the same without the variation, no noise | -80 | -10 | off, on | 80 |

Stretched: 384 layers, each 0.3 % thicker than the one below, 350 m to 1100 m, 0.15625 s.

## Error
Peak over all steps, and last step. a, c, ea, f: largest amount by which a cell of the 32 middle layers leaves the range of the two starting temperatures.
b, eb: largest |T - 300 K| there. d, ed: largest |T - start| in the whole column. u = largest |w - imposed wind| in the whole column (b, d, eb, ed).

## Invalid
A run that stops, asks for a redo or is not finite; start temperature off by more than 1e-6 K; in a, c, ea a wind more than 1 m/s off in the 32 layers.
J invalid where T is valid is a MISS. If T is invalid the comparison is listed, not scored.

## Limits for J, every seed
- a, c, ea: peak <= 1.1 x (T at g = 0, same case and seed) + 0.1 K. At g = 0 J must equal T in every recorded number.
- b, eb: peak <= T + 0.05 K; last u <= 1.1 x T + 1e-5 m/s.
- d, ed without noise: peak <= 1e-5 K and u <= 1e-6 m/s throughout. With noise: peak <= T + 0.001 K; last u <= 1.1 x T + 1e-6 m/s.
- f: peak <= 1.1 x (T at g = 0) + 0.5 K. With gravity a jump whose height varies does push the gas: about 0.15 % of the pressure, about 0.13 K
  adiabatically, so 0.1 K would test physics, not the scheme.
- f0: all columns equal to 1e-9 K, and peak equal to the 1-D run to 1e-9 K.
- **Growth** (b, d, eb, ed at rest, with noise): u at the last step must not exceed 2 x u at half time, unless it is below 2e-4 m/s (the size of the
  starting noise). This replaces rule 2's factor over the last 10 steps, which round-off could trip. T must pass it too; if T does not, that is reported as a weakness of this limit.

## Verdict
PASS if J meets every limit. Any miss is a FAIL for that group and for the whole, and is listed. Bitwise equality with the key off, the refusals, the split column and
the cost are reported as facts beside the verdict, except that a key-off difference is a FAIL. Anything else is exploratory.
