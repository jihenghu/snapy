# Combined note on #454

**DRAFT. C7 is open. Every K1 and K2 row scored so far in phase 1 passes, but neither line is passed as a whole. C5 is not passed. There is no recommendation on #454 yet.**

> Sihe checked this section against the thread. Four items could not be checked there and rest on Xinyue's saved files only: the SHA-256 of `c2-runs-454.md`, the C1 top-layer value (4.74807721368569 K at step 3), the "difference 0" for the C1 whole-column peak, and the line numbers in the score files.

<!-- BEGIN C1-C4 section v4, line 217 updated; SHA-256 2770cc6a277a0293bcb82f4284affa7d86b825c5b57d01c00870e408abd922fa -->
# C1 to C4: contact cases (#454 study, phase 1)

## 1. Result

C1 to C4 test whether a column at a uniform 348 K stays at 348 K when its water vapour jumps from one layer to the next (a "contact"). The error is |T - 348 K|. C3 also tests that the vertical velocity does not grow more with the closure on. "The closure" is the consistent-temperature closure. "Key on" is design A, the net-flux solve.

**All four cases passed. Each was scored once, on one set of runs.**

| Case | What moves | Result | Deciding value | Limit |
|---|---|---|---|---|
| C1 | contact at -40 m/s, explicit step, key off | **PASSED**, 1 of 1 | 6.41e-09 K | below 0.35 K |
| C2 | contact at -4 m/s, key on | **PASSED**, 2 of 2 | 0.0442 K (27.5 s), 0.0792 K (110 s) | below 1 K each |
| C3 | nothing but noise, key on | **PASSED**, 12 of 12 | peak ratio on/off 0.0226 to 0.1632 | at most 1.01, plus a growth test |
| C4 | 0.1 m/s start that dies away, key on | **PASSED**, 2 of 2 | 0.0151 K (27.5 s), 0.0082 K (110 s) | below 1 K each |

Main caveats:

- C1's pass covers the 32 middle layers only. Its end layers reach 7.12 K.
- C2, and C4 with the closure on, do not separate face rule D from P.
- In C3, two of the 12 pairs exceed the growth ratio and pass by the guard that the rule allows.
- C4 says nothing about a steady wind.

Three kinds of runs are kept apart below:

- **Deciding:** they give the verdict. In C2 to C4 these are rule D runs.
- **TEST ONLY:** key on with the closure off, which is not a shipped setting. Reported, except in C3, where rule D's closure-off runs are one half of each deciding pair.
- **Reported only:** rules P and B, main (key off), and C2 at -40 m/s. They decide nothing.

## 2. Provenance

| Item | Value |
|---|---|
| Rule | cshsgy/snapy `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c`, `notes/454_net_flux_solve/rule-text-454.md`, SHA-256 `64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833`. C1: line 21, C2: 23, C3: 25, C4: 27 |
| Scripts | XinyueWang05/snapy `5d8b9a577ccc94d9d781d15ba4d8d0c0f46ece0f`: `score.py` `c432eabe45227e0f79b80e27c74d8c1b9bd3c8169319c40d437116e9291464d0`; `run_c1.py` (C1) `5f169dac8438b691632fca2d5a64b43fb40503815ef7c4265994c8f2265710e4`; `run.py` (C2 to C4) `ac7f2806f506c067ff249587871e505abb73f00fc62e8a32e0afd35dabdbca58` |
| Build | jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, package `3.2.18.dev18+gf3ced0af`, kintera 2.7.8, torch 2.10.0+cu128, CPU, FP64, one thread; `libsnap_release.so` `f9b22068f6b3d65830efa1ba9452cbc3378966e08b2aa372a8d0787027bdb6f0` |

| Case | Deck | Deck SHA-256 |
|---|---|---|
| C1 | `tests/test_consistent_temperature.py` | `e4b72323850f14c701c3be6ae8dec3c866a391253af145d4364f65cb54dc30e0` |
| C2 | `decks/c2.yaml` | `ed17116f9b277dc2d321383ca1a26ec05743b4ef8947b12de7b49d4e356b309e` |
| C3 | `decks/c3.yaml` | `1b3ab8664fded6421d9a14268dd7281f9590744005d39113f78b2ccf4c54fee9` |
| C4 | `decks/c4.yaml` | `4080eb5f7977474e84982670f961ac73686c738d2ac0740d68240693e29cdde1` |

| Score record | SHA-256 |
|---|---|
| C1: saved output of `score.py`, copied in section 9 | `5f7c962e01ddbf7af7bf65abe7a4a78c383e61cf246ac39b24221c2de1418056` |
| C2: c2-score-454.md | `47042ac088df090237c760fbc75eab2220e56e55d37bd2527fbf3958cc31d4dc` |
| C3: c3-score-454.md | `7e5e474901efb9d9323fe99e40578fe071d192d3176731b1637efe23c9063bb4` |
| C4: c4-score-454.md | `9e5af97ba4dc01d26d16a8012231eb30966fa305b0cdb77d14395e0b6b762c0d` |

All columns are 384 layers of 500 m. Layers count from 0 at the bottom; the contact starts between layers 191 and 192. Vapour is given as below/above the contact. Steps count from 1.

## 3. C1: moving contact, explicit step

**Test** (rule line 21): vapour 0.65/0.05 moving at -40 m/s, g = 0, 80 steps of 0.3125 s, key off, closure on.
**Limit:** peak over all steps in the 32 middle layers below 0.35 K; 0.35 to 1.75 K is PARTIAL, not a pass.

| Run | Role | Steps | Peak, K | Limit, K | Outcome |
|---|---|---|---|---|---|
| key off, closure on | deciding | 80 / 80 | 6.414552444766741e-09 | < 0.35 | PASS |

**Verdict: PASSED, 1 of 1.** No floor acted.

**End layers.** Outside the scored layers the error is large. It reaches 7.122563606896449 K in the bottom layer (0) at step 4, and 4.74807721368569 K in the top layer (383) at step 3. It exceeds 0.35 K in layers 0 to 45 and 314 to 383. The rule does not score these layers. The cause is untested. In C4 too, both deciding peaks are at the reflecting top end (layer 383), not at the contact.

**Does not show:** that the whole column stays at 348 K, or anything about the net-flux solve, because the key is off.

## 4. C2: moving contact, net-flux solve

**Test** (rule line 23): vapour 0.65/0.05 at -4 m/s, g = 0, 2200 s, ends filled by the driver.
**Limit:** peak below 1 K at both step lengths, over all steps, in the layers centred within 8 km of the moving contact.

| Rule | Closure | Role | Peak at 27.5 s, K | Peak at 110 s, K |
|---|---|---|---|---|
| D | on | **deciding, PASS** | 0.044171365223292014 | 0.07921992370836506 |
| D | off | TEST ONLY | 7.545502260620424 | 10.989719165820475 |
| P | on | reported only | 0.044171365223292014 | 0.07921992370836506 |
| P | off | TEST ONLY | 7.545502260620424 | 10.989719165820475 |
| B | on | reported only | 0.04190521559735316 | 4.427349249839779 |
| B | off | TEST ONLY | 7.547448948043268 | 12.170048934106944 |
| main | off | reported only | 32.98161958019875 | 738.7164275712175 (1 accepted step, MARKED) |

