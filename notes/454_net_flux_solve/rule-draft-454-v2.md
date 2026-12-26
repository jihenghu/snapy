# Draft pass/fail rule for the design A prototype, version 2

> **DRAFT. NOT AGREED.** Sihe and Xinyue have to agree to the whole rule before the first scored run. **No scored run has been made.** The code, the allowed settings and the open choices (O-numbers) are in [`prototype-plan-454-v2.md`](prototype-plan-454-v2.md). The letters M, S, F, N, R, L and K are its sources.
>
> **For closure and conservation, [`rule-text-454.md`](rule-text-454.md) (R, by Sihe) is the text.** It is not changed here. Three points were settled after R or are proposed here and are not in it yet: K1 on closed columns only (settled with Sihe), the end-flow bound for C2 (settled with Sihe), and the floor marking (**proposed**). They have to go into R before the rule is fixed (O22).

Common to all runs:

- One commit, build and deck. Only the key changes.
- Pass, fail, or invalid. A rejected or stopped run is reported, not left out.
- Every scored run uses F or later, with the floor record on and `dynamics/face-event-counts: true` in its deck (section 5).
- No tuning between runs. **The rule does not change after the first scored run** (R section 4).
- Results are posted unrounded, with the full SHA, build options and package versions.
- The three face rules, D, P and B, are run and reported separately.

## 1. Closure and conservation: Sihe's text

**R is the rule for these lines.** The table is only an index; if it differs from R, R holds.

| Line | What | Limit |
|---|---|---|
| C1 | moving contact, explicit, key off | < 0.35 K pass; 0.35-1.75 K partial |
| C2 | moving contact, key on, 4 m/s, 27.5 and 110 s | < 1 K |
| C3 | contacts at rest | closure on <= closure off + 1 % |
| C4 | gravity drift, closure on | < 1 K |
| C5 | bitwise checks | `torch.equal` |
| C6 | CPU against CUDA | 1e-10 K; phase 2 |
| C7 | cost of the closure in one full stage | within +15 % |
| K1 | mass, momentum, E + P; **closed columns only in phase 1** | 1e-13 per step |
| K2 | each condensable | 1e-13 per step |

**Names:** K1 and K2 here are R's conservation lines. N uses K1 to K7 for seven tests of the limit; they are called "limit tests K1-K7 of N" below.

## 2. E + P, and the P that the solve books

R asks a build to state its P before the first scored run if it differs from main's. **It does not differ.**

    P = sum over cells of V [ rho |g| z - g1 (dz^2/12) d rho/dz ],   g1 = -|g|,   d rho/dz = main's three-point slope

- The solve takes the work coefficients from main's own object (M `src/hydro/gravity_work.hpp`), including the one-sided slopes at the walls.
- **In the solve:** `dE = L_E - rise(G - G_A) + g mean(F - A) + W[drho - L_rho]`. The last two terms are the work of the change beyond the explicit step. The explicit step's own work is already in L_E.
- **Unscored:** in closed columns with g = -10 the drift of E + P over 20 steps is at most 2.6e-16.
- `E + rho |g| z` is reported beside it and not scored.
- Use `torch.sum` or better for the sums (L, A8).
- **Not run:** the vertical momentum part of K1.
- **K1 is scored on closed columns only in phase 1** (agreed with Sihe). Columns with an open end, C2 among them, are excluded and reported, not scored.
- **Phase 2 must define the export of P through an open end before K1 can cover them:** g z of the mass that leaves, plus the slope term's share. R does not define it. In this rule's list it concerns T5; C2 has open ends but g = 0.

## 3. Flow through the ends: one cell per step

**Bound, agreed with Sihe: a sustained flow through driver-filled ends may cross at most one cell per step.**

