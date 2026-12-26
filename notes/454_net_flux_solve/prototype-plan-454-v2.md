# Snapy prototype of design A: code plan, version 2

> **DRAFT. NOT AGREED.** The solve exists, on CPU only. **No scored run has been made.** The draft pass/fail rule is the file next to this one, [`rule-draft-454-v2.md`](rule-draft-454-v2.md). Sihe and Xinyue have to agree to the whole rule before the first scored run. #454 stays on hold.

**What Sihe has agreed to. These points only, and by reading; not the plan and not the rule as a whole:**

| Point | Where |
|---|---|
| The tangential equations and the pressure row, also compared with the code at S | [section 12f](https://github.com/cshsgy/snapy/blob/876961ab5c068ad03427c500e5fb8245ab21729e/notes/454-part2-check.md?plain=1#L155), cshsgy/snapy `876961ab5c068ad03427c500e5fb8245ab21729e` |
| `H_f = G_A/A` as an accuracy assumption of phase 1 | 12f |
| The v_t,f paragraph of N (1.4) | 12f |
| One cell per step as the bound of the limit for flow through the ends; a limit that counts the inflow is parked | study thread, post 1798315410 |
| Floors, `interp_order` and `tracer-precision` allowed, **if** this plan states the pressure-floor hole and every scored run records the floors (1.5) | the same post |
| The floor rule, section 2b of R, as text. Xinyue and I agree to it too | [R, lines 46-60](https://github.com/cshsgy/snapy/blob/de52119d9046167ed4037268eb00e288f2306d63/notes/454_net_flux_solve/rule-text-454.md?plain=1#L46-L60) |
| K1 on closed columns only in phase 1 | the same post |

12f does not check the measured figures, the derivation of the 1.4 bound, the set-up of those runs or their results file. The study thread is not public; posts are cited by their Slack time, as in R.

## Changed since version 1

Version 1 is `prototype-plan-454.md` at jihenghu/snapy `7caec00197de8826897402403c67f0833447da85` (file SHA-256 `a4c2ead3f2424db6558f657e5e44ab617f20a6d90c6067e8df8b9896f6e3e027`). It stays in the branch unchanged.

- The scale error is corrected, and the solve uses the corrected equations (1.3).
- The closure port and the solve are written (1.1, 1.2). The first version's "smallest first step" and its per-piece plan are done and left out.
- The rule has its own file. Sihe's closure and conservation lines (R) replace the placeholders there. **R itself is not edited here.**
- **Line 323 of version 1 had a gap.** It said that the matching deck "with the key off must still load". With only the design A key off, the deck still has the closure on with `implicit-scheme: 1`, and that is refused. Corrected in section 7 of the draft rule.
- The Jupiter case of #496 is outside the prototype. A small Cartesian cloud case replaces it (1.6).
- New: a record of every floor that acts (1.5), code at F.
- New: allowed settings by deck (1.5). In the rule: the P that the solve books, how the one-transfer row is counted, and section 2b of R on floors.

## Sources

| Letter | Repository and full commit | What it is |
|---|---|---|
| **M** | chengcli/snapy `5c9370f02d5034fec7521b1c0c0f11aec6ca56de` | main, the base of the prototype |
| **C** | cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a` | Sihe's closure |
| **Q** | jihenghu/snapy `60bed3261eb080b9b4762d4e997666da01e91250` | closure port on M |
| **S** | jihenghu/snapy `4b495bebc09824328a952bc94612458ce6423d08` | the solve, branch `canoe246-prototype` |
| **F** | jihenghu/snapy `5cacb63aaf05e6286e047749c2513ef6ba47ad68` | S plus the floor record (counts), branch `canoe246-prototype` |
| **N** | jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d` | design text `PART2.md`, branch `pr454-net-flux-solve` |
| **R** | cshsgy/snapy `de52119d9046167ed4037268eb00e288f2306d63` | Sihe's rule text [`rule-text-454.md`](https://github.com/cshsgy/snapy/blob/de52119d9046167ed4037268eb00e288f2306d63/notes/454_net_flux_solve/rule-text-454.md), file SHA-256 `bb8587753edca95cf55a03e05de2ce951f1d2655b14b76cf17f37a2cf16ab4ba`. The copy next to this file is older and has no section 2b |
| **L** | jihenghu/snapy `ba5217f8a0009f759ac1fc84c283b13d5b5582be` | `CLOUD-CASE.md`, file SHA-256 `460ad2ced256b7373c22817f4822ccc1959e05918c68922c20d3aadaba5bd370` |
| **K** | chengcli/snapy `b495250d46ffa780a8ea830daa4243a84991971e` | head of #454 |
| **V1** | jihenghu/snapy `7caec00197de8826897402403c67f0833447da85` | plan version 1 |

Files at N, R and V1 are in `notes/454_net_flux_solve/`; `CLOUD-CASE.md` at L is in its folder `cloud_case/`.

---

**Which commit the evidence is from.** Everything below was measured **at S** unless it says F. That includes Sihe's own check of the build, the dense-solve comparison, the flow through the ends, C2's rejection, the 3.3-cell failure, and the v_t,f and H_f figures. F adds only the floor record. With the key off, eight decks are bitwise equal to M; with the key on or off, 24 more runs (984 saved arrays: every stage, the time step and each accept or reject answer) are bitwise equal to S. **The results at S carry over to F only through that bitwise comparison;** they were not rerun at F, except for the suite and the tests in 1.1. Scored runs use F or later.

## 1.1 What exists

| Step | Commit | State |
|---|---|---|
| Closure port | Q | identical to C in the seven ported files. Its test fails on M and passes on Q |
| Key, refusals, guard, TEST ONLY switch, solve | S | pushed. CPU, FP64 |
| Floor record | F | pushed. Diagnostic only, key on and off |

**Checks at S (development tests, nothing scored):**

- CPU suite: 357 tests, 322 passed, 27 skipped, 8 disabled, none failed.
- Key off: bitwise equal to Q in eight cases.
- The solve agrees with a separately written dense solve to 1.9e-13 of the state's scale, for all three rules and all three stages, and with the study's column script to 1.6e-12.
- `tests/test_vic_net_flux.py`: 71 tests, all pass. 63 are refusals, 8 check other things.
- Closed columns with tangential wind: mass, each gas, tangential momentum and E + P drift by less than 1e-13 over 20 steps, with the limit acting.
- **Sihe's own check of S** (12f, unscored, CPU): the closure test gives 3.508 K off and 6.4e-9 K on; key off is bitwise equal to Q in five cases; 71 + 8 tests pass. It checks the build, not the figures of 1.4.

**Checks at F:**

- CPU suite: 358 tests, 323 passed, 27 skipped, 8 disabled, none failed. `test_shallow_xy_decomp` is left out of the suite, as before.
- `tests/test_floor_record.py` (new): 10 tests. Nine fail on S, which has no record, and pass on F. The tenth compares idle floors with none and passes on both.
- Tested with the key off and all three rules: a pressure floor that acts only after stage 1, or only after stage 2, is recorded, and the step is accepted; idle floors give zero; a pressure floor that acts in the final stage is recorded, and the attempt is marked rejected.
- In the stage 1 case the flow itself brings the pressure down. In the stage 2 case the test takes heat out of one cell.
- Bitwise equal to S or M, as stated above under "Which commit the evidence is from".

**Key:** `integration/vic-net-flux: off | donor | flux-recon | recon`, off by default.

| Value | Rule | Ordinary faces | Reversed and near-zero faces | Status |
|---|---|---|---|---|
| `donor` | D | the explicit flux's own | donor cell | **provisional** (Xi); the final choice is open, O5 |
| `flux-recon` | P | the explicit flux's own | reconstructed face state | tested in the column model, not chosen |
| `recon` | B | reconstructed face state | the same | tested in the column model, not chosen |

Rule K is withdrawn and not in the code.

## 1.2 Parts of the solve still missing in snapy

All of these are refused with a message, none runs silently.

| Missing | Phase |
|---|---|
| CUDA kernel | 2 |
| Condensates | 2, if confirmed: 1.6 |
| Graph capture | later |
| FP32 and the perturbation form | later |
| `implicit-scheme: 9` | later; not derived |
| Settling | later |
| Passive scalars | later |
| Cubed sphere and face areas that vary with height | later; not derived |
| Cut cells | later; not derived |
| Several blocks in x1 | later |
| Stretched x1, conversion order 4, forcings other than gravity, variable heat capacities, integrators other than rk3 | when a test covers them |

Not measured: the time of the solve on its own in snapy.

## 1.3 The corrected scale

`A = dt x explicit flux`, the mass moved in the **full** step, in every stage. `h = w2 dt` is the implicit step of the stage, w2 = 1, 1/4, 2/3. Both mean-flow terms carry h/dt:

    F = A + h rho_d dS + (h/dt) A drho_d/rho_d
    momentum transfer: v_d dF + (h/dt) A dv_d

- The study's scripts at `0910954f50e2e5050a5729560431cb4c04a921b9` and before had these terms 4 times too large in stage 2 and 1.5 times in stage 3. Corrected at jihenghu/snapy `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`; N has the current text.
- snapy main does not have the error. S uses the corrected terms and is tested in all three stages. **A test of stage 1 alone cannot see this error,** and neither can a conservation check.
- No verdict of the study changed from pass to miss or back.

## 1.4 Tangential momentum

S carries v_2 and v_3. The equations are in N, section 2, and Sihe agrees to them (12f):

    M_t,f = v_t,f F_f
    dm_t  = L_t - rise(M_t - M_t^A)

v_t,f is the explicit flux's own `M_t^A/A` on ordinary faces, the donor cell's or the reconstructed value elsewhere, as for the gases. H contains the full |v|^2/2. The pressure row, with the full F as written:

    dp + k w dm - k (|v|^2/2) drho - k W[drho] - sum over faces of a_f F_f = base
    a_f  = k ( g/2 - s H_f + s sum_t v_t v_t,f ) - s T sum_n (R_n - k cv_n) y_n,f        s = +1/dz upper face, -1/dz lower face
    base = k { L_E + rise(G_A) - g mean(A) - W[L_rho] - sum_t v_t ( L_t + rise(M_t^A) ) } + T sum_n (R_n - k cv_n)( L_rho,n + rise(A_n) )

The code solves the same row for `F - A1`, with `+ sum of a_f A1_f` on the right. A1 is A, or A rho_d/rho_dA where the donor changes. Here k = R/cv of the cell's mixture, w and v_t are its velocities, W[.] is the work operator of the potential energy, L_* are the explicit increments, G_A is the explicit energy transfer, and M_t^A the explicit tangential one.

Checked: the solved dp against its definition in 3,279 random columns with 755 reversed faces, to 1.4e-14. This checks the row, not whether the model is the right one.

**What it costs to hold v_t,f at its start-of-stage value (N, section 2).** Composition, heat and tangential velocity are carried at their start-of-stage values, so they are advected explicitly; v_t,f is one instance of this. It limits time accuracy, not conservation.

Largest error as a share of the 10 m/s profile, sheared-profile test, limit off:

| Cells per step | 0.857 | 0.923 | 1.0 | 1.333 | 1.5 |
|---|---|---|---|---|---|
| Largest error | 0.84 % | 4.2 % | 5.1 % | 7.7 % | 8.3 % |

- This is not a smooth trend. The jump between 0.857 and 0.923 disappears when the WENO weights are held fixed. Its cause is **not traced**.
- With the limit off, the explicit advection is linearly unstable above about 1.4 cells per step. That is a **calculated** bound (WENO5 with fixed weights, RK3), not a measured threshold.
- With the limit on, sustained flow through an open end above one cell per step is rejected. Inside the column the transfer is cut to what the donor cell holds and the step is normally accepted, **which does not make it accurate**.
- **Not checked:** v_t,f accuracy with density or temperature contrasts, gravity, the filter or several columns, and C2 beyond 10 steps.
- **Source:** unscored CPU FP64 runs at S; 48 cells, uniform 15 m/s flow, 12 cells of travel. The errors come from an independent solve that takes its explicit fluxes from the prototype. The prototype's own solve gives the same digits at 0.857 and 0.923 with the limit on, and at 1.5 with the limit switched off by a local patch. **At 1.0 and 1.333 the prototype's own solve was not run.** The fixed-weight comparison is a scalar copy of the scheme.

**Why `H_f = G_A/A` in phase 1 (N, section 2).** It is the enthalpy the explicit flux actually carries, so the implicit side sees the same enthalpy. It differs from the donor cell's value **mainly because WENO reconstructs the face state across the contact**, not because of the Riemann solver's share, which was the reason given at first. In the accepted C2 runs (10 steps) the total difference is at most 0.21 of the donor value. The part that reconstruction does not explain, as a share of the same donor value, peaks at 2e-4 to 0.022, depending on the run. Unscored, same source.

## 1.5 Allowed settings by deck

**Allowed settings are named by deck.** R line 14: a setting that neither R nor V1's list names is refused until a test covers it, **except a setting that an agreed deck needs**. Version 2 has to name each one with its deck. These are the ones S allows.

| Setting | Decks that need it | S |
|---|---|---|
| `limiter: false` | straka, straka_single | allowed |
| `limiter: true` | C1-C4 contacts, counterflow column, small dry deck | allowed |
| `scale: false`, `shock: false` in weno5 | straka, straka_single | allowed |
| `scale: true`, `shock: true` in weno5 | C1-C4 contacts, counterflow column, small dry deck | allowed |
| reflecting x2 and x3 ends | straka, straka_single | allowed |
| periodic x2 and x3 ends | all others | allowed |
| several blocks in x2 (`nb2: 2`) | straka | allowed |
| several columns (nx2 > 1) | straka, straka_single, counterflow column (nx2 8), small dry deck | allowed |
| driver-filled x1 ends (`custom`) | C2 | allowed; bound in the draft rule, section 3 |
| `dynamics/acoustic-filter` | none of the decks; part of phase 1 in R line 15 | allowed, with its own test |
| density, pressure and temperature floors | every deck sets the first two | allowed (Sihe), with the record below; how they count is section 2b of R |
| `interp_order`, `tracer-precision` | none | allowed (Sihe); not in R |

**Three settings that were not examined before.** Unscored runs at S: a 0.65/0.05 contact, 24 cells, 60 s steps, 6 steps, all three rules.

| Setting | What the code does | Tested | Decision |
|---|---|---|---|
| floors | With the limiter on they act on cells and faces. In a cell, a temperature or dry-density floor adds energy or mass, but marks the step, which is then rejected and redone (density: read, not tested within a step) | Floors below the cell values: bitwise the same as the default. A temperature floor above them changes E + P by 2.0e-4 and 2.8e-4 (two cases) within the first step, and that step is rejected. A pressure floor within 0.1 % of the lowest cell also rejects the step | **allowed**, with the floor record |
| `interp_order` | Read by the cubed sphere's panel edges and by `conserve-axial-momentum`. Both are refused | 4 against 2: bitwise the same | **allowed** |
| `tracer-precision` | Acts only with FP32 and the perturbation form together, both refused. Scalars are refused too | `float32` against the default: bitwise the same | **allowed** |

**Known hole, shared with main: a pressure floor that acts only in stage 1 or 2 is not flagged.** The retry check tests only the end state against the pressure floor. If the floor acted earlier and is gone by then, the step is accepted. The next stage then used a pressure that does not match the stored energy. The transfers still conserve. main behaves the same way. F does not close the hole; it makes it visible, and a test at F shows such a step being accepted and recorded.

**The floor record (F).** Every block counts the interior cells that each floor or clamp changed in the state each stage left.

- **Where:** tables `floor_counts` (last attempt: input state and stages 1 to 3) and `floor_totals` (the run: accepted steps, and rejected attempts apart).
- **Log:** one line per attempt with a count, marked accepted or rejected. One line at the end of the run, also when it is "none".
- **Columns:** NaN set to zero; dry-density, temperature and species floors on the stored state (very small negative species in a column of their own; that split is the code's and plays no part in the rule); density, pressure and mass-fraction floors on the derived state; a cut user forcing; main's dry-gas clamp; and face floors if the deck counts them.
- It changes no state, no rejection and no time step.

**The rule for floors in scored runs is section 2b of R, and nothing else.** Source: [`rule-text-454.md`, lines 46-60](https://github.com/cshsgy/snapy/blob/de52119d9046167ed4037268eb00e288f2306d63/notes/454_net_flux_solve/rule-text-454.md?plain=1#L46-L60), cshsgy/snapy `de52119d9046167ed4037268eb00e288f2306d63`, file SHA-256 `bb8587753edca95cf55a03e05de2ce951f1d2655b14b76cf17f37a2cf16ab4ba`. Quoted word for word.

> ## 2b. Floors in scored runs (added 2026-12-26, after the floor record at jihenghu/snapy `5cacb63aaf05e6286e047749c2513ef6ba47ad68`; asked by Jiheng 1798318025; F1-F2 agreed by Xinyue 1798318237 and Jiheng 1798318332; F3 text from Jiheng 1798318332 with Xinyue's changes 1798318237 and details 1798318383)
>
> **F1** Every scored run, in every arm (design A key on, key off, and the comparison builds), runs with the floor record on and `dynamics/face-event-counts: true`. A build that cannot record floors has its runs listed as "floors not recorded", never as clean.
>
> **F2** A run in which any floor or clamp the record counts changed any cell in any stage of an accepted step is MARKED; a pressure floor that acts only in stage 1 or 2 marks the run the same way, because the step is still accepted, and face floors count the same way. A marked run is reported as "marked", a third category beside pass and fail, so that a floor hit and a wrong answer stay distinguishable. It stays in its table with its errors, the floor type, the cell counts and the stages; it is not dropped or replaced by a rerun with other settings, and a line that needs that run does not pass. Rejected attempts do not mark a run; their floor counts are reported with it.
>
> **F3** Round-off exemption. A floor change in an accepted step is exempt from F2 only if the record stores its size and all of the following hold, per floor type:
> - Per cell: the sum of the absolute changes over all stages of that accepted step, and over all floored partial densities of the cell when several species are floored, is at most 1e-13 of the scale.
> - Scale: for a partial density, the cell's total density before the floor; for pressure and for total density, the cell's own value before the floor. When the floor acted in several stages of the step, the scale is the smallest of those before-the-floor values. If the scale is zero, negative or not finite, there is no exemption.
> - Face floors: the same per-cell limit with the face's values: the face's total density for partial densities, the face's own pressure or total density for those floors; a species' own face value is never the scale. A build that floors mass fractions at faces (#455) converts the change to a partial density with the face's total density first. Face floors are left out of the run total, because a face value holds no mass.
> - Run total, per floor type: the sum of |change| x cell volume over all cells, stages and accepted steps (all species together for partial densities), divided by the initial domain mass for densities or by the initial sum of pressure x volume for pressure, is at most 1e-13 x the number of accepted steps. For partial densities this mostly follows from the per-cell limit and is a cross-check.
> - Reason for 1e-13: it is the K1/K2 per-step bar. It covers conservation only and does not bound the temperature errors of the closure lines.
> - Until every build in a comparison records the sizes, there is no exemption: any floor in an accepted step marks the run.
>
> Floors in the stages of a rejected attempt are recorded and reported with the run (F2) but enter neither the per-cell sum nor the run total. A marked run is scored and reported with its errors under "marked"; it is never a pass and is never counted as one.

**No exemption applies yet.** The prototype at F (`5cacb63aaf05e6286e047749c2513ef6ba47ad68`) records floor counts but not sizes, so any floor in an accepted step marks the run, in every arm. The size record is in progress: later commits on `canoe246-prototype`, up to `d330370dc3c2ca848ace1e50107629382195763c`, add sizes on CPU. They have not been checked against 2b here, and no comparison build with sizes is used here.

**In practice:** every result shows `floor_totals`, zeros included. If the driver does not call `finalize`, it must save `floor_totals` itself.

**Not in the record:** the limits on transfers, which act by design and have their own counters: the explicit species limiter, main's donor cap, and design A's limit with its short cells. Also the clamps inside the Riemann solver, which `face-event-counts` counts apart, and a floor applied while the run is being initialized.

**Comparison arms.** Main, #454 and #455 do not have the record. The smallest cover:

| Arm | Cover |
|---|---|
| main | (a) the prototype with the key off, bitwise equal to M in the eight decks; or (b) M plus the source part of F's commit, in a private build. Tested: applied to main it has no conflict, builds, gives the same bits as M in five of the eight decks, and passes the record's tests with the closure keys taken out of their deck |
| #454 (K) | the same patch in a private build. It applies without conflict as a three-way merge (`git apply --3way`), not as a plain patch; **not built** |
| #455 (chengcli/snapy `87728a7407cd13208ce37c7bf08054581dcb8bd6`) | the patch **conflicts** in three files (`meshblock.hpp`, `meshblock_advance.cpp`, `meshblock_redo.cpp`), because #455 has an older base. It needs a hand port |

Private builds of #454 and #455 with the record are being prepared; no result of them is used here. No branch of those was changed. A result from a patched build must name the base commit and F.

**A floor can also change a run before it starts.** It is applied to the starting state, so a floor above a cell value alters the run without a rejection. No deck here has such a floor.

**Where S is stricter than R and V1.** Each has a message and a refusal test. R line 14 asks for refusals of this kind, but its list does not name them. Sihe accepts them as named refusals:

- `const-gravity` present (grav1 may be 0) and along x1 only;
- weno5 only, vertical and horizontal;
- `flux-covariance` and `wb-wall-clamp` on;
- no `level-set-velocity`;
- x2 and x3 fluxes on;
- x2 and x3 ends periodic or reflecting;
- integrator rk3 only;
- constant heat capacities only (no nasa9, no H2 table);
- no chemistry.

**R's two refusals after setup.** A CUDA block and a user stage forcing can be attached after setup. They are refused at the first solve. The CUDA one has no test on a CPU build.

**CANOE-176.** I have not read the Jira entry, so this rests on Cheng's public wording for #454's key, at [#454](https://github.com/chengcli/snapy/pull/454#issuecomment-7959985951): "For every condition known at setup, setup stops with an error that names the key and the condition that failed", with a test for each refusal; "Only two cases are skipped silently, because there is nothing to correct: a gas with no species, and a block with one x1 cell." R line 12 is stricter for design A: closure off is refused in those two cases as well. S follows R. That the ruling also applies to this key is our extension of it, and the TEST ONLY call that turns the closure off is our own proposal: the public wording does not mention such a call. Cheng can object to either.

### Decks for C5 with the key on

| Deck | Change | State at S |
|---|---|---|
| `examples/straka_single.yaml` | ideal-moist with one dry species, HLLC, scheme 1 | loads and runs 20 steps, `donor` and `recon` |
| `examples/straka.yaml` | the same, and no scalar block | needs two processes; **not started yet** |
| uniform counterflow column | deck of K `tests/test_vic_counterflow.py`, #454's key left out, vapour made uniform in the driver | not started yet |
| **small dry deck**, below | - | loads and runs 20 steps, `donor` and `recon` |

**The small dry deck (R line 32 asks version 2 to name it).** M `examples/jupiter_crm_dry.yaml` with only these changes:

- `cells: {nx1: 60, nx2: 24, nx3: 1}`, same bounds. That is 5 km by 100 km cells;
- `nb2: 1`, `nb3: 1`;
- `outputs` reduced;
- for the key-on arm: `vic-net-flux`, `consistent-temperature: true` and `consistent-temperature-umin: 0` in `reconstruct/vertical`.

It keeps grav1 -22, the limiter, `scale` and `shock`, and cfl 0.45. The step is about 25 s. It has one dry gas and no vapour. The key-off comparison at S already uses it. The two C5 arms with the key on were **not** compared; that is a scored check. *The size and the step are my proposal:* O9.

## 1.6 Cloud support

**No cloud code exists. None is written until the contact runs are done and Cheng confirms (O6).** Cheng's provisional yes covers only this deck: Cartesian, FP64, one condensate, no settling.

- Case: the Cartesian strip of L, 100 layers by 48 cells, one condensate, no settling. Scored: 1200 s steps, hours 96 to 120, cloud mass within 2 % of the same build's own small-step run, three seeds.
- Tianhao's scored runs (L, A9): main is +6.72, +3.85 and +4.89 %, so it fails on every seed. Tianhao's test build (version 2) is -1.29, -1.10 and -1.43 %, so it passes on every seed. The case stays in.
- Cheng's provisional condition was that main fails and the test build passes. It is met.
- **The test build's pass does not count for design A.** If design A gets clouds it has to pass the same target itself.
- Scope if confirmed: one condensate from the saturation adjustment, Cartesian, FP64, no settling. Every other condensate path stays refused.
- To write: the condensate as one more gas with gas constant 0; its energy offset; its share in the limit; a test of the closure at a moving cloud edge. None of this has been run.
- **This case is not #496.** #496 is a cubed sphere with scheme 9, FP32 and CUDA, and stays open. A pass here does not show that #496 is fixed.

## 1.7 Phases

| Phase | Allows | Scored |
|---|---|---|
| **1** | Cartesian, FP64 total state, scheme 1, vapours, one block in x1, CPU, eager; the filter | C1-C5, C7, K1, K2 |
| **2** | CUDA; one condensate, if confirmed | C6, CUDA contacts, timing repeat, the cloud case |
| later | the rest of 1.2 | - |

## 1.8 Who does what

| Work | Who |
|---|---|
| Code, cost, this plan and the draft rule | Jiheng |
| Check of the closure and the conservation lines | Sihe |
| Contacts on CPU | Xinyue |
| Contacts and the timing repeat on CUDA, phase 2 | Zoey |
| Cloud case | Tianhao |
| Scoring C5, K1 and K2 | **open, O1** |

---

# 2. Open choices

Nothing in these tables is agreed. "Proposal" is mine.

**Xi decides**

| | Choice | Proposal |
|---|---|---|
| **O1** | Who scores C5, K1 and K2 | not me, since I wrote the solve. Sihe could take K1 and K2, Xinyue C5. Neither has been asked |
| **O16** | Cloud case: "settled" criterion, two halvings below 0.5 % each | keep |
| **O17** | Cloud case: must the test build reduce the rise on every seed, or on average | every seed. The present result is the same either way |
| **O18** | #496's Jupiter threshold (7.79 +- 1 %, and 7.779) | outside the prototype; it holds up nothing here |

**Cheng decides**

| | Choice | Proposal |
|---|---|---|
| **O5** | Final face rule | D stays provisional until the #454 note is out |
| **O6** | Cloud support in design A | confirm the narrow scope of 1.6 after the contact runs |
| **O7** | Date of the #454 note | **proposed:** three working days after the last phase 1 score (C1 to C5, C7, K1, K2) is posted. No calendar date before that |
| **O11** | Cost limits other than C7 | full stage <= 1.25 times today; key off within the noise of two copies of one program |

**Sihe and Xinyue decide, with the whole rule**

| | Choice | Proposal |
|---|---|---|
| **O2** | The whole rule, before any scored run | the draft rule together with R |
| **O8** | Zero faces with two opposing gas transfers, and how they are counted | keep the requirement unchanged, as Cheng provisionally does; count as in the draft rule, section 4 |
| **O13** | Where S is stricter than R (1.5) | keep as named refusals. Sihe accepts them; open for Xinyue |

**Others**

| | Choice | Proposal | Decides |
|---|---|---|---|
| **O9** | Size and step of the small dry deck | 60 x 24 cells, step about 25 s (1.5) | Sihe |
| **O10** | Ratify L9 | before it is scored; until then reported only | three in agreement, or Cheng |
| **O14** | Donor sides that do not settle in 29 passes | keep the last solution, count, report (N, section 2, point 5). 12f lists this text as read but does not name it as agreed | Sihe |
| **O21** | Set-up of the CUDA timing repeat | the draft rule, section 8 | Zoey and Sihe |
| **O22** | R does not yet hold two agreed points: K1 on closed columns only, and one cell per step for C2's ends | Sihe adds them to R in one commit before the rule is fixed | Sihe |

Settled, numbers not reused: O3 (equations, v_t,f), O4 (one cell per step), O12 (floors, `interp_order`, `tracer-precision`), O15 (K1 on closed columns; R still has to say it, O22), O19 (floors: section 2b of R, agreed as text by Sihe, Xinyue and me). O20 is dropped: the size record replaces it.

# 3. Not checked

- C2 over its full 2200 s; C3; C4; C7; K1's vertical momentum. None has been run in snapy as the rule asks.
- `straka.yaml` with the key on, and the uniform counterflow column.
- The closure on straka as shipped (ideal-gas, LMARS), which C5 asks for with the key off.
- T3, T4, T5, L3 to L9 and H8 in snapy.
- Anything else on CUDA.
- Condensates with the closure or the solve.
- The text of CANOE-176 in Jira.
- The floor record on CUDA, in graph capture and with several processes.
- The v_t,f error with density or temperature contrasts, gravity, the filter or several columns, and C2 beyond 10 steps.
- The prototype's own solve in the sheared-profile test at 1.0 and 1.333 cells per step.
- How large the changes behind the floor counts are: the record at F holds counts only. The later size record is not checked here.
