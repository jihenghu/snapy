# Draft pass/fail rule for the design A prototype, version 2

> **DRAFT. NOT AGREED.** Sihe, Xinyue and I have agreed to the whole of R, but not yet to this draft, the rule in version 2 of the plan. **No scored run has been made, and none starts before Sihe, Xinyue and I agree to the rule.** The code, the allowed settings and the open choices (O-numbers) are in [`prototype-plan-454-v2.md`](prototype-plan-454-v2.md). The letters M, S, F, G, N, R, L and K are its sources.
>
> **Open choices, by who decides** (proposals in section 2 of the plan):
>
> - **Sihe and Xinyue:** O2. Both say yes once their changes are in, and both still have to confirm this commit
> - **Sihe and Xinyue, apart from this commit:** O31, O32 and O33, on K1's vertical momentum: PROPOSED, NOT AGREED (draft rule, section 2). O34, on when they may be settled, needs an answer before the first scored run
> - **Xinyue:** O28, and the three readings for the C5 decks (plan, 1.5)
> - **Xi:** O1, O16, O17, O29
> - **Cheng:** O5, O6, O7, O11; O24 for cost and the cloud repeat
>
> **State of the agreement:** Sihe and Xinyue have each read both files in full at `73ad89c81e5656987d78091b051bc6818a88644f`. Sihe says yes once the H8 limit and the note on C3's growth guard are in (1798331025.097869, 1798331040.510599). Xinyue says yes once Xinyue's changes are in (1798331375.170129); Sihe and I agree to those changes (1798331440.651059). The text on H8's runs and its reference build (K) is agreed by all three (Sihe 1798333698.736789, Xinyue 1798333719.501179). All of them are in this version. Confirming this commit does not mean agreeing to O31, O32 or O33. **The rule is not yet agreed:** Sihe and Xinyue still have to confirm this commit, and no scored run starts before that.
>
> **Date of the #454 note: my proposal, not agreed (O7):** three working days after the last phase 1 score is posted.
>
> **Tests:** full CPU suite on a clean CPU build of jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`: 364 tests registered, 328 passed, 0 failed, 27 skipped (26 need CUDA, 1 needs MPS), 9 disabled (CUDA). CUDA and graph capture are not covered.
>
> **For closure, conservation and floors, [`rule-text-454.md`](https://github.com/cshsgy/snapy/blob/272b87be6bb6137ce28731823648c3c8c08a05b5/notes/454_net_flux_solve/rule-text-454.md) (R, by Sihe) is the text:** cshsgy/snapy `272b87be6bb6137ce28731823648c3c8c08a05b5`, SHA-256 `34d7552c402de9d0167482e6bc08432b485794766e6867067e00824d8f0f3f67`. All three, Sihe, Xinyue and I, have agreed to the whole file at this commit. It changes again only as its lines 3 and 74 say: until the first scored run by a reply in the thread and a new commit there, after that run not at all. The copy next to this file is older. R is not changed here.

Common to all runs:

- One commit, build and deck. Only the key changes.
- Pass, fail, or invalid; or marked, by section 2b of R (section 5). A rejected or stopped run is reported, not left out.
- Every scored run of the prototype uses G (jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`) or later, which records the sizes of floor changes. Floors: section 5.
- No tuning between runs. **The rule does not change after the first scored run** (R section 4).
- Results are posted unrounded, with the full SHA, build options and package versions.
- The three face rules, D, P and B, are run and reported separately.

## 1. Closure and conservation: Sihe's text

**R is the rule for these lines.** The table is only an index; if it differs from R, R holds.

| Line | What | Limit |
|---|---|---|
| C1 | moving contact, explicit, key off | < 0.35 K pass; 0.35-1.75 K partial, which is not a pass |
| C2 | moving contact, key on, -4 m/s (downward), 27.5 and 110 s | < 1 K |
| C3 | contacts at rest | closure on at most 1.01 times closure off, with a growth guard |
| C4 | gravity drift, closure on | < 1 K |
| C5 | bitwise checks; key off also with the filter on | `torch.equal` |
| C6 | CPU against CUDA | 1e-10 K; phase 2 |
| C7 | cost of the closure in one full stage, medians over 20 rounds | within +15 % |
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
- **Not run:** the vertical momentum part of K1. The Q7 wall-pressure formula covers only design A with its key on, so K1's vertical-momentum row reads "not run" for the main rows (key off) of C2 to C4, whether or not they are rejected.
- **K1's vertical momentum: PROPOSED, NOT AGREED.**
  - **Formula (O31).** The formula for the wall pressure at `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` was posted in 1798333865.482499. I agree to it. Sihe is reading the files and source lines, and Xinyue is running an independent check. It is not copied here, because it is not agreed.
  - **Transfer limit (O32).** A cut anywhere in the column, in any stage, makes that step's K1 vertical momentum "not determined", which is not a pass. One such step makes the run's K1 vertical momentum "not determined", with the number of steps reported. If a determined step fails, the run still fails. Xinyue proposed this version (1798333911.959709) and I agreed (1798333970.958099). Sihe's answer is pending.
  - **Fallback (O33).** Only if a scored run hits a cut, the solve is changed to record W_b and W_t, the implicit wall impulses at the bottom and the top. It records values only, has its own SHA and a test that results stay bitwise the same, and needs agreement from Sihe, Xinyue and me before any rerun. Answers from Sihe and Xinyue are pending.
  - **Until all three agree, K1's vertical-momentum row stays "not run" for every run.**
  - **Confirming this commit does not mean agreeing to these three proposals.** They will be settled in a later change limited to that row, so the other rows do not wait for them.
  - **OPEN (O34):** section 1 says that the rule does not change after the first scored run. If the later change comes after that run, this row needs an exception. My proposal: this row only, and only before any value of it has been read.
