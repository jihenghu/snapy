# Draft pass/fail rule for the design A prototype, version 2

> **DRAFT. NOT AGREED.** Sihe, Xinyue and I have agreed to the whole of R, but not yet to this draft, the rule in version 2 of the plan. **Scored so far:** T3 of H2 passes on rule D (driver at jihenghu/snapy `5a7ba4cac2034e7cd00c24aedca021a33e1c92b8`). C5, scored at jihenghu/snapy `04253071dc96c288b1d8708df6e1c89e68d34127`, is **not passed**: 31 of 31 scored comparisons are bitwise equal, 29 pass, and 2 are marked, both on `fp32_chemistry`, because the species clamp acted (Xinyue 1798468692, Cheng 1798468824). **L4 passes and is confirmed** (4 of 4 scored runs; the commits and the largest change are in line 3 of the plan). L3 is met, and L5 and L6 passed (same line). **K2 passed on the C5 runs; K1 is not passed**, because its vertical momentum is not run yet (source and limits: line 3 of the plan). Sihe, Xinyue and I have all confirmed that row; no further K1 or K2 value is read before this commit is pushed. **A line is scored only after its texts are confirmed by Sihe, Xinyue and me; the rule as a whole is still not agreed.** The code, the allowed settings and the open choices (O-numbers) are in [`prototype-plan-454-v2.md`](prototype-plan-454-v2.md). The letters M, S, F, G, N, R, L and K are its sources.
>
> **Open choices, by who decides** (proposals in section 2 of the plan):
>
> - **Sihe and Xinyue:** O2. Both still have to confirm this commit.
> - **Ruled by Cheng, no longer open** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), Done): O5, O6, O7, O11 and O24 (section 2 of the plan)
>
> **State of the agreement:** Sihe and Xinyue have each read both files in full at `73ad89c81e5656987d78091b051bc6818a88644f`. Sihe says yes once the H8 limit and the note on C3's growth guard are in (1798331025.097869, 1798331040.510599). Xinyue says yes once Xinyue's changes are in (1798331375.170129); Sihe and I agree to those changes (1798331440.651059). The text on H8's runs and its reference build (K) is agreed by all three (Sihe 1798333698.736789, Xinyue 1798333719.501179). All of them are in this version. O31, O32, O33, O34, O35, O28, the C5 readings and Xinyue's two texts on an early end and on whose verdict counts are now agreed; the posts are in section 2 of the plan. Xinyue's texts 1 and 2 on K1's vertical momentum (1798334702.850659, copied in 1798337232.220939) are now in the draft rule, section 2, word for word, with the later O32 text as the rule for a "not determined" step. O5, O6, O7, O11 and O24 are ruled by Cheng ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), Done). Sihe, Xinyue and I have all confirmed K1's vertical-momentum row (last condition lifted in 1798621902.345479); it stays "not run" until this commit is pushed and its values are read. Sihe confirmed the previous version, `74d2ebd669284aee9336292ca73384d810b3fbae` (1798335912). Xinyue has read it and asked for text changes only. **A line is scored only after its texts are confirmed by Sihe, Xinyue and me; the rule as a whole is still not agreed.** Sihe and Xinyue still have to confirm this commit.
>
> **Date of the #454 note (O7), ruled by Cheng** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250); text of 1798334333.423599): three working days after the last phase 1 score is posted. So the note could come out before the phase 2 cloud and CUDA results (Cheng, 1798334531.316969).
>
> **Tests:** full CPU suite on a clean CPU build of jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`: 364 tests registered, 328 passed, 0 failed, 27 skipped (26 need CUDA, 1 needs MPS), 9 disabled (CUDA). CUDA and graph capture are not covered.
>
> **For closure, conservation and floors, [`rule-text-454.md`](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md) (R, by Sihe) is the text:** cshsgy/snapy `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c`, SHA-256 `64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833`. All three, Sihe, Xinyue and I, have agreed to the whole file at `272b87be6bb6137ce28731823648c3c8c08a05b5` (SHA-256 `34d7552c402de9d0167482e6bc08432b485794766e6867067e00824d8f0f3f67`), the version C5 was scored under, and to the only changes since then, in lines 3, 37 and 74. It changes only by a reply in the thread and a new commit there; the texts of a line do not change after that line's first scored run. The copy next to this file is older. R is not changed here.

Common to all runs:

- One commit, build and deck. Only the key changes. Exception: the L tests use a second build only for the limit-off arm, which is never a scored arm of its own (line 204).
- Pass, fail, or invalid; or marked, by section 2b of R (section 5). The full-stage cost check has one more outcome of its own, "returned to Cheng" (O11, section 8). A rejected or stopped run is reported, not left out.
- A scored run of C1, C2, C3 or C4 that is rejected or ends before its last step does not pass its line. If C3's closure-off arm ends before step 20, the case reads "not scorable, closure-off arm rejected at step n": not a pass, and not counted as a failure of the closure. If C3's closure-off arm has a value that is not finite in an accepted step in which no floor that marks the run acted, the case reads: "not scorable, closure-off arm not finite at step n". It is not a pass and not a failure of the closure. K1 and K2 are then reported for the accepted steps and are not a pass for that run. Main decides none of these lines. *(Agreed: Xinyue 1798334407.732799, Sihe 1798334609.699889, and me. C1: Sihe 1798503601, Xinyue 1798503642, and me. C3's closure-off arm not finite in an accepted step: Xinyue 1798516081.464619, Sihe 1798515988.694219, and me.)*
- Every scored run of the prototype uses G (jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`) or later, which records the sizes of floor changes. Floors: section 5.
- No tuning between runs. **All three of us agree to a line's texts before any scored run of that line, and those texts do not change after its first scored run** (R section 4). One exception is K1's vertical-momentum row, under the conditions in O34. *(Xinyue 1798335184.)* A second exception, for C2-C4 only: the own (normal) scale of the mass, E + P and K2 rows, as defined in line 280. It was fixed before any K1 or K2 value of C2-C4 was computed. The closed-end E + P sentence in line 280 is also an exception, for C2-C4 only. C5 rows already scored keep their result.
- Results are posted unrounded, with the full SHA, build options and package versions.
- The three face rules, D, P and B, are run and reported separately. The verdict of each line is D's while D is the working rule (O5); P and B are reported beside it. Exception: L3, L5 and L6 run rule D only, and L4 uses the L3 runs; P and B read "not run" there (agreed: Sihe 1798481191, Xinyue, and me). If the #454 note changes the rule, the limits stay as they are, and the table says that the rule was chosen after the results were seen. *(Agreed: Xinyue 1798334407.732799, Sihe 1798334609.699889, and me. "Working rule": Sihe 1798460157, Xinyue 1798460187, and me. "If the #454 note changes the rule": Sihe 1798460334, Xinyue 1798460789, and me.)*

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
- **K1's vertical momentum. Agreed, except where marked.** Sihe, Xinyue and I have all confirmed the row (1798621902.345479). It stays "not run" for every run until this commit is pushed and its values are read. Scales, the C5 decks and their gas constants: section 11.
  - **Formula (O31), agreed for C2, C3, C4 and C7** (Sihe 1798334856.015979, Xinyue 1798334895.170639, and me). Posted in 1798333865.482499, for `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. Per unit area of one column, x1 upward, SI units. Each stage has weights w0, w1, w2 and the implicit step h = w2 dt. X = (u_out - w0 u0 - w1 u_in) / w2, with u0 the step's start, u_in the state the stage starts from and u_out the state after it. dr_s, drho, dm and dE_state are X's parts, in the lowest cell (b) and the highest cell (t). F is row 1 of `stage_f1` at the end faces, the explicit wall pressure included; g is negative (`notes/454_phase1_contacts/README.md`, line 157, at jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`):

        k   = sum_s(R_s r_s) / sum_s(c_s r_s),   Z = sqrt((1 + k) p rho)
        dv  = (dm1 - v1 drho) / rho
        dp  = k (dE - v.dm + K drho) + T sum_s (R_s - k c_s) dr_s
        W_b = + h (dp_b - Z_b dv_b)
        W_t = - h (dp_t + Z_t dv_t)
        Q   = dt (F_b - F_t) + g dz [dt sum_i rho_i + h sum_i drho_i] + W_b + W_t     each stage
        change of sum_i(m1_i dz) = Q_1/6 + Q_2/6 + 2 Q_3/3                            one step

  - **T, agreed** (Xinyue 1798335141, Sihe 1798335201, and me): T is computed from the state the stage starts from: T = (E - rho K - sum_s(e0_s r_s)) / sum_s(c_s r_s). E is the stored total energy per volume, K = |v|^2/2, r_s is the density of gas s, and rho = sum_s r_s. All sums include the dry gas. p = T sum_s(R_s r_s) uses this T. Source at `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`: `src/implicit/vic_net_flux_impl.h:98`, `src/eos/moist_base.cpp:123-124`, `src/eos/ideal_moist.cpp:263-273`.
  - **Gravity, agreed** (Xinyue 1798335141, Sihe 1798335201, and me): The gravity term stays g dz [dt sum_i rho_i + h sum_i drho_i] for any e0. In a closed column sum_i drho_i is zero to round-off; with an open end the h term must be kept.
  - **Energy change dE, agreed** (Xinyue 1798334702.850659, Sihe and Jiheng): dE = dE_state - sum_s(e0_s dr_s), where dE_state is the increment of the stored total energy and e0_s is the model's `hydro.eos.u0` in J/kg. All species are gases, rho is their total density, and v = momentum / rho.
  - **Source lines** at `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, `src/implicit/vic_net_flux_impl.h`: wall rows 225-233; k, T and Z 98-99; the pressure row 104, 129-137, 178-181 and 212-221; the potential-energy work of a density change 107-115, used in the pressure row at 179-181; the wall-slope correction 255-263, which adds that work's kt0 and kt1 terms. The formula needs no extra term for them: the solve puts the same work into its final energy change (355-357). The recursion of the stages is in `src/hydro/flux_register.cpp:858-864`, which holds no weight values. The values are in pyharp 2.9.0, `integrator.cpp:43-46`.
  - **Transfer limit: agreed by all three.** A cut anywhere in the column, in any stage, makes that step's K1 vertical momentum "not determined", which is not a pass. One such step makes the run's K1 vertical momentum "not determined", with the number of steps reported. If a determined step fails, the run still fails. Xinyue proposed this version (1798333911.959709) and I agreed (1798333970.958099). Sihe agrees (1798334303.648269, 1798334442.592079).
  - **How a step is judged (O32), agreed** (Sihe 1798334856.015979, Xinyue 1798334895.170639, and me): A step is 'not determined' if entry 2 or entry 3 is above 0 after the third stage of the accepted attempt; the count restarts with each attempt. Entries count from 0 in `net_flux_stats`. Entry 2 counts the (cell, gas) outflows cut to what the cell held; entry 3 counts the (cell, gas) pairs already short before the vertical transfer. Both add up over all columns of a block and over the stages of one attempt (`src/implicit/vic_net_flux.cpp:409-412`). The C3 and C4 decks have one column per block. In a block with more columns, a count in any of them marks the step for all.
  - **Floors, agreed** (Xinyue 1798335141, Sihe 1798335201, and me): A step with a floor that is not exempt under F3 is also 'not determined', even if the count is 0. Floors are not part of the count; they fall under section 2b of R (section 5).
  - **Transfer limit, agreed** (Xinyue 1798334702.850659, Sihe and Jiheng; the "not determined" sentence is O32's): A cut of any gas at an end cell's inner face makes that wall's term wrong, whichever cell is the donor. With gravity, a cut at the next two faces does too. Cuts further inside do not. `hydro.icorr.net_flux_stats[2]` counts cut (cell, gas) pairs over all columns and stages since the step began, without their position. A step is 'not determined' if entry 2 or entry 3 is above 0 after the third stage of the accepted attempt; the count restarts with each attempt. This does not count as a pass. Floors are not in this count; rule 2b covers them.
  - **Fallback (O33), agreed** (Xinyue 1798338364, Sihe 1798338510.312219, and me): Only if entry 2 or entry 3 makes a step of a scored closed-column run 'not determined' (O32), the solve may be changed to record W_b and W_t, the implicit wall impulses of each stage at the bottom and the top, as solved, before any transfer is cut. The change records values only, has its own SHA and a test that results stay bitwise the same, and needs agreement from Sihe, Xinyue and me before any rerun. The rerun uses the same deck and settings and must repeat the scored run bitwise: states, time steps and accept or reject answers. Only the steps that the count made 'not determined' are then judged with the recorded W_b and W_t, at R's 1e-13. A determined step that failed still fails; a step with a floor not exempt under F3 stays 'not determined'; the scored run stays in its table and no other line is rescored.
  - **When the row may be settled (O34), agreed** (Xinyue 1798334522.409979, Sihe 1798334609.699889, and me): K1's vertical-momentum row may be settled after the first scored run, but before any of its values is read. "Read" means computed, printed or plotted. Until the formula is agreed, every score table shows this row as "not run". Before the formula is agreed, the score table and the scoring log are posted in this thread, together with the SHA-256 of each saved run file, including rejected runs and runs that ended early. For this item, the formula counts as agreed only when Sihe, Xinyue and Jiheng have all confirmed the row.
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

**Row:** no face has two opposing gas transfers. **Limit: count = 0, scored in T6 only (O35).** From N, test T6.

**The requirement stays unchanged for design A.** That is Cheng's provisional view (study thread, post 1798316146). Tianhao's test build does not meet it in its 20-step sample: 3 cloud faces are left, against 17 without its switch, and 0 vapour faces against 8 (L, A9). This is recorded and does not relax the row. **Settled (O8): Sihe 1798331040.510599, Xinyue 1798331375.170129.**

**Definition of the count (O8, settled):**

1. **When:** after every Runge-Kutta stage, at its end. That is after the limit and, with the filter on, after the second solve.
2. **Where:** every x1 face between two cells, in every column. The two end faces are left out, because they keep the explicit flux.
3. **What:** F_n, the final x1 mass transfer of each gas n in the flux register, times dt. Dry gases count one by one, and the cloud too if there is one.
4. **Scale:** X, the largest |F_n| or explicit |A_n| over all gases and faces of the block in that stage.
5. **A face counts if** `min( max_n F_n, -min_n F_n ) > 1e-13 X`. That is, one gas goes up and another goes down, both by more than round-off.
6. **Report:** the number of face-stages, of distinct faces and of steps with a count, and the largest opposing transfer divided by X. In the C2, C3 and C4 runs these numbers read "not computed" until the condition in O35 below is met.
7. **Also:** `|sum_n F_n - F| <= 1e-13 X` on every such face, with F the solve's own net transfer.

- **Which runs are counted (O35), agreed** (Xinyue 1798335406 and 1798336970, Sihe 1798335438, and Jiheng; also 1798335381 and 1798335478): The one-transfer row for the key-on C2, C3 and C4 runs is reported only. It cannot fail a run, and no phase 1 line waits on it. It reads "not computed" until the explicit He and H2O transfers and the solve's own net transfer are rebuilt from saved data and checked. Section 4 is scored in T6 only. The count is made in every accepted step, for each face rule. Key-off runs are not counted.
- X must include the explicit transfer. The register holds the explicit flux plus the solve's correction, so its round-off is of that size.
- S's own test already uses this measure, in stage 1, with and without the filter.
- **Tianhao's two posted counts are not this count.** They count gases whose flux opposes the *total* mass flux, with other cutoffs. Each is a lower limit for this row (L, A9). For a comparison the test build has to be recounted with this definition.

## 5. Floors in scored runs: Sihe's text

**Section 2b of R is the only floor rule.** Sihe, Xinyue and I agree to it as text. Source: [`rule-text-454.md`, lines 47-66](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L47-L66), cshsgy/snapy `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c`, file SHA-256 `64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833`. Quoted word for word.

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
- Runs on plain main or on the base, and what line 49 means for each, are listed in the plan, 1.5. Settled (O23, O24): the scored C1 and the main arm of the contacts run on the prototype with the design A key off (Sihe 1798331040.510599, Xinyue 1798331375.170129). Cost and the cloud repeat: a private build of main with the size record (O24, ruled by Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250)). Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used.

**Sizes are recorded, so F3 can be applied, on CPU only.** The prototype at G records the size of each floor change and the sums that F3 asks for: per cell or face side over a step, all floored partial densities of a cell together, and the run total. The private #454 and #455 builds (plan, 1.5) record them too. The prototype's record was compared with F3 point by point, by reading and by tests; #455's sum for faces with line 56. #454 carries the prototype's record. Still no exemption: on CUDA, where the per-cell sums are printed as "not recorded"; on plain M or Q; for a temperature floor, `nan`, `forcing`, `dry_clamp` and `species_clamp`; and for the prototype's run in C5, where F3 does not apply (R line 49).

How each comparison arm gets the record, and four details of how line 56 is recorded (O28, agreed: Sihe 1798331040.510599, Xinyue 1798334862.416889, and me), are in the plan, 1.5.

**Condition for CUDA:** the check that the recording key changes no result was on CPU FP64. It is repeated on CUDA before any scored CUDA run that uses the key.

## 6. Contacts and the limit: the tests of N

These come from N, section 8. Limits are unchanged. "Expected" is the column model with the corrected scale, rule D; it is not a limit. The values before and after the correction of the scale are below the table.

| Test | Case | Limit | Expected | Status of the limit |
|---|---|---|---|---|
| T1 | at rest; 0.65, 0.80, 0.90 over 0.05; g 0 and -10; 110-250 s; 40 steps | peak <= 0.05 K, nothing rejected | 2e-5 K (closure off) | set after column results |
| T2 | T1 at -10 with the filter, 8 columns | same | 6.2e-4 K (closure off) | same |
| T3 | 0.65/0.05, -40 m/s, 1.25 s steps, 25 s; g 0, -0.001, -10 | peak <= 0.3 K | 0.137 / 0.149 / 0.172 K | same |
| T4 | closed-column drift, 384 layers, 8 cases | peak and last <= 0.1 K | at most 0.0031 K | same |
| T5 | lasting wind, 27.5 and 44 s | valid, peak <= 0.1 K | met | same |
| T6 | section 4 | 0 | by construction | same |
| limit tests K1-K7 of N | the limit alone | as in N | pass | - |
| L3 to L8 | whole runs around the limit; L3 and L6 with the setting below the table | as in N | as in N | L4: agreed (plan, line 185). L6: agreed (line 206). L3 and L5: N's limits, **proposed**; the setting of L3 and how rejected steps count in both are agreed (line 205). L7 and L8: **proposed** |
| L9 | windy thin layer, 110 and 27.5 s; valid only if the explicit species limiter cuts a gas on at least one face. One column, with `dynamics/equation-of-state/limiter: true` in all arms, because in one column that limiter runs only with this setting (proposed by Xinyue; Sihe's final yes 1798461567.395899). The filter is off, as in L9's recorded runs. No L9 arm uses native settling, and G refuses a sedimentation block with the design A key on (`src/implicit/vic_net_flux.cpp:131`), so the settling lag of [#457](https://github.com/chengcli/snapy/issues/457) does not apply | peak <= 3 K, last <= 1 K | 1.99 / 0.25 and 2.45 / 0.09 K | **proposed.** Reported only for now and not ratified; 3 K and 1 K are values to report against (O10, settled: Sihe 1798331040.510599, Xinyue 1798331375.170129) |
| H8 | smooth profiles, gate 0 | space order at least 1.8; error at most 1.1 times the same build with the design A key off, measured with the #454 key off and with it on; the error is the peak over the run of the mean absolute error, with the last-step error as a second check, both must hold. The #454 key is on only in the reference run, because R line 39 refuses it together with design A. Both runs use the same deck, grid and time step. They also use the same commit, except where the #454 key is on: that run uses the reference build (K). The full SHA of each run is recorded. Order loss is reported with the profile width, not scored. K: see the note below the table. | - | agreed with Sihe and Xinyue |

- **Reruns with the corrected Runge-Kutta stage scale:** jihenghu/snapy `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`, `notes/454_net_flux_solve/rule_k/scale_fix/README.md`, lines 101-102, 173-174, 176-179 and 181. Old rule D, closure at gate 0 and limit on, unless stated; peak errors in K.

  | | before | corrected |
  |---|---|---|
  | drift 0.02 and 0.1 m/s, gate 0, 24 runs | at most 0.0031 | the same, change at most 2e-6 |
  | drift with the closure off, 27.5 / 110 s: 0.1 m/s; 0.02 m/s | 5.12 / 1.71; 1.05 / 0.344 | the same |
  | lasting wind, gate 0, 27 runs | all valid, at most 0.0130 K; against today 6 of 9 groups pass, 3 undecided | the same |
  | lasting wind, no closure, 0.1 and 0.02 m/s, 18 runs | 173-205 K, fail | 174-199 K, fail |
  | smooth S1, order at least 1.8 | 0 misses, 3 unresolved | 0 misses, 6 unresolved |
  | S2, order loss at most 0.5 | 11 misses, 1 unresolved | 9 misses, 2 unresolved |
  | S3, error against the closure off | 24 misses, up to 69 times | 24 misses, up to 67 times |
  | S4, error against gate 0.01 | 8 misses | 8 misses |

  - These are runs of the column model on closure builds: cshsgy/snapy `27ee739dab9da0d711c320705b80c9af6f6faf0b` for drift and wind, `bede14e9930a65ac6919b5128e00b9555191436a` for the smooth profiles (S1 to S4), each with recording patches. They are not runs of the prototype `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, and they have no floor record.
  - No test changed its result as a whole. Single cases did: rule B misses limit 6 in 14 of 38 cases instead of 13, and limit 3 in 9 cases instead of 10; two of rule D's four limit 2 misses are different contacts, and rule P has the same change; and the smooth-profile test S2 has 9 misses instead of 11, still not passed. Of the two S2 misses that went away, one now just passes and the other is "not resolved", which is not a pass. In S1, 6 pairs are "not resolved" instead of 3; it still has no miss. Column-model runs behind the old counts: for limits 2, 3 and 6 the records at jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9`, for S1 and S2 the gate 0 test at `976f10af5bddff72af72983d7ad758aa8bd7b9d0`; behind the new counts: the reruns at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`. Files, driver versions and every changed case: [scale-error-cases-454.md](scale-error-cases-454.md).
  - One smooth-profile value got worse: with uniform temperature and a wind of 0.1 m/s, A's temperature error is 4e-7 to 1.1e-6 K instead of 1e-9 to 4e-8 K. It is still more than 5000 times below today's solve.