**Verdict: PASSED, 2 of 2.** Both deciding runs took all steps (80 and 20) and have no floor.

- **C2 does not separate rule P from rule D.** Their saved run files are byte-identical in all 8 pairs. The saved fluxes at -4 m/s have no face where the net flux reverses, and P differs from D only at such faces or where the explicit flux is almost zero.
- Rule B gives 4.427349249839779 K at 110 s with the closure on. It is reported only and does not decide.
- All 14 runs at -40 m/s were rejected, 13 at step 1 and one (main, 27.5 s) at step 3. The rule reports these and does not score them.

**Does not show:** a separate test of rule P; a contact that moves more than one cell per step; closed ends.

## 5. C3: contacts at rest

**Test** (rule line 25): vapour 0.80/0.05 and 0.90/0.05, g = -1e-6 and -10 m/s2, noise of 5e-5 m/s with seeds 1 to 3, 20 steps of 110 s. Each closure-on run is compared with the closure-off run that starts bitwise the same.
**Limit:** peak ratio on/off at most 1.01, **and** growth ratio on/off at most 1.01 or the guard. The guard, quoted from rule line 25: "The growth test also passes if max |w| with the closure on is below 1e-6 m/s after every step from 15 to 20, and is no larger after step 20 than after step 10."

Deciding pairs, rule D. Peaks are rounded here; the unrounded values are in c3-score-454.md.

| Contact | g, m/s2 | Seed | Peak on, K | Peak off, K | Peak ratio | Growth ratio | Passes growth by | Outcome |
|---|---|---|---|---|---|---|---|---|
| 0.80/0.05 | -1e-06 | 1 | 3.464e-06 | 8.729e-05 | 0.0397 | 1.000586 | ratio and guard | PASS |
| 0.80/0.05 | -1e-06 | 2 | 3.326e-06 | 6.786e-05 | 0.0490 | 0.999994 | ratio and guard | PASS |
| 0.80/0.05 | -1e-06 | 3 | 3.613e-06 | 2.214e-05 | 0.1632 | 0.999741 | ratio and guard | PASS |
| 0.80/0.05 | -10 | 1 | 3.450e-06 | 7.673e-05 | 0.0450 | 1.000080 | ratio and guard | PASS |
| 0.80/0.05 | -10 | 2 | 3.314e-06 | 6.747e-05 | 0.0491 | 1.000003 | ratio and guard | PASS |
| 0.80/0.05 | -10 | 3 | 3.618e-06 | 2.470e-05 | 0.1465 | 1.000004 | ratio and guard | PASS |
| 0.90/0.05 | -1e-06 | 1 | 3.937e-06 | 1.741e-04 | 0.0226 | 0.999616 | ratio and guard | PASS |
| 0.90/0.05 | -1e-06 | 2 | 3.763e-06 | 1.227e-04 | 0.0307 | 0.999880 | ratio and guard | PASS |
| 0.90/0.05 | -1e-06 | 3 | 4.040e-06 | 6.151e-05 | 0.0657 | 1.010588 | **guard only** | PASS |
| 0.90/0.05 | -10 | 1 | 3.948e-06 | 1.526e-04 | 0.0259 | 1.000023 | ratio and guard | PASS |
| 0.90/0.05 | -10 | 2 | 3.693e-06 | 1.113e-04 | 0.0332 | 0.999999 | ratio and guard | PASS |
| 0.90/0.05 | -10 | 3 | 4.059e-06 | 6.650e-05 | 0.0610 | 1.128451 | **guard only** | PASS |

**Verdict: PASSED, 12 of 12.**

**Two pairs pass by the guard, not by the ratio:** 0.90/0.05, seed 3, at both gravities. Rule line 25 allows this. The guard holds in all 12 pairs; the largest max |w| after steps 15 to 20 with the closure on is 2.10e-10 m/s.

**What the growth ratio measures here.** The rule's growth is (max(W20, w0) / max(W10, w0))^(1/10), with Wn the largest |w| after step n and w0 = 1e-9 m/s. In all 24 deciding runs W20 is below w0. So the ratio on/off becomes (W10_off / W10_on)^(1/10), and depends on step 10 only. In both guard pairs W10 is lower with the closure on, which puts the ratio above 1:

| Contact, seed | g, m/s2 | W10 on, m/s | W10 off, m/s | (W10_off / W10_on)^(1/10) |
|---|---|---|---|---|
| 0.90/0.05, 3 | -1e-06 | 5.713963797888943e-09 | 6.348597410720655e-09 | 1.010588 |
| 0.90/0.05, 3 | -10 | 6.613513734164499e-09 | 2.2144163318659243e-08 | 1.128451 |

**Reported only:**

- Rules P and B: `score.py` prints PASS for all 24 pairs. The same two set-ups pass by the guard.
- Main: all 12 runs print NO PASS. Each was rejected, at step 2 (5 runs) or step 3 (7 runs).
- P and D differ in all 24 matching runs. With the closure on, peaks differ by at most 5.2e-13 K. With it off, P's peak is 2 % to 67 % larger, at most 3.3e-05 K. The cause is untested.

**Does not show:** a lower growth with the closure on in every pair; the behaviour of a moving contact; what makes main fail.

## 6. C4: drift that dies away, with gravity

**Test** (rule line 27): vapour 0.80/0.05, g = -10 m/s2, 2200 s between reflecting ends, starting at 0.1 m/s downward plus noise of 5e-5 m/s, seed 1.
**Limit:** peak below 1 K at both step lengths, whole column, at the end of every accepted step.

| Rule | Closure | Role | Peak at 27.5 s, K | Peak at 110 s, K |
|---|---|---|---|---|
| D | on | **deciding, PASS** | 0.015064014332494935 | 0.008220227142430758 |
| D | off | TEST ONLY | 5.119195205433073 | 1.7141306822559272 |
| P | on | reported only | 0.015064014411962035 | 0.008220227773676925 |
| P | off | TEST ONLY | 6.3142402038595264 | 1.773420780161075 |
| B | on | reported only | 0.015064014112681434 | 0.00822022804777589 |
| B | off | TEST ONLY | 6.314203317392526 | 1.7734088851898946 |
| main | off | reported only | 53.48852087344062 | 287.8704781719256 (1 accepted step) |

**Verdict: PASSED, 2 of 2.** Both deciding runs took all steps (80 and 20) and have no floor.

- **The deciding peaks are in the top layer, 383, at the reflecting end,** not at the contact.
- With the closure off, rule D's peak is 340 times as large at 27.5 s and 209 times at 110 s. It is at the contact (layer 192).
- **With the closure on, D, P and B agree within 9.1e-10 K. C4 does not separate the rules there.** With it off, P and B peak above D by 1.20 K (27.5 s) and 0.06 K (110 s). The cause is untested.
- Main at 110 s was rejected at step 2. Its peak comes from its one accepted step. The cause is untested.

**Does not show: anything about a steady wind.** The starting velocity is not kept up. In the deciding runs the largest |w| at 2200 s is 3.4e-07 m/s (27.5 s) and 4.5e-09 m/s (110 s). C4 also covers only one contact and one seed.

## 7. Sihe's replications: reported, not scored

Sihe ran these on a separate build of `f3ced0af`. The scored results stay those above.

