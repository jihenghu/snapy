# #494: does the density reference cause the error at a moving temperature jump?

Code: cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a`, CPU, FP64, explicit scheme, private build with a diagnostic switch. With the switch off, all recorded numbers of 32 runs equal the clean build. Nothing was pushed.

## Verdict

**By the saved rule: UNDECIDED, because one of four scored cases misses the limit (0.366 K against 0.108 K). The evidence strongly favours the hypothesis:** turning off only the density reference removes 97.3 to 99.9 % of the excess in every case; turning off only the pressure reference leaves 99.6 to 99.8 %.

## Set-up

I found no saved definition of the earlier 7.7-11.5 K case, so this is my own set-up, not a repeat: the #494 script and deck with `implicit-scheme: 0`, 384 layers of 500 m, one column, closed ends, RK3, WENO5, HLLC, -40 m/s, 80 steps of 0.3125 s. Vapour is uniform. The temperature jumps between 250 and 348 K at the middle.

**Error:** the largest amount by which a cell leaves [250, 348] K in the 32 middle layers. Smearing between the two values does not count.

**Rule:** SHA-256 `34926072d545b02c9d775d88170d6e7aaceb4eb3ef3218c48b979ebaf07374b5`, saved 2026-12-25 23:32:19 UTC, before any run of this case. Full text at the end.

## Scored results: peak / last step, K

"Limit" applies to the peak with the density reference off. "Left" is the share of the gravity excess that remains.

| T below / above | Vapour | g = 0 | g = -10 | g = -10, closure on | Density reference off | Pressure reference off | Balanced path off | Limit | Density off | Left, density off | Left, pressure off |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 250 / 348 | 0.05 | 0.00546 / 0.0047 | 27.8 / 15.6 | 27.8 / 15.6 | 0.0319 / 0.0234 | 27.7 / 15.6 | 0.0315 / 0.023 | 0.106 | met | 0.1 % | 99.8 % |
| 250 / 348 | 0.65 | 0.00546 / 0.0047 | 28.4 / 14.7 | 28.4 / 14.7 | 0.0726 / 0.0726 | 28.3 / 14.6 | 0.0712 / 0.0712 | 0.106 | met | 0.2 % | 99.6 % |
| 348 / 250 | 0.05 | 0.00734 / 0.00382 | 12.8 / 7.56 | 12.8 / 7.56 | 0.0604 / 0.0604 | 12.8 / 7.54 | 0.0631 / 0.0631 | 0.108 | met | 0.4 % | 99.8 % |
| 348 / 250 | 0.65 | 0.00734 / 0.00382 | 13.2 / 7.71 | 13.2 / 7.71 | 0.366 / 0.366 | 13.1 / 7.67 | 0.372 / 0.372 | 0.108 | MISSED | 2.7 % | 99.6 % |

- No run was invalid. Uniform 250 K and 348 K controls stay below 1e-8 K with every switch.
- Seeds 1 to 3 (closure off, g = -10) give the same outcome in each case, to at least three digits.
- At g = 0 the switches change nothing, and the closure changes nothing.
- The closure never changes a number here: it acts only where the composition varies ([reconstruct.cpp:356-358](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/reconstruct.cpp#L356-L358)).

## Where it starts: the first stage of the first step, g = -10, vapour 0.05

| Face at the jump | Cells below / above | Face, lower side | Face, upper side (donor, wind is down) |
|---|---|---|---|
| Temperature, unmodified | 250.00 / 348.00 K | 281.63 K | 300.71 K |
| Density, unmodified | 0.03810 / 0.02724 | 0.03373 | 0.03159 |
| Density reference | same as the cells to about 1e-8 | 0.03373 | 0.03159 |
| Temperature, density reference off | 250.00 / 348.00 K | 250.04 K | 348.06 K |
| Temperature, g = 0 | 250.00 / 348.00 K | 250.00 K | 348.00 K |

**Density departs first.** On the donor side it is 16 % off its own cell, against 0.3 % for pressure (the normal half-cell change) and 2e-16 for vapour. The reversed jump behaves alike: donor cell 250 K, face 281.8 K.

**Why, in the code:**
- Each cell's reference is the reference pressure times that cell's own density/pressure ratio: [hydro_ref_x1_impl.h:259](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro_ref_x1_impl.h#L259), ratio at [line 111](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro_ref_x1_impl.h#L111). So it contains the whole jump.
- It is subtracted before WENO: [well_balanced_x1.cpp:56](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L56). WENO sees a density departure of about 1e-8 and has no jump to limit.
- The face reference is a linear `cp5` interpolation, kept if it lies between the two cells: [x1_reference.cpp:207](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L207) and [:228](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L228). It is added back at [well_balanced_x1.cpp:199-200](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L199-L200).
- Any x1 gravity turns this path on: [hydro_forward.cpp:626-627](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro_forward.cpp#L626-L627).

So the density jump is carried by an unlimited linear scheme, which over- and undershoots.

## Exploratory (added after the scored results; none of it changes the verdict)

- **The leftover in the missed case** (0.366 K) falls to 0.0146 K with a density reference that keeps the pressure slope but uses one density/pressure ratio for the whole column (`wb 4`). It is 0.073 K or less in the other three scored cases, 0.081 K at g = -5 and 0.007 K at g = -0.001. So it looks like WENO working on stratified density with no reference, a side effect of the switch.
- **Gravity size hardly matters:** 25.5 and 11.5 K at g = -0.001, against 28.4 and 13.2 K at -10 (vapour 0.65).
- **Thinner layers do not help:** 28.3 and 13.0 K with 768 layers.
- **Closure forced on at every moving face** (private change): at most 0.009 K, the same with or without the density reference.
- **Temperature and composition jump together** (0.65 / 0.05): 223.8 and 11.8 K with the closure off, at most 0.027 K with it on.
- **Composition jump alone, 348 K:** 101.6 K; 3.54 K with the density reference off; 0.012 K with the closure.
- Two runs at g = -1 did not start: `balance_column` stopped at 1.2e-13 against its 1e-13 tolerance.

`wb`: 0 unmodified, 1 balanced path off, 2 density reference off, 3 pressure reference off, 4 one-ratio reference. `act 1`: closure forced on. `ct`: closure key.

```
ERR RuntimeError: balance_column: no discrete balance after 4000 sweeps; residual bound on |a|/g is 1.20264e-13 > 1e-13

