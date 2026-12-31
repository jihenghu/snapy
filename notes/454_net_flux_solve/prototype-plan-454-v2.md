# Snapy prototype of design A: code plan, version 2

> **DRAFT. NOT AGREED.** The solve exists, on CPU only. **Scored so far:** T3 of H2 passes on rule D (driver at jihenghu/snapy `5a7ba4cac2034e7cd00c24aedca021a33e1c92b8`). **C1 to C4 passed**, each scored once (record: `notes/454_net_flux_solve/combined-note-454.md`, section 1, at jihenghu/snapy `a3cd660deaa3bf812a95a738682074d9da39fdcc`). C5, scored at jihenghu/snapy `04253071dc96c288b1d8708df6e1c89e68d34127`, is **not passed**: 31 of 31 scored comparisons are bitwise equal, 29 pass, and 2 are marked, both on `fp32_chemistry`, because the species clamp acted (Xinyue 1798468692, Cheng 1798468824). **L4 passes and is confirmed:** scored once, with `notes/454_l356_test_only/t/l4.py` at jihenghu/snapy `d6460ef0991282e9a47c65497031421dff46ac89`, on the L3 results at `51262352d4e4e4bc5b4c4409e92256f066291e05`. All 4 scored (limit-on) runs pass; the largest relative change in them is 5.879633e-16, in E + P, against the limit of 1e-12. Sihe's rerun gives the same verdict (Slack 1798496816). Output: `notes/454_l356_results/l4-judge-output-454.txt` at `df8aae1845c5622d63ec0d2fd37fb83c03aa7ee9`. The final script, at `20506e6c064445d3f9c37c489f09ecacaf2e383f`, prints the same output on Python 3.11.13; that is a check, not a score. L3 is met, and L5 and L6 passed, judged with rule D only; the judge output is `notes/454_l356_results/l356-judge-output-454.md` at jihenghu/snapy `7cf4f02050bfab0641fe7732192e11f34afc2699`. **K1 and K2: every row scored so far in phase 1 passes; neither line is called passed as a whole**, because it is still open whether C6 counts for them, and the open ends of K1 belong to phase 2 (draft rule, section 2). On the 24 key-on C5 runs, scored once, 102 of 102 scored rows of K1 without vertical momentum and of K2 pass, 34 for each of D, P and B. K2 has one case there, with uniform vapour, and the net-flux limit cut nothing. Output: `notes/454_phase1_c5/k1k2-scored-454.txt` at XinyueWang05/snapy `224fa71e1f04681171ae43a60c25ee580e00acb8`. Scored later, with rule D, under the draft rule at jihenghu/snapy `25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d`: 158 of 158 scored rows of K1 and K2 pass on C2 to C4 (XinyueWang05/snapy `969651be6983241462ca6bc5efd51edfd063a20f`), and 8 of 8 scored rows of K1's vertical momentum pass on C5 (XinyueWang05/snapy `dc89e2ab7a2096d3165786d9317f3a482c31e375`). C5 itself stays not passed. The draft pass/fail rule is the file next to this one, [`rule-draft-454-v2.md`](rule-draft-454-v2.md). Sihe, Xinyue and I have agreed to the whole of Sihe's rule file R, but not yet to the rule in this version 2. **A line is scored only after its texts are confirmed by Sihe, Xinyue and me; the rule as a whole is still not agreed.** #454 stays on hold.
>
> **Open choices, by who decides** (section 2 has the proposals):
>
> - **Sihe and Xinyue:** O2. Both still have to confirm this commit.
> - **Ruled by Cheng, no longer open** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), Done): O5, O6, O7, O11 and O24 (section 2 of the plan)
>
> **State of the agreement:** Sihe and Xinyue have each read both files in full at `73ad89c81e5656987d78091b051bc6818a88644f`. Sihe says yes once the H8 limit and the note on C3's growth guard are in (1798331025.097869, 1798331040.510599). Xinyue says yes once Xinyue's changes are in (1798331375.170129); Sihe and I agree to those changes (1798331440.651059). The text on H8's runs and its reference build (K) is agreed by all three (Sihe 1798333698.736789, Xinyue 1798333719.501179). All of them are in this version. O31, O32, O33, O34, O35, O28, the C5 readings and Xinyue's two texts on an early end and on whose verdict counts are now agreed; the posts are in section 2 of the plan. Xinyue's texts 1 and 2 on K1's vertical momentum (1798334702.850659, copied in 1798337232.220939) are now in the draft rule, section 2, word for word, with the later O32 text as the rule for a "not determined" step. O5, O6, O7, O11 and O24 are ruled by Cheng ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), Done). Sihe, Xinyue and I have all confirmed K1's vertical-momentum row (last condition lifted in 1798621902.345479); it was then scored under the draft rule at `25cd9e3b964c1ebb8a9c85e58509c0bac6cbd71d`, and all its scored rows pass (line 3). Sihe confirmed the previous version, `74d2ebd669284aee9336292ca73384d810b3fbae` (1798335912). Xinyue has read it and asked for text changes only. **A line is scored only after its texts are confirmed by Sihe, Xinyue and me; the rule as a whole is still not agreed.** Sihe and Xinyue still have to confirm this commit.
>
> **Date of the #454 note (O7), ruled by Cheng** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250); text of 1798334333.423599): three working days after the last phase 1 score is posted. So the note could come out before the phase 2 cloud and CUDA results (Cheng, 1798334531.316969).
>
> **Tests:** full CPU suite on a clean CPU build of jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`: 364 tests registered, 328 passed, 0 failed, 27 skipped (26 need CUDA, 1 needs MPS), 9 disabled (CUDA). CUDA and graph capture are not covered.

> **Warning:** the column scripts, `PART2.md` and the records beside this plan are the uncorrected versions, with the scale error (1.3). Do not run or quote them. The corrected ones are at jihenghu/snapy `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`; the current text of `PART2.md` is N. Two files are the same in the corrected commit: `clos.py` and `rule_k/cases.py`. Both load `two.py`, which is not.

**What Sihe has agreed to. These points only, and by reading; not the plan and not the draft rule next to it. R itself is agreed as a whole, see the last row:**

| Point | Where |
|---|---|
| The tangential equations and the pressure row, also compared with the code at S | [section 12f](https://github.com/cshsgy/snapy/blob/876961ab5c068ad03427c500e5fb8245ab21729e/notes/454-part2-check.md?plain=1#L155), cshsgy/snapy `876961ab5c068ad03427c500e5fb8245ab21729e` |
| `H_f = G_A/A` as an accuracy assumption of phase 1 | 12f |
| The v_t,f paragraph of N (1.4) | 12f |
| One cell per step as the bound of the limit for flow through the ends; a limit that counts the inflow is parked | study thread, post 1798315410 |
| Floors, `interp_order` and `tracer-precision` allowed, **if** this plan states the pressure-floor hole and every scored run records the floors (1.5) | the same post |
| The floor rule, section 2b of R, as text, with the later edits. Xinyue and I agree to it too | [R, lines 47-66](https://github.com/cshsgy/snapy/blob/1c5baffb5b4365cf1d99574cc988b9d203dfab9d/notes/454_net_flux_solve/rule-text-454.md?plain=1#L47-L66) |
| K1 on closed columns only in phase 1 | the same post; now R line 43 |
| **The whole of R, agreed by all three: Sihe, Xinyue and me.** This is agreement to the rule file, not yet to the rule in this version 2 | cshsgy/snapy `272b87be6bb6137ce28731823648c3c8c08a05b5`, file SHA-256 `34d7552c402de9d0167482e6bc08432b485794766e6867067e00824d8f0f3f67`; since then only lines 3 and 74 have changed, agreed by all three, at `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`, file SHA-256 `ed66fd7f91e828263d67a76ff4acfc7d850ab6666acf07d1e6873aa0f237e152` |

12f does not check the measured figures, the derivation of the 1.4 bound, the set-up of those runs or their results file. The study thread is not public; posts are cited by their Slack time, as in R.

## Changed since version 1

Version 1 is `prototype-plan-454.md` at jihenghu/snapy `7caec00197de8826897402403c67f0833447da85` (file SHA-256 `a4c2ead3f2424db6558f657e5e44ab617f20a6d90c6067e8df8b9896f6e3e027`). It stays in the branch unchanged.

- The scale error is corrected, and the solve uses the corrected equations (1.3).
- The closure port and the solve are written (1.1, 1.2). The first version's "smallest first step" and its per-piece plan are done and left out.
- The rule has its own file. Sihe's closure and conservation lines (R) replace the placeholders there. **R itself is not edited here.**
- **Line 323 of version 1 had a gap.** It said that the matching deck "with the key off must still load". With only the design A key off, the deck still has the closure on with `implicit-scheme: 1`, and that is refused. Corrected in section 7 of the draft rule.
- The Jupiter case of #496 cannot be run by the prototype. A small Cartesian cloud case takes its place in phase 2 (1.6). The pass line for #496 itself, set by Xi, is recorded there too.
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
| **G** | jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` | F plus the sizes of the floor changes, branch `canoe246-prototype` |
| **N** | jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d` | design text `PART2.md`, branch `pr454-net-flux-solve` |
| **R** | cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d` | Sihe's rule text [`rule-text-454.md`](https://github.com/cshsgy/snapy/blob/1c5baffb5b4365cf1d99574cc988b9d203dfab9d/notes/454_net_flux_solve/rule-text-454.md), file SHA-256 `ed66fd7f91e828263d67a76ff4acfc7d850ab6666acf07d1e6873aa0f237e152`. C5 was scored under `272b87be6bb6137ce28731823648c3c8c08a05b5` (file SHA-256 `34d7552c402de9d0167482e6bc08432b485794766e6867067e00824d8f0f3f67`); only lines 3 and 74 have changed since then. R changes only by a reply in the thread and a new commit there; the texts of a line do not change after that line's first scored run. The copy next to this file is older and has no section 2b |
| **L** | jihenghu/snapy `ba5217f8a0009f759ac1fc84c283b13d5b5582be` | `CLOUD-CASE.md`, file SHA-256 `460ad2ced256b7373c22817f4822ccc1959e05918c68922c20d3aadaba5bd370` |
| **K** | chengcli/snapy `b495250d46ffa780a8ea830daa4243a84991971e` | head of #454 |
| **V1** | jihenghu/snapy `7caec00197de8826897402403c67f0833447da85` | plan version 1 |

