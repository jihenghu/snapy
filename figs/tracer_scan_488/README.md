# 340-run tracer scan for PR #488

The setup and saved results of the scan used in the reviews of [chengcli/snapy #488](https://github.com/chengcli/snapy/pull/488).
Use it to repeat exactly the same runs at another head.

| file | content |
|---|---|
| `tracer_scan.py` | the scan: deck changes, tracer patterns, case lists, and the comparison with the saved results |
| `cases.csv` | all 340 runs: pattern, pulse, step, precision, the tracer value on each level, its starting maximum |
| `deck.yaml` | the complete deck, which is the same for all runs; for reading only |
| `results_ffd87671_cpu.csv` | the saved result of each run at `ffd87671c867ca73f32f9374ab3e853e90835477`, **CPU only** |

## How to run

You need an installed snapy of the commit to test and the `tests` directory of the same commit, because the script builds its deck from `tests/test_pert_sphere.py`. Run it in a writable directory.

CPU:

```
python figs/tracer_scan_488/tracer_scan.py --device cpu --tests <checkout>/tests --out scan_cpu.csv
```

CUDA:

```
python figs/tracer_scan_488/tracer_scan.py --device cuda --tests <checkout>/tests --out scan_cuda.csv
```

**The CUDA option has not been run.** I added it for this commit and tested the script on CPU only.

- Without `--tests`, the script uses the `tests` directory of the checkout it is in.
- `--part 0/8` to `--part 7/8` split the scan over eight processes. Give each its own `--out`, then count them together with `--summarize scan_*.csv`.
- `--runs 112,298` runs single cases by their number in `cases.csv`.
- At the end the script prints the counts and lists every run whose result differs from the saved one.

## What each run does

One imposed step from rest: three RK3 stages, then `Mesh.check_redo`.

- **Deck:** `BASE` of `tests/test_pert_sphere.py`, six cubed-sphere panels of 8 x 8 x 8 cells, 3 km levels, 250 K reference column, dry gas.
- **Changes from `BASE`:** `precision: float32`, `acoustic-filter: false`, `cfl: 1.2`, `implicit-scheme: 9`, `implicit-precision: auto`, `execution: eager`, one tracer. No scalar reconstruction is set, so snapy's default applies.
- **Pulse:** added to the pressure of one cell, panel 1, (x3, x2, level) = (0, 2, 4), counting from 0.
- **Tracer:** 1.001 or 0.001 on each level, the same in every column. The starting maximum is 1.001 in all runs.

| list | runs | patterns | pulse (Pa) | step (s) |
|---|---:|---|---|---|
| 1 | 96 | alt, alt2, step_up, step_down, hole7, lev6 | 5, 20, 50, 100 | 300, 1000, 2500, 5215 |
| 2 | 120 | the same | 110, 125, 150, 200, 400 | 1500, 2500, 3500, 4500 |
| 3 | 32 | lev0 to lev7, hole0 to hole7 | 90 | 3500, 4500 |
| 4 | 32 | lev0 to lev7, hole0 to hole7 | 200 | 2500, 3500 |
| 5 | 60 | alt, step_up, step_down, hole2, hole3, hole5, lev4, rnd1, rnd2, rnd3 | 70, 150, 200 | 4000, 5215 |

Four cases are in both list 2 and list 4, so 336 of the 340 are distinct. The repeated runs gave identical results.

## Expected counts

A run is *accepted* if `check_redo` returns 0 at this first attempt, and *rejected* if it returns 1. Rejected steps are not retried.

| at `ffd87671`, CPU | |
|---|---:|
| runs | 340 |
| accepted | 318 |
| rejected | 22 |
| accepted with a negative tracer | 0 |
| lowest accepted `scalar_r` | +3.0188e-04 (run 298: step_down, 200 Pa, 5215 s) |

All 22 rejected runs have one of three combinations: 150 Pa with 5215 s, 200 Pa with 4500 s, or 400 Pa with 4500 s.

## Reading the saved results

- `lowest_scalar_r`, its position (`panel`, `x3`, `x2`, `level`), `negative_cells` and `mass_error` belong to the accepted final state. They are empty for rejected runs, because `check_redo` had already restored the starting state when they were read.
- `stage1_min` to `stage3_min` are the lowest `scalar_r` after each stage, saved with four digits. For a rejected run, `stage3_min` describes the step that was thrown away. Some of these are negative, for example -0.40 in run 112.
- **Not saved:** the cause of each rejection, the level of `stage3_min`, and the starting maximum. The maximum in `cases.csv` is computed from the pattern. The script now writes the last two for new runs. snapy prints the cause to its output.

Versions of the saved runs: Python 3.11, torch 2.10.0, kintera 2.7.8, pyharp 2.9.0, CPU.

## Changes to the original script

The deck, the patterns, the cases and the order of operations in a run are unchanged.

1. The five lists were arguments in a shell script; they are now in `LISTS`.
2. Machine-specific paths and the environment setup are gone; `--tests` replaces an environment variable.
3. `--device` is new. The device is passed to the deck helpers, and the tracer pattern is moved to it.
4. Results go to a CSV instead of text lines. Values of the restored state are left empty for rejected runs.
5. New in the output: `start_max`, `stage3_min_level` and the error text.
6. New options: `--part`, `--runs`, `--threads` (2, as before), `--summarize` and `--reference`.
7. The code is laid out over more lines.

Check with this script on CPU at `ffd87671`: 16 of the 340 runs, 11 accepted and 5 rejected, from all five lists. Every saved field is the same. Runs: 1, 16, 96, 97, 112, 116, 132, 216, 217, 233, 249, 280, 281, 298, 320, 340.