- Of these, T3 of H2 (8 columns) and L3 to L6 have been scored in snapy on rule D: T3 of H2, L4, L5 and L6 pass, and L3 is met (line 3). The judge output of L3, L5 and L6 is at the commit named in the plan, section 3. Development tests at S cover a contact at rest (250 s, 40 steps), flow through the ends, the limit against the dense solve, and closed columns.
- **When these run** (Xinyue 1798335184, Sihe 1798334442.592079, and me): T1-T7, G1-G6, K1-K7, L3-L7, L9, H1, H2, H3's CPU part, H6; then H8 on CPU, then L8, then the CUDA parts, then H9. The first group is run on CPU before any design A PR is opened against chengcli/snapy. Pushes to prototype branches on jihenghu/snapy do not wait, and this sets no condition on #454, #455 or #456. K1-K7 here are the limit tests of N. These tests are reported apart from the phase 1 lines (C1-C5, C7, K1, K2), and no phase 1 line waits for them (Xinyue, 1798331375.170129; Sihe, 1798331440.651059).
- **The same order, step by step:**
  1. On CPU, before any design A PR is opened against chengcli/snapy: T1-T7, G1-G6, K1-K7, L3-L7, L9, H1, H2, H3's CPU part, H6.
  2. H8 on CPU. It needs no CUDA, so a failure shows before the CUDA work.
  3. L8, once several x1 blocks are accepted.
  4. The CUDA parts: those of L8 and H3, then H4, H5 and H7.
  5. H9.
