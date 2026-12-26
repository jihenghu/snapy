# #494: the jump-free density reference behind a key, explicit scheme only

Code: cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a` plus `keyed.patch`, CPU, FP64, private build. Nothing in `src`, `tests` or `python` is changed
on this branch. It is a proposal; Cheng and the team decide.

**Later:** the next option named below was scored under rule 4, see [per-cell.md](per-cell.md).

## Verdict: FAIL under rule 3

212 of 228 scored comparisons meet their limit, 16 miss. Rule 3 (`rule-3.md`, SHA-256
`babe3eceeaebd3bc0b074b5ee6e065870c5a129d9be4498296e1adf455108e7c`) was saved before any scored run, with seeds 51-53. The option itself was chosen after the
rule 2 results. Worst seed, g = -10:

| Missed case | Runs | Key off: peak / last | Key on: peak / last | Limit |
|---|---|---|---|---|
| 200/500 K, uniform vapour 0.30, -80 m/s, closure off and on | 6 | 188 / 113 K | 0.188 / 0.188 K | 0.121 K |
| 280/330 K with vapour 0.70/0.10, -80 m/s, closure off | 3 | 156 / 89 K | 0.175 / 0.175 K | 0.121 K |
| 330/280 K with vapour 0.70/0.10, -80 m/s, closure off | 3 | 20.8 / 12.7 K | 0.282 / 0.213 K | 0.248 K |
| contact 0.95/0.05 at rest, seeds 52 and 53, closure off and on | 4 | 0.0686 K, last u 2.2e-4 m/s | 0.00024 K, last u 3.4e-4 m/s | last u 2.6e-4 m/s (seed 53) |

| Group | Met | Key off: peak, K | Key on: peak, K |
|---|---|---|---|
| a, moving temperature jumps, 1-D | 90 of 96 | 7.8 to 207 | 0.0023 to 0.19 |
| b, contacts at rest | 8 of 12 | 0.0063 to 0.069 | 1e-5 to 0.00024 |
| b, contacts at 0.2 m/s | 12 of 12 | closure off 37.6 and 93.2, on 0.094 and 0.37 | off 2.2 and 7.3, on 0.084 and 0.37 |
| c, temperature and vapour jump together | 18 of 24, 12 more not scored | closure off 20.8 and 156, on 0.025 and 0.035 | off 0.18 and 0.28, on 0.025 and 0.035 |
| d, smooth columns at rest | 12 of 12 | 1.6e-5 | 1.6e-5 |
| ea, a on stretched layers | 24 of 24 | 8.1 and 11.6 | 0.017 and 0.020 |
| eb, contact on stretched layers | 12 of 12 | at rest 0.0028; 0.2 m/s 25.6 off, 0.12 on | 1.1e-5; 0.83 off, 0.096 on |
| ed, smooth column on stretched layers | 4 of 4 | 1.5e-5 | 1.5e-5 |
| f, 2-D, jump of varying height | 24 of 24 | 8.0 and 11.5 | 0.34 and 0.40 |
| f0, 2-D, flat jump | 8 of 8 | 7.8 and 11.2 | equal to the 1-D run |

Peaks are at g = -10. Last-step errors for every case are in `results-3.md`. "Not scored": 500/200 K with 0.70/0.10, where the wind near the jump is
1.5 to 1.6 m/s off with the key off **and** on, with and without gravity; the limit is 1 m/s.

**Contacts at rest:** followed four times as long (8800 s), the winds have fallen to about 1e-4 m/s with the key off and on, so the miss is the size of a
decaying wave at the moment it was read, not growth. This is exploratory and does not change the verdict.

## What fails in the moving cases, and the smallest next option (exploratory)

The error follows the column constant: for 200/500 K it is 0.034 K with the upwind gas's rho/p, 0.188 K with the column mean, 0.388 K with the other gas's.
Where a gas's rho/p differs from the constant, the departure p_ref (rho/p - c) keeps the pressure slope beside the jump.

**Next option: reconstruct rho / p_ref of each cell, and multiply by the face pressure p_f** (`ratio.patch`, about 10 lines in
[src/recon/well_balanced_x1.cpp:56](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L56) and [src/recon/well_balanced_x1.cpp:199-200](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L199-L200)). No constant and no slope.
- 42 of 44 rule 3 cases with gravity (one seed) are within the limits: every moving case is. The other two are the contact at rest above.
- 200/500 K: 0.019 K. 280/330 K with 0.70/0.10: 0.031 K. 330/280 K with 0.70/0.10: 0.145 K.
- **It works on a split column as it is:** 2 and 4 blocks agree with one to 2.8e-12 K.
- It needs its own rule and unused seeds. It is not tested with the column solve in any useful way.

## Key and refusals

`dynamics/reconstruct/vertical/column-density-reference: true`, off by default. Read in `ReconstructOptionsImpl::from_node`, used in
`X1Reference::evaluate` ([src/recon/x1_reference.cpp:75](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L75), after the exchange at [src/recon/x1_reference.cpp:188](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L188)), refusals after the closure's
([src/hydro/hydro.cpp:52-75](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro.cpp#L52-L75)).

Refused when the mesh is built: the key under `horizontal`; `implicit-scheme` other than 0; `perturbation`; `perturbation-flux`; `anomaly`; `float32`;
`conversion-order: 4`; `wb-wall-clamp: false`; `x1-mass-covariance`; `acoustic-filter`; sedimentation; any equation of state but `ideal-moist`; cloud species;
any Riemann solver but `hllc`; any vertical reconstruction but `weno5`; any grid but Cartesian; `nb1` above 1; x1 ends that are not both reflecting.

- **18 of 18 tested** (`refusals.log`): the deck builds with the key off, is refused with that guard's own message with it on, and the message is gone
  when only that guard is skipped (`test-build.patch`).
- **Embedded boundary:** refused when the geometry is set. My first version of this check, at the first step, never fired, and the key was silently
  ignored. The check now sits in `MeshBlockImpl::set_embedded_boundary` ([src/mesh/meshblock_eb.cpp:508](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/mesh/meshblock_eb.cpp#L508)) and is tested.
- **Other devices than the CPU:** refused at the first step. **This check is not tested:** the build has no CUDA.
- **Not refused, not tested:** upward gravity, scalars, 3-D, more than one process, Python code that switches the option on a built mesh. Without x1 gravity the key does nothing.

**Key off:** bitwise equal to unmodified `bede14e9` in 9 of 9 runs: six explicit (1-D, stretched, 2-D, split, closure on) and three with the column solve
(`implicit-scheme` 1 and 9 at 1.25 s, 1 at 110 s).

## Split column (`split.md`)

With the refusal skipped, today's reference on 2 or 4 blocks equals one block to 7e-12 K. The keyed form does not: 0.017 K after 25 s of a moving jump, 1.4e-7 K for a
contact at rest, because each block takes its own mean. With one given constant for all blocks it is equal to 3e-12 K. So `nb1` above 1 stays refused.

**The sum it would need:** c = sum over all blocks of the column of sum(rho/p), divided by the total number of cells, once per stage and column, before the
reference is formed. Today's link only passes a value from the top block down
([src/recon/x1_reference.hpp:221-226](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.hpp#L221-L226)), so it needs one pass up and one down, or a reduction over the column's blocks. The order of the sum must not
depend on the split, or runs differ at round-off. The next option above avoids all this.

## Cost (`cost.log`, one thread, Release build)

| Grid | Key off, ms/step | Key on, ms/step | Change, two runs |
|---|---|---|---|
| 384 x 1 | 4.07, 4.01 | 3.92, 3.87 | -3.6 %, -3.4 % |
| 384 x 64 | 67.0, 67.1 | 67.0, 66.4 | +0.1 %, -1.0 % |

Single repeats vary by up to 5 %, so the 2-D difference is not significant. The machine was shared (load 6.5 to 8.9 on 64 logical CPUs).

## RED/GREEN (`red-green.log`, `test_x1_temperature_jump_keyed.py`)

Unmodified `bede14e9`, `--without-key`: 28.4, 13.2, 25.5 and 11.5 K against 0.1 K, fails. Keyed build, key on: at most 0.015 K, passes. On unmodified code the key itself is
rejected as unknown, so RED is shown without it. **The test does not contain the cases missed above;** add 200/500 K at -80 m/s.

## Commands

    git apply keyed.patch                                    # on bede14e9, then build
    export ISSUE=issue_repro.py
    mkdir jq && python jqjobs.py                             # job lists, one run per line
    python jq.py case=a key=1 seed=51 ct=0 Tl=200 Th=500 V=-80 g=-10
    python jqscore.py runs-3-scored.txt                      # results-3.md
    python test_refusals.py                                  # 18 refusals; with test-build.patch: test_refusals.py skip
    PYTHONPATH=$PYTHONPATH:<source>/tests python test_eb_refusal.py
    python cost.py "COMMIT" Release

`keyoff.sh UNMODIFIED KEYED` compares two builds; it calls `run.sh BUILD SCRIPT ARGS`, any wrapper that puts that build on the Python path.
`test-build.patch` is a full patch on `bede14e9` (keyed form before the embedded-boundary fix, plus the skip switch). `ratio.patch` goes on top of `keyed.patch`.
The scored runs used the keyed build before the embedded-boundary fix; the final build is bitwise equal to it in 4 of 4 runs with the key on.

## Not run

CUDA, FP32, several processes, 3-D, clouds, sedimentation, other Riemann solvers or reconstructions, open x1 ends, a run long enough for large-scale 2-D motion, the closure's
cost together with the key, and a full pull-request test suite.

## Choices for Cheng and the team

1. Drop the keyed column-mean form and score the ratio form instead (my recommendation), or accept the column mean with its 0.2 to 0.3 K left at strong or combined jumps.
2. Whether an explicit-only fix is worth merging while #494 stays open for the column solve.
3. Key off by default, or on for explicit runs once CUDA and the other paths are tested.
4. Refuse every untested path, as here, or only the ones known to fail.