- **Cause, tested.** The explicit end flux is kept, and the limit cuts every inner face to what its donor cell holds. Above one cell per step the outflow cell loses more than it receives: after stage 1 it holds 2 - C of its mass, C cells per step.
- **Uniform 15 m/s flow, 20 steps:** no rejection at 0.5, 0.9 and 0.99 cells per step; rejected at 1.01 and above. The same for D, P and B. With the key off there is no rejection up to 3.3 cells per step in those 20 steps. **So the bound is a restriction of design A.**
- **C2, scored at 4 m/s:** 0.22 and 0.88 cells per step, inside the bound. Ten steps were tried and none was rejected. The full 2200 s has not been run.
- **C2, reported at 40 m/s:** 2.2 and 8.8 cells per step. **Both runs are rejected at step 1 with D, P and B, and also with the key off.** The report line for them will be "rejected at step 1", not a temperature.

  | Arm | First bad cell, stage 1 | Dry gas there, 2.2 / 8.8 cells per step | What rejects |
  |---|---|---|---|
  | key on, all three rules | 383, the outflow end | -0.01176 / -0.4000 kg/m3 | the density floor on the dry gas (1e-10) |
  | key off | 192, the contact | -6.9e-18 / -0.0381 kg/m3 | **the dry-gas clamp of main's column solve fires first** (`implicit_hydro.cpp:786`), then the same density floor |

  The floor is at `equation_of_state.cpp:347`, its mark at `:386` and the check at `meshblock_redo.cpp:157` (lines at S). With the key on the cause is the bound above. At 8.8 the explicit part alone is already negative at the contact, so a wider limit would not save that run. Upward flow; only step 1 was run. For downward flow at 2.2, key off accepts step 1 and key on fails at the other end.
- With the key off, 4 m/s at 110 s is rejected at step 1 too, so C2 has no main result beside it at that step.
- **No refusal is possible at setup,** because the wind is not known there. S rejects the step at run time. **This is about the ends.** Inside the column the limit cuts the transfer to what the donor cell holds and the step is normally accepted; that does not make it accurate.
- **Why the unlimited solve fails at 3.3 cells per step, in one sentence:** composition, heat content and tangential velocity travel with F at their start-of-stage face values, so they are advected explicitly (WENO5, RK3), which is linearly unstable above about 1.4 cells per step (calculated for fixed weights, not measured). Predicted growth at 3.3 is 21.3 per step; measured 18 to 21. It fails at step 14. Tested with more cells, held ghost cells and larger seeds; when the carried values follow their donor in the solve, no failure came in the 25 steps tried. So one cell per step also keeps the solve inside that calculated range.
- **Correction at 2.2 cells per step.** An earlier post of mine said that the unlimited solve stays uniform there. It does so only at first: the same instability grows (predicted 5.34 per step, measured 4.4 to 5.5) and the run fails at step 26 in the independent solve, and at steps 27 to 30 in the prototype with the limit switched off by a local patch.
- A limit that is swept downstream keeps a uniform flow above the bound, but still loses the contact at 2.2 cells per step (rejected at step 3). It would change an agreed limit. **Parked for a later phase** (agreed with Sihe). **Consequence:** until then design A cannot run a sustained flow through driver-filled ends above one cell per step. C2 has no 40 m/s temperature to report, and this is stated with every result of design A.

## 4. One transfer per face

**Row:** no face has two opposing gas transfers. **Limit: count = 0.** From N, test T6.

**The requirement stays unchanged for design A.** That is Cheng's provisional view (study thread, post 1798316146). Tianhao's test build does not meet it in its 20-step sample: 3 cloud faces are left, against 17 without its switch, and 0 vapour faces against 8 (L, A9). This is recorded and does not relax the row. **For Sihe and Xinyue to agree (O8).**

**Proposed definition of the count (O8):**

1. **When:** after every Runge-Kutta stage, at its end. That is after the limit and, with the filter on, after the second solve.
2. **Where:** every x1 face between two cells, in every column. The two end faces are left out, because they keep the explicit flux.
3. **What:** F_n, the final x1 mass transfer of each gas n in the flux register, times dt. Dry gases count one by one, and the cloud too if there is one.
4. **Scale:** X, the largest |F_n| or explicit |A_n| over all gases and faces of the block in that stage.
5. **A face counts if** `min( max_n F_n, -min_n F_n ) > 1e-13 X`. That is, one gas goes up and another goes down, both by more than round-off.
6. **Report:** the number of face-stages, of distinct faces and of steps with a count, and the largest opposing transfer divided by X.
7. **Also:** `|sum_n F_n - F| <= 1e-13 X` on every such face, with F the solve's own net transfer.