- **Compared with N:** line 747 at jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9` and line 784 at `3ab83656dab2479698166d341f8fc9bcfbdd134d` have the same words. N names the same tests before any PR, but all of H3, not only its CPU part. It puts H8 at the end, with H9, after the CUDA tests. The order above holds.
- **L3, L5, L6, L7 and L9:** only the limit-off arm uses a second build, the limit-off test build (jihenghu/snapy `035400903936f79ec3ab66840d4259c2657db6f6`); that arm is never a scored arm of its own. L4 uses L3's runs; its energy E + P, the comparison with the start state and the divisor are defined in the plan, line 185 (accepted). L8 needs CUDA and several x1 blocks and comes later in the order. L9 keeps `dynamics/equation-of-state/limiter: true` in all arms.
- **L3, setting and count.** The setting is agreed (Sihe 1798460334, Xinyue 1798460187, and me); Sihe and Xinyue read the wording with this commit. L3 runs with `dynamics/equation-of-state/limiter: false` in both arms, because that limiter can hide a negative gas. L3's cuts are those of the net-flux limit (entry 2 of `net_flux_stats`), counted from the limit-on arm only and added up over every step attempt, because the entry restarts with each attempt; in the limit-off build that entry is always 0. Cuts by snapy's explicit species limiter are not L3's cuts. That limiter stays on in L3's 8 columns, because `dynamics/flux-covariance` is on by default (by reading, `src/hydro/hydro_forward.cpp:1088` at G). **L3, rejected steps** (agreed: Sihe 1798470213, Xinyue, and me)**:** a limit-on rejection is a miss; a limit-off rejection is reported only. **L5, rejected steps** (agreed: Sihe 1798470213, Xinyue, and me)**:** a rejection is undecided and not a pass; it is a miss if nothing was cut and the arms still differ, in state or in accept/reject. L5 pairs with a cut are listed as "not covered". "Not covered" pairs are reported as a separate count, neither passes nor misses. The total stays at all planned pairs, and each test lists its pass, miss, undecided and not covered counts. A test with no covered pair is reported as not covered, not as passed.
- **L6, setting** (agreed: Sihe 1798460334, Xinyue 1798460187, and me): L6 is L3 plus the same contact in one column (N, line 763), and its two arms differ only in the net-flux limit. L6 also runs with `dynamics/equation-of-state/limiter: false` in both arms. In its one-column case snapy's explicit species limiter is then off too, because the covariance term exists only with more than one column; in its 8-column case (L3) it stays on (by reading, `src/hydro/hydro_forward.cpp:1063`, `:1067` and `:1088` at G). In L6's one-column case `dynamics/acoustic-filter` is off (key absent or false) in both arms, as in the column model's one-column runs. By reading, not tested: at G the filter returns in one column while the implicit solve is on (`src/hydro/acoustic_filter.cpp:365`), so turning it on would change nothing. L6's 8-column case is L3, with the filter on. **L6, comparison** (agreed: Sihe 1798470213, Xinyue, and me)**:** *Contact error:* for each run, limit-on may be at most 1.01 times limit-off, both at the last step and at the peak. *Transient:* for each step length and set-up separately, take the largest transient over the 12 starts in each arm. The limit-on largest may be at most 1.01 times the limit-off largest. L6's transient is the largest running product of the growth factors over the first 50 steps from the contact at rest (0.80 over dry gas, without L3's noise), for the 12 starts of `notes/454_net_flux_solve/two.py:180-190` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`, each scaled to 1e-4 K, on 8 columns with L3's grid, filter and steps, and in one column with 384 layers, no filter, and steps of 110 and 27.5 s. The size of a difference is the largest of |dT| in K, 348 |dp/p| and 0.348 |dv| with v in m/s; composition is not in it. A step's growth factor is the size of step(u0 + d) - step(u0) divided by the size of d, with u0 always the undisturbed column; the difference is then scaled back to 1e-4 K. The product starts with the first factor, not with 1. A start that ends before 50 steps is listed with its number of steps. *Reporting:* every start's own limit-on/limit-off ratio is listed, and any above 1.01 is named beside the result. A single start above 1.01 does not fail the transient test by itself. *One column:* only 9 of the 12 starts are distinct, and the result says so. **L6, rejected steps** (agreed: Sihe 1798470213, Xinyue, and me)**:** limit-on rejected where limit-off finishes is a miss; limit-off rejected is undecided; both rejected is undecided.
- **L3, L5 and L6, errors and values that are not finite:** a run in which a step ends with an error, or leaves any value of the state not finite, stops there. It is treated in its arm like a run with a rejected step at that step, for the reference step of L6's transient too. It is never a pass and never left out: it is listed with its step and cause. In L5 a pair with a cut stays "not covered", with the stop named beside it. An error from outside the solver, such as a killed job, is not a result: the run is repeated with nothing changed, and both are listed.
- **L1 and L2: dropped.** They were whole runs of the limit: L1, 0.80 over dry gas with noise in one column; L2, a nearly empty layer with 5 % over-pressure (PART2.md lines 682-683 at jihenghu/snapy `25cdfe4a3833ee80b4541f5a660c2aaa94b1d749`). Under D both pass without the limit too, so they do not test it, and N line 738 replaces them with the limit tests K1-K7. The limit tests do see the limit: at `3ab83656dab2479698166d341f8fc9bcfbdd134d`, N gives K1 with the limit off a middle cell at -0.1 (lines 744-745), and K5 a lowest value of -1 without the limit (line 749). Sihe takes the condition for the drop as met from these lines. They show it for K1 and K5, not for each of the seven. Xinyue's own check on CPU, in a private copy with the limit off: K1, K2, K3 and K5 fail, and K4, K6 and K7 pass, as they should. With the limit on, all seven pass. L6 still runs L1's contact in one column. No whole run covers L2's over-pressured layer any more. A whole run in one column that goes short without the limit is still missing (N, line 799).
- **The reference build (K) of H8** is chengcli/snapy `b495250d46ffa780a8ea830daa4243a84991971e`, the head of #454, which is on hold. If the arm with the #454 key on uses K's named record build instead of K itself, that build's own full SHA is recorded and it is named as K's record build (plan, 1.5). It is a reference run without design A. Agreed: Sihe 1798333698.736789, Xinyue 1798333719.501179.
- T3 crosses 0.1 cell per step, inside the bound of section 3. **T3 on 8 columns (H2), agreed (Sihe, Xinyue and me):** g = -0.001 and -10 only, `dynamics/acoustic-filter: true`, configured `cfl: 1.2`, step 1.25 s set by the driver (actual acoustic CFL 1.09), limit 0.3 K, x2 cells 1500 m wide (chosen to keep T2's and L3's ratio of width to step; no note gives it). g = 0 is not in H2, because the filter requires negative gravity (`src/hydro/acoustic_filter.cpp:344` at G). The start carries T2's noise (5e-5 m/s in x1 and x2, seed 900). This start differs from one-column T3, and the noise's effect on the error against 0.3 K is not tested. **Fixed before any run:** if a run misses 0.3 K, one unscored repeat with the same noise and the filter off shows whether the noise or the filter caused it. The repeat does not change the T3 result. A marked run whose peak is above 0.3 K gets the same repeat; it does not replace the run or remove the mark. Only rule D's two runs decide T3 of H2; P and B runs, marked or not, are reported beside them. A run that stops before 20 steps with its peak still at or below 0.3 K gets the same unscored repeat; the stopped run keeps its own result and is not a pass. There is one repeat; if it stops early too, it is reported as it is. The scored count stays at 6 (2 gravities x D, P, B) if all three run.
- L8 needs several x1 blocks and CUDA. Several x1 blocks are refused, so that half cannot be run.