| Case | Quantity | Sihe | Scored run | Difference | Post |
|---|---|---|---|---|---|
| C1 | peak, middle layers, K | 6.41443875792902e-09 | 6.414552444766741e-09 | 1.8e-5 relative | 1798600915.506699 |
| C1 | peak, whole column, K | 7.122563606896449 (layer 0, step 4) | 7.122563606896449 | 0 | 1798600915.506699 |
| C2 | D on, 27.5 s, K | 0.044171365223292014 | 0.044171365223292014 | 0 | 1798602409.926909 |
| C2 | D on, 110 s, K | 0.079219923708024 | 0.07921992370836506 | 4e-12 relative | 1798602409.926909 |
| C2 | D off, 27.5 s, K (TEST ONLY) | 7.5455022606205375 | 7.545502260620424 | 2e-14 relative | 1798602409.926909 |
| C2 | D off, 110 s, K (TEST ONLY) | 10.989719165798476 | 10.989719165820475 | 2e-12 relative | 1798602409.926909 |
| C3 | 24 deciding runs, peaks | table below | c3-score-454.md | 13 of 24 identical in every digit; largest 1.36e-12 K (0.80, g = -10, seed 1, off) | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798607105965859, first posted rounded in https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798604294063389 |
| C3 | growth ratio, 12 pairs (the post gives only the ratio, not per-arm growth values) | table below | table below | at most 2.8e-5; same two pairs by the guard | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798604294063389 |
| C3 | W10, g = -1e-6, on / off, m/s | 5.713963797888943e-09 / 6.348597410720655e-09 | as in section 5 | identical in every digit | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798607105965859 |
| C3 | W10, g = -10, on / off, m/s | 6.613513734164499e-09 / 2.2144163318658694e-08 | as in section 5 | on: identical in every digit; off: 5.5e-22 m/s, 2.5e-14 relative, equal when rounded to 14 significant digits. Likely cause, untested: rounding that differs between builds | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798607105965859 |
| C4 | D on, 27.5 s, K | 0.015064014332438092 | 0.015064014332494935 | 5.7e-14 K, about one FP64 step at 348 K | 1798606272.006889 |
| C4 | D on, 110 s, K | identical in every digit | 0.008220227142430758 | 0 | 1798606272.006889 |
| C4 | D off, 27.5 s, K (TEST ONLY) | 5.11919520542483 | 5.119195205433073 | 8.2e-12 K | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798605869632349 |
| C4 | D off, 110 s, K (TEST ONLY) | 1.7141306822763909 | 1.7141306822559272 | 2.0e-11 K | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798605869632349 |

The 24 reported-only runs of C2 were not replicated.

Sihe's C3 replication, rule D, 24 runs: reported, not scored. Sihe reports exit status 0 and "C3: PASSED, 12 of 12 deciding rows pass" from `score.py` on these runs.

| Contact | g, m/s2 | Seed | Peak on, K (Sihe) | Peak off, K (Sihe) | Growth ratio on/off (Sihe) | Growth ratio on/off (scored run) |
|---|---|---|---|---|---|---|
| 0.80 | -1e-6 | 1 | 3.464335463831958e-06 | 8.729214545155628e-05 | 1.000580 | 1.000586 |
| 0.80 | -1e-6 | 2 | 3.3255786888730654e-06 | 6.785562442246373e-05 | 0.999993 | 0.999994 |
| 0.80 | -1e-6 | 3 | 3.613289209170034e-06 | 2.214152567603378e-05 | 0.999769 | 0.999741 |
| 0.80 | -10 | 1 | 3.4501608183745702e-06 | 7.672669880776084e-05 | 1.000082 | 1.000080 |
| 0.80 | -10 | 2 | 3.314266280085576e-06 | 6.746890380782133e-05 | 1.000002 | 1.000003 |
| 0.80 | -10 | 3 | 3.61830217343595e-06 | 2.4703825545202562e-05 | 1.000004 | 1.000004 |
| 0.90 | -1e-6 | 1 | 3.9373964568767406e-06 | 0.00017414093576917367 | 0.999616 | 0.999616 |
| 0.90 | -1e-6 | 2 | 3.7629579310305417e-06 | 0.0001226543373604727 | 0.999880 | 0.999880 |
| 0.90 | -1e-6 | 3 | 4.040207556954556e-06 | 6.151311828261896e-05 | 1.010588 | 1.010588 |
| 0.90 | -10 | 1 | 3.94800628100711e-06 | 0.00015262019439887808 | 1.000024 | 1.000023 |
| 0.90 | -10 | 2 | 3.6933616911483114e-06 | 0.00011131710891731927 | 0.999999 | 0.999999 |
| 0.90 | -10 | 3 | 4.058703609643999e-06 | 6.650085936144023e-05 | 1.128451 | 1.128451 |

Against the scored run at full precision, 13 of the 24 peaks are identical in every digit. The largest absolute difference is 1.36e-12 K (1.8e-8 relative), for 0.80, g = -10, seed 1, closure off. The largest relative difference is 3.43e-8 (1.14e-13 K), for 0.80, g = -10, seed 2, closure on. The growth ratios differ by at most 2.8e-5, for 0.80, g = -1e-6, seed 3. The causes are untested.

When rounded to seven digits, two closure-off peaks differ from the scored run by 1 in the last digit. Their real differences are 6.25e-13 K (9.2e-9 relative) for 0.80, g = -1e-6, seed 2, and 5.68e-13 K (2.3e-8 relative) for 0.80, g = -10, seed 3. Both pairs lie on either side of a rounding boundary, so the seventh-digit mismatch comes only from rounding.

## 8. Limits of the evidence, and what is still open

- The scored runs use one machine, one build, CPU and FP64, in one column.
- Each case is judged on its own limit. A pass says nothing outside the set-ups listed.
- C1's end layers, main's rejections, and the differences between D and P in C3 and C4 have no tested cause.
- `score.py` does not compute the conservation lines K1 and K2 for any of these runs.

**Still open in phase 1:**

- **C7** (cost) has no scored result yet.
- **C5 is not passed:** two of its 31 scored comparisons are marked, both on `fp32_chemistry`, because the species clamp acted. All K1 and K2 rows scored so far on C5 pass.

## 9. C1 output of `score.py`, verbatim

C1 has no separate score document, so its saved output is copied here.

```
C1 | prototype f3ced0af4fbdfe593174af89bb7ae1f2b8123c47 | score.py SHA-256 c432eabe45227e0f79b80e27c74d8c1b9bd3c8169319c40d437116e9291464d0
  not checked here, compare by hand with the agreed contact driver run.py: SHA-256 ac7f2806f506c067ff249587871e505abb73f00fc62e8a32e0afd35dabdbca58
files read and floors (R 51):
  b7ff0e08353e4c82eeb2dd7232162ec59c7cbd5c73e279475bf34bdc2fbc0da0  C1/meta.json
  4b2b797bfb8ab0485ee67e408e57fa031f544c55abb86a53552eda0c1c7f56a7  C1/deck-used.yaml
  9e9f76167f31bf7beb6e2426cb60d9d8ac112d069eff25ec4cec4f66adc32d55  C1/run.npz
    C1: 80 steps taken, 0 rejected; all steps taken; floors that mark (cells by state): none; exempt under F3: none; in the rejected attempt: none
decides | run | values | outcome
yes | rule off, closure on, 0.65/0.05, g 0, u -40 m/s, dt 0.3125 s | peak |T - 348 K| 6.414552444766741e-09 K; gate 0.01 m/s, read back | PASS
C1: PASSED, 1 of 1 deciding rows pass
```

