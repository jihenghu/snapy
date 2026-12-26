# Scale of the mean-flow terms in design A: correction of 2026-12-26

Part 2 of the #454 study. **Column tests on CPU, FP64. Not runs of snapy with design A: no such build exists.** "Before" means the scripts at jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9`.

## In short

- **What was wrong:** two terms of design A that come from the mean flow were 4 times too large in Runge-Kutta stage 2 and 1.5 times in stage 3. Stage 1 was right.
- **What does not change:** design A with the closure at gate 0, B1c as the fallback, the old rule D as the provisional face rule, and every pass, miss or undecided result of A's tests.
- **What gets better:** A's peak errors at moving contacts. The known limitation at strong contacts falls from 8.5 and 11.0 K to 5.1 and 5.3 K.
- **What gets worse:** rule B misses limit 6 in 14 cases instead of 13, and its heat bound rises from 2.19 to 4.26 K; rule P's bound rises from 3.17 to 4.50 K. P no longer beats D at strong contacts without gravity: they are equal within 0.1 K. D now misses limit 2 at two other contacts than before, at -40 m/s.
- **The smooth-profile test at gate 0 is still not passed.**
- Not affected: B1c, today's solve, the closure, the explicit scheme, and contacts at rest (at most 1e-12 K).

## The equations

One stage is `u_new = w0 u + w1 b + w2 X`, with w2 = 1, 1/4, 2/3, and h = w2 dt. X is the increment for the **full** step, so

    X = dt f(b) + h f'(b) X

A, the explicit mass moved through a face, is for the **full** step dt. The matrix terms that follow the state must carry h. The two terms are therefore

    F = A + h rho_d dS + h S_A drho_d,   S_A = A/(dt rho_d),   so   h S_A drho_d = (h/dt) A drho_d/rho_d
    net momentum transfer: v_d dF + (h/dt) A dv_d

with h/dt = 1, 1/4, 2/3 in stages 1, 2, 3. The notes gave `S_A = A/(h rho_d)` and `A dv_d`, which hold only if A is the mass moved during h. The scripts used them with A for dt, so both terms were too large by dt/h = 1, 4, 1.5.

snapy does this correctly for today's solve: chengcli/snapy `5c9370f02d5034fec7521b1c0c0f11aec6ca56de`, `src/hydro/hydro.cpp:519-532` and `src/hydro/hydro_forward.cpp:1517-1533`.

**Changed lines:** `two.py:89` and `:91`; `netflux.py:51` and `:56` (with `dt` stored at `:21`); `bench.cpp:49`, `:54` and `:64`; `rule_k/smooth_limit/smooth.py:23-24`. `bench.cpp` and `bench.py` take the stage weight as an optional argument.

## The test of the error

Criteria: `criteria.md`, saved before the first run (SHA-256 `f7943da314d34b1de4adb3ef3e48e34f4be271cdba49bcb2188c28644c9f86e1`), and `criteria-addendum-C2b.md` (`d1a9eb49f7e5fe717f0a6cd1879a81a7f43131766dbbd5d6e39a3968de3a02e8`), written after C1 to C3 had been seen and before C2b was run.

| check | stage 1 | stage 2 | stage 3 |
|---|---:|---:|---:|
| C1: coefficient used / needed, before (`factor.py`) | 1.0000 | **4.0000** | **1.5000** |
| C1, corrected | 1.0000 | 1.0000 | 1.0000 |
| C2b: net transfer of the solve against snapy's own explicit transfer at the end of the stage, relative difference, before (`transfer_check.py`) | 0.0009 | **3.20** | **0.563** |
| C2b, corrected | 0.0009 | 0.0002 | 0.0006 |

C1 at -40 and +40 m/s; at -0.1 m/s the ratios are 0.9999, 3.9998 and 1.4999 before. Output: `factor.txt`, `transfer_check.txt`. **Two planned checks, C2 and C3, did not decide,** because they assumed that A and today's solve agree to first order in a uniform gas. They do not. C2b replaced C2.

## Reruns: before and after