Files at N, R and V1 are in `notes/454_net_flux_solve/`; `CLOUD-CASE.md` at L is in its folder `cloud_case/`.

---

**Which commit the evidence is from.** Everything below was measured **at S** unless it says F. That includes Sihe's own check of the build, the dense-solve comparison, the flow through the ends, C2's rejection, the 3.3-cell failure, and the v_t,f and H_f figures. F adds only the floor record. With the key off, eight decks are bitwise equal to M; with the key on or off, 24 more runs (984 saved arrays: every stage, the time step and each accept or reject answer) are bitwise equal to S. **The results at S carry over to F only through that bitwise comparison;** they were not rerun at F, except for the suite and the tests in 1.1. The five commits from F to G add to the floor record and leave the file of the design A solve (`vic_net_flux_impl.h`) unchanged; the results carry over to G the same way (checks at G, 1.1). **Scored runs use G or later,** because F has counts only.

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

**Checks at G (CPU, FP64, nothing scored):**

- `tests/test_floor_record.py`: 29 tests pass. The two for the combined sum per cell fail on G's parent. 7 more tests in C++ pass.
- States, time steps and accept or reject answers are bitwise equal along the chain F, `d330370dc3c2ca848ace1e50107629382195763c`, `7c08e56f08a496d8e47a64b53aaddb4034ce3960`, G. The last two links are 12 short decks each, key off and on.
- CPU suite: 321 passed, 28 skipped, 8 disabled, **2 failed**. Both failures were a test's list of allowed FP64 buffers that lacked the two new names; with the names added both pass. **The whole suite was then rerun on a clean CPU build of G:** 364 tests registered, 328 passed, 0 failed, 27 skipped (26 need CUDA, 1 needs MPS), 9 disabled (CUDA). CUDA and graph capture are not covered.

**Key:** `integration/vic-net-flux: off | donor | flux-recon | recon`, off by default.

| Value | Rule | Ordinary faces | Reversed and near-zero faces | Status |
|---|---|---|---|---|
| `donor` | D | the explicit flux's own | donor cell | the working rule until the #454 note (O5, ruled by Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250)) |
| `flux-recon` | P | the explicit flux's own | reconstructed face state | tested in the column model, not chosen |
| `recon` | B | reconstructed face state | the same | tested in the column model, not chosen |

Rule K is withdrawn and not in the code.

## 1.2 Parts of the solve still missing in snapy

All of these are refused with a message, none runs silently.