ERR RuntimeError: balance_column: no discrete balance after 4000 sweeps; residual bound on |a|/g is 1.20264e-13 > 1e-13

y 0.05/0.05 T 250/348 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.004424 last 0.003865 over 0.00276 under 0.00442 L1 1.9086 v -40.020 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 250/348 g -10     ct 1 wb 0 act 1 s 0 n 384 | peak 0.005867 last 0.005038 over 7.28e-05 under 0.00587 L1 1.8791 v -40.020 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 250/348 g -10     ct 1 wb 2 act 1 s 0 n 384 | peak 0.005867 last 0.005038 over 7.28e-05 under 0.00587 L1 1.8791 v -40.020 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 250/348 g 0       ct 1 wb 0 act 1 s 0 n 384 | peak 0.005488 last 0.004654 over 2.9e-05 under 0.00549 L1 1.8798 v -40.000 -40.000 dp 1.1e-15 init 6e-09 ok valid
y 0.05/0.05 T 348/250 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.005956 last 0.00299 over 0.00596 under 5.05e-05 L1 1.9227 v -40.020 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 348/250 g -10     ct 1 wb 0 act 1 s 0 n 384 | peak 0.007832 last 0.00436 over 0.00783 under 5.05e-05 L1 1.9446 v -40.019 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 348/250 g -10     ct 1 wb 2 act 1 s 0 n 384 | peak 0.007832 last 0.00436 over 0.00783 under 5.05e-05 L1 1.9446 v -40.019 -39.983 dp 0.012 init 6e-09 ok valid
y 0.05/0.05 T 348/250 g 0       ct 1 wb 0 act 1 s 0 n 384 | peak 0.007302 last 0.003859 over 0.0073 under 4.17e-05 L1 1.9466 v -40.000 -40.000 dp 1.1e-15 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 0 wb 0 act 0 s 0 n 384 | peak 223.8 last 115.1 over 224 under 12.6 L1 11.5218 v -40.103 -39.811 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 0 wb 2 act 0 s 0 n 384 | peak 0.1212 last 0.1212 over 0.00502 under 0.121 L1 2.1504 v -40.342 -39.803 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.0655 last 0.01861 over 0.0655 under 0.0312 L1 2.1444 v -40.341 -39.803 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 1 wb 0 act 0 s 0 n 384 | peak 0.0253 last 0.00851 over 0.00028 under 0.0253 L1 1.8853 v -40.342 -39.803 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 1 wb 2 act 0 s 0 n 384 | peak 0.0253 last 0.00851 over 0.000281 under 0.0253 L1 1.8853 v -40.342 -39.803 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 250/348 g -10     ct 1 wb 4 act 0 s 0 n 384 | peak 0.02532 last 0.008513 over 0.000281 under 0.0253 L1 1.8853 v -40.342 -39.803 dp 0.025 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 0 wb 0 act 0 s 0 n 384 | peak 11.81 last 10.58 over 0.255 under 11.8 L1 3.8775 v -40.337 -39.562 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 0 wb 2 act 0 s 0 n 384 | peak 0.03558 last 0.03558 over 0.0356 under 0.0195 L1 1.8268 v -40.177 -39.774 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.02748 last 0.01149 over 0.0275 under 0.00121 L1 1.821 v -40.177 -39.773 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 1 wb 0 act 0 s 0 n 384 | peak 0.02707 last 0.00569 over 0.0271 under 0.000512 L1 1.9302 v -40.177 -39.774 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 1 wb 2 act 0 s 0 n 384 | peak 0.02707 last 0.00569 over 0.0271 under 0.000525 L1 1.9302 v -40.177 -39.774 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/250 g -10     ct 1 wb 4 act 0 s 0 n 384 | peak 0.02705 last 0.005689 over 0.0271 under 0.000528 L1 1.9302 v -40.177 -39.774 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 0 wb 0 act 0 s 0 n 384 | peak 101.6 last 63.45 over 102 under 41.4 L1 6.952 v -40.202 -39.700 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 0 wb 2 act 0 s 0 n 384 | peak 3.54 last 3.531 over 3.54 under 2.78 L1 0.2264 v -40.061 -39.959 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 3.543 last 3.537 over 3.54 under 2.82 L1 0.225 v -40.060 -39.959 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 1 wb 0 act 0 s 0 n 384 | peak 0.01156 last 0.006953 over 0.00563 under 0.0116 L1 0.0019 v -40.061 -39.959 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 1 wb 2 act 0 s 0 n 384 | peak 0.01156 last 0.006953 over 0.00563 under 0.0116 L1 0.0019 v -40.061 -39.959 dp 0.018 init 6e-09 ok valid
y 0.65/0.05 T 348/348 g -10     ct 1 wb 4 act 0 s 0 n 384 | peak 0.01156 last 0.006953 over 0.00563 under 0.0116 L1 0.0019 v -40.061 -39.959 dp 0.018 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -10     ct 0 wb 0 act 0 s 0 n 768 | peak 28.25 last 17.15 over 28.3 under 0.414 L1 3.1586 v -40.008 -39.995 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -10     ct 0 wb 2 act 0 s 0 n 768 | peak 0.08873 last 0.06251 over 0.0887 under 0.0471 L1 2.3677 v -40.020 -39.984 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.009753 last 0.009753 over 0.00495 under 0.00975 L1 1.9096 v -40.041 -39.968 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -10     ct 1 wb 0 act 1 s 0 n 384 | peak 0.006656 last 0.005845 over 0.000128 under 0.00666 L1 1.8786 v -40.041 -39.968 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -10     ct 1 wb 2 act 1 s 0 n 384 | peak 0.006656 last 0.005845 over 0.000128 under 0.00666 L1 1.8786 v -40.041 -39.968 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -5      ct 0 wb 0 act 0 s 0 n 384 | peak 27.46 last 15.47 over 27.5 under 0.13 L1 3.1183 v -40.009 -39.994 dp 0.013 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -5      ct 0 wb 2 act 0 s 0 n 384 | peak 0.03577 last 0.02989 over 0.00543 under 0.0358 L1 1.9074 v -40.021 -39.983 dp 0.013 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -0.001  ct 0 wb 0 act 0 s 0 n 384 | peak 25.52 last 14.61 over 25.5 under 7.49e-06 L1 3.0217 v -40.000 -40.000 dp 2.6e-06 init 6e-09 ok valid
y 0.65/0.65 T 250/348 g -0.001  ct 0 wb 2 act 0 s 0 n 384 | peak 0.005458 last 0.004702 over 2.76e-05 under 0.00546 L1 1.9085 v -40.000 -40.000 dp 2.6e-06 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -10     ct 0 wb 0 act 0 s 0 n 768 | peak 13.03 last 9.546 over 0.0173 under 13 L1 2.6436 v -40.006 -39.993 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -10     ct 0 wb 2 act 0 s 0 n 768 | peak 0.2352 last 0.2352 over 0.0673 under 0.235 L1 2.4149 v -40.019 -39.983 dp 0.025 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -10     ct 0 wb 4 act 0 s 0 n 384 | peak 0.01458 last 0.01458 over 0.0146 under 7.29e-05 L1 1.9234 v -40.037 -39.965 dp 0.026 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -10     ct 1 wb 0 act 1 s 0 n 384 | peak 0.009015 last 0.005396 over 0.00902 under 7.22e-05 L1 1.9427 v -40.037 -39.965 dp 0.026 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -10     ct 1 wb 2 act 1 s 0 n 384 | peak 0.009015 last 0.005396 over 0.00902 under 7.22e-05 L1 1.9427 v -40.037 -39.965 dp 0.026 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -5      ct 0 wb 0 act 0 s 0 n 384 | peak 12.72 last 7.511 over 0.0172 under 12.7 L1 2.3975 v -40.006 -39.992 dp 0.013 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -5      ct 0 wb 2 act 0 s 0 n 384 | peak 0.08116 last 0.08116 over 0.044 under 0.0812 L1 1.9373 v -40.020 -39.982 dp 0.013 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -1      ct 0 wb 0 act 0 s 0 n 384 | peak 11.85 last 7.076 over 0.00491 under 11.9 L1 2.2959 v -40.002 -39.998 dp 0.0026 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -1      ct 0 wb 2 act 0 s 0 n 384 | peak 0.01241 last 0.0103 over 0.0124 under 0.000184 L1 1.9249 v -40.005 -39.996 dp 0.0026 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -0.001  ct 0 wb 0 act 0 s 0 n 384 | peak 11.49 last 6.865 over 1.2e-05 under 11.5 L1 2.255 v -40.000 -40.000 dp 2.6e-06 init 6e-09 ok valid
y 0.65/0.65 T 348/250 g -0.001  ct 0 wb 2 act 0 s 0 n 384 | peak 0.007342 last 0.003817 over 0.00734 under 4.41e-05 L1 1.9231 v -40.000 -40.000 dp 2.6e-06 init 6e-09 ok valid
```

## Together with the closure

In these runs, yes: with the closure on, composition contacts give the same result (to 3e-5 K) with the density reference unmodified, off or jump-free. The closure sets face density after the reference is added back ([well_balanced_x1.cpp:217-218](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L217-L218)). It does not cover uniform composition, so #494 still needs its own change there.

**Turning the reference off is not a fix.** In my earlier runs at `b495250d46ffa780a8ea830daa4243a84991971e` it brought back growth of a contact at rest (up to 1.50 per 110 s step at 0.80/0.05 and 8.50 at 0.90/0.05). The one-ratio reference has not been tested at rest.

## What a failing test for #494 should check

1. Uniform vapour 0.65, 250 K below / 348 K above, g = -10, -40 m/s, 80 x 0.3125 s, and the reversed jump. No cell outside [250, 348] K by more than 0.1 K. Today: 28.4 and 13.2 K. Uniform vapour matters: the closure cannot hide the error there.
2. The same at g = -0.001, to catch a fix that only works at one gravity. Today: 25.5 and 11.5 K.
3. The first-stage face temperature at the jump, donor side: within 1 K of its own cell. Today it is 47 K off.
4. A composition contact at rest (0.80/0.05 and 0.90/0.05, 110 s steps) must not grow, and a balanced column must stay at rest.

The 0.1 K and 1 K limits are my proposals.

## Not run

Column solve, CUDA, FP32, upward wind, other temperature contrasts, stretched layers, several columns, the acoustic filter, contacts at rest, uniform controls for the one-ratio reference.

## Commands

`python tj.py G CLOSURE T_BELOW T_ABOVE VAPOUR_BELOW VAPOUR_ABOVE [seed steps dt layers]`, with `SNAP_DIAG_WB=0..4` for the reference switch, `SNAP_DIAG_ACT=1` to force the closure and `SNAP_DIAG_DUMP=dir` for the face states.

### Driver

```python
"""Moving temperature jump (#494 set-up otherwise): explicit, one JSON line. T0 below / T1 above, vapour ylo below / yhi above.
usage: tj.py g ct Tlo Thi ylo yhi [seed(0=no noise)] [steps] [dt] [n]"""
import importlib.util, json, os, sys, tempfile, torch, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", "issue/repro.py"); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
a = sys.argv[1:] + ["0", "80", "0.3125", "384"][len(sys.argv) - 7:]
g, ct, Tl, Th, yl, yh, seed, steps, dt, n = float(a[0]), int(a[1]), *map(float, a[2:6]), int(a[6]), int(a[7]), float(a[8]), int(a[9]); dz, V = 192000. / n, -40.
torch.set_num_threads(1); torch.set_grad_enabled(False); MU, RU = I.MU, I.RU
cfg = yaml.safe_load(I.DECK); cfg["geometry"]["cells"]["nx1"] = n; cfg["forcing"]["const-gravity"]["grav1"] = g; cfg["integration"]["implicit-scheme"] = 0
for d in ("vertical", "horizontal") if ct else (): cfg["dynamics"]["reconstruct"][d]["consistent-temperature"] = True
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f: yaml.safe_dump(cfg, f); f.flush(); mesh = snapy.Mesh(snapy.MeshOptions.from_yaml(f.name))
b = mesh.blocks[0]; b.to(torch.device("cpu")); sl = tuple(b.part((0, 0, 0), False)); h = n // 2
w = torch.zeros(7, 1, 1, n, dtype=torch.float64); w[6] = yh; w[6, ..., :h] = yl; T0 = torch.full((n,), Th, dtype=torch.float64); T0[:h] = Tl
w[5] = (1 - w[6]) * (.15 * MU[1] / (.85 * MU[0] + .15 * MU[1])); R = (RU / MU * torch.stack((1 - w[5] - w[6], w[5], w[6]), -1)).sum(-1)[0, 0]
w[4] = 1e5; w[0] = w[4] / (R * T0)
if g:
    p = 1e5 * torch.exp(torch.cumsum(g * dz / (R * T0), 0)); w[4, 0, 0] = p; w[0, 0, 0] = p / (R * T0)
    w = snapy.balance_column(w, torch.full((n,), dz, dtype=torch.float64), -g, rtol=1e-13, max_iter=4000)[0]
