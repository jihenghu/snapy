# #494: density / reference pressure in each cell (R), explicit scheme, behind a key

Code: cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a` plus `per-cell.patch`, CPU, FP64, private build. Nothing in `src`, `tests` or `python` is
changed on this branch. It is a proposal; Cheng and the team decide.

## Verdict: FAIL under rule 4

410 of 415 scored comparisons meet their limit, 5 miss. Rule 4 (`rule-4-original.md`, SHA-256
`09e914368df710c5b8a8e603d05990347f0dc641e917782bbfa45bb866f3252e`) was saved before any scored run, with seeds 61-63. R itself was chosen after the rule 3 results.
R was not changed after the scored results.

**Amended on 2026-12-28, after scoring (CANOE-245):** `rule-4.md`, SHA-256
`a6f92827480267f08d951d6eec55b1057c125c211a9657b94065acd5a0af31ee`, adds the order range 1.84 to 2.00 on smooth profiles as a recorded exception. The original text
stands in it unchanged, no other limit is changed, nothing was scored again, and the verdict stays FAIL at 410 of 415.

| Missed | Key off | Key on | Limit |
|---|---|---|---|
| Order, T, smooth wave, vapour 0.30, closure off: finest two / fitted | 2.23 / 2.08 | 1.99 / 1.94 | key off - 0.1 |
| Order, density, same case | 2.24 / 2.10 | 1.99 / 1.93 | key off - 0.1 |
| Order, T, smooth wave, vapour 0.30 +- 0.10, closure off | 2.10 / 2.12 | 2.00 / 1.95 | key off - 0.1 |
| Order, density, same case | 2.12 / 2.13 | 1.99 / 1.84 | key off - 0.1 |
| Last wind, isothermal 150 K column at rest, g = -25, seed 61 | 0.00103 m/s | 0.00103 m/s | twice the half-time value, 0.00022 m/s |

- **Order:** R converges at second order and today's reference a little faster, but from a larger error. R's mean error is smaller at every resolution tested,
  8 to 38 times. With the closure on, R and today's reference give the same errors and orders.
- **Wind at rest:** the key off breaks the same limit by the same amount, so this is not something R adds. It is still a miss.
  Followed four times as long (exploratory), the wind falls, equally with the key off and on (`exploratory-4.md`).

## Scored results (ranges over cases and seeds, K, with gravity)

| Group | Met | Key off: peak | Key off: last | Key on: peak | Key on: last |
|---|---|---|---|---|---|
| a, moving temperature jumps | 144 of 144 | 6.4 to 208 | 5.0 to 132 | 0.0072 to 0.042 | 0.0041 to 0.042 |
| b, temperature and vapour jump together, closure off | 36 of 36 | 0.87 to 264 | 0.44 to 140 | 0.031 to 0.145 | 0.0052 to 0.10 |
| b, closure on | 36 of 36 | 0.025 to 0.074 | 0.0050 to 0.025 | 0.025 to 0.074 | 0.0050 to 0.025 |
| c, contacts at rest: temperature and last wind | 36 of 36 | 0.0066 to 0.092 | same | 8e-6 to 7e-5 | 3e-6 to 2.3e-5 |
| c, contacts at 0.5 m/s, closure off | 12 of 12 | 68 and 128 | 60 and 66 | **6.3 and 8.9** | 6.1 and 7.8 |
| c, contacts at 0.5 m/s, closure on | 12 of 12 | 0.36 and 0.93 | 0.15 and 0.49 | 0.36 and 0.93 | 0.15 and 0.49 |
| G, growth test, 28160 steps (8800 s) | 12 of 12 | 0.052 to 0.35 | same | 1.4e-5 to 6.8e-5 | 5e-6 to 5.0e-5 |
| d, smooth columns at rest | 27 of 28 | 4e-9 to 0.0051 | 3e-9 to 0.00043 | within 4 % of key off, each run | within 29 % |
| ea, a on stretched layers | 36 of 36 | 20 to 209 | 14 to 126 | 0.014 to 0.028 | 0.0088 to 0.017 |
| ec, contact on stretched layers, closure off | 12 of 12 | at rest 0.019; 0.5 m/s 94 | 0.019; 87 | 9e-5; **5.0** | 2.8e-5; 2.2 |
| ed, smooth column on stretched layers | 7 of 7 | 9e-9 to 0.00019 | 9e-9 to 0.00011 | within 5 % of key off, each run | within 18 % |
| f, 2-D, jump of varying height | 24 of 24 | 6.7 to 9.1 | 5.3 to 5.5 | 0.36 to 0.42 | 0.35 to 0.40 |
| f0, 2-D, flat jump | 8 of 8 | 6.5 to 8.8 | 5.1 to 5.3 | equal to the 1-D run | |
| S, smooth wave: size of the error | 6 of 6 | | | | |
| S, smooth wave: order | 2 of 6 | | | | |

Every case is in `results-4.md`. No run was invalid. At g = 0, key on and off give the same errors.

- **The cases rule 3 missed on temperature** now pass: 200/500 K at -80 m/s 0.019 K (limit 0.121), 280/330 K with vapour 0.031 K (0.121), 330/280 K with vapour 0.145 K (0.248).
- **The 0.95/0.05 contact at rest** meets the unchanged last-wind limit with these three seeds. It missed that limit in rule 3 with seeds 52 and 53, and that miss stands. The growth
  test was added after it, and is met by the key off and on in all six runs of each.
- **A contact in drift still needs the closure.** The limits are relative to today's error, so 6 to 9 K counts as met with the closure off. The ends are closed, so this wind is a transient, not a
  lasting wind.

## How R works

Today the cell reference is dref = p_ref (rho/p) of the same cell, so it contains the jump; it is subtracted at
[src/recon/well_balanced_x1.cpp:56](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L56), interpolated to the faces without a limiter
([src/recon/x1_reference.cpp:207](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L207), [:228](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L228)) and added back at
[src/recon/well_balanced_x1.cpp:199-200](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L199-L200).

R reconstructs rho/p_ref of each cell with the limited WENO5 and sets rho_face = (rho/p_ref)_face x p_f. The jump stays where the limiter sees it, and the hydrostatic slope is
in p_ref and p_f. The pressure path is unchanged. No column mean, no slope, no density reference. The closure still sets the face density afterwards
([:217-218](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L217-L218)).

`scale: true` is required: the WENO smoothness weights carry an absolute 1e-6 ([src/recon/recon_point.h:82-85](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/recon_point.h#L82-L85)), and rho/p_ref is of
order 1e-6, so unscaled weights would not see the jump. This is by reading; it was not run.

## Recommended design

1. `dynamics/reconstruct/vertical/density-over-reference-pressure: true`, **off by default**, explicit scheme only.
2. Read in `ReconstructOptionsImpl::from_node` (`src/recon/reconstruct.cpp`); early return in `X1Reference::evaluate` after the ghost-row exchange
   ([src/recon/x1_reference.cpp:186-196](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L186-L196)); the two lines above in `WellBalancedX1::forward`; refusals after the closure's
   ([src/hydro/hydro.cpp:52-75](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro.cpp#L52-L75)).
3. Use it with the closure when composition varies. It covers uniform composition, which the closure does not touch.
4. RED/GREEN test `test_x1_density_over_pressure.py`.
5. It does not close #494 for the column solve (`exploratory-4.md`).

## Refused

When the mesh is built, **23 of 23 tested** (`refusals-4.log`): the deck builds with the key off, is refused with that guard's own message with it on, and the message is gone when only
that guard is skipped. The key under `horizontal`; `implicit-scheme` other than 0; `perturbation`; `perturbation-flux`; `anomaly`; `float32`; `conversion-order: 4`;
`wb-wall-clamp: false`; `x1-mass-covariance`; `acoustic-filter`; sedimentation; any equation of state but `ideal-moist`; cloud species; any Riemann solver but `hllc`; any vertical
reconstruction but `weno5`, or with `scale: false` or `shock: false`; any grid but Cartesian; 3-D; scalars; upward gravity; periodic x1; x1 ends that are not reflecting.

Also refused and tested: an embedded boundary, and switching the option on a built mesh, either way (at the first step).

**Refused, not tested:** devices other than the CPU (this build has no CUDA).
**Neither refused nor tested:** changing *other* options from Python after the build, such as the implicit scheme; a split in x2 with the key on. Without x1 gravity the key does nothing.

## Split column: allowed (`split-4.md`)

With the key on, 2 blocks, 4 blocks and 2 processes agree with one block to 8e-13 K and 8e-13 m/s, most of them exactly. The refusal of rule 3's form is lifted. Two processes were run for the
200/500 K jump and the 0.95/0.05 contact at rest.

## Key off (`keyoff-4.log`)

Bitwise equal to unmodified `bede14e9` in 9 of 9 runs: six explicit (1-D, closure, stretched, 2-D, 4 blocks) and three with the column solve (`implicit-scheme` 1 at 1.25 and 27.5 s, 9 at 1.25 s).

## Cost (`cost-4.log`, one thread, Release build)

| Grid | Key off, ms/step | Key on, ms/step | Change, two runs |
|---|---|---|---|
| 384 x 1 | 4.07, 4.11 | 3.87, 3.90 | -5.0 %, -5.0 % |
| 384 x 64 | 68.1, 68.0 | 67.1, 66.9 | -1.3 %, -1.6 % |

Single repeats in 2-D range from -7 to +4 %, so the 2-D change is not significant. The machine was shared (load 6.4 to 9.0 on 64 logical CPUs).

## RED/GREEN (`red-green-4.log`)

Limit 0.1 K, g = -10 unless stated:

| Case | Unmodified `bede14e9` | Key on |
|---|---|---|
| 250/348 K | 28.4 | 0.0069 |
| 348/250 K | 13.2 | 0.0090 |
| 250/348 K, g = -0.001 | 25.5 | 0.0055 |
| 348/250 K, g = -0.001 | 11.5 | 0.0073 |
| 200/500 K at -80 m/s (new) | 188.5 | 0.019 |

The new case also fails rule 3's column-mean form (0.188 K). Unmodified code rejects the key itself, so RED is shown with `--without-key`. The part with a contact at rest passes either way;
it guards the balance.

## Commands

    git apply per-cell.patch                                 # on bede14e9, then build
    export ISSUE=issue_repro.py
    mkdir jr && python jrjobs.py                             # job lists, one run per line
    python jr.py case=a key=1 seed=61 ct=0 Tl=200 Th=500 yl=.30 yh=.30 V=-80 g=-10
    python jrscore.py runs-4-scored.txt                      # results-4.md
    python test_refusals4.py                                 # with per-cell-test-build.patch: test_refusals4.py skip
    PYTHONPATH=$PYTHONPATH:<source>/tests python test_eb_refusal4.py
    python test_switch_refusal.py
    python cost-4.py "COMMIT" Release
    python test_x1_density_over_pressure.py [--without-key]

## Not run

CUDA, FP32, 3-D, clouds, sedimentation, scalars, other Riemann solvers or reconstructions, open x1 ends, a lasting wind, long 2-D runs, the closure's cost together with the key, and the full
pull-request test suite.

## Choices for Cheng and the team

1. Accept R with second-order convergence on smooth columns and a smaller error, or ask for a form that also keeps today's slightly higher measured order. I recommend accepting it.
2. Whether an explicit-only fix is worth merging while #494 stays open for the column solve.
3. Key off by default (recommended), or on for explicit runs once CUDA and the other paths are tested.
4. Refuse every untested path, as here (recommended), or only the ones known to fail.