| Missing | Phase |
|---|---|
| CUDA kernel | 2 |
| Condensates | 2, after the contact runs (O6): 1.6 |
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
- No test changed its result as a whole. Single cases did: rule B misses limit 6 in 14 of 38 cases instead of 13, and limit 3 in 9 cases instead of 10; two of rule D's four limit 2 misses are different contacts, and rule P has the same change; and the smooth-profile test S2 has 9 misses instead of 11, still not passed. Of the two S2 misses that went away, one now just passes and the other is "not resolved", which is not a pass. In S1, 6 pairs are "not resolved" instead of 3; it still has no miss. Column-model runs behind the old counts: for limits 2, 3 and 6 the records at jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9`, for S1 and S2 the gate 0 test at `976f10af5bddff72af72983d7ad758aa8bd7b9d0`; behind the new counts: the reruns at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`. Files, driver versions and every changed case: [scale-error-cases-454.md](scale-error-cases-454.md).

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
| `limiter: false` | straka, straka_single; L3 and L6 of the draft rule, section 6 (agreed: Sihe 1798460334, Xinyue 1798460187, and me) | allowed |
| `limiter: true` | C1-C4 contacts, counterflow column, small dry deck; T3 (H2) of the draft rule, section 6; L5 of the draft rule, section 6, with its five tests, T1 to T5, `true` in both arms, because L5 repeats each test with the limiter setting it was run with, and the recorded runs used `true` (`tests/test_vic_counterflow.py:33` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`; agreed: Sihe 1798470213, Xinyue, and me). In L5 the closure is on at gate 0 in both arms of all five tests, because design A refuses to run without it. The recorded values quoted for T1 and T2 (2e-5 and 6.2e-4 K) were run with the closure off, and T3 at g = 0 with gate 0.01, so new and recorded values cannot be compared directly. L5 compares only its own two arms, so it uses no recorded value; L9 of the draft rule, section 6 (proposed by Xinyue; Sihe's final yes 1798461567.395899) | allowed |
| `scale: false`, `shock: false` in weno5 | straka, straka_single | allowed |
| `scale: true`, `shock: true` in weno5 | C1-C4 contacts, counterflow column, small dry deck; T3 (H2) of the draft rule, section 6; L3, L5 and L6 of the draft rule, section 6, L5 with its five tests, T1 to T5 | allowed |
| reflecting x2 and x3 ends | straka, straka_single | allowed |
| periodic x2 and x3 ends | all others | allowed |
| several blocks in x2 (`nb2: 2`) | straka | allowed |
| several columns (nx2 > 1) | straka, straka_single, counterflow column (nx2 8), small dry deck; T2, T3 (in H2 only), T5 and L3 (L4 uses the same runs) of the draft rule, section 6, 8 columns each; C7's 2-D slab, 64 columns<br>**L4, what is compared** (accepted: Sihe 1798484299.577889, Xinyue 1798484560.011119): L4 has no runs of its own. It checks L3's limit-on runs for total mass, each gas (H2, He, H2O) and the energy E + P; limit-off runs are printed for information only.<br>`E = sum_ij V u4_ij`<br>`P = sum_ij V [ rho_ij G z_i + G (h^2/12) s_ij ]`<br>The sums run over all interior cells: layer i = 1 to n from the bottom up, column j; no ghost cells. V is the cell volume, the same in every cell, so a common factor changes nothing. u4 is the stored total energy per volume (`hydro_u[4]`: internal plus kinetic, no potential energy). rho is the total density, the sum of all gases, H2 included. G = abs(g1), where g1 is `grav1`, negative downwards; so the slope term is `-g1 (h^2/12) s`, with a plus sign in front of G. h is the layer thickness, the same in every layer. z_i = (i - 1/2) h is the height of the cell centre, not of a face, above the lower wall, where z = 0. s_ij is the slope of rho with height, in each column on its own:<br>`s_i = (rho_(i+1) - rho_(i-1)) / (2h)` for i = 2 to n - 1<br>`s_1 = (-3 rho_1 + 4 rho_2 - rho_3) / (2h)`<br>`s_n = (3 rho_n - 4 rho_(n-1) + rho_(n-2)) / (2h)`<br>With g1 = 0, P is 0 and E alone is checked; L3 has g1 = -10 m/s2. **Limit:** after every accepted step k, `abs(Q_k - Q_0) / abs(Q_0) <= 1e-12` for each Q: total mass, each gas, and E + P. Q_0 is the value in the start state of the same run, before its first step; it is not the value of the previous step. P is computed in the same way in Q_k and Q_0. The divisor is the start value itself, for the energy E_0 + P_0 with z = 0 at the lower wall (accepted; the recorded column-model runs divide in the same way, `notes/454_net_flux_solve/rule_k/filt2d.py:17` and `two.py:203` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`). An L3 run that stops before its planned end does not pass L4; its accepted steps are still compared with the start state and printed. An L3 run where a floor acted in an accepted step is marked and does not pass L4; its values are still printed. A round-off repair is excepted only once a reviewer has checked its recorded sizes against F3 and posted the result as a comment on PR #454, naming the run and the full SHA of the results commit. Until then the run is marked and does not pass. The L4 script does not make this check, so it never passes such a run on its own. The ends are closed (x1 reflecting, x2 and x3 periodic: `notes/454_l356_test_only/t/ltest.py:52`, `l3.py:17` at jihenghu/snapy `4a2f5eee829e6dddf3db35f4ab749259ba71cf02`), so there is no export term. P is that of K1: R line 43 at cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`, scored with `notes/454_phase1_c5/score_k1k2.py:88-96` and `:231-234` at XinyueWang05/snapy `187566f5953b934e8e89a3cb468f86158ab63be0`. R does not state the height or the slope formula; they are from that script and `src/hydro/gravity_work.hpp:58` and `:90-118` at jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` | allowed |
| driver-filled x1 ends (`custom`) | C2, T5 | allowed; bound in the draft rule, section 3. T5 is the lasting wind, whose ends are driver-filled faces (`notes/454_net_flux_solve/STAGE4.md:59` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`) |
| `dynamics/acoustic-filter` | T2, L3 and L6 of the draft rule, section 6, with the design A key on (L3 and L6 agreed: Sihe 1798460334, Xinyue 1798460187, and me; in the one-column case of L6 it is off, key absent or false, O36). Otherwise on only in C5's key-off repeat; off or absent in every other scored run of C1-C7, K1 and K2 (R lines 15, 16 and 30). T3 on 8 columns in H2, design A key on: g = -0.001 and -10 only, configured `cfl: 1.2`, step 1.25 s set by the driver (actual acoustic CFL 1.09), limit 0.3 K, x2 cells 1500 m wide (chosen to keep T2's and L3's ratio of width to step; no note gives it). g = 0 is not in H2, because the filter requires negative gravity. The noise and the unscored repeat after a miss or an early stop are in the draft rule, section 6, line 210 | allowed, with its own test |
| density, pressure and temperature floors | every deck sets the first two | allowed (Sihe), with the record below; how they count is section 2b of R |
| `interp_order`, `tracer-precision` | none | allowed (Sihe); not in R |

**Three settings that were not examined before.** Unscored runs at S: a 0.65/0.05 contact, 24 cells, 60 s steps, 6 steps, all three rules.

| Setting | What the code does | Tested | Decision |
|---|---|---|---|
| floors | With the limiter on they act on cells and faces. In a cell, a temperature or dry-density floor adds energy or mass, but marks the step, which is then rejected and redone (density: read, not tested within a step) | Floors below the cell values: bitwise the same as the default. A temperature floor above them changes E + P by 2.0e-4 and 2.8e-4 (two cases) within the first step, and that step is rejected. A pressure floor within 0.1 % of the lowest cell also rejects the step | **allowed**, with the floor record |
| `interp_order` | Read by the cubed sphere's panel edges and by `conserve-axial-momentum`. Both are refused | 4 against 2: bitwise the same | **allowed** |
| `tracer-precision` | Acts only with FP32 and the perturbation form together, both refused. Scalars are refused too | `float32` against the default: bitwise the same | **allowed** |

**Known hole, shared with main: a pressure floor that acts only in stage 1 or 2 is not flagged.** The retry check tests only the end state against the pressure floor. If the floor acted earlier and is gone by then, the step is accepted. The next stage then used a pressure that does not match the stored energy. The transfers still conserve. main behaves the same way. F does not close the hole; it makes it visible, and a test at F shows such a step being accepted and recorded.

**The floor record (F, sizes at G).** Every block counts the interior cells that each floor or clamp changed in the state each stage left.

- **Where:** tables `floor_counts` (last attempt: input state and stages 1 to 3) and `floor_totals` (the run: accepted steps, and rejected attempts apart).
- **Log:** one line per attempt with a count, marked accepted or rejected. One line at the end of the run, also when it is "none".
- **Columns:** NaN set to zero; dry-density, temperature and species floors on the stored state (very small negative species in a column of their own; that split is the code's and plays no part in the rule); density, pressure and mass-fraction floors on the derived state; a cut user forcing; main's dry-gas clamp; and face floors if the deck counts them.
- **Added up to G:** `species_clamp`, the species part of #488's donor clamp, as a column; the size of every change; and the sums F3 needs, in `floor_steps`, `floor_partial` and `floor_amounts` and their run totals ([user guide at G](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/docs/user_guide/execution.rst?plain=1#L186)). Numbers are per block and start again at a restart: add them over blocks and restarts before dividing.
- It changes no state, no rejection and no time step.

**The rule for floors in scored runs is section 2b of R, and nothing else.** Source: [`rule-text-454.md`, lines 47-66](https://github.com/cshsgy/snapy/blob/1c5baffb5b4365cf1d99574cc988b9d203dfab9d/notes/454_net_flux_solve/rule-text-454.md?plain=1#L47-L66), cshsgy/snapy `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`, file SHA-256 `ed66fd7f91e828263d67a76ff4acfc7d850ab6666acf07d1e6873aa0f237e152`. Quoted word for word.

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
- The base is exempt because it has nothing to record, not because it refuses the key: by reading, Q, M, the prototype, #454 and #455 all accept it.
- On CPU FP64 the key changed no result: 2,324 state arrays compared on straka, straka_single, `jupiter_crm_dry` and the counterflow column, 0 differ (unscored, at `d330370dc3c2ca848ace1e50107629382195763c`, rule D and key off). No face floor acted in those decks; in three small extra cases floors acted and 0 of 272 arrays differ.
- **Condition for CUDA:** this comparison is repeated on CUDA before any scored CUDA run that uses the key.

**Runs on plain main (M) or on the base (Q).** By reading, both accept the key, but neither has a floor record. R line 49 exempts only "the C5 base". It lists the runs of any other build without a record as "floors not recorded", and "a line that needs such a run does not pass".

| Run | Build | How R line 49 applies |
|---|---|---|
| C5, both keys off, filter off and on (R line 30) | Q against the prototype | Q is exempt and is not judged on floors. The prototype records floors and sets the key |
| C5, closure on, key off (R line 32) | Q against the prototype | the same |
| C1 reference values (R line 17) | Q | not a scored run; R line 17 says it needs no floor record |
| C1, the scored run (R line 21) | R does not name the build | On the prototype, line 49 is met. On Q or M it is not: the exemption is for C5 only, so C1 could not pass. The prototype with the design A key off (O23, settled: Sihe 1798331040.510599, Xinyue 1798331375.170129) |
| K1 with the key off (R line 43) | "measures main" | reported only, so line 49 does not bind it. On plain M, state "floors not recorded" beside it |
| Contact comparison arm on main (table below) | M, or one of its covers | Plain M cannot meet line 49. Covers (a) and (b) can. No scored run on plain main; this arm is cover (a), the prototype at G with the key off. Settled for the contacts (O24: Sihe 1798331040.510599, Xinyue 1798331375.170129) |
| Cost, "key off against main" (draft rule, section 8) | M itself, with the size record added in a private build. The prototype with the key off cannot stand in for main here | **Ruled by Cheng** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), O24): a private build of main plus the size record. Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used. It has no SHA yet. The limit, within noise, is firm (O11). R does not say whether a timing against main is a scored run |
| Cloud case on main, phase 2 (1.6) | M | The runs that exist follow the rule in L, which is older than section 2b. **Ruled by Cheng** ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), O24): a repeat uses the same private build as the cost check (O24) |

No other scored run of phase 1 in R is planned on M or Q: C2, C3, C4, C7 and K2 use the prototype.

**Main rows of C2 to C4.** Most main rows (design A key off) of C2 to C4 may read "rejected at step n": in unscored trials of 3 steps each at ea348c8f361ed8f6e0d2f4d9991bcb0a58be7294, 16 of the 18 main runs were rejected within three steps. In the phase 1 runs it was 16 of 18 again (`notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md`, lines 231-246, at XinyueWang05/snapy `f6205a437824dcf3fa4bb5bab64082609f73c804`). The Q7 wall-pressure formula covers only design A with its key on, so K1's vertical-momentum row reads "not run" for the main rows (key off) of C2 to C4, whether or not they are rejected. With the key on, the formula and the rule for "not determined" steps are agreed (draft rule, section 2).

**Files on the wall-pressure formula, beside this plan:** [`Q7-wall-term.md`](Q7-wall-term.md) (SHA-256 `20ba636eb8f7f81e4a0d8f85ab56b994c414f73b97e200766dcc92caa5038e00`), [`TOLERANCE.md`](TOLERANCE.md) (`fb60b8f7ba45c42d08e4c40bd1d254d94dd4dafa87780f8607bfa9ac1aafecb6`) and [`Q7-test-and-source-lines.md`](Q7-test-and-source-lines.md) (`0ebb48c22a5275b327f7cc093a89bb334ecd39618f386a47fc87891ac8ea0aa9`). They are unchanged records from before the agreement. **The agreed texts in the draft rule take precedence over older wording in these files,** for example on T, on which entries of `net_flux_stats` count, and on what is still proposed. The test column in them has g = -5 m/s2, 5 steps of 20 s and three stages per step.

**Sizes are recorded, so F3 can be applied, on CPU only.** The prototype at G records the size of each floor change and the sums that F3 asks for: per cell or face side over a step, all floored partial densities of a cell together, and the run total. The private #454 and #455 builds below record them too. The prototype's record was compared with F3 point by point, by reading and by tests; #455's sum for faces with line 56. #454 carries the prototype's record. Still no exemption: on CUDA, where the per-cell sums are printed as "not recorded"; on plain M or Q; for a temperature floor, `nan`, `forcing`, `dry_clamp` and `species_clamp`; and for the prototype's run in C5, where F3 does not apply (R line 49).

**In practice:** every result shows `floor_totals`, zeros included. If the driver does not call `finalize`, it must save `floor_totals` itself.

**Not in the record:** the limits on transfers, which act by design and have their own counters: the explicit species limiter, and design A's limit with its short cells. Main's donor clamp in the column solve **is** in the record, as `dry_clamp` and `species_clamp`; design A's solve does not reach it. Also the clamps inside the Riemann solver, which `face-event-counts` counts apart, and a floor applied while the run is being initialized.

**Comparison arms.** Main, #454 and #455 as published do not have the record. The builds that have it:

| Arm | Cover |
|---|---|
| main | (a) the prototype at G with the key off. F is bitwise equal to M in eight decks, and G to F as stated in 1.1. Or (b) M plus the record in a private build: tested with F's counts only, **not built with sizes**. Sihe takes (a) (1798331040.510599). (b) counts only if it is rebuilt with sizes, and is then named "M plus the record". Settled for the contacts (O24). For the cost check "key off against main", (a) cannot stand in for main; that needs (b), rebuilt with sizes. Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used (O24) |
| #454 (K) | K's record build: private build, local commit `8051a9681933655c531c929baeeb21414026ce24` on K, **not pushed**. With #454's key off and on, 12 short decks are bitwise equal to K without the record. Record tests: 29 pass with the key off; 28 with it on, with one test left out and one threshold lowered from 1e-6 to 1e-7 |
| #455 (chengcli/snapy `87728a7407cd13208ce37c7bf08054581dcb8bd6`) | private merge onto M, local commit `5d322f5fd887209e14c9f9ee9412bb693874ae1d`, plus the record, local commit `4624eb469bf6e006541d7acd4fd51a8743401916`, **not pushed**. Its results are labelled "#455 merged onto main", not as the PR head. With #455's option off and on, 12 short decks are bitwise equal to the merge without the record; with the option off the merge equals M. Record tests: 29 pass in both. **Usable with the filter off only:** with it on, #455 cancels a second time in #480's extra column solve |

All builds use kintera 2.7.8. These checks are unscored, CPU FP64. CUDA and graph capture are untested in the private builds, and the full suite was not run on the #455 build. No branch of #454 or #455 was changed. A result from a patched build names the base commit and the record commit.

**How line 56 of R is recorded.** The #455 build adds `face_species`, `face_fraction` and `face_fraction_roundoff` per side of a face, as line 56 asks. Four details that the text does not spell out (**O28**, agreed: Sihe 1798331040.510599, Xinyue 1798334862.416889, and me):

1. The divisor is the smallest density over the stages in which one of the three acted, as line 55 does for cells.
2. Only changes of the listed species are counted, not the matching change of the implied H2.
3. `face_species` is also recorded on one ghost face beyond the column's outer end, in all three builds. By reading, this can only refuse an exemption, never grant one.
4. `face_fraction` reported on its own still uses the density after the density floor. The 1e-13 limit applies to the combined sum, which uses the density before it.

`face_species` is multiplied by the face density exactly once. Checked numerically for vertical faces in FP64 without gravity, 40 random columns in each of two wind settings, option on and off. **The gravity, horizontal-face and FP32 paths were read, not run.**

**The #455 arm, agreed by all three** (Sihe 1798326332.455359, Jiheng 1798326406.607659):

- It is scored unchanged, as Yichen wrote it. #455's option gets the H2 fraction wrong at faces beside a contact with almost no H2 ([review on #455](https://github.com/chengcli/snapy/pull/455#pullrequestreview-6517755525)). That fault is named only if a scored run stops or rejects steps and this is the cause. A fix is Yichen's choice, and would be a new commit and a new arm.
- The lowest starting H2 of every scored deck is listed below, and a deck under 1e-3 is flagged before it runs.
- **Separate open item:** at 0.95/0.05 with 11.25 s steps the first step is rejected, at +40 m/s with #455's option on and off, at -40 m/s only with it on. Not traced.

**A floor can also change a run before it starts.** It is applied to the starting state, so a floor above a cell value alters the run without a rejection. No deck here has such a floor.

**Where S is stricter than R and V1.** Each has a message and a refusal test. R line 14 asks for refusals of this kind, but its list does not name them. Sihe (1798331040.510599) and Xinyue (1798331375.170129) accept them as named refusals:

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

### Decks for C5 with the key off: entries from the thread

R line 33 makes the section 2.5 cases of V1 part of C5. 20 steps each. The files are the same at M and at jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`. In every entry only the filter key differs between filter off and filter on; the prototype also sets the recording key (1.5).

**With the key off, C5 scores only one thing: whether the two builds agree bitwise at the same settings.** It does not score stability, growth or accuracy of these decks.

| Deck | Filter key and rate | Named change and starting gas |
|---|---|---|
| **Scheme 9:** `make_mesh(12)`, 12 x 12 x 26, FP64, `tests/test_acoustic_filter_rest.py:51-105` | off; on, **rate 0.47 at cfl 0.9** (0.92 at the deck's own 1.5) | **cfl 0.9 instead of 1.5, filter off and on.** With the filter off at 1.5 the largest speed grows to 1.62 m/s by step 20. **The filter-on run is a half-strength check of the filter.** |
| **Graph capture:** row `("hllc", 9, 1, "float32", True)`, 6 panels of 8 x 8 x 8, `tests/test_acoustic_sphere.py:91-148` | off; on, **rate 0.7773 at cfl 1.2** | **One cfl, 1.2, filter off and on.** The driver takes 1.5 with the filter on (line 108). **The steps are the test driver's own fixed steps, about 1 s. Cfl 1.2 only sets the filter's strength here (computed rate 0.7773), so this run tests the filter, not whether the deck is stable at cfl 1.2.** *Agreed by all three: Sihe 1798329079.521609 and 1798329500.859939, Jiheng 1798329841.195239, Xinyue 1798329867.881139.* The four steps of line 94 (1, 0.5, 1.25 and 0.75 s) are repeated up to step 20. Phase 2, because capture needs CUDA |
| **Cubed sphere:** `start("cpu", "hllc", "weno5", filter, True, 1, hydro_precision="float64", perturbation=False)`, 6 panels of 8 x 8 x 8, scheme 1, `tests/test_acoustic_sphere.py:24-76`, deck in `tests/test_pert_sphere.py:67-95` | off; on, **rate 0.7773 at cfl 1.2** | Cfl 1.2 is the driver's default. **The steps are the test driver's own fixed steps, about 1 s. Cfl 1.2 only sets the filter's strength here (computed rate 0.7773), so this run tests the filter, not whether the deck is stable at cfl 1.2.** *Agreed by all three: Sihe 1798329079.521609 and 1798329500.859939, Jiheng 1798329841.195239, Xinyue 1798329867.881139.* Every step is 1 s (line 84), up to step 20. Dry air, one species |
| **FP32:** `run("cpu", "float32", filter, True)`, 24 x 8 x 4, `tests/test_perturbation_kinetics.py:14-66` | off; on | **No separate H2.** The dry gas is one H/He species, `dry` (`examples/jupiter_crm.yaml:6-8`), and starts at 0.988989 in every cell |

- **Rate:** `(1 - (0.7/cfl)^2) / (1 - (0.7/1.8)^2)`, from M `src/hydro/acoustic_filter.cpp:333-337` and `429-430`. One number per run for a deck with two horizontal directions.
- **Scheme 9, unscored check on M, CPU:** at 0.9, 20 of 20 steps accepted and none rejected, filter off and on, with the largest speed about 3e-7 m/s at step 20. At 1.5 with the filter off all 20 steps are accepted too, but the flow is unstable.
- **Graph deck and cubed sphere, unscored check on M, CPU:** 20 of 20 steps accepted and none rejected in every run, with the drivers' fixed steps of about 1 s and with the full step at cfl 1.2. **Graph capture on CUDA is untested.** If the filter-on run is rejected at 1.2, the question goes back to the thread.
- **Settled (O25):** the graph deck and the cubed sphere take the drivers' own fixed steps, as in the table. Agreed by all three: Sihe 1798329079.521609 and 1798329500.859939, Jiheng 1798329841.195239, Xinyue 1798329867.881139.
- **The filter-on run is faster at first at these fixed steps** (step 20, filter off against on: 0.58 against 1.24 m/s on the graph deck, 0.58 against 1.29 on the sphere). The excess is **temporary on both decks over 200 steps, cause not known**: the filter-off run is first the faster one at step 66 (graph) and 54 (sphere), and after that the order changes several times. Unscored, M, CPU; 200 of 200 steps accepted.
- **O26, not scored:** how main behaves on the graph deck at full steps, below. A rejection of the filter-on run under graph capture on CUDA also goes back to the thread.

**Open item O26, unscored: the graph deck on main at full steps. The result is undecided.** That it is kept this way is agreed by all three: Sihe 1798329079.521609 and 1798329500.859939, Jiheng 1798329841.195239, Xinyue 1798329867.881139. The full-step runs at cfl 1.2 are not a stability line and are not scored. They are unscored CPU runs on M, without graph capture. No step was rejected and every field stayed finite. The test was written before the first run: largest speed in the last third of the run over that in the middle third; at most 1.05 is levelling off; at least 1.20, and still near its peak at the end, is growing; if filter off and on differ, the result is undecided.

| Run | Filter off | Filter on | By the test |
|---|---|---|---|
| 60 full steps, cfl 1.2: last third / middle third | 1.042 | 1.430 | **undecided**, off and on differ |
| Speed at the end of those runs, cfl 1.2 / cfl 0.9 at the same time | 6.81 / 6.78 m/s | 8.99 / 9.53 m/s | within the 20 % set beforehand: no dependence on the step size |
| About 240 full steps (3.2e5 s): peak speed, cfl 1.2 / 0.9 | 40.3 / 40.7 m/s | 28.0 / 33.5 m/s | **undecided**, all four runs: the speed eases after its peak, but the kinetic energy keeps rising; cause untested |
| The same runs: kinetic energy at the end, over the energy of the starting pressure pulse, cfl 1.2 / 0.9 | 3.13 / 3.18 | 1.65 / 2.15 | no test set |

- **The result of the runs of about 240 steps is "undecided".** Two facts belong together: the peak speed eases after 28 to 41 m/s, **but the kinetic energy keeps rising to the end**. The cause is untested. **The easing must not be read as levelling off.**
- So these runs do not show that the flow stays bounded, at cfl 1.2 or at 0.9, and they are not evidence of stability.
- **The cause is untested. Graph capture on CUDA is not tested.**

- **FP32, filter strength:** the deck's cfl is 1.0 (`tests/test_sk4_chemistry_source.py:47`), so the same formula gives rate 0.60. The driver's step is 0.1 s, so here too the cfl sets only the filter's strength.

**Three readings for these decks.** Agreed: Sihe, Xinyue (1798334862.416889) and I:

1. *Phase:* the phase 1 limit "Cartesian, FP64 total state, scheme 1" (R line 15) applies to runs with the design A key on. The cubed-sphere, FP32 and scheme 9 key-off checks count in phase 1.
2. *"Each deck as it is":* the step count (20) and the filter key may change. Any other change is named here. The prototype also sets the recording key (R line 64).
3. *FP32:* robert stays out as an FP32 perturbation deck. The FP32 key-off check is a separate case, although its deck also uses the perturbation form.

Conditions with them: the same settings on both sides; H2 alone, or "no H2", stated for each deck; the coverage gap stated. **Coverage gap:** no C5 deck combines vapour with scheme 9 in FP64 total state, or vapour with the cubed sphere.

### Decks for C5 with the key on

| Deck | Change | State at S |
|---|---|---|
| `examples/straka_single.yaml` | ideal-moist with one dry species, HLLC, scheme 1 | loads and runs 20 steps, `donor` and `recon` |
| `examples/straka.yaml` | the same, and no scalar block | loads and runs 20 steps in two processes, `donor` (unscored, at `d330370d`) |
| uniform counterflow column: 48 layers x 8 columns, no gravity | deck of K `tests/test_vic_counterflow.py:20-49`, #454's key left out; in the driver (line 72) the vapour is 0.05 in every layer instead of 0.65/0.05 (O27, settled: Sihe 1798331040.510599, Xinyue 1798331375.170129) | runs 20 steps of 110 s, `donor` (unscored, at `d330370d`) |
| **small dry deck**, below | - | loads and runs 20 steps, `donor` and `recon` |

**The small dry deck (R line 33 asks version 2 to name it).** M `examples/jupiter_crm_dry.yaml` with only these changes:

- `cells: {nx1: 60, nx2: 24, nx3: 1}`, same bounds. That is 5 km by 100 km cells;
- `nb2: 1`, `nb3: 1`;
- `outputs` reduced;
- for the key-on arm: `vic-net-flux`, `consistent-temperature: true` and `consistent-temperature-umin: 0` in `reconstruct/vertical`.

It keeps grav1 -22, the limiter, `scale` and `shock`, and cfl 0.45. The step is about 25 s. It has one dry gas and no vapour. The key-off comparison at S already uses it. C5 has compared the two arms with the key on, closure off against on, at G with `donor`, `flux-recon` and `recon`: bitwise equal over 20 accepted steps. With one gas the closure returns before it does anything, so this does not test the closure. C5 as a whole is not passed (line 3). The size and the step are my proposal, and Sihe agrees (O9, 1798331040.510599).

### Deck table: commit and filter key

R line 16 asks for this table before the first scored run of each deck; each row is then posted in the #454 review thread. Default of the key: false. Deck files are the same at M, Q and G unless a commit is given.

| Run | Deck and commit | Filter key |
|---|---|---|
| C1; C5 uniform C1 deck | `tests/test_consistent_temperature.py:24-81` at Q and G | absent. No filter-on repeat: gravity is 0 |
| C2, C3, C4, C7 | written: `notes/454_phase1_contacts/decks/` (`c2.yaml`, `c3.yaml`, `c4.yaml`, `c7.yaml`, `c7_slab.yaml`) at jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`, branch `canoe246-phase1-c5`. C2 to C4 have been scored on these decks (line 3; rows: `notes/454_net_flux_solve/c1-c4-deck-rows-454.md` at jihenghu/snapy `8606ecae9d83a433b0e009c8d651aa4f40e060df`). C7 has not been run as the rule asks. Its decks are final at `b5e7f6d1bde874696659804cf96f7d3b82bd3413`: Sihe, Xinyue and I have confirmed them, although the rule as a whole is still not agreed. The earlier commit `aee8e3d89d2aabb11ff2a87696a2c8148e9956e2` differs only in the first comment line of each deck. The full SHA of the final decks commit is posted in the #454 review thread before the first scored run (R line 16) | absent in all five, read in the decks; the driver stops if it is set |
| C5 straka, straka_single | `examples/straka.yaml`, `examples/straka_single.yaml` at G | absent. No filter-on repeat: the shipped decks use ideal-gas |
| C5 straka_key, straka_single_key | `notes/454_phase1_c5/decks/straka_key.yaml`, `notes/454_phase1_c5/decks/straka_single_key.yaml` at jihenghu/snapy, branch `canoe246-phase1-c5`, `c4705e133632486970af6c34dd3d7cfeaea3bc97` (confirmed: Xinyue 1798460944, Sihe 1798460981) | absent; true in the key-off repeat, where it changes nothing because cfl 0.9 is the filter's start in 2-D (by reading, and bitwise equal in unscored CPU runs of 19 accepted steps on `straka_single_key` and `straka_key`, base and prototype; run record: Xinyue's post 1798462749.738649, file `t3-final-texts-454.md`, SHA-256 `47e9dc5738bcc3affb62c78bad133bddb3df4ccf7442cbc9cfc2838ae7db183e`. It gives the builds, commands and SHA-256 of inputs and records: 0 arrays differ between filter off and on, and 8 differ in a control at cfl 0.95. It does not cover step 20, CUDA or a rejected step, and the record files are not published) |
| C5 small dry deck | `examples/jupiter_crm_dry.yaml` at G, with the changes above | absent; true in the key-off repeat, where it changes nothing because cfl 0.45 is below the filter's start (0.9 in 2-D) |
| C5 uniform counterflow column | `tests/test_vic_counterflow.py` at K | absent. No filter-on repeat: gravity is 0 |
| C5 scheme 9, FP32, cubed sphere, graph capture | the table "Decks for C5 with the key off", at G | false, and true in the repeat |
| K1, K2 | no deck of their own; the runs above | as there |
| Cloud case, phase 2 | `cloud_strip.yaml` and `cloud_strip.py` at L | absent |

Where the filter-on repeat is refused is by reading M `src/hydro/acoustic_filter.cpp:338-363`: the filter needs ideal-moist, negative gravity and a cfl of at most 1.5.

### Lowest H2 in each deck's starting state

Mass fraction, 1 minus the sum of all others. **No deck is below 1e-3, so none is flagged; none is below 1e-2 either.** This covers starting states only.

| Run | Lowest H2 | From |
|---|---|---|
| C1 | 0.25919, layers 0-191 | built |
| C2, C7 | 0.25919, below the contact | text of R (0.65/0.05) |
| C3, 0.80/0.05 and 0.90/0.05 | 0.14811 and **0.07405, the lowest** | text of R |
| C4 | 0.14811 | text of R |
| C5 uniform C1 deck; uniform counterflow column at 0.05 | 0.70351 | built |
| C5 straka, straka_single, small dry deck, scheme 9, cubed sphere, graph capture | no H2: one dry gas, fraction 1 | loaded or built |
| C5 FP32 | no separate H2: H/He dry gas 0.98899 | built |
| Cloud case | no separate H2: H/He dry gas 0.97498 | built |

**C2 to C4 (and C7) use the C1 deck's dry gas: 85 % H2 and 15 % He by mole.** R gives only the vapour. Agreed by Sihe and Xinyue. H2 is then 0.740539 x (1 - vapour). The decks are written (`b5e7f6d1bde874696659804cf96f7d3b82bd3413`), and C2 to C4 have been scored on them (line 3). The C2, C3, C4 and C7 rows are from R's text. They were checked on the decks' starting states in unscored trials before the first scored run, and the lowest H2 agrees (`notes/454_phase1_contacts/README.md`, line 183, at jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`).

## 1.6 Cloud support

**No cloud code exists. None is written until the contact runs are done (O6, ruled by Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250)).** Cheng's yes covers only this deck: Cartesian, FP64, one condensate, no settling.

