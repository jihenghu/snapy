# C7 scoring script: DRAFT

`score_c7.py` turns the raw stage times that `run.py --case C7` saves into C7's result. **It has been tested on made-up records only. No real C7 data has been scored, and no timing was taken for it.**

R is `notes/454_net_flux_solve/rule-text-454.md` at cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`. The decks are those of jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`, unchanged; `run.py` is the one in this commit.

```
python score_c7.py SESSION [SESSION ...] [--slab SLAB]     # every session, in the order run
python test_score_c7.py             # the tests
python test_score_c7.py --broken    # breaks each guard in turn
```

Exit: 0 pass, 10 fail, 11 undecided (not passed), 12 marked (not a pass), 13 the repeat session is needed, 14 no valid session, 2 refused.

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

## Agreed choices that R does not make

Agreed by Sihe (1798501071), Xinyue (1798501069) and Jiheng.

| Choice, as coded | Where |
|---|---|
| The 2 % is the difference of the two closure-off medians divided by the smaller one. Exactly 2 % is not "more than 2 %" | `copies_difference()` |
| A session starts only when the 1-minute load is below 2; at exactly 2 it does not | `start_load()` in `run.py`, checked again in `load_problem()` |
| A session is invalid if any recorded 1-minute load is above 4; exactly 4 is valid | `load_problem()` |
| The load samples are saved with the session. A record without them is refused | `cost()` in `run.py`, `Session.arrays()` |
| A floor in the untimed warm-up marks C7 like any other floor in an accepted step | `floors()` |

## PROPOSED, until Sihe answers

Xinyue's clause (1798501432), to which Jiheng agrees: **a session's invalidity is decided before its times are read. An invalid session is run again and does not count as the one allowed repeat.**

As coded: give every session in the order run. An invalid one is reported with its reason, its file hash and any floors, and passed over. The first valid session is session 1 of R; a second valid one is the repeat, allowed only if session 1 asked for it. A third is refused. Without a valid session the exit code is 14.

## The other cost check (O11)

The draft rule's O11 check (`rule-draft-454-v2.md`, line 244, at jihenghu/snapy `9a08bef3d3da0d1d30e7eb6effd1753f9e9a3c2b`) compares a full stage, closure included, with today's code. C7's closure-on figure can serve there as the new-code side only. Today's code is timed separately. Neither C7's closure-off arm nor its ratio stands for today's code, and this script does not judge O11.

## What `run.py` records about load, and what it does not record

- **Load samples.** `run.py` already saved one before each round. The first came after the warm-up, and none after the last round. It now also saves one before anything is built (`load_start`) and one after the last round (`load_end`). A session of 20 rounds or more does not start at a 1-minute load of 2 or above.
- **Load during a short session.** The 1-minute value is an average over the past minute. If the 20 rounds take only seconds, which I expect for one 384-layer column but have not measured, the value hardly moves and says little about the session itself.
- **Warm-up floors apart from the others.** The floor totals of each arm run over all its accepted steps. The agreed choice needs no more.
- **The state each arm started from.** One saved state is stored. That every arm got it rests on the driver, whose SHA-256 is checked.
- **Order of the arms.** Also only in the driver.
- **Date and session number.** The files cannot show which session came first, or that no other session was run and left out.
- **Device.** Not stored as a field. The deck, the build text `CUDA=OFF` and the driver's CPU-only save imply CPU. The build text is typed by the user, not read from the build.
- **Machine name.** Only the CPU count is stored.

## Tests

All on made-up records. The driver is tested with a stand-in for snapy, a made-up clock and made-up loads: no stage is computed or timed.

- **RED:** at `c784879fdcefd124dd56aaf511be2395b932818c` the new tests give 18 of 30. Of the 12 that fail, 7 stop because the old script takes one session, not a list; the other five fail on the load samples, the limits and the driver.
- **GREEN:** 30 of 30. They cover a valid session, invalid then valid, invalid then a genuine repeat, missing load samples, loads of exactly 2 and exactly 4, and a floor in a warm-up step.
- **Broken guards:** 101 of 101 are caught, 8 of them in `run.py`: every check always true, every required setting removed, and changed comparisons, constants or formulas.
- The layout of the made-up records was compared at `c784879f` with two short trials of `run.py`, by names, shapes, types, metadata and decks. No clock time was read.

## Before a score

Sihe's answer on the proposed clause, R line 37 with its new text confirmed by all three (R 74), the final deck commit posted (R 16), and a quiet machine. The script expects the decks of `b5e7f6d1bde874696659804cf96f7d3b82bd3413` and the `run.py` of its own commit, both by SHA-256.
