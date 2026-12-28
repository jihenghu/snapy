# Rule 4: density / reference pressure in each cell (R), explicit scheme (#494)

Saved before any scored run. Rules 1 (34926072d545b02c9d775d88170d6e7aaceb4eb3ef3218c48b979ebaf07374b5, undecided), 2
(19c8c4bc20afb0aa9ef706265c40208cb700509b01968901667a13ffdd4d3efc, cause supported, general replacement failed) and 3
(babe3eceeaebd3bc0b074b5ee6e065870c5a129d9be4498296e1adf455108e7c, failed) and their verdicts stand unchanged.

**R was chosen after the rule 3 results.** It was found by looking at why the column-mean form missed there.
**The growth test below was added after the rule 3 misses** at the 0.95/0.05 contact at rest. It does not replace the last-step wind limit that was missed:
that limit is kept as it was, both are scored, and both are reported.

## Compared (CPU, FP64, explicit, cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a plus the private key)
- T: key off. R: `dynamics/reconstruct/vertical/density-over-reference-pressure: true`: rho / p_ref of each cell is reconstructed and multiplied by the
  face pressure p_f. The pressure path is today's.

## Already seen
- R, exploratory, one seed (51 or 53): every rule 3 case with gravity, among them 200/500 K at -80 m/s (0.019 K), 280/330 and 330/280 K with vapour
  0.70/0.10 (0.031 and 0.145 K), the 0.95/0.05 contact at rest (last wind 3.4e-4 m/s, outside the limit; dying down in runs of 28160 steps, seeds 52 and 53).
- Key off, unmodified commit, no noise: one run of each new case type below, to check that the wind stays valid and the start is balanced; the smooth wave at 192 and 1536 layers.
- Not seen with R: every case marked "new".

## Cases. Seeds 61, 62, 63 (normal noise on the vertical wind, 5e-5 m/s), not used before
384 layers of 500 m, closed ends, RK3, WENO5, HLLC, 0.3125 s, 80 steps, one column, closure off and on, unless said otherwise. Below/above the middle.

| Group | Cases | Wind, m/s | g |
|---|---|---|---|
| a | uniform vapour 0.30: 200/500 and 500/200 K | -80 | 0, -10 |
| a, new | uniform vapour 0.45: 200/500, 500/200, 220/420, 420/220 K | -80 and +45 | 0, -10 |
| a, new | uniform vapour 0.45: 260/300, 300/260 K | -120 | 0, -10 |
| b | vapour 0.70/0.10 with 280/330, 330/280 K | -80 | 0, -10 |
| b, new | vapour 0.60/0.15 with 230/400, 400/230 K | -80 and +45 | 0, -10 |
| c rest | contacts 0.95/0.05 and 0.70/0.10 at 300 K; new: 0.85/0.15 at 320 K; 7040 steps | 0 | -10 |
| c drift, new | contacts 0.95/0.05 at 300 K and 0.85/0.15 at 320 K; 7040 steps | -0.5 | -10 |
| G, growth | contacts 0.95/0.05 at 300 K and 0.85/0.15 at 320 K; 28160 steps; closure off | 0 | -10 |
| d, new | smooth columns, vapour 0.45, 7040 steps, closure off: 150 K at g = -25 (pressure falls by a factor of about 2e+06); 150 to 600 K linear at g = -25; 200 to 500 K within about 4 km at g = -10. Also without noise | 0 | |
| d | 500 to 200 K linear with vapour 0.60 to 0.05; as above | 0 | -10 |
| ea, new | uniform vapour 0.45: 220/420, 420/220, 200/500 K, stretched, 160 steps | -80 | 0, -10 |
| ec, new | contact 0.95/0.05, stretched, 7040 steps, closure off | 0, -0.5 | -10 |
| ed, new | 200 to 500 K within 4 km, stretched, 7040 steps, closure off. Also without noise | 0 | -10 |
| f, new | 2-D, 32 columns, uniform vapour 0.45: 260/300, 300/260 K, height of the jump a sine of 2 layers | -80 | 0, -10 |
| f0, new | the same without the variation, no noise | -80 | -10 |
| S, new | smooth wave, 300 +- 30 K, 24 km long, moved 2 km (whole layers), no noise: uniform vapour 0.30; vapour 0.30 +- 0.10, closure off and on; 192, 384, 768 and 1536 layers, step in proportion | -80 | -10 |