w[1] = V
if seed: w[1] += 5e-5 * torch.randn(1, 1, n, dtype=torch.float64, generator=torch.Generator().manual_seed(seed))
s = mesh.initialize([{"hydro_w": torch.nn.functional.pad(w, (3, 3, 0, 0, 0, 0), mode="replicate")}])[0]; eos = b.module("hydro.eos")
prim = lambda: eos.compute("U->W", (s[0]["hydro_u"].clone(),)); temp = lambda W: eos.compute("W->T", (W,))[sl[1:]][0, 0]
Ti = temp(prim()); m = slice(h - 16, h + 16); lo, hi = min(Tl, Th), max(Tl, Th); st, rec = "ok", []; p0 = prim()[4][sl[1:]][0, 0]
for k in range(steps):
    mesh.set_cycle(k + 1)
    for stage in range(3): mesh.forward(s, dt, stage)
    if mesh.check_redo(s) or not bool(torch.isfinite(s[0]["hydro_u"]).all()): st = "redo or nonfinite"; break
    W = prim(); T = temp(W)[m]; v = W[1][sl[1:]][0, 0][m]
    rec.append(((k + 1) * dt, float((T - hi).clamp(min=0).max()), float((lo - T).clamp(min=0).max()), float(v.min()), float(v.max()), float((W[4][sl[1:]][0, 0][m] / p0[m]).sub(1).abs().max())))