- X must include the explicit transfer. The register holds the explicit flux plus the solve's correction, so its round-off is of that size.
- S's own test already uses this measure, in stage 1, with and without the filter.
- **Tianhao's two posted counts are not this count.** They count gases whose flux opposes the *total* mass flux, with other cutoffs. Each is a lower limit for this row (L, A9). For a comparison the test build has to be recounted with this definition.

## 5. Floors that act in a scored run

**PROPOSED, not agreed (O19).** Agreed with Sihe is only that every scored run records its floors.

1. **Marked.** If any floor acted in an **accepted** step, the run is marked "floor acted". A marked run is **not counted as a pass**. If it also misses a limit it is a fail, as without the mark.
2. **Round-off repairs alone do not mark a run.** They are reported.
3. **A round-off repair** is a negative gas set to zero whose size is at most **4096 x 2^-52 = 2^-40, about 9.1e-13, of the cell's total gas density** (FP64). For the mass fractions derived from the state the same number is the limit on the fraction itself. Anything larger is a real repair and marks the run.
4. **Basis.** It is the code's existing limit, not a new one: `kPositivityRoundoffUlp` and `kSpeciesRepairMarkUlp` at F, `src/hydro/flux_positivity.hpp:20,32`, used at `src/eos/equation_of_state.cpp:505-512,556-561`. main has the same numbers and treats a stored deficit below it as round-off, with no retry. main's comment says the final value is still to be set from the retry logs of another deck. **It is not a measured round-off of these runs.** K1 and K2 still judge the run at 1e-13, with or without a repair.
5. **How to read it.** Take `floor_totals[0]` (accepted steps), all rows:

| Column | Marks the run? |
|---|---|
| 4 `species_roundoff` | no; report it |
| 3 `species`, 7 `w_species`: negative gas above the size limit | any count marks |
| 0 `nan`, 1 `density`, 2 `temperature`, 5 `w_density`, 6 `w_pressure`, 8 `forcing`, 9 `dry_clamp` | any count marks. They have no round-off class |
| 10 `face_density`, 11 `face_pressure` | any count marks |
| 12 `face_species` | any count marks, **because it cannot be split**, see 6 |

   `floor_totals[1]` (rejected attempts) is reported and does not mark the run: the state of a rejected attempt is thrown away.

6. **What the record cannot tell.** It holds counts, not sizes. For the cells the code sorts negative gases by size before it counts, so columns 3, 4 and 7 are enough. For the **faces** it does not: `face_species` counts every reconstructed fraction below zero, however small (`src/recon/reconstruct.cpp:314`). How often that happens at the contacts here is not known.
   **Smallest change (O20), not made:** one more column, `face_species_roundoff`, that uses the same 2^-40 limit in that count and in the CPU and CUDA face-floor kernels. It would only count and change no state.
7. **Comparison runs are marked the same way,** main, #454 and #455 included. A marked comparison run is reported, but no candidate is scored against it; a line that needs it stays undecided until there is an unmarked one. A comparison run without the record is labelled "floors not recorded" and is not used for scoring. How each arm gets the record is in the plan, 1.5.
8. **Known hole, shared with main:** a pressure floor that acts only in stage 1 or 2 does not reject the step. The record shows it; under point 1 it marks the run.

## 6. Contacts and the limit: the tests of N

These come from N, section 8. Limits are unchanged. "Expected" is the column model with the corrected scale, rule D; it is not a limit.

| Test | Case | Limit | Expected | Status of the limit |
|---|---|---|---|---|
| T1 | at rest; 0.65, 0.80, 0.90 over 0.05; g 0 and -10; 110-250 s; 40 steps | peak <= 0.05 K, nothing rejected | 2e-5 K (closure off) | set after column results |
| T2 | T1 at -10 with the filter, 8 columns | same | 6.2e-4 K (closure off) | same |
| T3 | 0.65/0.05, -40 m/s, 1.25 s steps, 25 s; g 0, -0.001, -10 | peak <= 0.3 K | 0.137 / 0.149 / 0.172 K | same |
| T4 | closed-column drift, 384 layers, 8 cases | peak and last <= 0.1 K | at most 0.0031 K | same |
| T5 | lasting wind, 27.5 and 44 s | valid, peak <= 0.1 K | met | same |
| T6 | section 4 | 0 | by construction | same |
| limit tests K1-K7 of N | the limit alone | as in N | pass | - |
| L3 to L8 | whole runs around the limit | as in N | as in N | **proposed** |
| L9 | windy thin layer, 110 and 27.5 s | peak <= 3 K, last <= 1 K | 1.99 / 0.25 and 2.45 / 0.09 K | **proposed**, not ratified: O10 |
| H8 | smooth profiles, gate 0 | order >= 1.8; error <= 1.1 times the same build with the key off | - | agreed with Sihe and Xinyue |