## 10. Check table for Sihe

| Code | Source | SHA-256 |
|---|---|---|
| S1 | C1 output, section 9 | `5f7c962e01ddbf7af7bf65abe7a4a78c383e61cf246ac39b24221c2de1418056` |
| S2 | c2-score-454.md | `47042ac088df090237c760fbc75eab2220e56e55d37bd2527fbf3958cc31d4dc` |
| S3 | c3-score-454.md | `7e5e474901efb9d9323fe99e40578fe071d192d3176731b1637efe23c9063bb4` |
| S4 | c4-score-454.md | `9e5af97ba4dc01d26d16a8012231eb30966fa305b0cdb77d14395e0b6b762c0d` |
| Q2 | c2-runs-454.md | `13b9b490ea5af6e9f5c8112a2845b0726ed7a2f810d2ffa904d024a774bb079e` |
| Q3 | c3-runs-454.md | `7ba974ef79e381356aa70f8f395d04c9e02f22ce33e14cbf29a8640d666856cd` |
| Q4 | c4-runs-454.md | `ab6b8dc419dfd9bcc0fd5e0654a0f026c71a0f6e445ffcb489c86ccdd780e396` |
| R | rule file | `64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833` |
| N1 | C1 `run.npz` (listed in S1) | `9e9f76167f31bf7beb6e2426cb60d9d8ac112d069eff25ec4cec4f66adc32d55` |

"Line" is the line in the source file.

| Claim or number | Source | Line or field |
|---|---|---|
| C1 peak 6.414552444766741e-09 K, PASS | S1 | 9 |
| C1 last line, 1 of 1 | S1 | 10 |
| C1: 80 steps, no floor | S1 | 7 |
| C1 limit 0.35 K, 32 middle layers | R | 21 |
| C2 limit 1 K, both step lengths, 8 km window | R | 23 |
| C3 limits, growth, guard, w0 | R | 25 |
| C4 limit 1 K, whole column, all steps | R | 27 |
| C2 last line, 2 of 2 | S2 | 6 |
| C2 rule D, closure on, 27.5 s: 0.044171365223292014 K | S2 | 285 |
| C2 rule D, closure on, 110 s: 0.07921992370836506 K | S2 | 286 |
| C2 rule D, closure off, 110 s: 10.989719165820475 K | S2 | 287 |
| C2 rule D, closure off, 27.5 s: 7.545502260620424 K | S2 | 288 |
| C2 rule P, closure off, 110 s: 10.989719165820475 K | S2 | 293 |
| C2 rule P, closure off, 27.5 s: 7.545502260620424 K | S2 | 294 |
| C2 rule P, closure on, 110 s: 0.07921992370836506 K | S2 | 297 |
| C2 rule P, closure on, 27.5 s: 0.044171365223292014 K | S2 | 298 |
| C2 rule B, closure off, 110 s: 12.170048934106944 K | S2 | 301 |
| C2 rule B, closure off, 27.5 s: 7.547448948043268 K | S2 | 302 |
| C2 rule B, closure on, 110 s: 4.427349249839779 K | S2 | 305 |
| C2 rule B, closure on, 27.5 s: 0.04190521559735316 K | S2 | 306 |
| C2 main, 110 s: 738.7164275712175 K | S2 | 309 |
| C2 main, 27.5 s: 32.98161958019875 K | S2 | 310 |
| C2: D and P files byte-identical, 8 pairs; no reversed face | S2 | 62 |
| C2 at -40 m/s: main, 27.5 s, rejected at step 3 | S2 | 312 |
| C2 deciding runs: no floor | S2 | 99 |
| C3 last line, 12 of 12 | S3 | 6 |
| C3 0.80, g -1e-06, seed 1: peak ratio 0.0397, growth ratio 1.000586 | S3 | 27 |
| C3 0.80, g -1e-06, seed 2: peak ratio 0.0490, growth ratio 0.999994 | S3 | 28 |
| C3 0.80, g -1e-06, seed 3: peak ratio 0.1632, growth ratio 0.999741 | S3 | 29 |
| C3 0.80, g -10, seed 1: peak ratio 0.0450, growth ratio 1.000080 | S3 | 30 |
| C3 0.80, g -10, seed 2: peak ratio 0.0491, growth ratio 1.000003 | S3 | 31 |
| C3 0.80, g -10, seed 3: peak ratio 0.1465, growth ratio 1.000004 | S3 | 32 |
| C3 0.90, g -1e-06, seed 1: peak ratio 0.0226, growth ratio 0.999616 | S3 | 33 |
| C3 0.90, g -1e-06, seed 2: peak ratio 0.0307, growth ratio 0.999880 | S3 | 34 |
| C3 0.90, g -1e-06, seed 3: peak ratio 0.0657, growth ratio 1.010588 | S3 | 35 |
| C3 0.90, g -10, seed 1: peak ratio 0.0259, growth ratio 1.000023 | S3 | 36 |
| C3 0.90, g -10, seed 2: peak ratio 0.0332, growth ratio 0.999999 | S3 | 37 |
| C3 0.90, g -10, seed 3: peak ratio 0.0610, growth ratio 1.128451 | S3 | 38 |
| W10 at g -1e-06: on 5.713963797888943e-09, off 6.348597410720655e-09 | S4 | 108 |
| W10 at g -10: on 6.613513734164499e-09, off 2.2144163318659243e-08 | S4 | 109 |
| C3 largest guard value 2.10e-10 m/s (0.80, g -1e-06, seed 2) | S3 | 49 |
| C3: W20 below w0 in all 24 runs | S3 | 61 |
| C3 main: 12 NO PASS, step 2 (5) and step 3 (7); first of 12 lines | S3 | 697 |
| C3 P and B: 24 pairs print PASS; first line | S3 | 721 |
| C3 D against P, closure on: at most 5.2e-13 K | S3 | 146 |
| C3 D against P, closure off: 2% to 67%, 3.3e-05 K | S3 | 147 |
| C3 starts bitwise equal | Q3 | 65 |
| C4 last line, 2 of 2 | S4 | 6 |
| C4 rule D, closure on, 27.5 s: 0.015064014332494935 K | S4 | 182 |
| C4 rule D, closure on, 110 s: 0.008220227142430758 K | S4 | 183 |
| C4 rule D, closure off, 110 s: 1.7141306822559272 K | S4 | 184 |
| C4 rule D, closure off, 27.5 s: 5.119195205433073 K | S4 | 185 |
| C4 rule P, closure off, 110 s: 1.773420780161075 K | S4 | 186 |
| C4 rule P, closure off, 27.5 s: 6.3142402038595264 K | S4 | 187 |
| C4 rule P, closure on, 110 s: 0.008220227773676925 K | S4 | 188 |
| C4 rule P, closure on, 27.5 s: 0.015064014411962035 K | S4 | 189 |
| C4 rule B, closure off, 110 s: 1.7734088851898946 K | S4 | 190 |
| C4 rule B, closure off, 27.5 s: 6.314203317392526 K | S4 | 191 |
| C4 rule B, closure on, 110 s: 0.00822022804777589 K | S4 | 192 |
| C4 rule B, closure on, 27.5 s: 0.015064014112681434 K | S4 | 193 |
| C4 main, 110 s: 287.8704781719256 K | S4 | 194 |
| C4 main, 27.5 s: 53.48852087344062 K | S4 | 195 |
| C4 deciding peaks in layer 383 | S4 | 27 |
| C4 deciding peaks in layer 383, 110 s | S4 | 28 |
| C4 closure off: 340 and 209 times | S4 | 58 |
| C4 closure on: D, P, B within 9.1e-10 K | S4 | 59 |
| C4 closure off: 1.20 K and 0.06 K | S4 | 60 |
| C4 max abs w at 2200 s, 27.5 s: 3.4e-07 m/s | S4 | 52 |
| C4 max abs w at 2200 s, 110 s: 4.5e-09 m/s | S4 | 53 |
| C4 main, 110 s: 1 of 20 steps | S4 | 40 |
| C4 deciding runs: 80/80 and 20/20, no floor | Q4 | 96 |
| Library and C4 deck hash | Q4 | 85 |
| C3 deck hash | Q3 | 16 |
| C2 deck hash | Q2 | 16 |
| C1 end layers: 7.122563606896449 K (layer 0, step 4), 4.74807721368569 K (layer 383, step 3), above 0.35 K in layers 0-45 and 314-383 | N1 | field `temperature`, accepted steps |
| C1 deck and `run_c1.py` hashes | `score.py` | lines 44 and 48 |
| C3 guard, quoted sentence | R | 25 |
| Section 7, Sihe's C3 table: 24 peaks, 12 growth ratios, 12 of 12 | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798607105965859; rounded peaks in https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798604294063389 | 12-pair table and text |
| Section 7, C3 table, peaks and growth ratios of the scored run | S3 | 27 to 38 |
| Section 7, two closure-off peaks at a rounding boundary, scored run | S3 | 28 and 32 |
| Section 7, C3 W10, four values from Sihe | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798607105965859 | item 2 |
| Section 7, C4 D off: 5.11919520542483 K (27.5 s), 1.7141306822763909 K (110 s) | https://athena-snap.slack.com/archives/C0C2D3PCW20/p1798605869632349 | - |
| Section 7, Sihe's other values | posts named there | - |
| Section 8, what is open | Sihe's post 1798606272.006889 | last paragraph |
<!-- END C1-C4 section v4 -->

