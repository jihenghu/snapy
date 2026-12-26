# A with the closure at gate 0: evidence for smooth-profile order and column cost

Evidence for the #454 study, part 2. Column model of part 2 at `a9122e033beabffd78882fa0acf676d84b555027` ([`notes/454_net_flux_solve`](../454_net_flux_solve/PART2.md)), Sihe's closure at cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a`. CPU, FP64, one thread per run. A does not exist in snapy.

- [RULE5.md](RULE5.md): the rule, unchanged. SHA-256 `e6c8be0628159c2a3530ec1cc3b4704fca619267c217d5b6c51482e106ab0ff2`, recorded 2026-12-26 00:58:06 UTC, after two pilots and before the scored runs.
- [RESULTS.md](RESULTS.md): the tables.

## 1. The rule is NOT passed

**The limits are Jiheng's. They are not agreed with Sihe and Xinyue.**

| check | limit | result |
|---|---|---|
| S1 | space order of A at gate 0 >= 1.8 on the two finest pairs | no miss (1.91-2.00); **3 pairs not resolved** |
| S2 | that order at most 0.5 below A without the closure | **fails: 11 misses**, all density; 1 pair not resolved |
| S3, against A without the closure | total error <= 1.1 times | **fails: 24 misses** |
| S3, against today's solve | total error <= 1.1 times | passes, 0 misses in 90; **largest ratio 0.66** |
| S4 | total error <= 1.1 times A at gate 0.01 | **fails: 8 misses**, all at 0.005 m/s |

P1 = vapour wave, P2 = vapour and temperature wave.

- **S1, not resolved:** temperature at 0.1 m/s: P1 500 to 250 m, P1 250 to 125 m, P2 250 to 125 m.
- **S2, misses:** density in P1 and P2, at 40, 0.1 and 0.005 m/s, 500 to 250 m (2.0 against 4.39-4.61) and 250 to 125 m (2.0 against 2.51-2.59). **Not resolved:** P2, 0.1 m/s, 250 to 125 m.
- **S3, misses against A without the closure:**

| | 1000 m | 500 m | 250 m | 125 m |
|---|---|---|---|---|
| density, 40 m/s, P1 / P2 | 1.22 / 1.21 | 1.42 / 1.44 | 1.12 / 1.13 | - |
| density, 0.1 m/s | 1.12 / 1.13 | 8.41 / 8.97 | 47.6 / 46.9 | 69.2 / 63 |
| density, 0.005 m/s | - | 7.62 / 7.82 | 45.9 / 47.7 | 69.1 / 68 |
| vapour, 0.1 m/s | 1.10 / 1.10 | - | - | - |
| vapour, 0.005 m/s | 1.11 / 1.10 | - | - | - |

- **S4, misses:** the 0.005 m/s rows of that table. Gate 0.01 never acts there, so it equals no closure.
- The 1.10 entries are just above the limit of 1.1. Every miss with its values is at the end of [out/score.txt](out/score.txt).

### Against today's solve

The rule tested only "at most 1.1 times". Checked again from the saved states ([out/ratio.txt](out/ratio.txt)):

| today's solve, same step | largest ratio, mean error | entries above 1 |
|---|---:|---:|
| key off, base step (**scored**) | **0.660** (P1, 0.005 m/s, vapour, 2000 m) | 0 of 90 |
| key off, a quarter of the base step | 0.956 (same entry) | 0 of 90 |
| #454 key on, at `27ee739dab9da0d711c320705b80c9af6f6faf0b`, base step (reported only) | **1.034** (same entry) | 1 of 90 |

So "every error is at or below today's solve" is true with the key off. With the key on it is not: one entry is 3.4 % above. In the gravity case, which has no exact solution and measures a difference between resolutions instead of an error, vapour on the coarsest pair is 1.19 times today's at 27.5 s steps and 0.82 times at 110 s.

## 2. Cost

**This is one column solve with a stand-alone closure kernel, not a full snapy stage.** 48 layers, one CPU thread, medians of 600 rounds: today 15.4 us, A 14.7-14.8 us, A with the closure 16.7-16.9 us, which is 1.14 times A and 1.08-1.09 times today. The closure kernel is hand-written for one column. snapy's own closure code is timed separately, within the explicit stage, and is not comparable.

### Part 2's timing program leaves out one gravity term