- Case: the Cartesian strip of L, 100 layers by 48 cells, one condensate, no settling. Scored: 1200 s steps, hours 96 to 120, cloud mass within 2 % of the same build's own small-step run, three seeds.
- Tianhao's scored runs (L, A9): main is +6.72, +3.85 and +4.89 %, so it fails on every seed. Tianhao's test build (version 2) is -1.29, -1.10 and -1.43 %, so it passes on every seed. The case stays in.
- The 2 % was chosen after the unscored pilots had been seen (L, line 98).
- **Settled by Xi (1798334303.852559, 1798334319.412199):** a cloud case is settled once two successive step halvings change its cloud mass by under 0.5 % (O16). Design A must reduce the cloud rise on every seed, not only on average (O17).
- Cheng's condition was that main fails and the test build passes. It is met.
- **The test build's pass does not count for design A.** If design A gets clouds it has to pass the same target itself.
- Scope (O6): one condensate from the saturation adjustment, Cartesian, FP64, no settling. Every other condensate path stays refused.
- To write: the condensate as one more gas with gas constant 0; its energy offset; its share in the limit; a test of the closure at a moving cloud edge. None of this has been run.
- **This case is not #496.** #496 is a cubed sphere with scheme 9, FP32 and CUDA, and stays open. A pass here does not show that #496 is fixed.

