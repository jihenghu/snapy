# Changed-lines check of the part 3 note

Note: cshsgy/snapy `c531ee864af06f2386a9dcc0f59c05231e52f95c` (moved from `f44aa670b25dae29819a8f36a92ecdce83118106` during the check; the new commit adds line 125 only). Code: `src/`, `python/` and `tests/` are identical to `bede14e9930a65ac6919b5128e00b9555191436a`.

**Not citable as is: six text corrections on three lines (61, 125, 128). No code change.** Line numbers are at the new head.

## Must-fix

1. **Line 61.** Wrong evidence: the parity test (R2.4, and `test_key_off_default`) compares arms inside one package, never with main.

   Current:
   ```text
   (bit for bit the main code by the parity test)
   ```
   Replacement:
   ```text
   (key off equals main bit for bit in Xinyue's 24 of 24 comparisons at 69df42f8, section 8.3)
   ```

2. **Line 125.** The section 2 threshold table is the contact at rest under the column solve, not the -40 m/s case.

   Current:
   ```text
   (the thresholds 1e-3 to 1 m/s in section 2 gave identical results in the -40 m/s case; a sustained 0.005 m/s run with umin = 1e-3 was not run)
   ```
   Replacement:
   ```text
   (the thresholds 1e-3 to 1 m/s in section 2 were compared only for contacts at rest under the column solve; a sustained 0.005 m/s run with umin = 1e-3 was not run)
   ```

3. **Line 125.** It was tested in part 2, at 27ee739d (STAGE4 section 4, a9122e033beabffd78882fa0acf676d84b555027).

   Current:
   ```text
   The column solve under a sustained wind with a contact is untested (refused with the key at bede14e9; part 2).
   ```
   Replacement:
   ```text
   The column solve with the closure under a sustained wind with a contact was run in part 2 at 27ee739d (STAGE4, section 4: 0.80/0.05, 0.02 and 0.1 m/s, gate 0.01 m/s): peak errors 29-50 K at 27.5 and 44 s, and invalid runs at 110 s; the combination is refused at bede14e9.
   ```

4. **Line 128.** The 7.2e-9 K value is not only the offset. With EOS-consistent density the same run (-40 m/s, 50 s) still gives 2.6e-9 K at the edge of the window, the same for uniform gas with the closure on or off; in a column twice as tall it is below 1e-12 K.

   Current:
   ```text
   So every g = 0 value of 6e-9 to 7e-9 K in this note is that initial offset carried through the run, and
   ```
   Replacement:
   ```text
   So the g = 0 values of 6.4e-9 K in this note are that initial offset carried through the run; the 7.2e-9 K values in xmoving.log (-40 m/s, 50 s) also contain up to 2.6e-9 K from an end-wall disturbance that reaches the edge of the measuring window, and
   ```

5. **Line 128.** "Round-off" does not occur in sections 2 and 3; the wording is in section 1, line 15.

   Current:
   ```text
   The "round-off" wording in sections 2 and 3 should be read with this in mind.
   ```
   Replacement:
   ```text
   The "round-off" wording for step 1 in section 1 should be read with this in mind.
   ```

6. **Line 128.** Section 8.2 no longer quotes 72-166x; only its table implies it.

   Current:
   ```text
   The same offset is behind the 72-166x temperature gain quoted in section 8.2:
   ```
   Replacement:
   ```text
   The same offset is why the temperature gain computed from the table in section 8.2 rises from 72x to 166x:
   ```


## Optional

1. **Line 97.** The slow-wind runs at 0.005 m/s show the explicit scheme keeps its error below the gate.

   Current:
   ```text
   The explicit scheme is unaffected:
   ```
   Replacement:
   ```text
   The explicit scheme does not show this error (below the gate it keeps the closure-off error, see section 8.4):
   ```

2. **Line 122.** Xinyue's check has reported (line 124).

   Current:
   ```text
   (a comment fix, deferred until Xinyue's check reports so that the code she checks does not move)
   ```
   Replacement:
   ```text
   (a comment fix, not made at bede14e9)
   ```

3. **Lines 112 and 119.** Xinyue's g = 0 temperature gain is 19-25x on 112 and 19-20x on 119. If these are different runs, name them; Xinyue can say.

## Figures and their sources

| figure | committed source | my check |
|---|---|---|
| both-keys cost, 1-D 5.20-5.21 -> 5.86-5.94 ms | timing-bede14e9-bothkeys.log | +12.5 and +14.2 % |
| both-keys cost, 2-D 87.7-88.7 -> 107.5-107.8 ms | same log | +21.2 and +22.9 % |
| 5.4e-12 K | PART2.md line 242; G_exp.log, 5.4001e-12 | matches |
| 6.4e-9 K after the run | xmoving.log, 6.42e-9 | rerun: 6.414e-9 at 25 s |
| 348 K - 6.4138703e-9 K at the start | none | rerun: same digits |
| 5.7e-14 K at the start | none | rerun: 5.7e-14 to 1.1e-13 K |
| steady 72x gain, order 2.00 | none (order.log gives 72, 75, 88, 166) | rerun with EOS density: 71.5-71.6x, order 2.00 |
| density ratio 61 at 50 s | none (order.log is 10 s) | rerun: 61.4 on 250 and 125 m layers |
| line 125 figures | none on this branch | not checked, except 247 K and 0.0131 K for 0.80/0.05, which match my own runs |

Reruns: existing private build of bede14e9, CPU FP64, one thread, a few seconds each; not committed.

## Not checked

- Word-for-word agreement of lines 112, 118, 119, 124 and 125 with Xinyue's posts: the text of 1798244728 was not available to me.
- "Single thread" in the cost row: neither the script nor the log records the thread count. The load falling from 5.5 to 2.0 fits one thread.
- The timing itself was not rerun.

## Corrections added after the check

The text above is unchanged from the original check.

- **2026-12-25, must-fix 4 (line 128).** The replacement text there says the 7.2e-9 K values "also contain up to 2.6e-9 K". That is misleading. The 7.2481e-9 K peak is at layer +13 and is -6.413e-9 K of start offset plus -8.35e-10 K of disturbance. The 2.58e-9 K is at layer +15, the last layer of the window, where it has the opposite sign and lowers the total to 3.84e-9 K (`signed.log`). Use the replacement sentence that goes with this correction: the 7.2e-9 K values are the offset plus 8.3e-10 K from the disturbance, whose largest value in the window is 2.6e-9 K.
- **2026-12-25, must-fix 4 (line 128).** "Below 1e-12 K" in the double-height column holds for 0.65/0.05 at the four steps the original script printed (8.53e-13 K), but not for 0.80/0.05 (1.02e-12 K at step 140). Over all 160 steps the peaks are 1.14e-12 K (0.65/0.05) and 1.08e-12 K (0.80/0.05). Read it as "about 1e-12 K".
- **2026-12-25, "Reruns: ... not committed".** The scripts and logs are now in this directory; see `README.md`.