[`notes/454_net_flux_solve/bench.cpp:54`](https://github.com/jihenghu/snapy/blob/a9122e033beabffd78882fa0acf676d84b555027/notes/454_net_flux_solve/bench.cpp#L54) sets A's energy row to

```
out[4*n+i]=L[4*n+i]-(gu-pr[3])/dz+.5*g*(mu+pr[4]);
```

The model ends that row with the corrected potential-energy work of the final density change, `+(dr-Lr)@Wm.T` ([`two.py:106`](https://github.com/jihenghu/snapy/blob/a9122e033beabffd78882fa0acf676d84b555027/notes/454_net_flux_solve/two.py#L106)). `bench.cpp` does not. The term is zero without gravity.

- **Its own check could not see it:** line 56 compares density, momentum and species, not energy.
- **Size in the energy row:** up to 0.12-0.20 of the row's largest value at rest and 0.04-0.05 in the drift case.
- **Size in the timings:** A's median changed by -0.01, +0.07 and +0.03 us of 14.7 us (at most 0.5 %) when the term was added in `bench5.cpp`. These are two separate batches, and the change is within their spread.
- **What uses the program:** only timings, in PART2.md lines 29 and 272-280. STAGE4.md does not use it. No error, growth or stability number comes from it; those come from `two.py`, which has the term.
- **One sentence is too broad:** STAGE2.md line 143 says the hand-written A "matches the model to 4e-13". That holds for the rows it checked, not for energy with gravity.

## 3. Hypothesis, not tested

Why density is second order with the closure is **not established**. The hypothesis, Sihe's: the closure uses a temperature formed from cell averages, which is only second-order accurate.

## 4. Not measured

A full snapy stage with A; CUDA; FP32; the acoustic filter; upward wind; a wind that crosses the gate; gravity with an exact solution. The gravity case here is one profile and one wind.

## 5. Runs and logs

| kind | what | script | log |
|---|---|---|---|
| **pilot** | set-up check, another profile | `s/pilot.py` | `out/pilot.printed.txt` * |
| **pilot** | step refinement, same profile as the first pilot but with a temperature wave | `s/pilot2.py` | `out/pilot2.printed.txt` * |
| **scored** | 340 runs, S1 to S4 | `s/order.py`, `s/score.py` | `out/score.txt`, `out/errors.csv`, `out/states.npz`, `out/ord.log` |
| reported, not scored | 60 runs of today's solve with the key on | `s/order.py` | same files, set `ordk`; `out/ordk.log` |
| reported, not scored | case G, gravity | `s/grav.py` | `out/grav.log` |
| **exploratory** | 7 runs with 6.9 s steps | `s/order.py`, `s/x16.py` | `out/x16.printed.txt` *, `out/errors.csv`, `out/x16.log` |
| after the runs | ratios against today | `s/ratio.py` | `out/ratio.txt` |
| cost, no limit | column solves, final batch | `s/bench5.py`, `s/bench5.cpp`, `s/tab.py` | `out/times_*.txt`, `out/tab.txt`, `out/load2.txt`, `out/bench5-final.printed.txt` *, `out/bench-inputs.printed.txt` * |
| cost, **discarded** | two earlier batches | earlier versions of `s/bench5.cpp` | `out/bench5-discarded.printed.txt` * |
| cost, no limit | snapy's explicit stage | `s/snapcost.py` | `out/snapcost.printed.txt` *, `out/load.txt` lines 2 and 3 |

**\* These logs were never saved as files.** Their text is the output printed at the time, copied from the session record. Nothing was rerun to make them.

**Not available:**
- the state files of the pilots and of case G;
- the round-by-round times of `snapcost.py`, of the discarded batches, and of the rerun of part 2's program;
- the two earlier versions of `bench5.cpp`. In the first, a work array was not cleared and the wall factors were not reset, so A did not match the model. The second fixed that but lacked the gravity term.

**Not included for size:** the 407 full state files. `out/states.npz` holds density, vapour and temperature in the scored window, with the exact profiles. `out/errors.csv` has the errors of every run and the SHA-256 of its full state file.

**Changes for publication:** local paths were removed from the scripts, `s/run.sh` was shortened, and `s/score.py` now reads `out/states.npz`. From these files `score.py`, `ratio.py`, `x16.py` and `tab.py` reproduce their outputs exactly.

### Commands, from this directory

```
PYTHONPATH=s python s/score.py          # tables and every miss
PYTHONPATH=s python s/ratio.py
PYTHONPATH=s python s/x16.py
PYTHONPATH=s python s/tab.py
```

New runs need a build of the closure commit with the recording buffers added by `s/rec.py`:

```
s/run.sh s/order.py out/ord 14 P1:A:1:0:-0.1:384:1 ...    # profile:scheme:closure:gate:wind:cells:step divisor[:key]
s/run.sh s/grav.py 14
s/run.sh s/bench5.py; g++ -O3 -funroll-loops -funroll-all-loops -fstrict-aliasing -std=c++17 ... s/bench5.cpp -o out/bench5; out/bench5 rest 600
s/run.sh s/snapcost.py 200
```

The runs themselves were made before publication, with the original paths; the published copies of the run scripts were not run again.