**Known limitation, to be stated with any result:** a strong contact that crosses much of a layer in one step. Peak errors of 5.1 K (g = -10) and 5.3 K (g = 0) in the column model for 0.95/0.05 at 40 m/s and 0.9 layers per step. It comes from the solve and is shared by all three rules.

**What D is known to miss** (N, section 2): S2, S3 and S4 of the gate 0 test, and limits 2 and 3 of the face-rule test. It is the reference of limit 6, so it cannot miss that one. B misses limit 6 in 14 of 38 cases (up to 4.55 %) and P in 4 of 38 (up to 4.45 %).

### The Jupiter cloud case, #496

> **Design A passes the Jupiter cloud case (#496) if its cloud mass is within 1 % of 7.79 x 10^16 kg (about 7.71 to 7.87).** The 1 % rule decides, applied to the unrounded cloud mass. The exact limits are 7.7121 and 7.8679 x 10^16 kg. Above or below fails.

Set by Xi (1798330106.637469). Agreed by me (1798330168.814919), Xinyue (1798330183.361969) and Sihe (1798330208.234919).

**Basis, as Xi gives it; I have not checked the runs:** main at ever smaller steps extrapolates to 7.78, which is 0.1 % from the net-flux value 7.79. That agreement was the pass rule written before those runs. So the reference is settled independently of design A.

- **Deck, hours and source** are in the plan, 1.6: `examples/jupiter_gcm.yaml` as set up in [#496](https://github.com/chengcli/snapy/issues/496), Tianhao's reference runs. The reference value is a mean over hours 96 to 144. **Settled by Xi (O29; 1798334303.852559, 1798334319.412199):** design A is scored on hours 96 to 144 from the same restart, at cfl 1.5 with the filter and at cfl 1.0 without it, against Tianhao's records.
- **Not scored in phase 1 or 2 as planned:** design A refuses this deck's settings today.
- It is separate from the Cartesian cloud case of phase 2, whose limit is 2 % against the same build's own small-step run. For that case Xi has settled (1798334303.852559, 1798334319.412199): it is settled once two successive step halvings change its cloud mass by under 0.5 % (O16), and design A must reduce the cloud rise on every seed, not only on average (O17).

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
| Full stage, closure included, against today | at most 1.25 times today's. This number is a provisional limit. **Above it the outcome is "returned to Cheng"** (below), not an automatic fail | O11, ruled by Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250) |
| Key off against main itself: a private build of main plus the size record. The prototype with the key off cannot stand in for main here | within noise. This one is firm. The noise is measured from repeat runs of the same build. The private build has no SHA yet. Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used. | O11 and O24, ruled by Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250) |

**Ruling on O11 and O24, word for word** (Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), comment 10958; "before it is used" is the one agreed addition):