### The Jupiter cloud case, #496: pass line

> **Design A passes the Jupiter cloud case (#496) if its cloud mass is within 1 % of 7.79 x 10^16 kg (about 7.71 to 7.87).** The 1 % rule decides, applied to the unrounded cloud mass. The exact limits are 7.7121 and 7.8679 x 10^16 kg. Above or below fails.

Set by Xi (1798330106.637469). Agreed by me (1798330168.814919), Xinyue (1798330183.361969) and Sihe (1798330208.234919).

**Basis, as Xi gives it; I have not checked the runs:** main at ever smaller steps extrapolates to 7.78, which is 0.1 % from the net-flux value 7.79. That agreement was the pass rule written before those runs. So the reference is settled independently of design A.

- **Deck:** `examples/jupiter_gcm.yaml` with 48 x 48 x 100 cells per panel, FP32 with the perturbation key, HLLC, WENO5, RK3, `implicit-scheme: 9`, limiter and redo on, CUDA; saturation adjustment only, no settling and no kinetics ([#496](https://github.com/chengcli/snapy/issues/496), "Setup"). All runs there start from one restart at hour 24, made with the filter on at cfl 1.2, and run to hour 144. The driver is not attached to the issue.
- **When the cloud mass is read:** the reference value 7.79 in #496 is a mean over hours 96 to 144. Design A is read over the same hours (O29, settled by Xi, 1798334303.852559, 1798334319.412199).
- **Step size, filter and start for design A's runs (O29, settled by Xi):** cfl 1.5 with the filter on and cfl 1.0 without it, both from the same restart at hour 24. It matters: #496 is about large steps, and main's error grows with the step.
- **Source of the reference runs:** Tianhao's. The net-flux values are in #496: 7.79, 7.79, 7.78, 7.77 and 7.75 for cfl 0.15, 0.3, 0.5 and 1.0 without the filter and 1.5 with it, on M with a test patch that is not design A. Main's runs at cfl 0.075 and 0.0375 (8.058 and 7.923) and the limits 7.779 and 7.788 are in N, lines 214-217, from Tianhao's post 1798307452.782599. They are not in the issue. **Tianhao's records are the reference (O29, settled by Xi).** The records and the patch are not public, and no link or hash for them is recorded yet.
- **Limits of the reference (N, lines 216-217):** main's value is an extrapolation; one deck and, for the small steps, one start; the cloud mass is still rising at hour 144. N makes no claim about when the 1 % was set: that part rests on Xi. N line 225 says that no pass threshold is agreed; that was written before this line.
- **All five net-flux runs lie inside the limits. No run of main does,** not even the one at cfl 0.0375 (7.923). This is my arithmetic on the values above.
- **Design A cannot run this deck today.** It refuses CUDA, FP32 and the perturbation form, scheme 9, the cubed sphere and condensates (1.2). So the line is not scored in phase 1, nor by phase 2 as planned in 1.7. It is recorded now, before design A has any result there. The working rule D is not shown to meet it (N, "Open item").
- **What it settles:** O18, the threshold for #496. **It is separate from** O16 and O17, which Xi settled for the Cartesian strip above. That case has its own limit: 2 % against the same build's own small-step run, hours 96 to 120. The two limits do not conflict, because each belongs to its own case. The strip is not scored against 7.79, and #496 is not scored with 2 %. R has no cloud-mass limit, so nothing there conflicts either.

## 1.7 Phases

| Phase | Allows | Scored |
|---|---|---|
| **1** | Cartesian, FP64 total state, scheme 1, vapours, one block in x1, CPU, eager; then the filter, scored only in C5's key-off check (R line 15). These limits are for runs with the key on; the cubed-sphere, FP32 and scheme 9 key-off checks of C5 count here too (1.5) | C1-C5, C7, K1, K2 |
| **2** | CUDA; one condensate, after the contact runs (O6) | C6, CUDA contacts, timing repeat, the cloud case |
| later | the rest of 1.2 | #496, once design A can run that deck (1.6) |

## 1.8 Who does what

| Work | Who |
|---|---|
| Code, cost, this plan and the draft rule | Jiheng |
| Check of the closure and the conservation lines | Sihe |
| Contacts on CPU | Xinyue |
| Contacts and the timing repeat on CUDA, phase 2 | Zoey |
| Cloud case | Tianhao |
| Running and scoring C5, K1 and K2 on CPU | Xinyue (O1, settled by Xi; accepted 1798334379.779719) |

---

# 2. Open choices

The first table is ruled. The choice in the second is not agreed yet; "Proposal" is mine.

**Ruled by Cheng ([CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), Done), no longer open.** O5, O6 and O7 are given here in the words of the plan, from 1798334333.423599 and 1798334531.316969

| | Choice | Ruling |
|---|---|---|
| **O5** | Final face rule | D is the working rule until the #454 note |
| **O6** | Cloud support in design A | yes, after the contact runs, and only for the Cartesian FP64 cloud deck of 1.6. Every other condensate path stays refused. The cloud code is not written before the contact runs are done |
| **O7** | Date of the #454 note | three working days after the last phase 1 score (C1 to C5, C7, K1, K2) is posted. No calendar date before that. Consequence, as Cheng states it (1798334531.316969): the date counts from the last phase 1 score, so the note could come out before the phase 2 cloud and CUDA results |
| **O11** | Cost limits other than C7 | the text below, word for word. A full stage above 1.25 times today's has its own outcome, "returned to Cheng" (draft rule, section 8). The draft rule already shows a few unscored timings |
| **O24** | Main in the cost check "key off against main", and in a repeat of the cloud case (1.5). The contacts are settled: Sihe (1798331040.510599) and Xinyue (1798331375.170129) take cover (a), the prototype at G with the key off, and no scored run on plain main | the text below, word for word. The build has no SHA yet. The prototype with the key off cannot stand in for main there |

**Ruling on O11 and O24, word for word** (Cheng, [CANOE-250](https://fridica.atlassian.net/browse/CANOE-250), comment 10958; "before it is used" is the one agreed addition):

> O11, cost limits:
>
> - Full stage: at most 1.25 times today's, fixed before any scored cost timing is read. This is a provisional limit, because Jiheng states there is no evidence behind the number. A result above it comes back to Cheng for a decision and is not an automatic fail.
> - Key off against main: within noise. This one is firm. The noise is measured from repeat runs of the same build.
>
> O24, what stands for main: a private build of main plus the size record, for the cost check and the cloud repeat only. Its full SHA is given, and its results are shown to be bitwise the same as main's, before it is used. No PR or merge is approved.

**Sihe and Xinyue decide, with the whole rule**

| | Choice | Proposal |
|---|---|---|
| **O2** | The rule in this version 2 as a whole. T3 of H2, C5, L3 to L6, and K1 and K2 on the C2 to C5 runs are already scored (line 3). R itself is agreed by all three | the draft rule together with R at `1c5baffb5b4365cf1d99574cc988b9d203dfab9d`. The answers that follow were given with R at `272b87be6bb6137ce28731823648c3c8c08a05b5`. Sihe: yes, once the H8 limit and the C3 guard note are in (1798331025.097869, 1798331040.510599). Xinyue: yes, once Xinyue's changes are in (1798331375.170129). Sihe has since confirmed `1da64a77f5219965374c21cd7130ef0aca1c5db1` (1798334442.592079), without O31, O32 and O33 as rule text, and then `74d2ebd669284aee9336292ca73384d810b3fbae` (1798335912); Xinyue has read both and asked for text changes only. **Both still have to confirm this commit** |

**O26 needs no decision.** It is an open question about main (1.5): undecided, not scored, cause untested, nobody assigned.

Settled by Xi (1798334303.852559, 1798334319.412199), numbers not reused: O1 (Xinyue runs and scores C5, K1 and K2 on CPU; accepted by Xinyue, 1798334379.779719), O16 (a cloud case is settled once two successive step halvings change its cloud mass by under 0.5 %), O17 (design A must reduce the cloud rise on every seed, not only on average) and O29 (#496 is scored on hours 96 to 144 from the same restart, at cfl 1.5 with the filter and at cfl 1.0 without it, against Tianhao's records).

Settled since the previous version, numbers not reused:

- **O28** (four details of how line 56 of R is recorded) and the **three readings for the C5 decks** (1.5): Sihe 1798331040.510599, Xinyue 1798334862.416889.
- **O31** (the wall-pressure formula in K1's vertical momentum, for C2, C3, C4 and C7): Sihe 1798334856.015979, Xinyue 1798334895.170639. Its sentences on T and on gravity: Xinyue 1798335141, Sihe 1798335201. All with my yes.
- **O32** (when a step's K1 vertical momentum is "not determined"): Sihe 1798334856.015979, Xinyue 1798334895.170639; the sentence on floors: Xinyue 1798335141, Sihe 1798335201. Text 2 on the transfer limit, and text 1 on the energy change (part of O31): Xinyue 1798334702.850659, Sihe 1798334856 (text 1) and 1798335217 (text 2 final). All with Jiheng's yes.
- **O35** (which runs the one-transfer count covers; draft rule, section 4): "The one-transfer row for the key-on C2, C3 and C4 runs is reported only. It cannot fail a run, and no phase 1 line waits on it. It reads "not computed" until the explicit He and H2O transfers and the solve's own net transfer are rebuilt from saved data and checked. Section 4 is scored in T6 only." Xinyue 1798335406 and 1798336970, Sihe 1798335438, and Jiheng; also 1798335381 and 1798335478.
- **O33** (fallback if entry 2 or entry 3 makes a step of a scored closed-column run "not determined"; the full text is in the draft rule, section 2): Xinyue 1798338364, Sihe 1798338510.312219, and me.
- **O34** (K1's vertical-momentum row may be settled after the first scored run, before any of its values is read; the full text is in the draft rule, section 2): Xinyue 1798334522.409979, Sihe 1798334609.699889, and me.
- **O36** (`dynamics/acoustic-filter` is off in both arms in the one-column case of L6; the full text is in the draft rule, section 6): Sihe 1798461567.395899, Xinyue 1798461599.484889, and Jiheng.
- **Xinyue's two texts** in the draft rule, before section 1, on an early end and on whose verdict counts: Xinyue 1798334407.732799, Sihe 1798334609.699889, and me.
- **The order of the tests of N** (draft rule, section 6): Xinyue 1798335184, Sihe 1798334442.592079, and me. L1 and L2 are dropped; the reason is there.

Settled, numbers not reused: O8 (zero faces with two opposing gas transfers, counted as in the draft rule, section 4), O10 (L9 is reported only for now and not ratified; 3 K and 1 K are values to report against), O13 (the code's stricter named refusals), O23 (the scored C1 runs on the prototype with the design A key off) and O27 (vapour 0.05 in every layer of the uniform counterflow column): Sihe, 1798331040.510599, and Xinyue, 1798331375.170129. O18 (pass line for #496: set by Xi, agreed by Sihe, Xinyue and me; 1.6). O9 (small dry deck, 60 x 24 cells, step about 25 s), O14 (donor sides that do not settle in 29 passes: keep the last solution, count, report; N, section 2, point 5): Sihe, 1798331040.510599. O21 (set-up of the CUDA timing repeat): Sihe, 1798331040.510599, and Zoey, 1798331059.316249. O25 (fixed steps of the graph deck and the cubed sphere). O30 (the reference build of H8 is K, `b495250d46ffa780a8ea830daa4243a84991971e`; if K's record build is used instead, its own full SHA is recorded and it is named so): Sihe 1798333698.736789, Xinyue 1798333719.501179. O3 (equations, v_t,f), O4 (one cell per step), O12 (floors, `interp_order`, `tracer-precision`), O15 (K1 on closed columns, R line 43), O19 (floors: section 2b of R, agreed as text by Sihe, Xinyue and me). O20 is dropped: the size record replaces it. O22 is done: R now holds K1 on closed columns (line 43) and one cell per step for the ends (line 23).

# 3. Not checked

- No longer open: C2 at -4 m/s, the direction R scores (R line 23), has since been scored and passed (line 3).
- Graph capture on CUDA, and the scheme 9 deck at cfl 0.9 beyond 20 steps.
- Whether the graph deck stays bounded at full steps on main, and why its kinetic energy rises (O26). The fixed-step and full-step runs were on M only, not on the prototype, #454 or #455.
- What the recording key does to the states on the base, and on CUDA. The bitwise check of the key was on the prototype, CPU FP64.
- C7. It has not been run in snapy as the rule asks. C2 over its full 2200 s, C3, C4 and K1's vertical momentum have since been scored (line 3).
- `straka.yaml` (its ideal-moist version) and the uniform counterflow column with the key on, beyond 20 steps. C5 ran both at G for 20 accepted steps with `donor`, `flux-recon` and `recon`, closure off and on.
- The closure on `straka.yaml` and `straka_single.yaml` as shipped (ideal-gas, LMARS), key off, beyond 20 steps. C5 ran both with the closure on, on the base and at G: bitwise equal over 20 accepted steps. With one gas the closure returns before it does anything, so this does not test the closure. C5 as a whole is not passed (line 3).
- T3 in one column, T4, T5, L7 to L9 and H8 in snapy. T3 of H2 (8 columns) and L4 are scored (line 3). L3, L5 and L6 have been judged, with rule D only: L3 met, L5 and L6 passed; the judge output is `notes/454_l356_results/l356-judge-output-454.md` at jihenghu/snapy `7cf4f02050bfab0641fe7732192e11f34afc2699`.
- Anything else on CUDA.
- Condensates with the closure or the solve.
- The runs behind the reference value of #496. I read the issue and N, not the run records.
- The text of CANOE-176 in Jira.
- The floor record on CUDA, in graph capture and with several processes.
- The v_t,f error with density or temperature contrasts, gravity, the filter or several columns, and C2 beyond 10 steps.
- The prototype's own solve in the sheared-profile test at 1.0 and 1.333 cells per step.
- Which floors act in the scored decks that have not run yet (in phase 1 only C7), and how large they are. Recorded so far: the species clamp acted in the two marked C5 runs on `fp32_chemistry` (line 3). No floor marked a deciding run of C1 to C4; the species clamp marked two C2 runs with the key off, which are reported only (C1: the record in line 3; C2 to C4: `notes/454_phase1_k1k2/k1k2-c2-c4-results-454.md`, line 214, at XinyueWang05/snapy `f6205a437824dcf3fa4bb5bab64082609f73c804`).
- The floor sizes on CUDA: the per-cell sums exist on CPU only.
- The private #454 and #455 builds on CUDA, and the full suite on the #455 build.