sh = -V * steps * dt / dz; ish = int(round(sh)); ref = torch.cat((T0[ish:], T0[-1:].expand(ish))) if ish else T0
e = [max(r[1], r[2]) for r in rec] or [float("nan")]
print("RES " + json.dumps(dict(g=g, ct=ct, Tl=Tl, Th=Th, yl=yl, yh=yh, seed=seed, wb=os.environ.get("SNAP_DIAG_WB", "0"), act=os.environ.get("SNAP_DIAG_ACT", "0"), n=n, dt=dt, steps=len(rec), status=st, init_err=float((Ti - T0).abs().max()),
    peak=max(e), last=e[-1], over=max(r[1] for r in rec), under=max(r[2] for r in rec), l1=float((temp(prim())[m] - ref[m]).abs().mean()) if abs(sh - ish) < 1e-9 else None, vmin=min(r[3] for r in rec), vmax=max(r[4] for r in rec), dp=max(r[5] for r in rec), series=[float(f"{x:.5g}") for x in e], T=[float(f"{x:.6f}") for x in temp(prim())[m]], snapy=snapy.__file__.split("/")[-3])))
```

### Private diagnostic patch

```diff
diff --git a/src/hydro/hydro_forward.cpp b/src/hydro/hydro_forward.cpp
index 9db45c14..4731c289 100644
--- a/src/hydro/hydro_forward.cpp
+++ b/src/hydro/hydro_forward.cpp
@@ -1,5 +1,7 @@
 // C/C++
 #include <algorithm>
