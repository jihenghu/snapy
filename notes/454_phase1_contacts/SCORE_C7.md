# C7 scoring script: DRAFT

`score_c7.py` turns the raw stage times that `run.py --case C7` saves into C7's result. **It has been tested on made-up records only. No real C7 data has been scored, and no timing was taken for it.**

R is `notes/454_net_flux_solve/rule-text-454.md` at cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`. The driver and the decks are those of jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`.

```
python score_c7.py SESSION [--repeat SESSION2] [--slab SLAB]
python test_score_c7.py             # the tests
python test_score_c7.py --broken    # breaks each guard in turn; about 80 s with 4 processes
```

Exit: 0 pass, 10 fail, 11 undecided (not passed), 12 marked (not a pass), 13 the repeat session is needed, 2 refused.

## What R says and what the script does

| R | Script |
|---|---|
| 37: "medians over 20 rounds" | exact medians of the whole nanoseconds; any other number of rounds is refused |
| 37: "the closure-off arm run twice per round and its median taken over both copies" | the reference is the median of all 40 closure-off times, not the mean of the two medians |
| 37: "closure on within +15 % of closure off" | pass at exactly +15 %, fail above it; compared as exact fractions |
| 37: the copies' medians "differ by more than 2 %": "repeat the session once and report both sessions; the repeat decides" | exit 13 until the repeat is given, and then the repeat alone decides. A repeat is refused if session 1 did not ask for one |
| 37: "if its copies also differ by more than 2 %, C7 is undecided, not passed" | exit 11 |
| 37: "The 2-D slab with both closure keys is reported, not scored" | `--slab` prints its numbers and never changes the result |
| 37: "same build", "same saved state", "single pinned thread" | build, driver, decks, settings, thread count and CPU pinning are checked against the record. The repeat must have the same package, library hashes and CPU count, and bitwise the same saved state |
| 49 to 66 (F1 to F3) | a missing floor record is refused; a floor in an accepted step marks C7 unless F3 exempts it as round-off |

When a repeat is needed, the script does not print the closure-on median before the repeat is given. R does not ask for this; it keeps the first ratio out of the decision to repeat.

## PROPOSED choices, not yet agreed by Sihe and Xinyue

| | Choice, as coded | Where |
|---|---|---|
| a | The 2 % is the difference of the two closure-off medians divided by the smaller one. Exactly 2 % is not "more than 2 %" | `copies_difference()` |
| b | The 1-minute load must be below 2 at the first round. A session with any recorded 1-minute load above 4 is invalid. Both are decided before the times are read. An invalid session is not R's repeat | `START_LOAD`, `MAX_LOAD`, `load_problem()` |
| c | A floor in the untimed warm-up marks C7 like any other floor in an accepted step | `floors()` |

## What `run.py` does not record

- **Load before the start.** The first value is read at round 1, after the warm-up, so (b) can refuse a session afterwards but cannot stop it from starting. Nothing is read after the last round.
- **Load during a short session.** The 1-minute value is an average over the past minute. If the 20 rounds take only seconds, which I expect for one 384-layer column but have not measured, the value hardly moves and says little about the session itself.
- **Warm-up floors apart from the others.** The floor totals of each arm run over all its accepted steps. This supports (c). The opposite choice could not be scored from these files.
- **The state each arm started from.** One saved state is stored. That every arm got it rests on the driver, whose SHA-256 is checked.
- **Order of the arms.** Also only in the driver.
- **Date and session number.** The files cannot show which session came first, or that no other session was run and left out.
- **Device.** Not stored as a field. The deck, the build text `CUDA=OFF` and the driver's CPU-only save imply CPU. The build text is typed by the user, not read from the build.
- **Machine name.** Only the CPU count is stored.

## Tests

- 24 of 24 tests pass: pass, fail 1 ns above 15 %, both exact boundaries, repeat decides (pass and fail), repeat undecided, repeat not allowed, slab, every refusal, load limits, and floor marks with their round-off exemption.
- 85 of 85 broken guards are caught: every check in the script made always true, every required setting removed, and 37 changed comparisons, constants or formulas.
- The made-up records have the same array names, shapes and types and the same metadata fields as two short trials of `run.py` from its development, a column and a slab. Only names, shapes, types, metadata and decks were compared; no clock time was read. The made-up set leaves out two floor arrays per arm that the script does not use.

## Before a score

If the final deck commit changes a deck or `run.py`, their SHA-256 in `score_c7.py` must follow. Sihe and Xinyue have to confirm C7's texts (R 74) and settle a, b and c first.