---

# Background, design A and open points (parts taken over from the older draft)

This part is separate from the C1 to C4 section above and changes nothing in it. It takes over what still holds from my unpublished draft of 2026-12-26. **It makes no recommendation.**

- **Evidence.** "Column model" is a stand-alone single-step or multi-step model of the column solve. "Prototype" is design A in snapy, at jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`: CPU, FP64, off by default. A column-model number is not a scored phase 1 result. [[P2:788](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L788)]
- **Corrected numbers.** The column model once had two mean-flow terms too large. All design A numbers with a mean flow below are the corrected ones, not those of the older draft. Sihe checked the correction by reading, without column runs, and found every verdict unchanged. That check does not cover the design A texts added at `545109f71046098396719b9fd2fdb2897d1b78c5` and after. [[P2:7-14](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L7-L14)] [[P2:20](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L20)]
- **Contacts** are written as vapour mass fraction below/above, for example 0.80/0.05. Layers are 500 m deep unless stated.

## A. What goes wrong today

At one face, the explicit flux moves mass A and the implicit correction moves mass B. Each carries the composition of its own upwind side. When A and B oppose, their sum exchanges gas even where the net mass flux is small: [[EQ:31-38](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L31-L38)]

```
a_n + b_n = y_dom,n (A + B) - min(|A|,|B|) (y_up,n - y_low,n)
            net transport     exchange at zero net mass