- **K1 is scored on closed columns only in phase 1** (R line 43). Columns with an open end, C2 among them, are excluded and reported, not scored.
- **Phase 2 must define the export of P through an open end before K1 can cover them:** g z of the mass that leaves, plus the slope term's share. R does not define it. In this rule's list it concerns T5; C2 has open ends but g = 0.

## 3. Flow through the ends: one cell per step

**Bound (R line 23): a sustained flow through driver-filled ends may cross at most one cell per step.**

- **Cause, tested.** The explicit end flux is kept, and the limit cuts every inner face to what its donor cell holds. Above one cell per step the outflow cell loses more than it receives: after stage 1 it holds 2 - C of its mass, C cells per step.
- **Uniform 15 m/s flow, 20 steps:** no rejection at 0.5, 0.9 and 0.99 cells per step; rejected at 1.01 and above. The same for D, P and B. With the key off there is no rejection up to 3.3 cells per step in those 20 steps. **So the bound is a restriction of design A.**
- **C2, scored at -4 m/s:** 0.22 and 0.88 cells per step, inside the bound. Ten steps at 4 m/s were tried and none was rejected. Neither -4 m/s, the direction R scores, nor the full 2200 s has been run.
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

**The requirement stays unchanged for design A.** That is Cheng's provisional view (study thread, post 1798316146). Tianhao's test build does not meet it in its 20-step sample: 3 cloud faces are left, against 17 without its switch, and 0 vapour faces against 8 (L, A9). This is recorded and does not relax the row. **Settled (O8): Sihe 1798331040.510599, Xinyue 1798331375.170129.**

**Definition of the count (O8, settled):**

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

## 5. Floors in scored runs: Sihe's text

