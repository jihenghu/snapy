# Combined note on #454

**DRAFT. C7, K1 and K2 are open. C5 is not passed. There is no recommendation on #454 yet.**

> Sihe checked this section against the thread. Four items could not be checked there and rest on Xinyue's saved files only: the SHA-256 of `c2-runs-454.md`, the C1 top-layer value (4.74807721368569 K at step 3), the "difference 0" for the C1 whole-column peak, and the line numbers in the score files.

<!-- BEGIN C1-C4 section v4, unchanged; SHA-256 b846c46f0ff5e125b4aabe84971ab465bd6de0384f89cac60246adec6b13b9e5 -->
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
- **K1 and K2 for C5** are open. **C5 is therefore not passed.**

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
