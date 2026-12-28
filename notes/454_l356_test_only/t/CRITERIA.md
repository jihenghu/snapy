# L3, L5 and L6 with the net-flux limit on and off: criteria, grids and seeds

**TEST ONLY, REPORTED, NEVER SCORED.** First written 2026-12-26, revised 2026-12-28 for the agreed readings. None of the three tests had been run at either date.

- **N** (limit on): prototype jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. **T** (limit off): `035400903936f79ec3ab66840d4259c2657db6f6`. CPU, FP64. Both arms use the same decks, starting states and steps.
- **DR**, **PL** = `rule-draft-454-v2.md`, `prototype-plan-454-v2.md` in `notes/454_net_flux_solve/` at jihenghu/snapy `f0816a7728d08e7848dac9978e4849d4e9db8d55`.
- **P2** = `PART2.md` in the same folder at `3ab83656dab2479698166d341f8fc9bcfbdd134d`. All model scripts below are in that folder at that commit.
- **Start:** `--run` asks for the message on the diff at T, the full SHA of the confirmed plan with its messages, and the message that settles the values marked **proposed** below.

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

**The cut count** is `net_flux_stats[2]`, counted from 0, added over every attempt, rejected ones included (DR:205). `Block.step` in `ltest.py` reads it once per attempt, after the third stage and before the accept-or-reject answer. The short trial in `../trial` checked this on both builds (logs of its final repeat in `../trial/log`).

## Grids, seeds and other settings

A value with a definition or an agreed text behind it is **given**. A value that comes only from the recorded column-model runs is **proposed**, with its source. The source says where the number was used; it does not make it agreed.

### All tests

| Setting | Value | Source | Status |
|---|---|---|---|
| gas, temperature, layer | H2/He/H2O, 348 K, 500 m | P2:28 | given |
| face rule; closure | D (`donor`); on, gate 0 | P2:697 | given, but the closure in T1 and T2 is **proposed** (point 9) |
| helium | 0.15 of the dry gas by mole | `two.py:30`, `clos.py:11` | proposed |
| base pressure | 1e5 Pa, balanced column | `two.py:30`, `clos.py:12-15` | proposed |
| balance tolerance | 1e-13, at most 4000 iterations | `clos.py:15` has 1e-13 and 2000; `two.py:31` used snapy's default for T1, T2, L3 and the transient | proposed |
| reconstruction, Riemann solver, floors | weno5 with scale and shock, hllc, 1e-10 | `tests/test_vic_counterflow.py:33-36` at `3ab83656` (hllc: line 37) | proposed |
| ends in x1 | closed (reflecting), except T5 | same file, lines 40-41 | proposed |

### L3

| Setting | Value | Source | Status |
|---|---|---|---|
| contact | 0.80 over dry gas | P2:760 | given |
| columns, filter, steps | 8, on, 40 of 110 and of 250 s | P2:760 | given |
| noise size, seeds | +-5 m/s, 1 and 2 | P2:760 | given |
| noise form | uniform, x1 and x2, numpy `default_rng(seed)` | `rule_k/filt2d.py:7` | proposed |
| layers | 48 | `two.py:11` | proposed |
| gravity | -10 m/s2 | `rule_k/filt2d.py:7` | proposed |
| cell width in x2 | 1200 m/s x step | `two.py:27` | proposed |
| configured cfl | 1.2 | `two.py:23` | proposed |

### L5