**Section 2b of R is the only floor rule.** Sihe, Xinyue and I agree to it as text. Source: [`rule-text-454.md`, lines 47-66](https://github.com/cshsgy/snapy/blob/272b87be6bb6137ce28731823648c3c8c08a05b5/notes/454_net_flux_solve/rule-text-454.md?plain=1#L47-L66), cshsgy/snapy `272b87be6bb6137ce28731823648c3c8c08a05b5`, file SHA-256 `34d7552c402de9d0167482e6bc08432b485794766e6867067e00824d8f0f3f67`. Quoted word for word.

> ## 2b. Floors in scored runs (added 2026-12-26, after the floor record at jihenghu/snapy `5cacb63aaf05e6286e047749c2513ef6ba47ad68`; asked by Jiheng 1798318025; F1-F2 agreed by Xinyue 1798318237 and Jiheng 1798318332; F3 text from Jiheng 1798318332 with Xinyue's changes 1798318237 and details 1798318383)
>
> **F1** Every scored run, in every arm (design A key on, key off, and the comparison builds) except the C5 base, which has no floor record, runs with the floor record on and `dynamics/face-event-counts: true`. A build that cannot record floors has its runs listed as "floors not recorded", never as clean. A line that needs such a run does not pass, except C5 against the base. The base has no floor record, so its run is not judged on floors. The prototype's run must be recorded, and F3 does not apply to it in this comparison: any floor in an accepted step of the prototype's run marks it.
>
> **F2** A run in which any floor or clamp the record counts changed any cell in any stage of an accepted step is MARKED; a pressure floor that acts only in stage 1 or 2 marks the run the same way, because the step is still accepted, and face floors count the same way. A marked run is reported as "marked", a third category beside pass and fail, so that a floor hit and a wrong answer stay distinguishable. It stays in its table with its errors, the floor type, the cell counts and the stages; it is not dropped or replaced by a rerun with other settings, and a line that needs that run does not pass. Rejected attempts do not mark a run; their floor counts are reported with it.
>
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

**The recording key.** Every scored run that records floors sets `dynamics/face-event-counts: true`, in every arm, including the #454 and #455 builds. Only the C5 base is exempt, because it has no floor record (R lines 49 and 64). Sihe, Xinyue and I read the two lines this way.

- In C5's filter-on repeat (R line 30), "only" `dynamics/acoustic-filter: true` does not count the recording key: the prototype sets the key with the filter off and on, and the base runs without it.
- If a key-off run differs from the base, repeat it without the recording key before blaming the prototype. That repeat is a diagnosis; it does not replace the scored run.
- The base is exempt because it has nothing to record, not because it refuses the key.
- Runs on plain main or on the base, and what line 49 means for each, are listed in the plan, 1.5. Settled (O23, O24): the scored C1 and the main arm of the contacts run on the prototype with the design A key off (Sihe 1798331040.510599, Xinyue 1798331375.170129). Cost and the cloud repeat are open with Cheng (O24).

**Sizes are recorded, so F3 can be applied, on CPU only.** The prototype at G records the size of each floor change and the sums that F3 asks for: per cell or face side over a step, all floored partial densities of a cell together, and the run total. The private #454 and #455 builds (plan, 1.5) record them too. The prototype's record was compared with F3 point by point, by reading and by tests; #455's sum for faces with line 55. #454 carries the prototype's record. Still no exemption: on CUDA, where the per-cell sums are printed as "not recorded"; on plain M or Q; for a temperature floor, `nan`, `forcing`, `dry_clamp` and `species_clamp`; and for the prototype's run in C5, where F3 does not apply (R line 49).

How each comparison arm gets the record, and four details of how line 55 is recorded (O28: Sihe agrees, 1798331040.510599; open for Xinyue), are in the plan, 1.5.

**Condition for CUDA:** the check that the recording key changes no result was on CPU FP64. It is repeated on CUDA before any scored CUDA run that uses the key.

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
| L9 | windy thin layer, 110 and 27.5 s; valid only if the explicit species limiter cuts a gas on at least one face | peak <= 3 K, last <= 1 K | 1.99 / 0.25 and 2.45 / 0.09 K | **proposed.** Reported only for now and not ratified; 3 K and 1 K are values to report against (O10, settled: Sihe 1798331040.510599, Xinyue 1798331375.170129) |
| H8 | smooth profiles, gate 0 | space order at least 1.8; error at most 1.1 times the same build with the design A key off, measured with the #454 key off and with it on; the error is the peak over the run of the mean absolute error, with the last-step error as a second check, both must hold. The #454 key is on only in the reference run, because R line 39 refuses it together with design A. Both runs use the same deck, grid and time step. They also use the same commit, except where the #454 key is on: that run uses the reference build (K). The full SHA of each run is recorded. Order loss is reported with the profile width, not scored. K: see the note below the table. | - | agreed with Sihe and Xinyue |

- None of these has been scored in snapy. Development tests at S cover a contact at rest (250 s, 40 steps), flow through the ends, the limit against the dense solve, and closed columns.
- **When these run (Xinyue, 1798331375.170129; agreed by Sihe, 1798331440.651059, and me):** T1 to T6, the limit tests, L3 to L7 and L9 are run on CPU before any PR of design A. They are reported apart from the phase 1 lines (C1-C5, C7, K1, K2), and no phase 1 line waits for them. L8 and H8 come after that.
- **The reference build (K) of H8** is chengcli/snapy `b495250d46ffa780a8ea830daa4243a84991971e`, the head of #454, which is on hold. If the arm with the #454 key on uses K's named record build instead of K itself, that build's own full SHA is recorded and it is named as K's record build (plan, 1.5). It is a reference run without design A. Agreed: Sihe 1798333698.736789, Xinyue 1798333719.501179.
- T3 crosses 0.1 cell per step, inside the bound of section 3.
- L8 needs several x1 blocks and CUDA. Several x1 blocks are refused, so that half cannot be run.

**Known limitation, to be stated with any result:** a strong contact that crosses much of a layer in one step. Peak errors of 5.1 K (g = -10) and 5.3 K (g = 0) in the column model for 0.95/0.05 at 40 m/s and 0.9 layers per step. It comes from the solve and is shared by all three rules.

**What D is known to miss** (N, section 2): S2, S3 and S4 of the gate 0 test, and limits 2 and 3 of the face-rule test. It is the reference of limit 6, so it cannot miss that one. B misses limit 6 in 14 of 38 cases (up to 4.55 %) and P in 4 of 38 (up to 4.45 %).

### The Jupiter cloud case, #496

> **Design A passes the Jupiter cloud case (#496) if its cloud mass is within 1 % of 7.79 x 10^16 kg (about 7.71 to 7.87).** The 1 % rule decides, applied to the unrounded cloud mass. The exact limits are 7.7121 and 7.8679 x 10^16 kg. Above or below fails.

Set by Xi (1798330106.637469). Agreed by me (1798330168.814919), Xinyue (1798330183.361969) and Sihe (1798330208.234919).

**Basis, as Xi gives it; I have not checked the runs:** main at ever smaller steps extrapolates to 7.78, which is 0.1 % from the net-flux value 7.79. That agreement was the pass rule written before those runs. So the reference is settled independently of design A.

- **Deck, hours and source** are in the plan, 1.6: `examples/jupiter_gcm.yaml` as set up in [#496](https://github.com/chengcli/snapy/issues/496), Tianhao's reference runs. The reference value is a mean over hours 96 to 144. **OPEN for Xi (O29):** the hours, step size, filter setting and start for design A's own run, and which record is cited for the reference runs.
- **Not scored in phase 1 or 2 as planned:** design A refuses this deck's settings today.
- It is separate from the Cartesian cloud case of phase 2, whose limit is 2 % against the same build's own small-step run. O16 and O17 concern that case and stay open.

## 7. Refusals

Each refused path stops with an error that names the key and the failed setting. One test per path.

**Correction of V1 line 323.** The matching deck must still load **with the design A key and the closure both off** (R line 70). With only the design A key off, the closure with `implicit-scheme: 1` is still refused, as agreed. Exception: a path that main itself refuses, which is more than one block in x1.

- Closure off with the key on is refused for every deck. Only a call from test code reaches it. No deck can. Such a run prints TEST ONLY.
- Only the vertical closure is required. If a deck turns the horizontal one on, its gate must be 0 too.

## 8. Cost

| Check | Limit | Source |
|---|---|---|
| C7: closure on against off, one full stage, key on in both arms, same saved state, one pinned thread, medians | +15 % | R; set after a +12 % measurement |
| Implicit stage against today | <= 1.5 times | N, H7 |
| Full stage, closure included, against today | <= 1.25 times | **proposed**, O11 |
| Key off against main itself, with the size record added in a private build. The prototype with the key off cannot stand in for main here | within the noise of two copies of the same program | **proposed**, O11 |

- The solve has not been timed on its own in snapy, and C7 has not been run.
- **The floor record's own cost.** One full step, 100 x 48 cells, one CPU thread, medians of 20 steps, S and F in turn, 4 rounds, with other work running: about 30.3 against 30.9 ms with the key off (2 %) and 26.8 against 28.0 ms with `donor` (4 to 5 %). Two copies of S differ by up to 2 to 6 % between rounds, so read this as "a few per cent". Both arms of C7 carry it. A key-off cost against main has to be measured with it in both programs, or say that it is included.
- At least 20 rounds in rotating order. One program runs twice, and the difference is the noise. Record the machine's load.
- **CUDA timing is phase 2 and is Zoey's.** S refuses CUDA today, so there is nothing to time yet. **Set-up (O21), agreed by Sihe (1798331040.510599) and Zoey (1798331059.316249)**, so that Zoey's repeat and my C7 can be compared:
  - deck: C2 at -4 m/s, 27.5 s steps, 384 layers of 500 m, limit on, rule D; one column for C7 on CPU, and 1 and 96 identical columns on CUDA;
  - both arms from one saved state, after 10 warm-up steps; one full stage timed, with a device synchronization before each clock reading;
  - 20 rounds, arms in turn, one arm run twice for the noise; medians and spread. No limit is set for CUDA here: the results are measured times only, not a pass or fail. The 1-column and the 96-column CUDA results are given separately. The arm that runs twice shows the variation from run to run.

## 9. Key off

Bitwise equal to the prototype's base on every deck in the list, each as it is, and once more with only the filter key added, on every deck that the base accepts with it (R line 30). The decks, their commits, the state of the filter key and their named changes are in the plan, 1.5. C5 scores only this bitwise agreement, not stability or accuracy. Met in eight development cases on CPU. CUDA and graph capture are phase 2.

## 10. Fixing the rule

- The rule is fixed when Sihe, Xinyue and I have agreed to all of it in the study thread. For R that is done; for this draft it is not: Sihe and Xinyue still have to confirm this commit, and no scored run starts before that. The commit SHA and the SHA-256 of this file and of R are posted then, before the first scored run.
- **Limits chosen after results were seen:** C7's 15 %, H8, L9, and T1 to T5 (N, V1 section 2.8); the 2 % of the Cartesian cloud case (L, line 98). The line for #496 was set after the reference runs, and before any run of design A on that deck. Section 2b of R was written after the unscored runs at S, before any scored run. The 1e-6 m/s guard of C3 and its start at step 15 (R line 25) are judgements made with the part-3 decay rates, Xinyue's made-up 5.7e-9 m/s example and Sihe's seed-1 per-step log known; that log is from the #454 build, not the prototype, and its two arms are bitwise identical, so it shows the guard's numbers, not the false failure.