Stretched: 384 layers, each 0.5 % thicker than the one below, 350 m to 2360 m, 0.15625 s.

## Error
As in rule 3. Peak over all steps, and last step. a, b, ea, f: largest amount by which a cell of the 32 middle layers leaves the range of the two starting
temperatures. c, ec, G: largest |T - start| there. d, ed: largest |T - start| in the whole column. u = largest |w - imposed wind| in the whole column.
S: mean |difference| of T and of density from the start profile moved with the wind, middle third of the column, last step.

## Invalid
As in rule 3: a run that stops, asks for a redo or is not finite; start temperature off by more than 1e-6 K; in a, b, ea a wind more than 1 m/s off in the 32
layers. R invalid where T is valid is a MISS. If T is invalid the comparison is listed, not scored.

## Limits for R, every seed (a to f: unchanged from rule 3)
- a, b, ea: peak <= 1.1 x (T at g = 0, same case and seed) + 0.1 K. At g = 0 R must equal T in every recorded number.
- c, ec: peak <= T + 0.05 K. **Separately: last u <= 1.1 x T + 1e-5 m/s.** The two are scored one by one.
- d, ed without noise: peak <= 1e-5 K and u <= 1e-6 m/s throughout. With noise: peak <= T + 0.001 K; last u <= 1.1 x T + 1e-6 m/s.
- c, d, ec, ed at rest with noise: last u not above 2 x u at half time, unless below 2e-4 m/s (rule 3's growth limit; counted with the last-u score).
- f: peak <= 1.1 x (T at g = 0) + 0.5 K. f0: all columns equal to 1e-9 K, and peak equal to the 1-D run to 1e-9 K.
- **G, growth test (added after the rule 3 misses):** U2 and U4 are the largest u over the second and the last quarter of the run. Met if U4 <= 1.1 x U2, U4 of R <=
  1.1 x U4 of T + 1e-5 m/s, and peak <= T + 0.05 K. T must meet U4 <= 1.1 x U2 too; if not, that is reported as a weakness of the test.
- **S, order:** order = slope of log(error) against log(layer thickness), once fitted over the four resolutions and once from the finest two. For T and for density, in each of the
  three wave cases, both orders of R must be >= those of today's reference - 0.1. Also the error of R at each resolution <= 1.2 x today's. Largest errors are reported, not scored.

## Verdict
PASS if R meets every limit. Any miss is a FAIL for its group and for the whole, and is listed; a last-u miss stays a miss whatever the growth test says.
Key off must be bitwise equal to the unmodified commit, otherwise FAIL.
The split refusal is lifted only if 2 and 4 blocks agree with one block to 1e-9 K and 1e-9 m/s with the key on.
Refusals and cost are facts beside the verdict. Column-solve runs and anything else are exploratory and never counted.
Exploratory column solve, peak error of R against today's in the nine cases of rule 2's group g: "equal" within 10 % or 0.01 K, otherwise better or worse; a run that stops is worse
than one that does not.

---

# Amendment of 2026-12-28: recorded exception to the order limit

**Written after scoring.** Everything above this line is the rule as it was saved before the first scored run, byte for byte: SHA-256
`09e914368df710c5b8a8e603d05990347f0dc641e917782bbfa45bb866f3252e`, kept as `rule-4-original.md` and in commit `f40044012031dd6ee85bcebf6c8fab0d5175a903`.
The amendment is a condition of CANOE-245, set after the results were known.

**The verdict stays FAIL, 410 of 415.** Nothing was scored again, and no limit above is changed. The five misses stay misses.

- **Exception:** for `density-over-reference-pressure`, explicit scheme, closure off, an order of convergence of **1.84 to 2.00** on the smooth wave (group S) is
  accepted as a recorded exception to "both orders of R must be >= those of today's reference - 0.1". It is not a pass.
- **What it covers:** the four missed order comparisons: temperature and density, with vapour 0.30 and 0.30 +- 0.10. Both orders count, the one from the finest two
  grids and the one fitted over 192 to 1536 layers. Today's reference gives 2.08 to 2.24 in the same cases.
- **Outside the range,** on either side, is not covered. The test `--case order` of chengcli/snapy#498 fails there. It allows 0.005 on each end, because the ends are
  rounded to two decimals.
- **Not covered:** the fifth miss, the last wind in the 150 K column at rest (0.00103 m/s against 0.00022 m/s, the same with the key off). See chengcli/snapy#497.
