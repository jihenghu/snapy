# Peak-in-time errors of the gate 0 smooth-profile cases

Evidence for the #454 study, a follow-up to [`../454-gate0-smooth-cost`](../454-gate0-smooth-cost/README.md). **Gate 0 stays "not passed" under [RULE5.md](../454-gate0-smooth-cost/RULE5.md)**; nothing here changes that. **A is a column model, not snapy code.** "Today" is snapy's own column solve, driven from Python on the same column.

- [RULE6.md](RULE6.md): the rule, unchanged. SHA-256 `a84d1a6228244564f9045f30d78847b6599e22fcff00bb2535abff91495527b4`. Saved before these runs, but **written after the gate 0 results were known**, including the last-step ratios.
- [out/pk.txt](out/pk.txt), [out/peak.csv](out/peak.csv): the results, unchanged.
- [out/samestep.txt](out/samestep.txt): the same-step ratios, exploratory.

## What was run

30 cases: profiles P1 (vapour wave) and P2 (vapour and temperature wave); 40, 0.1 and 0.005 m/s downward; 48 to 768 cells on 96 km (layers of 2000 to 125 m); base time step. Each case has three scored runs, with the error recorded at every step. CPU, FP64.

| scheme | build of cshsgy/snapy |
|---|---|
| A with the closure at gate 0 (its explicit stage) | `bede14e9930a65ac6919b5128e00b9555191436a` with recording buffers |
| today's solve, #454 key off | `bede14e9930a65ac6919b5128e00b9555191436a` |
| today's solve, #454 key on | `27ee739dab9da0d711c320705b80c9af6f6faf0b` |

30 more runs, today with the key off at `27ee739d`, are for the build check only. All final states equal the saved gate 0 ones bit for bit, 90 of 90 (pk.txt line 1).

## Results

Error of A / error of today's solve. 30 cases x 3 quantities = 90 ratios per key setting; limit 1.1. "Peak" is the largest error over the steps, taken separately for each scheme.

| largest ratio | key off | key on |
|---|---|---|
| **peak, mean error (scored)** | **0.6603** (pk.txt line 4) | **1.0342** (line 24) |
| last step, mean error (second check) | 0.6603 (line 8) | 1.0342 (line 28) |
| peak, error of the worst cell (reported, not scored) | 0.6148 (line 44) | 0.9236 (line 62) |

- **Mean error, both settings:** P1, 0.005 m/s, 2000 m, vapour. The peak is at the last step, 20 of 20, so the peak and last-step ratios are equal. No ratio is above 1.1; with the key on, this one is the only one above 1 (lines 3 and 23).
- **Worst cell:** key off, P2, 40 m/s, 2000 m, vapour; key on, P1, 0.1 m/s, 2000 m, vapour.
- **Build check:** with the key and the closure off, the two builds give bitwise equal states at every step in 30 of 30 cases (line 2).

### Same-step ratios (exploratory, looked at after the runs)

The peak ratio compares each scheme's own largest error, which can fall at different steps. At the same step, the mean error of A is above 1.1 times today's in **10 of 90 series for each key setting**, by up to **1.51 (key off) and 1.52 (key on)**, both at step 1.

- Only at 40 m/s, on layers of 500 m or thinner, in density and vapour.
- Last seen at step 17 of 64 (P1, 125 m, vapour).
- The peak ratios of these series are at most 0.3506 (key off) and 0.3514 (key on).
- **The cause is unknown.**

## Not run

A in snapy; steps other than the base step; gravity; upward wind; a wind that crosses the gate; CUDA; FP32. No test of the cause of the early same-step ratios.

## Left out, and how to get it

- **State files:** 120 `.npz` files, about 60 MB, in `out/A`, `out/off`, `out/on` and `out/offkey`. They hold the states and errors at every step.
- **Gate 0 state files** (`ord/`, `ordk/`), which `s/pk.py` and `s/w.py` compare with. `../454-gate0-smooth-cost` has their SHA-256 in `out/errors.csv` and the commands to make them.
- The run logs, which hold only a count of finished runs.

To regenerate, from this directory. The recording buffers come from `../454-gate0-smooth-cost/s/rec.py`:

```
J() { while read p v n; do echo "$p:$1:$v:$n:1$2"; done < c.txt; }
INST=<bede14e9 + buffers> TESTS=<its tests> s/run.sh s/peak.py out/A 14 $(J A:1:0)
INST=<bede14e9> TESTS=<its tests> s/run.sh s/peak.py out/off 14 $(J today:0:0)
INST=<27ee739d> TESTS=<its tests> s/run.sh s/peak.py out/on 14 $(J today:0:0 :1)
INST=<27ee739d> TESTS=<its tests> s/run.sh s/peak.py out/offkey 14 $(J today:0:0)
GATE0_OUT=<folder with ord/ and ordk/> python s/pk.py > out/pk.txt    # also writes out/peak.csv
python s/samestep.py > out/samestep.txt
```

## Changes for publication

| file | change |
|---|---|
| `s/pk.py` line 2, `s/w.py` line 2 | the local folder of the gate 0 states is now the variable `GATE0_OUT` |
| `s/smooth.py` line 4 | the local path of the part 2 model is now relative; same file as in `../454-gate0-smooth-cost/s` |
| `s/run.sh` lines 2-4 | local paths replaced by `INST` and `TESTS` |
| `s/samestep.py`, `out/samestep.txt` | new, written for this folder from the saved per-step errors |

`s/peak.py`, `s/order.py`, `s/two_c.py` and the case list `c.txt` are unchanged. The published `s/pk.py` was run on the saved states and gives `pk.txt` and `peak.csv` byte for byte. All scripts parse, but the published `s/smooth.py` and `s/run.sh` were not used for a model run.