- None of these has been scored in snapy. Development tests at S cover a contact at rest (250 s, 40 steps), flow through the ends, the limit against the dense solve, and closed columns.
- **H8 "with the #454 key on"** needs a build that contains #454, which is on hold.
- T3 crosses 0.1 cell per step, inside the bound of section 3.
- L8 needs several x1 blocks and CUDA. Several x1 blocks are refused, so that half cannot be run.

**Known limitation, to be stated with any result:** a strong contact that crosses much of a layer in one step. Peak errors of 5.1 K (g = -10) and 5.3 K (g = 0) in the column model for 0.95/0.05 at 40 m/s and 0.9 layers per step. It comes from the solve and is shared by all three rules.

**What D is known to miss** (N, section 2): S2, S3 and S4 of the gate 0 test, and limits 2 and 3 of the face-rule test. It is the reference of limit 6, so it cannot miss that one. B misses limit 6 in 14 of 38 cases (up to 4.55 %) and P in 4 of 38 (up to 4.45 %).

## 7. Refusals

Each refused path stops with an error that names the key and the failed setting. One test per path.

**Correction of V1 line 323.** The matching deck must still load **with the design A key and the closure both off** (R line 48). With only the design A key off, the closure with `implicit-scheme: 1` is still refused, as agreed. Exception: a path that main itself refuses, which is more than one block in x1.

- Closure off with the key on is refused for every deck. Only a call from test code reaches it. No deck can. Such a run prints TEST ONLY.
- Only the vertical closure is required. If a deck turns the horizontal one on, its gate must be 0 too.

## 8. Cost

| Check | Limit | Source |
|---|---|---|
| C7: closure on against off, one full stage, key on in both arms, same saved state, one pinned thread, medians | +15 % | R; set after a +12 % measurement |
| Implicit stage against today | <= 1.5 times | N, H7 |
| Full stage, closure included, against today | <= 1.25 times | **proposed**, O11 |
| Key off against main | within the noise of two copies of the same program | **proposed**, O11 |

- The solve has not been timed on its own in snapy, and C7 has not been run.
- **The floor record's own cost.** One full step, 100 x 48 cells, one CPU thread, medians of 20 steps, S and F in turn, 4 rounds, with other work running: about 30.3 against 30.9 ms with the key off (2 %) and 26.8 against 28.0 ms with `donor` (4 to 5 %). Two copies of S differ by up to 2 to 6 % between rounds, so read this as "a few per cent". Both arms of C7 carry it. A key-off cost against main has to be measured with it in both programs, or say that it is included.
- At least 20 rounds in rotating order. One program runs twice, and the difference is the noise. Record the machine's load.
- **CUDA timing is phase 2 and is Zoey's.** S refuses CUDA today, so there is nothing to time yet. **Proposed set-up (O21)**, so that Zoey's repeat and my C7 can be compared:
  - deck: C2 at 4 m/s, 27.5 s steps, 384 layers of 500 m, limit on, rule D; one column for C7 on CPU, and 1 and 96 identical columns on CUDA;
  - both arms from one saved state, after 10 warm-up steps; one full stage timed, with a device synchronization before each clock reading;
  - 20 rounds, arms in turn, one arm run twice for the noise; medians and spread. No limit is set for CUDA here.

## 9. Key off

Bitwise equal to the prototype's base on every deck in the list, each as it is (R, C5). Met in eight development cases on CPU. CUDA and graph capture are phase 2.

## 10. Fixing the rule

- The rule is fixed when Sihe and Xinyue have agreed to all of it in the study thread. The commit SHA and the SHA-256 of this file and of R are posted then, before the first scored run.
- **Limits chosen after results were seen:** C7's 15 %, H8, L9, and T1 to T5 (N, V1 section 2.8). The floor marking was written after the unscored runs at S, before any scored run.