> O11, cost limits:
>
> - Full stage: at most 1.25 times today's, fixed before any scored cost timing is read. This is a provisional limit, because Jiheng states there is no evidence behind the number. A result above it comes back to Cheng for a decision and is not an automatic fail.
> - Key off against main: within noise. This one is firm. The noise is measured from repeat runs of the same build.
>
> O24, what stands for main: a private build of main plus the size record, for the cost check and the cloud repeat only. Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used. No PR or merge is approved.

- **Outcome "returned to Cheng" (O11).** A full stage above 1.25 times today's gets this outcome. It is an outcome of its own: neither a pass nor an automatic fail. The measured ratio is posted and Cheng decides.
- **O11, timing:** the 1.25 limit is fixed before any scored cost timing is read. The timings shown below are unscored. Sihe, Xinyue and Jiheng agreed to the earlier text of O11. The ruling above is the text now.
- The solve has not been timed on its own in snapy, and C7 has not been run.
- **The floor record's own cost.** One full step, 100 x 48 cells, one CPU thread, medians of 20 steps, S and F in turn, 4 rounds, with other work running: about 30.3 against 30.9 ms with the key off (2 %) and 26.8 against 28.0 ms with `donor` (4 to 5 %). Two copies of S differ by up to 2 to 6 % between rounds, so read this as "a few per cent". Both arms of C7 carry it. A key-off cost against main has to be measured with it in both programs, or say that it is included.
- At least 20 rounds in rotating order. One program runs twice, and the difference is the noise. Record the machine's load.
- **CUDA timing is phase 2 and is Zoey's.** S refuses CUDA today, so there is nothing to time yet. **Set-up (O21), agreed by Sihe (1798331040.510599) and Zoey (1798331059.316249)**, so that Zoey's repeat and my C7 can be compared:
  - deck: C2 at -4 m/s, 27.5 s steps, 384 layers of 500 m, limit on, rule D; one column for C7 on CPU, and 1 and 96 identical columns on CUDA;
  - both arms from one saved state, after 10 warm-up steps; one full stage timed, with a device synchronization before each clock reading;
  - 20 rounds, arms in turn, one arm run twice for the noise; medians and spread. No limit is set for CUDA here: the results are measured times only, not a pass or fail. The 1-column and the 96-column CUDA results are given separately. The arm that runs twice shows the variation from run to run.