| Test | Setting | Value | Source | Status |
|---|---|---|---|---|
| T1, T2 | contact; gravity | 0.65, 0.80, 0.90 over 0.05; T1 0 and -10, T2 -10 | DR:168, DR:169 | given |
| T1, T2 | steps, noise size | 40 steps, 5e-5 m/s; T2 with the filter, 8 columns | P2:703, P2:704 | given |
| T1, T2 | step lengths | 110, 150, 200, 250 s | definition: "110-250 s"; `STAGE2.md:182` | proposed |
| T1, T2 | seeds, noise form | 900, 901, 902, 903; normal, x1 and x2, numpy | `filt.py:12-13` | proposed |
| T1, T2 | layers; columns in T1 | 48; 1 | `two.py:11`, `filt.py:5` | proposed |
| T1, T2 | cell width; configured cfl | 1200 m/s x step; 1.2 | `two.py:27`, `two.py:23` | proposed |
| T3 | contact, wind, step, gravity | 0.65/0.05, -40 m/s, 20 steps of 1.25 s, g 0, -0.001, -10 | DR:170 | given |
| T3 | layers, columns, cfl, noise | 384, 1, 0.3, none (no seed) | `rule_k/cases.py:7-8`, `clos.py:9` | proposed |
| T4 | layers, number of cases | 384, 8 | DR:171 | given |
| T4 | cases | 0.80 and 0.90 over 0.05; 0.02 and 0.1 m/s downward; 27.5 and 110 s | `RULE4.md:14` | proposed |
| T4 | length, gravity | 2200 s, -10 | P2:553, in section 6, named by P2:706 | given |
| T4 | columns, cfl | 1, 0.3 | `clos.py:9` | proposed |
| T4 | seeds, noise | 21, 22, 23; uniform +-5e-5 m/s in x1, torch | P2:564, `clos.py:18-20` | proposed |
| T5 | step lengths | 27.5 and 44 s | DR:172 | given |
| T5 | layers, columns, contact, gravity, seeds, length | 48, 8, 0.80/0.05, -10; 12, 13, 14; 5000 s at 0.1 m/s, otherwise 25,000 s | `STAGE4.md:57`, named by P2:707 | given |
| T5 | winds | 0.1, 0.02, 0.005 m/s downward | P2:617-619, in section 6, named by P2:707 | given |
| T5 | cell width, cfl, noise form | 800 km, 0.3, normal 5e-5 m/s in x1 and x2, torch | `wind.py:12`, `wind.py:16` | proposed |

### L6

| Part | Setting | Value | Source | Status |
|---|---|---|---|---|
| 8 columns | all | L3's own runs | P2:763 | given |
| one column | layers, steps, length | 384; 110 and 27.5 s; 2200 s | P2:763 | given |
| one column | seeds, noise | 1, 2, 3; uniform +-5 m/s in x1, torch | `rule_k/dry.txt:1-6`, `rule_k/cases.py:11`, `clos.py:18-20` | proposed |
| one column | gravity, cfl | -10, 0.3 | `rule_k/cases.py:11`, `clos.py:9` | proposed |
| transient | what it is | largest running product of the growth factors in the first 50 steps, contact at rest without L3's noise | `two.py:191-202`, `rule_k/fpart.py:11`; DR:206 uses the word without a formula | proposed |
| transient | size of the starts | 1e-4 K | P2:306 | proposed |
| transient | the 12 starts | random 100-103 (x1 and x2) and 200-201 (x1, the same in all columns), numpy normal; T, p, v in the two cells at the contact, plain and alternating | `two.py:178-190` | proposed |
| transient, 8 columns | grid, steps | as L3: 48 layers, filter on, 110 and 250 s | P2:314 | proposed |
| transient, one column | grid, steps | as L6's one column: 384 layers, filter off, 110 and 27.5 s | no recorded run; from DR:206 "for each step length and set-up separately" | proposed |

## Points 8 to 11: proposed, not agreed

Sihe and Xinyue have not yet answered these. No case is run before they do. The numbers are those used in the thread.

- **8 (proposed). Values without a definition:** every row marked **proposed** above.
- **9 (proposed). Closure in T1 and T2: on in both arms.** The scripts have it on (P2:697, "'After' is A with the closure, gate 0"). The recorded values of T1 and T2 are for the closure off (P2:703-704, DR:168-169), while PL:179 says L5 "repeats each test as it was run". The two texts differ.
- **10 (proposed). A run that ends with an error or a value that is not finite** is treated like a rejected step. Neither text names this case.
- **11 (proposed). Sentence for DR:206,** which uses "transient" without a formula: "L6's transient is the largest running product of the growth factors over the first 50 steps from the contact at rest, for 12 starts of 1e-4 K, on 8 columns with L3's grid, filter and steps, and in one column with 384 layers, no filter, and steps of 110 and 27.5 s."

Not run in any arm: rules P and B, T3 on 8 columns (H2) and T5's uniform-gas controls.