Same builds, seeds, settings and limits; only the factor differs. The cases and limits of the second half are in `criteria-reruns.md`, saved before those runs (`9280c36b6dc10ebd49e2002d9e026634cd88595fdc869a2c8589185ba23523f7`). Old rule D, closure at gate 0 and limit on, unless stated. K is kelvin; "peak / last" as in PART2.md.

### At rest

| | before | corrected |
|---|---|---|
| T1: no closure, no filter, 0.65, 0.80, 0.90 over 0.05, 110-250 s, g = 0 and -10 (24 cases of A, and 24 of the variant Bf) | growth 1.0000, stable | the same; peak at most 1.1e-4 K (limit 0.05 K) |
| T1 with `filt.py`, 24 cases | growth 1.0000, stable | the same; at most 1.8e-5 K |
| T2: with the filter, 8 columns, 48 nonlinear runs | at most 6.2e-4 K | the same; no cell broken |
| consistent face density in A, g = -10, 0.80 and 0.90, 110 and 200 s | growth 1.0000 | the same |
| closure on, 24 runs | last at most 1.031e-8 K | the same, change at most 1e-12 K |

### Growth, largest per step

Growth / largest transient over all starts, 110 to 250 s, 0.65, 0.80 and 0.90 over 0.05. **Before and corrected agree to the digits given in every row,** so one value is given.

| set | runs per rule* | D | B | K | P |
|---|---:|---:|---:|---:|---:|
| closure on, filter on, g = -10 | 144 | 1.0000073 / 1.040 | 1.0000074 / 1.042 | 1.0000074 / 1.042 | 1.0000074 / 1.042 |
| closure on, filter off, g = -10 | 144 (D 192) | 1.0000000 / 1.013 | 1.0000001 / 1.013 | 1.0000001 / 1.013 | 1.0000001 / 1.013 |
| closure off, filter on, g = -10 | 144 | 1.00033 / 6.57 | 1.00017 / 17.18 | 1.00017 / 17.18 | 1.00017 / 17.18 |
| closure off, filter off, g = 0 and -10 | 384 | 1.0000000 / 2.77 | 1.0000000 / 4.48 | 1.0000000 / 4.48 | 1.0000000 / 4.48 |

\* With the filter off, D's 192 and every 384 include one 40-step nonlinear run for each three linear starts.

- The growth of one start changes by at most 2.9e-6 and its transient by at most 1.3e-5 relative. No start changes its verdict, and no flag of `../criteria_pb.md` is raised.
- With the closure off and the filter on, 8 of 12 cases have a transient above 10 under B, K and P, and none under D, as before.
- Over dry gas, closure and filter on, 24 starts for each rule: at most 1.0000064 / 1.022, the same.
- At g = -1e-6, closure off, filter on, D, 144 linear starts and 48 nonlinear runs: no growth above 1.001 and 8 of 12 cases marginal, as before. Largest transient 15.6 (15.3 before), peak at most 8.6e-4 K (9.0e-4).

### Moving contacts without the closure, 0.65/0.05, -40 m/s, g = 0, 1.25 s steps, peak in K

| | before | corrected |
|---|---:|---:|
| as stated | 3.605 | 3.463 |
| +40 m/s | 3.23 | 3.32 |
| 0.90/0.05 | 9.64 | 9.47 |
| g = -0.001 | 95.98 | 96.17 |
| g = -10 | 101.6 | 101.7 |
| steps of 0.3125, 0.625, 2.5 s | 3.509, 3.528, 3.741 | 3.501, 3.489, 3.395 |
| steps of 12.5 s | 5.8 | 4.42 |
| density reference off, g = -0.001 | 3.63 | 3.51 |
| consistent face density, g = -0.001 / -10 | 0.20 / 0.22 | 0.149 / 0.172 |

**One reading changes:** the error of A no longer grows with the step up to 2.5 s. It falls slightly.

### Contacts with the closure

