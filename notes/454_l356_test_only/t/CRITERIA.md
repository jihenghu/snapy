# L3, L5 and L6 with the net-flux limit on and off: criteria, grids and seeds

**The limit-off arm (T) is TEST ONLY and never a scored arm of its own (DR:204).** First written 2026-12-26; revised 2026-12-28 for the agreed readings and points 8 to 14, before any run. L3, L5 and L6 were run on 2026-12-28 with this file as it was at `b6e9e68683d8c6f424ac1b4ed3a428efcdfbedd1`; later changes are to labels and the L4 text.

**No case is run before Sihe and Xinyue have read the published commit of these files.**

- **N** (limit on): prototype jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. **T** (limit off): `035400903936f79ec3ab66840d4259c2657db6f6`. CPU, FP64. Both arms use the same decks, starting states and steps.
- **DR**, **PL** = `rule-draft-454-v2.md`, `prototype-plan-454-v2.md` in `notes/454_net_flux_solve/` at jihenghu/snapy `15c78f89052a78c84d90d3f2ad780c40e9d89b96`, the commit with the agreed plan and draft texts of points 8 to 11.
- **R** = `rule-text-454.md` in the same folder at cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`.
- **P2** = `PART2.md` in the same folder at `3ab83656dab2479698166d341f8fc9bcfbdd134d`. All model scripts below are in that folder at that commit.
- **Start:** `--run` asks for the message on the diff at T, the full SHA of the confirmed plan with its messages, and the message that settles points 8 to 14.

## Definitions, quoted

- **L3**, P2:760 "0.80 over dry gas, +-5 m/s noise, 8 columns with the filter and the second solve, 40 steps of 110 and 250 s, seeds 1-2 | no gas below -1e-14 of the density after any stage"
- **L5**, P2:762 "T1 to T5, where nothing runs short | bitwise equal with the limit on and off". T1 to T5: P2:703-707; also DR:168-172.
- **L6**, P2:763 "L3, and the same contact in one column (384 layers, 110 and 27.5 s, 2200 s) | contact error and transient at most 1 % larger than with the limit off"
- "Peak" is "the largest |T - 348 K| over all steps", "last" the value at the last step, both in the 32 layers around the contact (P2:26).
- P2:756 and DR:175 mark the limits of L3 to L8 as proposed.

## The four readings

Agreed 3 of 3: Sihe (1798470213), Xinyue and Jiheng.

| | Reading | Text |
|---|---|---|
| a | **L5 limiter:** `dynamics/equation-of-state/limiter` is `true` in both arms of T1 to T5 | PL:179 |
| b | **L6 transient:** for each step length and set-up separately, the largest transient over the 12 starts in each arm; limit-on at most 1.01 times limit-off. Every start's own ratio is listed and any above 1.01 is named; one such start does not fail the test. In one column only 9 of the 12 starts are distinct, and the result says so | DR:206 |
| c | **1 % limit per run:** contact error of each run, limit-on at most 1.01 times limit-off, at the last step and at the peak | DR:206 |
| d | **Rejected steps.** L3: limit-on rejection is a miss, limit-off rejection is only reported. L5: a rejection is undecided; it is a miss if nothing was cut and the arms still differ, in state or in accept or reject. L6: limit-on rejected where limit-off finishes is a miss; limit-off rejected, or both, is undecided | DR:205, DR:206 |

Also agreed: L3 and L6 have the limiter `false` in both arms (DR:205, DR:206, PL:178); L6's one-column filter is off in both arms (DR:206, PL:187, PL:497).

## What the scripts judge

**L3**, 4 runs in each build. Met if, with N, the lowest gas partial density / total density after any stage is at least -1e-14 in all runs and all 40 steps are taken. Two readings of "after any stage" are recorded and the lower counts: the saved state, and b + X before the Runge-Kutta average, as in `rule_k/filt2d.py:9`. For T the number of runs below the limit is reported.

**L5**, 189 pairs: T1 96, T2 48, T3 3, T4 24, T5 18. A pair in which N cuts a transfer in any attempt is "not covered". Otherwise SHA-256 digests are compared: state, primitives and x1 flux after every stage, state and floor record after every attempt. Pass, miss, undecided and not covered are counted for each test, over all planned pairs (DR:205). A test with no covered pair is "not covered", not "passed". The temperature limits of T1 to T5 are not judged here.

**L6**, L3's 4 runs, 6 runs in one column, 48 transient runs (12 starts x 2 steps x 2 set-ups), in each build. Readings b, c and d.

**Marked runs** (DR:21; R section 2b, F2): a run with any floor or clamp in an accepted step is "marked", never a pass. L3: a marked limit-on run means L3 is not passed. L5 and L6: a comparison that would pass is "marked" if either arm is marked; a miss stays a miss. How a mark combines in L5 and L6 is point 14. Floor sizes are saved with each run. The scripts do not apply the F3 exemption.

- An L5 pair with a cut stays 'not covered' even with a floor; the floor is listed beside it and does not mark the test. (Agreed: 1798483433.047609)
- A floor in L3's limit-off arm is reported only; in L6 it marks the comparison. Agreed by Sihe, Xinyue and Jiheng.

**The cut count** is `net_flux_stats[2]`, counted from 0, added over every attempt, rejected ones included (DR:205). `Block.step` in `ltest.py` reads it once per attempt, after the third stage and before the accept-or-reject answer. The short trial in `../trial` checked this on both builds (logs of its final repeat in `../trial/log`).

**Exit codes of `--judge`:** 0 passed; 1 missed, undecided, not covered or marked; 3 refused; 4 incomplete. L5 can return 0 with some pairs "not covered", as long as every one of its five tests has a covered pair and all covered pairs pass; the counts are printed and are quoted with the result.

**L4.** P2:761 "L3 | mass, each gas and energy conserved to 1e-12 relative". It uses L3's limit-on runs (DR:204); limit-off runs are printed for information only. The rule is line 185 of `prototype-plan-454-v2.md` in `notes/454_net_flux_solve/` at jihenghu/snapy `7626cf7354f93faadc00edc82724c9d5cb879e57`. The judge is `t/l4.py`.

- For each limit-on L3 run, the total mass, each gas and E + P are compared with the start state after every accepted step. Limit: |X(step n) - X(start)| <= 1e-12 X(start).
- E is the total energy `u[4]` (internal and kinetic), summed over the interior cells. P is that of K1, slope term included (R:43): `P = sum V [rho |g| z - g1 (h^2/12) d rho/dz]`, `g1 = -|g|`, z from the lower wall. The column model's recorded energy has the same two parts (`two.py:203`).
- The difference is divided by the start value of the same quantity: total mass, that gas's mass, or E + P. Every L3 case starts with all three gases.
- An L3 run that stops before its planned end does not pass L4; its accepted steps are still compared with the start state and printed.
- An L3 run where a floor acted in an accepted step is marked and does not pass L4; its values are still printed. A round-off repair is excepted only once a reviewer has checked its recorded sizes against F3 and posted the result as a comment on PR #454, naming the run and the full SHA of the results commit. Until then the run is marked and does not pass. The L4 script does not make this check, so it never passes such a run on its own.
- Exit codes of `l4.py --judge`: 0 passed; 1 missed, stopped early or marked; 2 wrong command line; 3 refused, or the judge could not finish; 4 a run is missing. All eight L3 runs, limit-off included, must be there and readable before anything is judged. 2, 3 and 4 are not an L4 miss.
- Momenta are recorded only.
- **What is saved:** `totals` in each run's record, with the column names in `totals_row` of `meta.json`. Its first entry is step 0, the start; then one entry per accepted step, with its step number. A rejected attempt adds none. The sums leave out ghost cells and are multiplied by the layer thickness: kg/m2 for the gases and the mass, kg/(m s) for the momenta, J/m2 for the energy and the two parts of P, each added over the columns. L5's runs and L6's one-column runs save the same field; T5's ends are open, so its sums are not conserved.
- **Scored** once on 2026-12-28, with `t/l4.py` and this file at jihenghu/snapy `d6460ef0991282e9a47c65497031421dff46ac89` on the L3 results at `51262352d4e4e4bc5b4c4409e92256f066291e05`: exit code 0, `L4: PASSED; 4 of 4 scored runs pass`. The printed output has SHA-256 `0c5d0c5dd1cfe7d96035b31db14961c1ee05df2f9f2a9e648e2fbb285166127a`; it is `notes/454_l356_results/l4-judge-output-454.txt` at `df8aae1845c5622d63ec0d2fd37fb83c03aa7ee9`. Scoring post: Slack 1798496613. Sihe's rerun (Slack 1798496816) confirms the score: the same files and command, exit code 0, the same verdict. The score used Python 3.11.13; the rerun used 3.12.16, and its output has SHA-256 `7f0cd381d6269e9593974345c89a5c6b3063c5b4f067e278f2a9697274c82155`. Only the eight E + P lines differ, because Python's own `sum()` of floats is compensated since 3.12. With left-to-right addition the rerun gives the first hash exactly. So the published score used left-to-right addition, under Python 3.11.13. From the commit after `2c358382807029abeaf8613aa28cef535794afe6` on, `l4.py` itself adds the parts of E + P from left to right, so its values no longer depend on the Python version. E + P is added left to right as written: `energy`, then `P_potential`, then `P_slope`. This must not be changed to `fsum` or reordered, because that can change the last digits and the output hash. The score remains the one made at `d6460ef0991282e9a47c65497031421dff46ac89`; L4 was not scored again with the changed script.

## Grids, seeds and other settings

A value with a definition behind it is **given**. All others belong to point 8, agreed by Sihe, Xinyue and Jiheng:

- **point 8:** taken from the recorded column-model runs, with the place where the number was used.
- **new choice (8):** a seed or a width that no definition fixes. The numbers repeat the recorded scripts, so that the runs can be compared, but they are choices made for these tests.

### All tests

| Setting | Value | Source | Status |
|---|---|---|---|
| gas, temperature, layer | H2/He/H2O, 348 K, 500 m | P2:28 | given |
| face rule; closure | D (`donor`); on, gate 0 | P2:697 | given; for the closure in T1 and T2 see point 9 |
| closure across the columns | `consistent-temperature: true`, `consistent-temperature-umin: 0` in `reconstruct/horizontal` too, in both arms of every test; it matters only on 8 columns (T2, T5, L3, L6) | `rule_k/fpart.py:6-7` (used by `rule_k/filt2d.py:7`), `wind.py:9-10`, `clos.py:6-8`; allowed by R line 13 | point 8 |
| helium | 0.15 of the dry gas by mole | `two.py:30`, `clos.py:11` | point 8 |
| start pressure | At g = 0 (T1, T3): 1e5 Pa everywhere. Otherwise a 348 K column whose first guess has 1e5 Pa one layer below the lowest cell of the array (in T5 the array includes three ghost layers); balancing keeps the top cell's pressure | `clos.py:12-15`, `wind.py:13-15`. The old T1 (g = -10), T2, L3 and 8-column transient runs had 1e5 Pa in the top cell instead (`two.py:30-31`), 1.37e5 to 1.71e5 Pa in the lowest cell | point 8 |
| balance tolerance | 1e-13, at most 4000 iterations | `clos.py:15` has 1e-13 and 2000; `two.py:31` used snapy's default for T1, T2, L3 and the transient | point 8 |
| reconstruction, Riemann solver, floors | weno5 with scale and shock, hllc, 1e-10 | `tests/test_vic_counterflow.py:33-36` at `3ab83656` (hllc: line 37) | point 8 |
| ends in x1 | closed (reflecting), except T5 | same file, lines 40-41 | point 8 |

### L3

| Setting | Value | Source | Status |
|---|---|---|---|
| contact | 0.80 over dry gas | P2:760 | given |
| columns, filter, steps | 8, on, 40 of 110 and of 250 s | P2:760 | given |
| noise size, seeds | +-5 m/s, 1 and 2 | P2:760 | given |
| noise form | uniform, x1 and x2, numpy `default_rng(seed)` | `rule_k/filt2d.py:7` | point 8 |
| layers | 48 | `two.py:11` | point 8 |
| gravity | -10 m/s2 | P2:302, `rule_k/filt2d.py:7` | point 8 |
| cell width in x2 | 1200 m/s x step | `two.py:27` | **new choice (8)** |
| configured cfl | 1.2 | `tests/test_vic_counterflow.py:143` at `3ab83656`, `two.py:23` | point 8 |

### L5

| Test | Setting | Value | Source | Status |
|---|---|---|---|---|
| T1, T2 | contact; gravity | 0.65, 0.80, 0.90 over 0.05; T1 0 and -10, T2 -10 | DR:168, DR:169 | given |
| T1, T2 | steps, noise size | 40 steps, 5e-5 m/s; T2 with the filter, 8 columns | P2:703, P2:704 | given |
| T1, T2 | step lengths | 110, 150, 200, 250 s | P2:302 and the definition say "110 to 250 s"; `STAGE2.md:182` has the four | point 8 |
| T1, T2 | seeds | 900, 901, 902, 903 | `filt.py:12-13` | **new choice (8)** |
| T1, T2 | noise form | normal, x1 and x2, numpy | `filt.py:13` | point 8 |
| T1, T2 | layers; columns in T1 | 48; 1 | `two.py:11`, `filt.py:5` | point 8 |
| T1, T2 | cell width in x2 | 1200 m/s x step | `two.py:27` | **new choice (8)** |
| T1, T2 | configured cfl | 1.2 | `tests/test_vic_counterflow.py:143` at `3ab83656`, `two.py:23` | point 8 |
| T3 | contact, wind, step, gravity | 0.65/0.05, -40 m/s, 20 steps of 1.25 s, g 0, -0.001, -10 | DR:170 | given |
| T3 | layers, columns, cfl, noise | 384, 1, 0.3, none (no seed) | `rule_k/cases.py:7-8`, `clos.py:9` | point 8 |
| T4 | layers, number of cases | 384, 8 | DR:171 | given |
| T4 | cases | 0.80 and 0.90 over 0.05; 0.02 and 0.1 m/s downward; 27.5 and 110 s | P2:566-575, in section 6, named by P2:706; `RULE4.md:14` | given |
| T4 | length, gravity | 2200 s, -10 | P2:553, in section 6, named by P2:706 | given |
| T4 | columns, cfl | 1, 0.3 | `clos.py:9` | point 8 |
| T4 | seeds | 21, 22, 23 | P2:564 | **new choice (8)** |
| T4 | noise form | uniform +-5e-5 m/s in x1, torch | `clos.py:18-20` | point 8 |
| T5 | step lengths | 27.5 and 44 s | DR:172 | given |
| T5 | layers, columns, contact, gravity, seeds, length | 48, 8, 0.80/0.05, -10; 12, 13, 14; 5000 s at 0.1 m/s, otherwise 25,000 s | `STAGE4.md:57`, named by P2:707 | given |
| T5 | winds | 0.1, 0.02, 0.005 m/s downward | P2:617-619, in section 6, named by P2:707 | given |
| T5 | cell width, cfl, noise form | 800 km, 0.3, normal 5e-5 m/s in x1 and x2, torch | `wind.py:12`, `wind.py:16` | point 8 |

### L6

| Part | Setting | Value | Source | Status |
|---|---|---|---|---|
| 8 columns | all | L3's own runs | P2:763 | given |
| one column | layers, steps, length | 384; 110 and 27.5 s; 2200 s | P2:763 | given |
| one column | seeds | 1, 2, 3 | `rule_k/dry.txt:1-6` | **new choice (8)** |
| one column | noise form | uniform +-5 m/s in x1, torch | `rule_k/cases.py:11`, `clos.py:18-20` | point 8 |
| one column | gravity, cfl | -10, 0.3 | `rule_k/cases.py:11`, `clos.py:9` | point 8 |
| transient | what it is | largest running product of the growth factors over the first 50 steps, contact at rest without L3's noise | `rule_k/fpart.py:11`, `two.py:191-202` | point 11 |
| transient | size of the starts | 1e-4 K, by the size measure of point 11 | 8 columns with the filter: P2:306, P2:314. One column: no recorded run at this size; the recorded ones used 1e-3 K (P2:307) | point 8 |
| transient | number of starts | 12 | P2:302 | point 8 |
| transient | seeds of the random starts | 100-103 (x1 and x2), 200-201 (x1, the same in all columns), numpy normal | `two.py:178-181` | **new choice (8)** |
| transient | the other 6 starts | T, p, v in the two cells at the contact, plain and alternating | `two.py:182-190` | point 8 |
| transient, 8 columns | grid, steps | as L3: 48 layers, filter on, 110 and 250 s | P2:314 | point 8 |
| transient, one column | grid, steps | as L6's one column: 384 layers, filter off, 110 and 27.5 s | no recorded run; from DR:206 "for each step length and set-up separately" | point 8 |

## Points 8 to 14

Agreed by Sihe (1798481191.967439), Xinyue and Jiheng, as worded in Xinyue's `l356-exact-texts-454.md` (XinyueWang05/snapy `bb3e564d8eda9b06cd7ef037760ee040cf6ca130`): questions 8 to 11, and script points 1 to 6. Points 12 and 14 come with script points 3 and 4, point 13 with script point 6. The numbers are those used in the thread.

- **8. Values without a definition:** every row above with status "point 8" or "new choice (8)", as written there. New choices: seeds 900-903 (T1, T2), 21-23 (T4), 100-103 and 200-201 (transient), 1-3 (L6 in one column), and the x2 cell width of 1200 m/s x step.
- **9. Closure in T1 and T2: on at gate 0 in both arms**, as in T3 to T5 (P2:697, "'After' is A with the closure, gate 0"). Design A refuses to run without it. The recorded values of T1 and T2 are for the closure off (P2:703-704, DR:168-169), so new and recorded values cannot be compared directly. L5 compares only its own two arms and uses no recorded value. The closure at gate 0 is a required setting for design A (P2:16). The limiter stays `true` in T1 and T2 (reading a).
- **10. A run that ends with an error or a value that is not finite** is treated like a run with a rejected step at that step (DR:207; reading d). Every value of the state after every stage is checked. The record names the cause: `ended` starts with "error", then the step, the exception's type and its message, or with "non-finite value", and with "rejected" only if the state is finite and snapy rejects the step. A state that is not finite and also rejected reads "non-finite value at step n, also rejected by snapy". `attempts_rejected` counts snapy's own rejections, attempts that threw and attempts with a value that is not finite. A saved record that ends normally but holds a value that is not finite is judged in the same way. The type helps to tell a script error (for example `TypeError`) from a solver error, which reaches Python as `RuntimeError` in most cases; the traceback, saved in its own field, shows where it arose. An error outside the steps, for example while a deck is built, ends only its own case. An error from outside the solver, such as a killed job, is not a result (DR:207).
- **11. Transient,** as in DR:206: "L6's transient is the largest running product of the growth factors over the first 50 steps from the contact at rest (0.80 over dry gas, without L3's noise), for the 12 starts of `notes/454_net_flux_solve/two.py:180-190` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`, each scaled to 1e-4 K, on 8 columns with L3's grid, filter and steps, and in one column with 384 layers, no filter, and steps of 110 and 27.5 s. The size of a difference is the largest of |dT| in K, 348 |dp/p| and 0.348 |dv| with v in m/s; composition is not in it. A step's growth factor is the size of step(u0 + d) - step(u0) divided by the size of d, with u0 always the undisturbed column; the difference is then scaled back to 1e-4 K. The product starts with the first factor, not with 1. A start that ends before 50 steps is listed with its number of steps." The 50 steps are the recorded window: `rule_k/fpart.py:11` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`, `np.cumprod(r[1][:50]).max()`. P2:288 gives no window.
- **12. Transient windows that end early.** The window is 50 steps (`l6.py`, `ITER`). If a gas departs by more than 2 % of the density before step 50 (`two.py:201`), the start is recorded as "window cut short". A start whose window is cut short in either arm is undecided. A limit-on stop for any other reason is a miss only where limit-off finishes. If the disturbance has died out (`two.py:198`), the window counts as complete; its record reads "ended early after n of 50 factors: the disturbance died out". A start with fewer than 50 factors is listed with its number.
  - One undecided start makes its group of 12 undecided, whatever the largest values are, unless another start in the group is a miss. L6 is then not passed. Agreed by Sihe, Xinyue and Jiheng.
- **13. Face rules.** L3, L5 and L6 run rule D only. DR:26 has D, P and B run and reported separately, with D's verdict deciding; for these three tests P and B read "not run". This is a departure from DR:26, agreed by Sihe (1798481191), Xinyue and Jiheng; P and B may be added later as reported runs.
- **14. Marked runs in L5 and L6.** A comparison that would pass is "marked" if either arm has a floor or clamp in an accepted step.
  - For the transient, the comparison is the whole group of 24 runs; each run with a floor is named. Agreed by Sihe, Xinyue and Jiheng.

Not run in any arm: rules P and B (point 13), T3 on 8 columns (H2) and T5's uniform-gas controls.