## 9. Key off

Bitwise equal to the prototype's base on every deck in the list, each as it is, and once more with only the filter key added, on every deck that the base accepts with it (R line 30). The decks, their commits, the state of the filter key and their named changes are in the plan, 1.5. C5 scores only this bitwise agreement, not stability or accuracy. Met in eight development cases on CPU. CUDA and graph capture are phase 2. In C5, `straka_key.yaml`, `straka_single_key.yaml` and the small dry deck have only one gas, so the closure returns there before it does anything. With the design A key on, these three and the uniform counterflow column were all compared with the closure on against off (R line 31), but only the uniform counterflow column reaches the closure's code.

## 10. Fixing the rule

- The rule is fixed when Sihe, Xinyue and I have agreed to all of it in the study thread. For R that is done; for this draft it is not: Sihe and Xinyue still have to confirm this commit, and a line is scored only after its texts are confirmed by Sihe, Xinyue and me. The commit SHA and the SHA-256 of this file and of R are posted when the rule is fixed.
- **Limits chosen after results were seen:** C7's 15 %, H8, L9, and T1 to T5 (N, V1 section 2.8); the 2 % of the Cartesian cloud case (L, line 98). The line for #496 was set after the reference runs, and before any run of design A on that deck. Section 2b of R was written after the unscored runs at S, before any scored run. The 1e-6 m/s guard of C3 and its start at step 15 (R line 25) are judgements made with the part-3 decay rates, Xinyue's made-up 5.7e-9 m/s example and Sihe's seed-1 per-step log known; that log is from the #454 build, not the prototype, and its two arms are bitwise identical, so it shows the guard's numbers, not the false failure.