```

The second term is an artefact of the splitting. Nothing in the equations corresponds to it.

**What the #454 key does.** It removes the second term in the first solve, so the species move with the upwind composition of the net transfer. [[EQ:40-46](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L40-L46)]

- Mass, species and energy are conserved. Partial densities stay non-negative if the cell's inventory was non-negative before the key acted. [[EQ:211](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L211)]
- **The heat does not follow.** The energy flux of the solve is left as it was, so the key does not make the temperature at a contact right. [[EQ:67](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L67)] [[EQ:216](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L216)]
- **The filter's second solve can leave new opposing pairs.** Largest water flux of a pair at the contact, in kg/m²/s: [[EQ:120-127](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L120-L127)]

| column width, step | CFL | removed in the first solve | left by the second solve | ratio |
|---|---:|---:|---:|---:|
| 18 km, 10 s | 1.2 | 9.6e-3 | 1.24e-3 | 13 % |
| 18 km, 10 s | 1.5 | 9.6e-3 | 1.82e-3 | 19 % |
| 72 km, 60 s | 1.2 | 9.6e-3 | 9.1e-5 | 0.9 % |
| 72 km, 60 s | 1.5 | 9.6e-3 | 1.3e-4 | 1.4 % |

An earlier equations draft gave these in kg/m². That unit was wrong. [[EQ:234](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L234)]

## B. Growth at a contact at rest, with today's solve

The key does not make a steep contact stable. Growth is the factor per step of a small perturbation; 1.000 means none. [[EQ:75-83](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L75-L83)]

**110 s steps, key on, filter off** [[EQ:77-83](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L77-L83)]

| gravity (m/s²) | 0.80/0.05 | 0.90/0.05 |
|---|---:|---:|
| 0 | 1.473 | 5.219 |
| -1e-6 | 1.000 | 1.000 |
| -10 | 1.000 | 2.405 |

- **Tiny gravity is not zero gravity.** A run at -1e-6 cannot stand in for one at zero: any nonzero gravity switches on the balanced vertical reconstruction. [[P2:397-400](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L397-L400)]
- With the key off, growth at -10 is 637 and 1732 per step. [[EQ:88](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L88)]

**0.80/0.05, g = -10, filter on, nine seeds:** key in the first solve only, or in both. [[P2:360-366](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L360-L366)]

| step | first solve only | both solves |
|---|---:|---:|
| 150 s | 2.02-2.09 | 2.02-2.09 |
| 200 s | 1.086-1.123 | 1.225-1.293 |
| 250 s | 1.61-1.63 | 2.12-2.22 |

- This supports the key in the first solve only at 200 and 250 s, and shows no difference at 150 s. [[P2:368-370](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L368-L370)]
- Neither choice is stable at these steps. Why growth is not monotonic in the step is unknown. [[P2:371-377](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L371-L377)]
- **Not measured:** first only against both where a clamp acts. [[P2:381](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L381)]

## C. Does the key change a converged answer? (Xinyue)

> Source: Xinyue's report "Does the counterflow key change a converged answer?", a PDF posted in the study thread, SHA-256 `1a95b958043f8566d30653d15f933b0f4e18c454d725e800c3a89399aa6f88ec`. It is not on GitHub. Page numbers below refer to it.
>
> **In this section only, "key on" means the key of #454** at `b495250d46ffa780a8ea830daa4243a84991971e`, not design A as in section 1.

- **No converged difference between key on and key off was found, and no counter-example,** where the time step resolves the motion. This is numerical evidence over the cases run, not a proof. (p. 1)
- **What converges is the volume-mean (L1) error.** The maximum temperature error at sharp moving contacts does not fall, with the key on, with it off, or without VIC. (pp. 6, 8)
- **Formally undecided:** the sharp contacts moving at +100 and -100 m/s, and the columns GE, GF, GD and GB, when layer depth and time step are halved together. They miss the report's own order threshold with the key on and off alike. (pp. 1, 3-5, 8)
- **Steep contacts at rest, above an onset step:** with the key on, the error grows by a fixed factor per step, and the growth persists when layer depth and time step are halved together. With the key off the same path is far more unstable. (p. 1)
- **Moving contacts at a fixed layer depth:** in the two worst of 174 contacts the temperature error is 9.5 to 16.1 % larger with the key on. When layer depth and time step are halved together, this gap falls to 0.9 % and 0.3 % at the finest level. For the sharp contact at -100 m/s it is still about 3 % there, with HLLC and with LMARS. (pp. 1, 4, 5, 8)
- **Sharp 2-D contact: undecided** against a reference. The explicit runs themselves converge only slowly there at 20 m/s, and do not settle at 1 m/s. (p. 7)
- **How fast the on-off difference falls at sharp contacts in motion** (last two halvings):
  - At a fixed layer depth its order in the time step is 0.89 to 0.99 at -100 m/s (HLLC and LMARS) and in GE. With the +100 m/s and oscillating contacts and GF included it is 0.89 to 1.06. (pp. 2-6, 8)
  - At a fixed Courant number, with HLLC, it is 0.54 to 0.72 for -100 m/s, GE and GF, and 0.38 to 0.55 for +100 m/s, not 1. (pp. 2-5)
  - With LMARS it is 0.53 to 0.62 at -100 m/s and -0.23 to 0.46 at +100 m/s. At +100 m/s the difference is below 0.1 % of the error. (pp. 1, 8)

My own equations draft, not Xinyue's report, measured these orders for the on-off difference in H₂O density, in a column with a 5 m/s standing sound wave: [[D:163-172](https://github.com/jihenghu/snapy/blob/6a4b75eb17bc67798fe6d0ca3fdc67c2789751d7/notes/454-counterflow-equations-draft.md?plain=1#L163-L172)]

| refinement, 16 s | smooth profile | sharp contact |
|---|---:|---:|
| layer depth and step halved together | 1.95-2.02 | 1.11-1.76 |
| step halved, 192 cells | 0.93-1.00 | 0.80-0.98 |

Over 160 s the orders are lower: 1.32-1.60 and 1.00-1.53 when both are halved, 0.31-0.69 and 0.71-0.84 when only the step is.

**The report does not contain this case, so it does not verify the table.** The sharp-contact orders of 1.11-1.76 are well above the report's orders for the ±100 m/s contacts, GE and GF, and should not be applied to them.

## D. Design A: one net flux

A solves for one mass transfer per face, and species and heat follow it. An opposing pair then cannot arise, so the #454 key has nothing left to do. [[P2:88](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L88)]

For one Runge-Kutta stage, L and R are the cells below and above the face, Z = rho c, d is the donor cell, dt the full step and h the implicit step of the stage: [[P2:68-82](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L68-L82)]

```
S  = S_A + dS,   S_A = A/(dt rho_d),   dS = (Z_L dv_L + Z_R dv_R + dp_L - dp_R)/(Z_L + Z_R)
dP = (Z_R dp_L + Z_L dp_R + Z_L Z_R (dv_L - dv_R))/(Z_L + Z_R)
F  = A + h rho_d dS + h S_A drho_d
F_n = y_n,f F,   G = H_f F
```

h/dt is 1, 1/4 and 2/3 in the three stages. [[P2:82](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L82)] The unknowns are density, momentum and pressure, so the blocks are 3x3 for any number of species. [[P2:86](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L86)]

- **Conserved exactly, with closed ends:** mass, each species, and energy plus potential energy. [[P2:282-284](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L282-L284)]
- **Proved for a narrow case only:** no growth at rest, without gravity, at uniform temperature and pressure, with donor-cell reconstruction and without the limit. Gravity, WENO5, the filter, the closure and a mean flow are outside the proof. [[P2:292-298](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L292-L298)]
- **Limit on the net flux.** A cell cannot send out more of a gas than it holds. [[P2:244-256](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L244-L256)]

### The face rule: the old rule (D), provisional

D uses the explicit flux's own species and heat, and the donor cell on reversed and near-zero faces. [[P2:131](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L131)] Cheng ruled that it is the working rule until this note. [[PL:464](https://github.com/jihenghu/snapy/blob/9af2e0288fecfa73e51edcbcab2638857a32fc45/notes/454_net_flux_solve/prototype-plan-454-v2.md?plain=1#L464)] B and P were tested and not chosen. K is withdrawn. [[P2:132-134](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L132-L134)]

**Known misses of D:**

| limit | result |
|---|---|
| heat left by the limit, bound under 0.1 K | missed in 4 moving 0.95/0.05 contacts: bound up to 4.93 K, measured up to 1.5 K [[P2:141](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L141)] |
| contacts within 1e-9 K of rule K | missed in 24 of 51, by at most 2.3e-7 K; 16 strong-noise runs left out, up to 2.1e-4 K [[P2:142](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L142)] |
| smooth profiles, closure at gate 0 | **not passed**: 9 misses in order; 24 misses against the closure off, density error up to 67 times; 8 against gate 0.01. I set these limits alone; they were not agreed with Xinyue and Sihe beforehand. The failures are for design A with the closure at gate 0 [[P2:146-150](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L146-L150)] |
| new extremes of a gas | D is the reference here, so it cannot miss. Its own reach 5.4 % of the gas's jump within a step and 0.12 % at the end of one [[P2:184-190](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L184-L190)] |

No rule meets all six limits set for the rules. [[P2:459](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L459)]

**Large steps at a strong contact.** A 0.95/0.05 contact at +40 m/s crosses 0.9 of a layer per 11.25 s step. The peak error is 5.05 K (g = -10) and 5.27 K (g = 0) with D, and 5.10 and 5.35 K with P. At half the step it is 1.46 and 1.90 K. This is a limitation of A, not of one face rule. [[P2:494-505](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L494-L505)]

### Growth with A, column model

Largest growth per step at rest, 0.65, 0.80 and 0.90 over 0.05, g = 0 and -10, 110 to 250 s, filter off, 24 cases each: [[P2:318-327](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L318-L327)]

| scheme | largest growth | unstable cases |
|---|---:|---:|
| today, key off | 10724 | 24 |
| today, key on | 50.4 | 17 |
| A, rule D | 1.0000 | 0 |
| B1c, the fallback | 1.0000 | 0 |

B1c keeps today's matrix and changes one entry. It exists only in the column model and has no limit on the net flux. [[P2:87](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L87)] [[P2:788](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L788)]

In a wind that lasts, A without the closure stays wrong at a contact. With the closure at gate 0 all 27 runs are valid and at most 0.1 K, but at 110 s the comparison with today's solve is undecided, because today's solve has no valid run there. Against A with the closure off, the 3 groups at 0.005 m/s are undecided too. [[P2:432-436](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L432-L436)]

## E. Prototype results outside C1 to C5 and C7

Rule D, CPU, FP64. None of these is a phase 1 line, and the pass/fail rule for them is still a draft, not agreed as a whole: [[DR:3](https://github.com/jihenghu/snapy/blob/25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d/notes/454_net_flux_solve/rule-draft-454-v2.md?plain=1#L3)], at jihenghu/snapy `25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d`.

| test | result |
|---|---|
| moving contact 0.65/0.05 at -40 m/s, 8 columns, filter and closure on (T3 of H2) | pass: 0.149 K (g = -0.001) and 0.172 K (g = -10), limit 0.3 K [[P2:775](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L775)] |
| L3, no gas below zero in a whole run | met [[J3:17](https://github.com/jihenghu/snapy/blob/7cf4f02050bfab0641fe7732192e11f34afc2699/notes/454_l356_results/l356-judge-output-454.md?plain=1#L17)] |
| L4, conservation with the limit acting | pass, 4 of 4: at most 5.9e-16, limit 1e-12 [[J4:9](https://github.com/jihenghu/snapy/blob/df8aae1845c5622d63ec0d2fd37fb83c03aa7ee9/notes/454_l356_results/l4-judge-output-454.txt?plain=1#L9)] [[J4:53](https://github.com/jihenghu/snapy/blob/df8aae1845c5622d63ec0d2fd37fb83c03aa7ee9/notes/454_l356_results/l4-judge-output-454.txt?plain=1#L53)] |
| L5 and L6 | pass [[J3:32](https://github.com/jihenghu/snapy/blob/7cf4f02050bfab0641fe7732192e11f34afc2699/notes/454_l356_results/l356-judge-output-454.md?plain=1#L32)] [[J3:124-125](https://github.com/jihenghu/snapy/blob/7cf4f02050bfab0641fe7732192e11f34afc2699/notes/454_l356_results/l356-judge-output-454.md?plain=1#L124-L125)] |
| T2 on 8 columns | not run [[P2:775](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L775)] |

## F. The closure in the explicit scheme (Sihe's part 3)

At a moving contact the face density and the face composition are reconstructed separately and need not belong to one temperature. The closure sets the face density from the face's pressure, composition and temperature. [[P3:69](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L69)] [[P3:32](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L32)] The scored explicit case is C1 above. Further explicit runs, not scored in phase 1:

- **18 moving cases:** at most 0.037 K with the closure on. [[P3:102](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L102)]
- **Lasting wind, 42 runs scored by Xinyue under Xinyue's own rule:** at 0.02 and 0.1 m/s all 10 contacts pass with the closure on (0.0075, 0.0131 and 0.0208 K for 0.65, 0.80 and 0.90 over 0.05). With it off all 13 fail. [[P3:125](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L125)]
- **Gap below the gate:** at 0.005 m/s, under the 0.01 m/s gate, the closure does nothing and all 3 contacts fail. [[P3:125](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L125)]
- **Not safe with today's column solve:** in a slow uniform drift of 0.02 to 0.1 m/s, with 110 s steps and gravity, it raises the error to 1.81-14.2 K. [[P3:95-97](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L95-L97)] The combination is refused in Sihe's code. [[P3:98](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L98)]
- **Cost in the explicit scheme:** +12 to +14 % per step in one column and +21 to +23 % on a 2-D slab. This misses Sihe's 5 % bar. [[P3:61](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L61)]

## G. Related issues

- **#494** (a moving contact goes wrong once gravity is nonzero) is on main and not caused by #454: the key-off run matches main. [[EQ:183-189](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md?plain=1#L183-L189)] The density reference that causes it also holds a contact at rest, so removing it is not a fix. [[P2:412](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L412)] [#498](https://github.com/chengcli/snapy/pull/498) is a draft for the explicit scheme only. It is off by default and fails its own rule, with 410 of 415 comparisons within limits.
- **#496** (Jupiter cloud mass grows with the time step) stays open. *Reported by Tianhao and quoted with Tianhao's agreement; not rerun by me:* as the step shrinks, main tends to about 7.78e16 kg, and a test build that moves species with the net flux gives 7.787e16 kg. The two agree within 1 %. This does not show that the value is physically right. [[P2:212-217](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L212-L217)]
- **Design A has no Jupiter result,** and no face rule is shown to pass both the species limits and the Jupiter case. [[P2:201](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L201)] [[P2:224](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L224)]

## H. Literature (read by Sihe)

| source | what it does | bearing |
|---|---|---|
| WRF-ARW v4 technical note | species advected once, with the acoustic loop's mass flux [[LIT:17](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L17)] | no pair to cancel |
| IFS-FVM, Kühnlein et al. 2019 | one advector for mass, species and heat [[LIT:18](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L18)] | same principle as A, but the advector is set before the implicit solve |
| Gardner et al. 2018 | nearly cancelling vertical transport terms should be handled together; dry momentum only [[LIT:19](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L19)] | analogy |
| Gross et al., coupling review | consistent transport; written about physics coupling [[LIT:20](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L20)] | analogy |
| Abgrall 1996; Johnsen 2008 | what is uniform across a contact must be reconstructed as uniform [[P3:75-76](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L75-L76)] | supports the closure for pressure and velocity; temperature is Sihe's inference |

The models read avoid the pair by construction. [[LIT:24](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L24)] Several standard papers could not be read. [[LIT:31](https://github.com/cshsgy/snapy/blob/3c25fcaca5730b0a50be05e1b6aebc50205f8afd/figs/vic484/r454-round/seat3.md?plain=1#L31)]

## I. Phase 1 lines that are still open, and K1 and K2

- **C5: not passed.** Scored once: 31 of 31 scored comparisons are bitwise equal, 29 pass and 2 are marked, both on `fp32_chemistry`, because the species clamp acted. [[PL:3](https://github.com/jihenghu/snapy/blob/9af2e0288fecfa73e51edcbcab2638857a32fc45/notes/454_net_flux_solve/prototype-plan-454-v2.md?plain=1#L3)]
- **C7: no scored result.** It compares one full stage with the closure on and off, limit +15 %. [[R:37](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L37)]
- **K1 (mass, momentum, and energy plus potential energy): every row scored so far in phase 1 passes,** vertical momentum included. K1 is not passed as a whole: columns with an open end are reported only, and phase 2 must first define the export through that end. [[R:43](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L43)] [[DR:79-80](https://github.com/jihenghu/snapy/blob/25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d/notes/454_net_flux_solve/rule-draft-454-v2.md?plain=1#L79-L80)]
- **K2 (each condensable gas): every row scored so far in phase 1 passes.** K2 is not passed as a whole: C6 is scored in phase 2. [[R:45](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L45)] [[R:35](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L35)]

**K1 and K2 results, rule D, key on.** The limit is a relative residual of 1e-13 per step. Xinyue scored all rows. Sihe checked the C2 to C4 rows (Slack 1798634825.326069) and the 8 new C5 rows (Slack 1798635272.716019). Both were scored on 2026-12-30 under the draft rule at jihenghu/snapy `25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d`, C2 to C4 at XinyueWang05/snapy `969651be6983241462ca6bc5efd51edfd063a20f` and C5 at `dc89e2ab7a2096d3165786d9317f3a482c31e375`. The links show the current text of both files.

| set | quantity | scored rows that pass | largest residual |
|---|---|---:|---:|
| C3 and C4, K1 | mass, three momenta, energy plus potential energy | 130 of 130 | 7.35e-16 [[KA:8-10](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L8-L10)] |
| C2 to C4, K2 | H₂O | 28 of 28 | 4.02e-17 [[KA:12-26](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L12-L26)] |
| C5, K1, new | vertical momentum | 8 of 8 | 4.53e-16 [[KC:7-14](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1-c5-results-454.md?plain=1#L7-L14)] |
| C5, K1, scored on 2026-12-28 | mass, two horizontal momenta, energy plus potential energy | 32 of 32 | 1.94e-17 [[KE:93](https://github.com/XinyueWang05/snapy/blob/224fa71e1f04681171ae43a60c25ee580e00acb8/notes/454_phase1_c5/k1k2-scored-454.txt?plain=1#L93)] [[KE:328](https://github.com/XinyueWang05/snapy/blob/224fa71e1f04681171ae43a60c25ee580e00acb8/notes/454_phase1_c5/k1k2-scored-454.txt?plain=1#L328)] |
| C5, K2, scored on 2026-12-28 | H₂O, one deck with uniform vapour | 2 of 2 | 1.63e-17 [[KE:97](https://github.com/XinyueWang05/snapy/blob/224fa71e1f04681171ae43a60c25ee580e00acb8/notes/454_phase1_c5/k1k2-scored-454.txt?plain=1#L97)] [[KE:331](https://github.com/XinyueWang05/snapy/blob/224fa71e1f04681171ae43a60c25ee580e00acb8/notes/454_phase1_c5/k1k2-scored-454.txt?plain=1#L331)] |

What these rows do not show:

- **C5 stays not passed.** K1 adds conservation evidence only. [[KC:3](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1-c5-results-454.md?plain=1#L3)]
- **The 8 new C5 rows are 3 independent measurements.** Runs with the closure on and off are byte-identical there, for reasons that depend on the deck, so they do not show what the closure does to vertical momentum where it acts. [[KC:16-19](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1-c5-results-454.md?plain=1#L16-L19)]
- **52 of the 130 rows are exactly 0** (the two horizontal momenta) and say little. [[KA:9](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L9)]
- **K2 with the limit acting** is scored in one run here: C2 at 110 s, where 1 of the 20 steps has a cut or short cell. [[KA:215](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L215)]
- **Reported only, not scored:** rules P and B, runs with the key off, and C2's K1 rows, among others. Apart from the plain sum in the next point, three of these rows are above 1e-13, all energy plus potential energy of C2 with the key off, at most 8.76e-8; the cause was not tested. [[KA:207-211](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L207-L211)] Vertical momentum is not run with the key off. [[DR:57](https://github.com/jihenghu/snapy/blob/25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d/notes/454_net_flux_solve/rule-draft-454-v2.md?plain=1#L57)]
- **The plain sum E + rho\|g\|z,** which the rule reports and does not score, is above 1e-13 in 34 of the C2 to C4 runs, among them both scored C4 runs. [[KA:212](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L212)] [[R:43](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L43)]
- **28 of the 126 C2 to C4 runs ended early,** and `species_clamp` marks two C2 runs with the key off. None of these has a scored row. [[KA:213-214](https://github.com/XinyueWang05/snapy/blob/f6205a437824dcf3fa4bb5bab64082609f73c804/notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md?plain=1#L213-L214)]

**Cost so far, not a C7 result.** Stand-alone program, one column of 48 layers at rest, FP64, one CPU thread: 15.4 µs for today's solve and 14.59 µs for A with rule D and the limit. [[P2:641](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L641)] A with the closure took 16.7 to 16.9 µs in another session. [[P2:646](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L646)] A full stage with A was not measured there. [[P2:679](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L679)]

## J. Not known

- Design A with clouds, settling, several blocks, scheme 9, FP32 or CUDA. [[P2:797](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L797)]
- A solve in which the limit acts, in a whole one-column run that would go short without it. [[P2:799](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L799)]
- What the density term in A's solve does outside the strong contacts tested. [[P2:800](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L800)]
- B1c with the limit. [[P2:802](https://github.com/jihenghu/snapy/blob/371f2e3e89936131adaa6f6f600104287738482c/notes/454_net_flux_solve/PART2.md?plain=1#L802)]

## K. Before this note can carry a recommendation

- C7 still needs a result. C5 is recorded as **not passed**: 2 of its 31 scored comparisons are marked, both on `fp32_chemistry`, because the species clamp acted (section 8).
- The date is three working days after the last phase 1 score is posted. Cheng ruled this, and noted that the note may come out before the cloud and CUDA results. [[PL:466](https://github.com/jihenghu/snapy/blob/9af2e0288fecfa73e51edcbcab2638857a32fc45/notes/454_net_flux_solve/prototype-plan-454-v2.md?plain=1#L466)]
- The final choice of face rule and any merge are Cheng's.
- #454 stays on hold. Its head is `b495250d46ffa780a8ea830daa4243a84991971e`. [[PL:3](https://github.com/jihenghu/snapy/blob/9af2e0288fecfa73e51edcbcab2638857a32fc45/notes/454_net_flux_solve/prototype-plan-454-v2.md?plain=1#L3)]

## Sources

| tag | file | commit |
|---|---|---|
| P2 | jihenghu/snapy, `notes/454_net_flux_solve/PART2.md` | `371f2e3e89936131adaa6f6f600104287738482c` |
| EQ | jihenghu/snapy, `notes/454-equations-final.md` | `b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570` |
| D | jihenghu/snapy, `notes/454-counterflow-equations-draft.md` | `6a4b75eb17bc67798fe6d0ca3fdc67c2789751d7` |
| P3 | cshsgy/snapy, `notes/454-part3-moving-contact.md` | `a719fc803cc7f48bcbe1302a8661119093be1f35` |
| LIT | cshsgy/snapy, `figs/vic484/r454-round/seat3.md` | `3c25fcaca5730b0a50be05e1b6aebc50205f8afd` |
| PL | jihenghu/snapy, `notes/454_net_flux_solve/prototype-plan-454-v2.md` | `9af2e0288fecfa73e51edcbcab2638857a32fc45` |
| DR | jihenghu/snapy, `notes/454_net_flux_solve/rule-draft-454-v2.md` | `25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d` |
| J3 | jihenghu/snapy, `notes/454_l356_results/l356-judge-output-454.md` | `7cf4f02050bfab0641fe7732192e11f34afc2699` |
| J4 | jihenghu/snapy, `notes/454_l356_results/l4-judge-output-454.txt` | `df8aae1845c5622d63ec0d2fd37fb83c03aa7ee9` |
| KA | XinyueWang05/snapy, `notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md` | `f6205a437824dcf3fa4bb5bab64082609f73c804` |
| KC | XinyueWang05/snapy, `notes/454_phase1_k1k2/k1-c5-results-454.md` | `f6205a437824dcf3fa4bb5bab64082609f73c804` |
| KE | XinyueWang05/snapy, `notes/454_phase1_c5/k1k2-scored-454.txt` | `224fa71e1f04681171ae43a60c25ee580e00acb8` |
| R | cshsgy/snapy, `notes/454_net_flux_solve/rule-text-454.md` | `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c` |