| | before | corrected |
|---|---:|---:|
| T3, g = 0 / -0.001 / -10, peak (limit 0.3) | 0.194 / 0.200 / 0.223 | 0.137 / 0.149 / 0.172 |
| thin water layer in +-20 m/s, 110 s (limits 3 and 1) | 2.077 / 0.292 | 1.991 / 0.247 |
| the same, 27.5 s | 2.460 / 0.094 | 2.452 / 0.094 |
| over-pressured layer, 110 / 27.5 s, peak | 5.004 / 4.998 | the same |
| strong noise of 1 m/s, 0.80 over 0.05, no closure, 110 s, three seeds, peak | 0.133, 2.338, 0.130 | 0.132, 2.339, 0.131 |
| drift 0.02 and 0.1 m/s, gate 0, 24 runs | at most 0.0031 | the same, change at most 2e-6 |
| drift with the closure off, 27.5 / 110 s: 0.1 m/s; 0.02 m/s | 5.12 / 1.71; 1.05 / 0.344 | the same |
| gate 0.01, starting wind 0.0095 m/s, 110 s | 0.1625 | the same |

### Strong contact 0.95/0.05, +40 m/s, 11.25 s steps, peak in K

| | g = -10 | g = 0 |
|---|---:|---:|
| old rule D | 8.52 -> 5.05 | 10.98 -> 5.27 |
| P | 9.65 -> 5.10 | 8.71 -> 5.35 |
| B | 16.29 -> 11.97 | 16.88 -> 12.89 |
| nothing withheld by either limiter | 12.67 -> 8.78 | 12.20 -> 8.53 |
| limit on the net flux off | 9.87 -> 7.36 | 9.65 -> 7.23 |
| half / a third of the step | 3.44 / 1.35 -> 1.46 / 1.35 | 3.24 / 1.78 -> 1.90 / 1.78 |
| 20 m/s | 3.34 -> 2.31 | 3.19 -> 2.24 |
| density term off | 4.49 -> 4.54 | 4.18 -> 4.23 |
| density term and limit off | 1.60 -> 1.61 | 2.06 -> 2.06 |

**The density term is no longer the main lever:** switching it off gained 4 to 7 K and now gains 0.5 to 1.0 K with the limit on.

### Heat left by the limit, 0.95/0.05, old rule D: bound / measured per solve, K

| wind, g | before | corrected |
|---|---:|---:|
| +40 m/s, -10 | 5.63 / 3.69 | 4.93 / 1.98 |
| +40 m/s, 0 | 4.72 / 3.41 | 1.69 / 1.47 |
| -40 m/s, 0 | 0 | 0.231 / 0.043 |
| -40 m/s, -10 | 0 | 0.167 / 0.031 |

- 0.80/0 and 0.80/0.05 at +40 m/s fall from 0.14 and 0.10 K to 0.030 and 0.014 K.
- "Measured" is the largest temperature difference in one solve between the limit as it is and withheld gas that takes the heat of the face. Signed, before: -2.17 K (g = -10) and -2.32 K (g = 0) at +40 m/s. Corrected: **+1.53** and -1.10 K, and at -40 m/s -0.152 K (g = -10) and -0.213 K (g = 0). **The sign at +40 m/s, g = -10, has changed.**
- The variant in which the withheld gas takes that heat raises the peak error in all four cases, by up to 0.20 K. It is still not adopted.
- All cases and rules: [leftover-heat-tables.md](leftover-heat-tables.md).

### Which faces make P differ from D: windy layer, 110 s, peak error in K

| | before | corrected |
|---|---:|---:|
| species of P with heat of D | 5.51 | 5.43 |
| heat of P with species of D | 6.49 | 6.07 |

The conclusion holds: heat and species must come from the same rule on a face.

### How often the limit acts

39 limit cases; solves in which the limit scales a transfer / of these, by more than 1e-14 of the donor cell's density.

| | before | corrected |
|---|---:|---:|
| old rule D | 9470 / 169 | 9459 / 178 |
| B | 23311 / 11777 | 23313 / 11775 |
| P | 20780 / 4768 | 20762 / 4762 |
| K (withdrawn) | 23310 / 11777 | 23313 / 11778 |

The reading holds: D needs the limit least. In the over-pressured layer it no longer acts under P (1 solve before).

**Runs without the limit,** lowest mass fraction, K in the last two lines for comparison:

| | before | corrected |
|---|---:|---:|
| D, dry gas, one column, 6 runs | -5e-19 | -1.1e-18 |
| D, 8 columns with the filter, 4 runs | -1.4e-11, nothing short at the end of a step | -1.5e-11; **one run has short cells at the end of a step** |
| K, dry gas, one column | -3.4e-9 | -3.4e-9 |
| K, over-pressured layer | -6.2e-4 | -6.3e-4 |

With the limit nothing goes short in any of these runs, before and after. L3 without the limit fails in the same 3 of 4 runs.

### Lasting wind and smooth profiles

| | before | corrected |
|---|---|---|
| uniform-gas control, 72 runs | 72 pass | 72 pass |
| gate 0, 27 runs | all valid, at most 0.0130 K; against today 6 of 9 groups pass, 3 undecided | the same |
| no closure, 0.1 and 0.02 m/s, 18 runs | 173-205 K, fail | 174-199 K, fail |
| flags of P and B at gate 0.01, wind 0.005 m/s, invalid runs | 4 | 1, B |
| smooth S1, order at least 1.8 | 0 misses, 3 unresolved | 0 misses, 6 unresolved |
| S2, order loss at most 0.5 | 11 misses, 1 unresolved | 9 misses, 2 unresolved |
| S3, error against the closure off | 24 misses, up to 69 times | 24 misses, up to 67 times |
| S4, error against gate 0.01 | 8 misses | 8 misses |

**One smooth-profile value gets worse:** with uniform temperature and a wind of 0.1 m/s A's temperature error is 4e-7 to 1.1e-6 K instead of 1e-9 to 4e-8 K. It is still more than 5000 times below today's solve.

### bench.cpp

The corrected `bench.cpp` agrees with `two.py` to 8.9e-13 at h/dt = 1, 1/4 and 2/3 (criterion 1e-10). The old one was off by up to 3.9e-2 with the input of stage 2 and 1.2e-2 with that of stage 3, against the corrected `two.py`, and right for stage 1. Old and corrected program run in turn on one core of a busy machine, median of 12: A takes 15.45 and 15.18 us without the limit, 15.84 and 15.63 us with it. The change is below the 2 % set beforehand, so **the published timings stand**.

## Not rerun

In PART2.md:

- **Contacts at rest:** the variant "species only" and the counts of faces with almost no explicit flux or a reversed one. D, K, B and P were rerun.
- **Strong contact:** the first solve (a stage 1 solve, so it cannot change), steps below a third of 11.25 s, and the other switches of the [report](../peak_error/peak-error-cause.md).
- **Timings:** taken with the input of stage 1, where the factor is 1, and with the program before the correction.
- **The withdrawn sizes** 0.0071 and 0.0012 K, measured with rule K, and `../leftover.jsonl`.
- **A cell already short,** at `3ebe3f587d7534c788f71eb0987160950b5fbadb`: Sihe's check of the limit under K.

In the stage notes and other files:

- STAGE3.md, the wind near the contact and the number of faces where the closure acted.
- [CARRYOVER-2026-12-25.md](../../CARRYOVER-2026-12-25.md): the runs of A at `bede14e9930a65ac6919b5128e00b9555191436a`.
- The gate 0 test at `976f10af5bddff72af72983d7ad758aa8bd7b9d0` as published. Its smooth-profile runs of A were repeated here.

Never run, before or after: B1c with the limit, clouds, several blocks, scheme 9, FP32, CUDA, and snapy itself with design A. B1c does not contain the two terms.

## Files

`factor.py`, `transfer_check.py` and their output; `runs.txt`: result lines of T1, of the consistent face density, of the moving contacts without the closure, of the step sizes, of the strong noise and of the drift at 0.02 and 0.0095 m/s; `nonlinear_and_tiny_gravity.jsonl`: the 48 runs of T2 and the 192 at g = -1e-6; `bench.txt`: the timing in turn; the other corrected records are in `../records*`, `../limit6/` and `../smooth_limit/`. `python ../tables_d.py`, `../tables_dl.py`, `../tables_p.py`, `../tables_pb.py` and `../tables.py` print the figures without snapy. The records before the correction are at `0910954f50e2e5050a5729560431cb4c04a921b9`.