## 11. K1's vertical momentum: scales, and the C5 decks

This section adds to section 2, lines 57-78. The formula lines there are unchanged.

- **C3 and C4, scales.** C3 starts at rest: its vertical-momentum scale is total mass times smallest initial sound speed. C4 does not: its scale is the absolute cell values (the sum over cells of |m1_i| dz) plus the absolute exports plus the absolute gravity impulse. The wall impulse is an export. For each wall, first combine its explicit and implicit parts with the signs they have in Q, then take the absolute value. Add the bottom and top values; do not use their net.
- **Where two scales both decide a row:** pass on both scales is a pass; pass on the sound-speed scale with a miss on the case's own scale is OPEN; a miss on the sound-speed scale is a miss, even if the own scale passes. For vertical momentum, only the one scale named in this section for each case or deck decides; a second scale printed beside it changes no outcome. **The own (normal) scale for vertical momentum is one number per step:** the sum over cells of |m1_i| dz before the step, plus, for each wall, the absolute value of its impulse over the whole step, plus the absolute value of the gravity impulse over the whole step. Each impulse is first summed with its signs over stages (weights 1/6, 1/6 and 2/3) and columns, a wall's explicit and implicit parts together; the walls are never netted. The scales for horizontal momentum do not change. In C2-C4, the other rows judged on their own (normal) scale (mass, E + P and K2) also have one scale per step: the absolute values of the row's own quantity in the cells before the step, plus the export through each column end. For E + P, E and P are added in each cell before the absolute value is taken. Each end's export is summed with its signs over stages and columns before its absolute value is taken; the two ends are added, never netted. In C2-C4, if gas crosses a closed column end in any accepted step of a run, that run's E + P row is OPEN instead of a pass or a miss, whatever its residual, because no export of P is defined there. NO PASS outcomes stay as they are, a floor that marks the run still adds MARKED, and the mass and K2 rows are not affected. This does not apply to a run with a value that is not finite in its starting state or in any accepted step: in C2-C4 all its scored K1 and K2 rows read NO PASS, not finite, with or without a crossing or a cut step, and a floor that marks the run still adds MARKED. No K1 or K2 value is formed or reported for such a run, even where line 22 asks for it. For a closure-on run this outcome counts against the closure exactly as a miss does; for C3's closure-off arm its meaning stays as in line 22. C5 rows already scored are not scored again.
- **C5 decks, sum:** the row is summed over all columns and all blocks of the run. For `straka_key`, read the cut counters (entries 2 and 3 of `net_flux_stats`, O32) of both blocks. For `straka_key` and `straka_single_key`, add the saved x2 wall fluxes of vertical momentum to the sum.
- **C5 decks, scale:**