+#include <cstdlib>
+#include <fstream>
 #include <chrono>
 #include <limits>
 #include <numeric>
@@ -625,6 +627,13 @@ torch::Tensor HydroImpl::forward_into(StepDt dt, torch::Tensor u,
     // with a distributed scan, so WB now engages under x1 decomposition too.
     bool wb_x1 =
         grav1 && w.size(0) > IPR && options->eos()->type() != "shallow-water";
+    // PRIVATE DIAGNOSTIC, never to be pushed. SNAP_DIAG_WB: 1 balanced x1
+    // reconstruction off; 2 density reference off; 3 pressure reference off;
+    // 4 density reference from one rho/p for the whole column (no jump in it).
+    static int const diag_wb =
+        std::getenv("SNAP_DIAG_WB") ? std::atoi(std::getenv("SNAP_DIAG_WB")) : 0;
+    if (diag_wb == 1) wb_x1 = false;
+    std::vector<torch::Tensor> diag_ref;
 
     // SNAP_X1_CENTROID_EXACT (spherical-polar): a cell value is the r^2 dr
     // average, but the reconstruction, the hydrostatic scan and the reference
@@ -706,6 +715,20 @@ torch::Tensor HydroImpl::forward_into(StepDt dt, torch::Tensor u,
         input.dp = perturb.pressure_delta;
       }
       auto ref = _hydro_ref_x1(input);
+      if (diag_wb == 2) {
+        ref.dref = torch::zeros_like(ref.dref);
+        ref.dsf_lr = torch::zeros_like(ref.dsf_lr);
+      }
+      if (diag_wb == 3) {
+        ref.pref = torch::zeros_like(ref.pref);
+        ref.psf_lo = torch::zeros_like(ref.psf_lo);
+      }
+      if (diag_wb == 4) {
+        auto c = (wx1[IDN] / wx1[IPR]).mean(-1, true);
+        ref.dref = ref.pref * c;
+        ref.dsf_lr = torch::stack({ref.psf_lo * c, ref.psf_lo * c});
+      }
+      diag_ref = {ref.dref, ref.dsf_lr, ref.pref, ref.psf_lo};
       if (split_flux) {
         pressure_base1 = ref.face0;
         // The unclamped scan satisfies grad(p0)=g*rho0 analytically. Retain
@@ -753,6 +776,15 @@ torch::Tensor HydroImpl::forward_into(StepDt dt, torch::Tensor u,
       }
     }
 
+    if (char const* dir = std::getenv("SNAP_DIAG_DUMP")) {
+      static int calls = 0;
+      std::vector<torch::Tensor> t = {w.clone(), wtmp.clone()};
+      for (auto const& r : diag_ref) t.push_back(r.clone());
+      auto bytes = torch::pickle_save(c10::IValue(t));
+      std::ofstream(std::string(dir) + "/" + std::to_string(calls++) + ".pt",
+                    std::ios::binary)
+          .write(bytes.data(), bytes.size());
+    }
     auto wlr1 =
         cut ? cut->faces(wtmp, DIM1, precon1->pinterp1->stencils() / 2 + 1)
             : wtmp;
diff --git a/src/recon/reconstruct.cpp b/src/recon/reconstruct.cpp
index 8fa0e5b1..56b553ce 100644
--- a/src/recon/reconstruct.cpp
+++ b/src/recon/reconstruct.cpp
@@ -1,4 +1,5 @@
 // C/C++
+#include <cstdlib>
 #include <limits>
 
 // torch
@@ -356,6 +357,9 @@ void ReconstructImpl::consistent_faces(torch::Tensor const& w, int dim,
   auto win = w.narrow(0, ICY, ny).unfold(dim, 2 * radius + 2, 1);
   auto centre = win.narrow(-1, radius + 1, 1);
   auto act = ((win - centre).abs().amax(-1) > 1e-14).any(0);
+  // PRIVATE DIAGNOSTIC: act at every moving face, uniform composition too
+  static bool const diag_act = std::getenv("SNAP_DIAG_ACT") != nullptr;
+  if (diag_act) act = torch::ones_like(act);
   int ivx = IVX + (w.dim() - 1 - dim);  // normal velocity row of `dim`
   auto ul = faces[ILT][ivx].narrow(dim - 1, start, nface).abs();
   auto ur = faces[IRT][ivx].narrow(dim - 1, start, nface).abs();
```

### Rule

**Rule: does the density reference cause the error at a moving temperature jump in uniform vapour? (#494)**

Written before any run of this case by me. Code: cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a plus a private diagnostic switch
(off = unmodified, checked bitwise). CPU, FP64, explicit scheme. The earlier 7.7-11.5 K figure at g = -10 is known; its definition was not
found, so this is a new set-up, not a repeat. The earlier result for a *composition* contact is known too: with the density reference off,
its excess with gravity goes away.

#### Set-up
Script and deck of #494 with implicit-scheme 0: 384 layers of 500 m, one column, closed ends, RK3, WENO5 (scale, shock), HLLC, no filter,
wind -40 m/s in every cell, 80 steps of 0.3125 s (25 s, the jump moves exactly 2 cells). The jump starts between layers 192 and 193.
Vapour is uniform (0.05 or 0.65). Start: 1e5 Pa at the bottom, balanced by snapy.balance_column; uniform 1e5 Pa at g = 0.
Jumps: 348 K below / 250 K above, and 250 K below / 348 K above. Exact answer: the column moves rigidly, each parcel keeps its temperature.

Scored cases: 2 jumps x 2 vapours x g = 0 and -10 x closure off and on, no noise. Gravity cases also with seeds 1, 2, 3 (normal velocity noise,
5e-5 m/s), closure off. Control: uniform 348 K and uniform 250 K, same vapours, g, closure and switches.

#### Error measure
E = largest amount by which any cell leaves [250, 348] K in the 32 layers around the start position. Smearing between the two values does not
count. Reported: peak over all steps, last step. Also reported, not scored: mean |T - exact| of the 32 layers at the last step.

#### Validity
A run is INVALID if it stops, asks for a redo or is not finite, if the start temperature is off by more than 1e-6 K, or if the wind in the
32 layers leaves -40 by more than 1 m/s. A control with E (departure from its uniform temperature) above 0.1 K makes its jump runs invalid.

#### Switches (one at a time)
D: density reference set to zero in cells and faces. P: pressure reference set to zero. W: balanced reconstruction off.
All else the same. At g = 0 the balanced path is not used, so the switches must change nothing.

#### Decision, closure off, no noise. X = E(g=-10) - E(g=0), unmodified
- Reproduced if X >= 1 K in at least one jump; only such cases are scored.
- SUPPORTED if in every scored case E with D <= 1.1 E(g=0) + 0.1 K and with P at least 80 % of X remains.
- REJECTED if in every scored case at least 50 % of X remains with D.
- Otherwise UNDECIDED. Seeds: the same outcome must hold for each seed, else UNDECIDED.
Anything else (face states, other switches, closure forced on, other gravities, composition contacts) is exploratory.

