# Short trial of the step path on real snapy: set-up and pass check

**TEST ONLY, UNSCORED.** Written before the first step of this trial. It says nothing about L3, L5 or L6 passing or failing.

**Builds:** N `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` (limit on) and T `035400903936f79ec3ab66840d4259c2657db6f6` (limit off), checked by `ltest.check_build`. CPU, FP64, one thread per run.

**Column:** 32 layers of 500 m, vapour mass fraction 0.50 below and 0.10 above, 348 K, g = -5 m/s2, but 1e-6 vapour in layer 20 and 60 m/s upward in layers 20 to 22 (counted from 0). It is none of the test cases: L3, L5 and L6 have 48 or 384 layers, 0.65 to 0.90 vapour below, g = 0, -0.001 or -10, steps of 1.25 or 27.5 to 250 s, and no jet or thin layer.

| run | set-up | attempts |
|---|---|---|
| A-true, A-false | one column; `equation-of-state/limiter` true or false; `Block.step` | steps of 20, 20, 2000, 20, 20000, 20 s; the two long ones are meant to be rejected |
| M | one column, limiter false; `march()` | at most 3 of 2000 s; `march()` must stop at the first rejection |
| B | 4 columns with the filter, limiter false, +-3 m/s noise (seed 7); `march()` | 4 of 20 s |
| W | 4 columns, driver-filled ends, wind -0.3 m/s, no thin layer or jet, limiter true; `march()` | 4 of 15 s |
| G | 4 columns, no filter, limiter false, L6's `transient()` with start 0 and 4 instead of 50 steps | 5 of 20 s |

**Independent log.** A wrapper around `mesh.forward` and `mesh.check_redo` writes one line per call: the counter before and after the stage, and the answer. `total.py` reads only this log and adds the stage increments (after minus before; after itself in stage 0). It does not use `CutSum`. Both read the same snapy buffer, so this checks the bookkeeping, not the solver's own counting. Check 5 is the evidence for the counting.

**Pass check, for each run and build**

1. `CutSum`'s cuts, short cells, attempts and rejected attempts equal those from the log exactly.
2. Every attempt has 3 stages, and the value `Block.step` returns is the one after the third stage.
3. The counter is set to 1000 before stage 0 of the first attempt. The solver must clear it, so no total may hold it.
4. T counts 0 in every stage.
5. Until the first stage with a cut in N, the states of N and T are equal bit for bit. They differ from that stage on. (Runs A, M, B, W. With the limit off nothing else differs.)
6. After a rejected attempt the state equals the one before it, bit for bit, and time and cycle do not move.

If no attempt is rejected, or a build cuts nothing, the report says that this part was not exercised. No setting is changed to make a check pass. If the long steps are not rejected, one more ladder may be tried and is listed.

## Second ladder (written after the first set, before its first step)

The first set (saved in `out1`) passed every check, but no attempt was rejected, even at 20,000 s, and N cut only one transfer. This is the one further ladder allowed above. The pass check is unchanged; the text before this heading was not edited.

Same 32-layer column, with 1e-6 vapour in layers 10, 14, 18 and 22, and an upward jet in layers 8 to 24 of J = 300, 1000 or 3000 m/s. One column, limiter true or false. Attempts of 0.5, 20, 0.5, 100, 0.5 s. Runs `J300-true` to `J3000-false`: 6 in each build. The jet is unphysical on purpose, to empty cells. It is still none of the test cases.

## Addition: `march()` at a rejected attempt (written after the second ladder, before its first step)

The second ladder (`out2`) passed every check and gave rejected attempts with cuts, but only through `Block.step`. Run M never met a rejection. Runs `K-true` and `K-false`: `march()` on the J = 3000 m/s column, 3 steps of 0.5 s asked. From `out2` the first attempt is known to be rejected with 172 (true) and 57 (false) cuts in N and 0 in T. Expected: `march()` stops after one attempt and reports those totals and one rejected attempt.