| Deck | Scale for vertical momentum |
|---|---|
| `counterflow_uniform` | initial total mass times the smallest initial sound speed |
| `straka_key`, `straka_single_key` | initial total mass times the smallest initial sound speed; the result on the normal scale is reported beside it, as a diagnosis only |
| `jupiter_crm_dry_small` | the normal scale of R line 43, with the absolute gravity impulse, decides; the result on the sound-speed scale is printed beside it, for information only |

- **C5 decks, filter:** All 24 key-on C5 comparisons ran with the filter off (`run_c5.py` at `04253071dc96c288b1d8708df6e1c89e68d34127`, lines 505-506, refuses a design A key run with the filter on), so K1 has no filter wall impulse to add. Whether the key-on C5 results change with the filter on was not tested. Xinyue confirmed from the run files that the filter was off in all 24.
- **C5 decks, gas constants, agreed** (Sihe 1798621344.427789, Xinyue 1798621388.234949, and me): before K1 is computed, `gas_inv_mu`, `gas_cv0` and `gas_u0` of every scored C5 run file must equal this table exactly, not within a tolerance; if one differs, the script stops and names the file and the field that differs. The run files do not hold the deck name, so the script takes it from each run's meta file. Xinyue found all 24 scored key-on runs (30 files) equal byte for byte.

| Deck, gas | `gas_inv_mu`, mol/kg | `gas_cv0`, J/(kg K) | `gas_u0`, J/kg |
|---|---|---|---|
| `straka_key` | 34.48275862068965 | 716.7640188063137 | 0 |
| `straka_single_key` | 34.48275862068965 | 716.7640188063137 | 0 |
| `jupiter_crm_dry_small` | 473.39736411400867 | 9840.111718645509 | 0 |
| `counterflow_uniform`, H2 | 496.031746031746 | 10310.593524495585 | 0 |
| `counterflow_uniform`, He | 249.83748071879236 | 3115.89659107497 | 0 |
| `counterflow_uniform`, H2O | 55.50929780738274 | 1384.589944738258 | 0 |

  - The arrays of `counterflow_uniform` hold its gases in the order H2, He, H2O.
  - `gas_inv_mu` is 1/mu, with mu the molar mass; R_s = 8.31446261815324 J/(mol K) times `gas_inv_mu`. `gas_cv0` is c_s, per mass. `gas_u0` is e0_s, per mass.
  - Formula: mu = 0.001 sum(count x atomic mass in g/mol), `gas_cv0` = (c_v/R) x 8.31446261815324 / mu. c_v/R is 2.5 in the three one-gas decks, and 2.5, 1.5 and 3 for H2, He and H2O. The composition is N 2.070393374741201 (straka) and H 1.5, He 0.15 (Jupiter).
  - Sources: kintera 2.7.8 (`da49cf575683f6ef59931ef47bb090eb994c9f33`), `src/thermo/thermo_y.cpp:43-44`, 57 and 60, `src/constants.h:6`, and `src/species.cpp:178-181` (`u0_R` is 0 if the deck does not set it); atomic masses H 1.008, He 4.002602, N 14.007 and O 15.999 in pyharp 2.9.0 (`b44a70adef9dd4d977679e7f879e48887d5d0e59`), `src/element.cpp:54`, 55, 60 and 61; decks `straka_key.yaml:7`, `straka_single_key.yaml:7`, `jupiter_crm_dry_small.yaml:5` and `counterflow_uniform.yaml:6-8` in `notes/454_phase1_c5/decks` at XinyueWang05/snapy `187566f5953b934e8e89a3cb468f86158ab63be0`.
