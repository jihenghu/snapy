# DRAFT: Cartesian cloud case for the design A prototype, and Sihe's decks against the refusal list

**Status: draft, preparation only.** No design A code exists. No scored run was made. The pilots below ran on main only and are not evidence for or against any scheme. The cloud-mass target is open: Xi, Tianhao and Jiheng have to agree on it before the first scored run.

**This is a Cartesian case of the same kind as [chengcli/snapy#496](https://github.com/chengcli/snapy/issues/496). It does not show #496's own case,** which is a cubed sphere with scheme 9, FP32 in perturbation form and CUDA.

## Sources

| Letter | Repository and full commit |
|---|---|
| **M** | chengcli/snapy `5c9370f02d5034fec7521b1c0c0f11aec6ca56de`, head of main on 2026-12-26 |
| **P** | jihenghu/snapy `7caec00197de8826897402403c67f0833447da85`, [plan version 1](https://github.com/jihenghu/snapy/blob/7caec00197de8826897402403c67f0833447da85/notes/454_net_flux_solve/prototype-plan-454.md) |
| **T** | jihenghu/snapy `09cbabf160f0ed44572c54944eb2a0c8d32d310d`, Tianhao's species test patch version 2, SHA-256 `e69e861a052c351e80c409c16187a6a5571808bbc7c11e3260a2f9a6e783bf1c` |
| **N** | jihenghu/snapy `0910954f50e2e5050a5729560431cb4c04a921b9`, `notes/454_net_flux_solve/PART2.md` |
| **C** | cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a`, Sihe's closure |
| **K** | chengcli/snapy `b495250d46ffa780a8ea830daa4243a84991971e`, head of #454 |

"Test build" means M with T applied and `SNAPY_VIC_NET=1`. It has no switch for reversed faces, so this case does not test that part.

---

# Part A. The case

## A1. Deck

Files beside this note: [`cloud_strip.yaml`](cloud_strip.yaml) (deck) and [`cloud_strip.py`](cloud_strip.py) (driver: starting state, fixed step, records).

- **Base:** M `examples/jupiter_crm.yaml`, which is already Cartesian with scheme 1, HLLC and ideal-moist. Taken out: NH3, H2S, rain, settling, heating, the third dimension and the split into four blocks.
- **Grid:** one x1-x2 strip, 100 layers of 3 km, 48 cells of 2288 km, periodic in x2, closed at both x1 ends. The cell width is that of `examples/jupiter_gcm.yaml` at 48 cells per panel, so the time step at a given CFL number is about the one in #496.
- **Start:** hydrostatic, 100 bar and 600 K at the bottom, adiabatic, exactly saturated above the cloud base (about 8.2 bar, 294 K), **no cloud**. A smooth seed wind along x2 (at most 10 m/s, wavenumbers 1 to 4, fixed seed) lifts and sinks the air. All cloud is therefore made by the model.
- **Measure:** cloud mass per area, mean of the records at hours 96, 102, 108, 114 and 120.
- **Why it should show the mechanism of #496:** vapour falls by a factor of ten over seven layers above the cloud base. The column solve's transfer M carries the donor cell's vapour, which adds an upward flux `|M| dy / 2`. That flux should grow with the step. Pilot 4 below measures it.

Run: `python cloud_strip.py cloud_strip.yaml --dt 600 --hours 120 --out run.json`

## A2. Settings against the refusal list

Lines are those of P.

| Setting | Value | Design A as planned |
|---|---|---|
| Execution | eager | accepted (line 125) |
| Blocks in x1 | 1 | accepted (126) |
| Terrain, cut cells | none | accepted (127) |
| Geometry | Cartesian, equal face areas | accepted (128) |
| Native sedimentation | none | accepted (129) |
| Precision, state | FP64, total state | accepted (130) |
| `implicit-scheme` | 1 | accepted (131) |
| Diffusion | none | accepted (132) |
| Passive scalars | none | accepted (133) |
| `anomaly`, `perturbation-flux`, `x1-mass-covariance`, x1 flux off | not set | accepted (134) |
| Equation of state, Riemann solver | ideal-moist, HLLC | accepted (135) |
| x1 ends | reflecting | accepted (136) |
| Closure | not in the deck, since M does not have it. For A: on, `consistent-temperature-umin: 0` | needed (137) |
| #454 key | not set | accepted (138) |
| Condensate `H2O(l)` | present | **refused (140)** |
| Gravity, limiter, saturation adjustment, several columns, periodic x2 | on | not in the list |

**The condensate is the only setting that design A refuses.**

## A3. Smallest addition to design A

1. **Carry the condensate as one more species** in `F_n = y_n F`, with gas constant 0. In the pressure response `T sum_n (R_n - k cv_n) drho_n` only `R_n` becomes 0. In the enthalpy, `cp_n T` becomes `cv_n T`: a cloud has no pressure share. main's `species_enthalpy` already does this (M `src/eos/ideal_moist.cpp:341-360`). N line 655 lists the formulas as derived, not run.
2. **Energy offsets.** `H2O(l)` has `u0_R = -3430 K`, vapour has 0. The solve works without the offsets, so the sum of offset times transfer has to be taken out before it and put back after it, for the cloud as well (P section 1.2 b). In a dry or vapour-only test with zero offsets this error would not show.
3. **The limit on the net flux has to cover the condensate.** Cloud is zero in most cells and has sharp edges, so this limit will act far more often than in the vapour-only runs.
4. **The closure with a condensate.** Its face density uses R(y_f), and cloud then counts as mass without pressure. No run has tested this. It needs its own small test first: a cloud edge at uniform temperature and pressure, moving.
5. **Refusals:** allow one condensate that comes from the saturation adjustment and does not settle. Keep refusing the rest.

No change is needed in the saturation adjustment. It runs once at the end of a step, at fixed density and energy, after the solve (M `src/mesh/meshblock_advance.cpp:507-518`).

**Settling can be left out.** #496 has none either ("no settling and no kinetics"), so nothing is lost against it. What the case then cannot show: rain, the fall of cloud into drier air and its evaporation there, and a cloud mass limited by fallout. Cloud leaves a layer only by motion or evaporation. If settling is wanted later, #456's split step is a route without native sedimentation. I have not tested it with this deck.

## A4. Draft method for the reference

1. **Same deck, grid and seed.** Fixed steps of 1200, 600, 300, 150, 75, 37.5 and 18.75 s. CFL number 1 is 1268 s in the pilots, so these are CFL 0.95 down to 0.015.
2. **Each build gets its own series:** main, the test build and design A.
3. **Proposed criterion for "no longer changes":** two halvings in a row change the cloud mass by less than 0.5 % each, and the second changes it by no more than the first. The value at the smallest step is then that build's limit. An extrapolated value is reported beside it but not used for the score.
4. **Cross-check, proposed:** main with `implicit-scheme: 0`, on the same deck and grid. It has no column solve, so it has none of the solve's transfer. Its step is about 1.25 s.
5. **If the builds agree** at the smallest step within the agreed tolerance, the common value is the reference.
6. **If they do not agree,** the case has no single reference and the cloud-mass check is *undecided* for all of them. No build is chosen as the truth. Differences that remain at small steps are then differences in space, not in time. The next test is the same series with 200 layers. Each build's own dependence on the step can still be reported.
7. **If a build does not meet the criterion** at 18.75 s, say so and do not extrapolate.

#496's cloud masses belong to another case and are not used here.

## A5. Draft pass/fail rule

Nothing here is agreed except where the source says so. **The proposed limits were written after the pilots below had been seen.** The final text needs its SHA-256 posted before the first scored run.

| Check | Limit | Status |
|---|---|---|
| Valid run | finite, no step rejected or redone; otherwise reported as invalid | sourced: P section 2, "Common to all groups" |
| **Cloud mass against the step:** largest \|C(dt)/C_ref - 1\| over 1200, 600, 300 and 150 s | **OPEN** | Xi, Tianhao and Jiheng to agree |
| The case can decide | main must fail the cloud-mass check; if main passes, the check proves nothing | proposed |
| Reference | criterion in A4, item 3 | proposed |
| Vapour plus cloud plus exports, each condensable | closes to 1e-13 relative per step | taken from Sihe's K2, which refers to K1. K1's latest wording was not available to me |
| Total mass and total energy | drift <= 1e-12 relative over the run | sourced: P section 2.6, H1. **Main does not meet it for energy here,** see A6 |
| One transfer per face | no face with two opposing species transfers | sourced: T6, P line 317 |
| Lowest vapour and cloud | not below zero | proposed |
| Key off | bitwise equal to the parent commit | sourced: H3, P section 2.5 |
| Seeds | 1, 2 and 3; every one must pass | proposed |
| D, P and B | scored separately, same commit, deck and steps | sourced: P section 2 |

Exports are zero here because both x1 ends are closed. The check must still count them.

## A6. Unscored pilots

All pilots, including the ones that failed to start. Main only, CPU, one thread, source build of M (Release, GCC 13.3, torch 2.10.0, kintera 2.7.8), on a shared machine with a load of 9 to 33 on 32 cores. Cloud in kg/m2.

| No. | Pilot | Step, s | Mean cloud, last fifth | % above the group's smallest step | Wall time, s |
|---|---|---|---|---|---|
| 1 | the deck, seed 1, 120 h | 1200 / 600 / 300 / 150 / 75 / 37.5 / 18.75 | 3.961 / 3.834 / 3.774 / 3.746 / 3.727 / 3.717 / 3.712 | +6.7 / +3.3 / +1.7 / +0.9 / +0.4 / +0.1 / +0.0 | 14 / 27 / 53 / 109 / 230 / 400 / 814 |
| 2 | seed 2 | 1200 / 300 / 150 | 5.066 / 4.935 / 4.910 | +3.2 / +0.5 / +0.0 | 14 / 56 / 110 |
| 3 | seed 3 | 1200 / 300 / 150 | 5.122 / 4.953 / 4.922 | +4.1 / +0.6 / +0.0 | 15 / 55 / 107 |
| 4 | the deck, 48 h, vapour flux recorded | 1200 / 600 / 300 / 150 | see below | - | under 60 |
| 5 | seed wind changed at 1e-14 relative | 1200 / 150 | 3.961 / 3.746 | +5.8 / +0.0 | 14 / 108 |
| 6 | seed wind 30 m/s | 1200 / 600 / 300 / 150 | 9.944 / 9.615 / 9.463 / 9.389 | +5.9 / +2.4 / +0.8 / +0.0 | 13 / 28 / 54 / 103 |
| 7 | 200 layers of 1.5 km | 1200 / 600 / 300 | 3.145 / 3.123 / 3.112 | +1.1 / +0.4 / +0.0 | 23 / 46 / 90 |
| 8 | 24 km cells, 6 h | 12 / 6 / 3 / 1.5 | 3.594 / 3.730 / 3.825 / 3.898 | -7.8 / -4.3 / -1.9 / +0.0 | 65 / 154 / 281 / 527 |
| 9 | explicit scheme, 2 h | 1.25 / 0.625 | 0.868 / 0.868 | +0.0 / +0.0 | 130 / 254 |
| 10 | the deck, 2 h | 1.25 | 0.863 | +0.0 | 204 |
| 11 | the deck without water, 120 h | 1200 | no cloud | - | 12 |
| 12 | the deck without the `reactions` block | 1200 | **did not start:** the water species are dropped | - | - |
| 13 | start-up checks, 6 h, before and after balancing the start; the second is the deck's | 1200 | 2.38 / 2.67 at hour 6 | - | 1 / 1 |

What the pilots show, on main only:

1. **Cloud mass grows with the step, as in #496, but much less.** In pilot 1 it is 6.7 % higher at 1200 s than at 18.75 s. For seeds 2 and 3 it is 3.2 % and 4.1 % higher at 1200 s than at 150 s, for the stronger wind 5.9 %. In #496 the growth from CFL 0.15 to 1.0 is 35 %. **The case is therefore only weakly sensitive.** A cloud-mass limit of several percent would let main pass.
2. **It settles as the step falls.** Each halving in pilot 1 changes the cloud mass by 3.32, 1.59, 0.75, 0.51, 0.28 and 0.13 %. The criterion of A4 is first met at 18.75 s.
3. **The donor-cell flux of #496 is there.** In pilot 4, `|M| dy / 2` for vapour through the face at 189 km, just above the cloud base, averages 1.4e-6, 2.0e-6, 2.5e-6 and 3.8e-6 kg/m2/s at 150, 300, 600 and 1200 s (third Runge-Kutta stage, 48 h, my own diagnostic). It grows more slowly than the step, so it does not vanish quickly at small steps. That this flux causes the extra cloud here is a hypothesis: only a run that changes the species transfer can show it.
4. **Round-off noise does not matter:** the mean cloud changes by less than 1e-10 relative.
5. **Layer thickness matters more than the step.** At 300 s, 200 layers give 3.112 against 3.774 with 100 layers, 18 % less. The growth with the step falls to 1.1 % (1200 against 300 s; 5.0 % with 100 layers). A donor-cell flux would behave this way. The reference is therefore valid only for the same grid.
6. **The 24 km strip is not usable.** Its cloud mass *falls* as the step grows, by 7.8 % from 1.5 to 12 s, and it has not settled at 1.5 s. I do not know why. This variant is not proposed.
7. **The explicit scheme runs on the same deck.** After 2 hours it gives 0.868 at both 1.25 and 0.625 s, against 0.863 with the column solve at 1.25 s.
8. **Water** closes to 5e-14 relative or better over 120 hours. Total energy with `rho g z` drifts by 1.8e-10 to 2.5e-10 in pilot 1 and by 1.4e-9 with the stronger wind at 1200 s.

The deck was fixed before I looked at any step dependence, except for the two edits in pilot 13 and a rewrite of numbers in the YAML. Pilots 2, 3 and 5 to 11 vary it to see how robust the result is. None of them was adopted to raise the sensitivity.

**Test build:** it starts and forms cloud (600 s, 6 hours, 36 steps, no redo). With its switch unset, a 120-hour run at 1200 s equals main bit for bit. I did not compare its cloud mass with main's.

## A7. Run list and cost

Measured on main: about 0.04 s per step at 100 layers, 0.06 s at 200 layers, 0.023 s with the explicit scheme. All CPU, one thread, shared machine.

| Runs | Steps | Cost, CPU hours |
|---|---:|---:|
| One series, 1200 to 18.75 s, one build, one seed | 45,720 | 0.5 (measured rate) |
| Main and test build, 3 seeds | 274,320 | 3 (test build assumed equal to main) |
| Design A with D, P and B, 3 seeds | 411,480 | 4.6 if a step costs what main's does; not known |
| Explicit cross-check at 1.25 s, 120 hours, 3 seeds | 1,036,800 | 6.5 |
| 200 layers, 1200 to 75 s, one build, one seed | 11,160 | 0.2 |
| Key-off check, 20 steps, each deck | small | - |

The runs are independent and can go side by side.

---

# Part B. Sihe's decks against the refusal list

I read the decks at M, or where noted. Sihe's rule text is not changed here. **I had the rule as first posted. The amended wording of C2, C5 and K1 did not reach me,** so a conflict below may already be solved there.

## B1. Decks

"Refused" means with the prototype key on. **Every deck is also refused by line 137 whenever the closure is off.** That is not repeated in the table.

| Deck | Settings that design A refuses | Smallest change |
|---|---|---|
| **straka**, M `examples/straka.yaml` | ideal-gas, line 14 (P 135); LMARS, line 26 (P 135); `implicit-scheme: 0`, line 40 (P 131); one passive tracer, lines 45-47 (P 133) | ideal-moist with one dry species, HLLC, scheme 1, no `scalar` block |
| **straka_single**, M `examples/straka_single.yaml` | ideal-gas, line 15; LMARS, line 27; scheme 0, line 41 | as above; it has no tracer |
| **robert** | **There is no Robert deck on main.** M `docs/derivations/acoustic_cases.py:55-80` builds one from `straka_single.yaml`: ideal-moist and HLLC by default, but FP32 in perturbation form (line 98; P 130) and scheme 0 (from `straka_single.yaml:41`; P 131). The archived `examples/robert.yaml` at `ef23e22abeaf1480747a1ea38364b645a13f0d36` has ideal-gas (17), LMARS (31) and scheme 0 (50) | the generated deck with `precision: float64`, no `perturbation`, no `reference-column`, scheme 1 |
| **bryan**, M `examples/bryan.yaml` | LMARS, line 47 (P 135); scheme 0, line 61 (P 131); condensate, lines 20-23 and 75-78 (P 140) | HLLC and scheme 1; run it only once condensates are allowed. `bryan_perturbation.yaml` has HLLC but also FP32 and perturbation (lines 36-37; P 130) |
| **counterflow, uniform column**, K `tests/test_vic_counterflow.py:20-49` | none in the deck itself. The test switches on #454's key (line 61; P 138). The file is on #454's head, **not on main** | leave the #454 key out. The vapour has to be made uniform in the driver (line 72) |
| **dry deck** | not named in the rule. M `examples/jupiter_crm_dry.yaml` is HLLC (47), ideal-moist (35), scheme 1 (61), no species and no tracer: nothing is refused | name this one. A small x1-x2 version would do |
| **C1 contact**, C `tests/test_consistent_temperature.py:24-47` | `implicit-scheme: 0`, line 44 (P 131) | none, if C1 is read as key off. With the key on it cannot run |
| **C2 to C4 contacts**, the same deck with scheme 1 | none in the deck. Sihe's drift setup also sets `vic-cancel-counterflow: true` ([part 3 note, line 64](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L64); P 138) | leave the #454 key out when the prototype key is on, and set the gate to 0; the closure's default is 0.01 m/s |

**No deck has a diffusion conflict.** The straka decks carry `K: 75.` (`straka.yaml:68`, `straka_single.yaml:63`), but `examples/straka.cpp` does not read it and the decks have no `diffusion` block. Straka here is therefore run without its usual viscosity.

`nb2: 2` in `straka.yaml:8` splits x2, not x1, so line 126 does not apply. All x1 ends are reflecting (P 136 does not apply).

## B2. Points in the rule itself

1. **C2, C3, C4 and C5 need the key on with the closure off; line 137 refuses that.** C2 reports closure off beside closure on. C3 and C4 compare the two. C5 runs the key with the closure off. Smallest change: a test-only setting that allows it, with the refusal as the default and its own test.
2. **C5 may ask for more than design A can give.** It wants results bitwise equal with the key on. Design A replaces the heat transport and the matrix on every face, also where the composition is uniform, so I expect small differences there. This is from reading, not from a run. Bitwise equality can hold with the key off, or where the vertical solve does not run. With the key on, uniform decks would need a tolerance, or a stated branch that takes main's path. Note also that with `implicit-scheme: 0` the test would never reach design A.
3. **Bryan is not a uniform-composition deck.** Its total water is uniform (`qt`, line 88), but its vapour and cloud fractions are not. It belongs with the cloud tests.
4. **K1 covers "every run above, with the key on and off".** C1 with the key on is refused (line 131), so K1 can only cover it with the key off.
5. **K1's energy limit needs a check on main first.** In pilot 1 the total energy including `rho g z` drifts by about 2e-10 over 120 hours, against 1e-13 per step in the rule as first posted. At 1200 s that is 7e-13 per step. The cause is not known. A dry version of the deck drifts by the same amount, so condensation is not needed for it.

## B3. Face areas that vary with height

**The existing rows cover them; a new row is not strictly needed.** Line 128 refuses every non-Cartesian grid and gives varying face areas as the reason. In a Cartesian grid the x1 face area is `dx2 * dx3`, the same at every height, also with stretched layers (M `src/coord/coordinate.cpp:545-554`). The only exception is a cut cell, where it is multiplied by the open fraction (same lines), and line 127 refuses that.

Sihe's rule lists the cubed sphere and height-varying face areas separately. For a one-to-one match, line 128 could be split into two rows, or its message could name both. That changes no behaviour.

## Not checked

- No design A run: there is no code.
- The amended texts of C2, C5 and K1.
- The refusals themselves: they are planned, not written. The table compares decks with the plan's text.
- Whether the modified decks in B1 run. None was tried.
- Why the energy drifts, and why the 24 km strip behaves differently (A6).
- CUDA, three dimensions, several blocks, the filter with this deck.
