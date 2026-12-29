# C7 scoring script: DRAFT

`score_c7.py` turns the raw stage times that `run.py --case C7` saves into C7's result. **It has been tested on made-up records only. No real C7 data has been scored, and no timing was taken for it.**

R is `notes/454_net_flux_solve/rule-text-454.md` at cshsgy/snapy `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c`, SHA-256 `64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833`, agreed by Sihe, Xinyue and Jiheng. The decks are those of jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`, unchanged; `run.py` is the one of `4e7b2d9cb0a93f0daf57a285f34a928a86ac2d14`, unchanged in this commit.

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

## Session, load and repeat (R 37)

All of this is in line 37 and agreed by Sihe, Xinyue and Jiheng.

| R 37 | As coded | Where |
|---|---|---|
| "The 2 % is the difference of the two closure-off medians divided by the smaller one." | exactly 2 % is not "more than 2 %" | `copies_difference()` |
| "A session starts only when the 1-minute load is below 2." | at exactly 2 it does not start | `start_load()` in `run.py`, checked again in `load_problem()` |
| "It is invalid if any recorded 1-minute load exceeds 4; this is decided before its times are read, and the load samples are saved with the session." | exactly 4 is valid; a record without load samples is refused | `load_problem()`; `cost()` in `run.py`, `Session.arrays()` |
| "An invalid session is run again and does not count as the repeat." | give every session in the order run. An invalid one is reported with its reason, its file hash and any floors, and passed over. The first valid session is session 1 of R; a second valid one is the repeat. A third is refused | `score()` |
| "A floor in the untimed warm-up also marks C7." | unless F3 exempts it, next section | `floors()` |

## Floors: the test applied, warm-up and timed alike

Agreed by Sihe (1798501946), Xinyue (1798501942) and Jiheng: F3 covers a warm-up floor exactly as a timed one. Any other warm-up floor marks C7, and so does a floor whose saved record cannot show that it meets F3. Both arms run with the floor record on. Lines 53 to 66 of R, word for word:

> **F3** Round-off exemption. A floor change in an accepted step is exempt from F2 only if the record stores its size and all of the following hold, per floor type:
> - Per cell: the sum of the absolute changes over all stages of that accepted step, and over all floored partial densities of the cell when several species are floored, is at most 1e-13 of the scale.
> - Scale: for a partial density, the cell's total density before the floor; for pressure and for total density, the cell's own value before the floor. When the floor acted in several stages of the step, the scale is the smallest of those before-the-floor values. If the scale is zero, negative or not finite, there is no exemption.
> - Face floors: the same per-cell limit with the face's values: the face's total density for partial densities, the face's own pressure or total density for those floors; a species' own face value is never the scale. A build that floors mass fractions at faces (#455) converts the change to a partial density with the face's total density first. `face_species`, `face_fraction` and `face_fraction_roundoff` are one floor type: their absolute changes, as partial densities, are added over all species and all stages of the accepted step on the same side of the same face, so that opposite changes do not cancel. The 1e-13 limit applies to that sum, divided by the smallest total density that side of the face had before any of them acted. Each name is also reported on its own. If a build does not record this sum, there is no exemption in a run where more than one of the three acted in accepted steps. Face floors are left out of the run total, because a face value holds no mass.
> - Run total, per floor type: the sum of |change| x cell volume over all cells, stages and accepted steps (all species together for partial densities), divided by the initial domain mass for densities or by the initial sum of pressure x volume for pressure, is at most 1e-13 x the number of accepted steps. For partial densities this mostly follows from the per-cell limit and is a cross-check.
> - Reason for 1e-13: it is the K1/K2 per-step bar. It covers conservation only and does not bound the temperature errors of the closure lines.
> - Until every build in a comparison records the sizes, there is no exemption: any floor in an accepted step marks the run.
> - Record names: `density` (dry-gas floor), `species` and `species_roundoff` are partial densities; `w_species` is converted with the cell's total density. `nan`, `temperature`, `forcing` and `dry_clamp` (the column solve's clamp, not `density`) are never exempt. A floor in a step's input state counts like one in a stage, but once only if the end of the previous step already recorded it. `w_density` and `w_pressure` are the primitive density and pressure floors and take the cell's own value as scale; `face_density`, `face_pressure` and `face_species` are the face floors of the face bullet above. `species_clamp`, the species part of #488's donor clamp, is never exempt, like `dry_clamp`; its size (the withheld species mass as a magnitude, summed over the clamped species, relative to the cell's total density) is reported only. `face_fraction` and `face_fraction_roundoff`, #455's rescaling of face mass fractions, are converted with the face's total density as in the face bullet above; until their sizes are recorded, any such event in an accepted step marks the run. `species_roundoff` can also count a mass fraction set to zero in the primitive state; that change is converted with the cell's total density, like `w_species`.
> - In F3, `density`, `species`, `species_roundoff` and `w_species` are one floor type: their sizes are summed, per cell and in the run total. Sizes recorded under two of these names for the same cell and stage are both summed; this can only mark more, never less. Different floor types are not summed with each other. The once-only clause covers the input state only.
> - #455's rescaling of face mass fractions that sum to more than one (`hydro_forward.cpp:761` at `87728a74`) is a floor, recorded separately. It marks the run unless F3 exempts it.
> - The cancellation limits in #454 and #455, #455's pressure damping and design A's transfer limit are not floors and do not mark a run.
> - Every scored run that records floors uses `dynamics/face-event-counts: true`. Where a C5 deck run as shipped does not set it, the prototype's run adds it; the deck still counts as run as it is.
>
> Floors in the stages of a rejected attempt are recorded and reported with the run (F2) but enter neither the per-cell sum nor the run total. A marked run is scored and reported with its errors under "marked"; it is never a pass and is never counted as one.

As coded in `floors()`:

- **Per cell:** the largest sum over an accepted step, divided by its scale, is above 0 and at most 1e-13, and no cell lacks a scale. For `density`, `species`, `species_roundoff` and `w_species` this holds for the floor's own record and for the sum of the four.
- **Run total:** above 0 and at most 1e-13 x the accepted steps of the arm. Warm-up, untimed step and rounds count together: 31 steps with the closure on, 21 in each closure-off copy. Face floors have no run total.
- **Never exempt, however small:** `nan`, `temperature`, `forcing`, `dry_clamp`, `species_clamp`.
- **Not in this build:** `face_fraction` and `face_fraction_roundoff`, which are #455's.
- **Incomplete records mark.** At `4e7b2d9cb0a93f0daf57a285f34a928a86ac2d14` three kinds did not: a partial-density floor whose own size is flagged "not recorded" while the sum of the four is there; an infinite initial mass or pressure x volume; a floor that acted with a stored size of zero. The recorder gives every floor that acted a size above zero, so a zero is no size.

## The other cost check (O11)

The draft rule's O11 check (`rule-draft-454-v2.md`, line 244, at jihenghu/snapy `9a08bef3d3da0d1d30e7eb6effd1753f9e9a3c2b`) compares a full stage, closure included, with today's code. C7's closure-on figure can serve there as the new-code side only. Today's code is timed separately. Neither C7's closure-off arm nor its ratio stands for today's code, and this script does not judge O11.

## What `run.py` records about load, and what it does not record

- **Load samples.** `run.py` saves one before anything is built, so before the warm-up (`load_start`), one before each round and one after the last round (`load_end`). No separate start script is needed. A session of 20 rounds or more does not start at a 1-minute load of 2 or above.
- **Load during a short session.** The 1-minute value is an average over the past minute. If the 20 rounds take only seconds, which I expect for one 384-layer column but have not measured, the value hardly moves and says little about the session itself.
- **Warm-up floors apart from the others.** The floor totals of each arm run over all its accepted steps. R needs no more.
- **The state each arm started from.** One saved state is stored. That every arm got it rests on the driver, whose SHA-256 is checked.
- **Order of the arms.** Also only in the driver.
- **Date and session number.** The files cannot show which session came first, or that no other session was run and left out.
- **Device.** Not stored as a field. The deck, the build text `CUDA=OFF` and the driver's CPU-only save imply CPU. The build text is typed by the user, not read from the build.
- **Machine name.** Only the CPU count is stored.

## Tests

All on made-up records. The driver is tested with a stand-in for snapy, a made-up clock and made-up loads: no stage is computed or timed.

- **RED:** at `4e7b2d9cb0a93f0daf57a285f34a928a86ac2d14` 33 of 38 pass. The five that fail are the incomplete records: no own size, zero size and unusable starting totals in the warm-up, and the same in the general floor tests.
- **GREEN:** 38 of 38.
- **Warm-up floors** are put into the 5th of the 10 warm-up steps: exempt at exactly 1e-13 (each of the nine exemptible kinds); marked at 1.01e-13; never-exempt kinds marked at 1e-300; incomplete records marked. A warm-up floor and one in round 10 that are each within the run total mark C7 when their sum is above it. All but the incomplete records passed before this commit too, as did a record flagged incomplete in every field.
- **Broken guards:** 108 of 108 are caught, 8 of them in `run.py`: every check always true, every required setting removed, and changed comparisons, constants or formulas.
- The layout of the made-up records was compared at `c784879f` with two short trials of `run.py`, by names, shapes, types, metadata and decks. No clock time was read.

## Before a score

Sihe's and Xinyue's read of this script, the final deck commit posted with the deck-table rows (R 16), and a quiet machine. The script expects the decks of `b5e7f6d1bde874696659804cf96f7d3b82bd3413` and the `run.py` of `4e7b2d9cb0a93f0daf57a285f34a928a86ac2d14`, both by SHA-256.
