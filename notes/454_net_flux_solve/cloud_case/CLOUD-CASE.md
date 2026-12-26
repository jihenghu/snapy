# DRAFT: Cartesian cloud case for the design A prototype, and Sihe's decks against the refusal list

**Status: draft, preparation only.** No design A code exists. None of the runs made for this note is scored. **The scored cloud runs are Tianhao's (A9): at 1200 s main fails the 2 % target on all three seeds and Tianhao's test build passes on all three, so the case stays in.** I did not rerun them. The pilots below ran on main only and are not evidence for or against any scheme. The cloud-mass target and its scoring hours are fixed (A5).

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
| **R** | cshsgy/snapy `29c5bcf20b055878d445ae310d4ca4226ebb8b53`, `notes/454_net_flux_solve/rule-text-454.md`, Sihe's rule text with the amended C2, C5 and K1. For K1 it is replaced by R2 |
| **R2** | jihenghu/snapy `aef4ea38ddb311477be92f236dc6319d21bf975b`, `notes/454_net_flux_solve/rule-text-454.md`, SHA-256 `7528cf275f0efb5e09dd5cc0d756fe1025104aa0e5160a69f63b6ca467ee41f3`, the later rule text with the agreed K1. Used here for K1 only |

"Test build" means M with T applied and `SNAPY_VIC_NET=1`. It has no switch for reversed faces, so this case does not test that part. The commit T only adds the patch file and its description; the patch is not applied to the source there. **Building T itself therefore tests the wrong code:** check out M, apply the file, then build.

---

# Part A. The case

## A1. Deck

Files beside this note: [`cloud_strip.yaml`](cloud_strip.yaml) (deck), [`cloud_strip.py`](cloud_strip.py) (driver: starting state, fixed step, records) and [`cloud_mean.py`](cloud_mean.py) (means over the scored hours, from the records).

- **Base:** M `examples/jupiter_crm.yaml`, which is already Cartesian with scheme 1, HLLC and ideal-moist. Taken out: NH3, H2S, rain, settling, heating, the third dimension and the split into four blocks.
- **Grid:** one x1-x2 strip, 100 layers of 3 km, 48 cells of 2288 km, periodic in x2, closed at both x1 ends. The cell width is that of `examples/jupiter_gcm.yaml` at 48 cells per panel, so the time step at a given CFL number is about the one in #496.
- **Start:** hydrostatic, 100 bar and 600 K at the bottom, adiabatic, exactly saturated above the cloud base (about 8.2 bar, 294 K), **no cloud**. A smooth seed wind along x2 (at most 10 m/s, wavenumbers 1 to 4, fixed seed) lifts and sinks the air. All cloud is therefore made by the model.
- **Measure:** cloud mass per area, mean of the records at hours 96, 102, 108, 114 and 120.
- **Why it should show the mechanism of #496:** vapour falls by a factor of ten over seven layers above the cloud base. The column solve's transfer M carries the donor cell's vapour, which adds an upward flux `|M| dy / 2`. That flux should grow with the step. Pilot 4 below measures it.

- **Filter:** neither the deck nor the driver sets the acoustic filter with #480's second solve (`dynamics/acoustic-filter`). Its default in M is off (`src/options/hydro.yaml:59-62`), so it is off at every step.

Run: `python cloud_strip.py cloud_strip.yaml --dt 600 --hours 120 --out run.json`

Mean: `python cloud_mean.py run1200.json run600.json --ref run18.json`. It reads the driver's records and prints the mean cloud mass over hours 96 to 120, both ends included, and the percent above the reference run. `--hours 72 96` takes other hours. `--temp` adds the mean temperature of each level minus the reference's, over the same hours. It stops if the seed or the record hours differ from the reference. It does not check the build. On the saved pilots it reproduces all 22 values of the 120-hour groups 1, 2, 3, 5, 6 and 7 in A6 as printed there.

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
2. **Each build gets its own series:** main first, then the test build. Design A does not run on this deck (A5).
3. **Proposed criterion for "no longer changes":** two halvings in a row change the cloud mass by less than 0.5 % each, and the second changes it by no more than the first. The value at the smallest step, 18.75 s, is then that build's reference for that seed, `C_ref`. An extrapolated value is reported beside it but not used for the score.
4. **Cross-check, proposed:** main with `implicit-scheme: 0`, on the same deck and grid. It has no column solve, so it has none of the solve's transfer. Its step is about 1.25 s.
5. **The builds have to agree at the smallest step:** the test build (v2) and main must agree within 1 % at 18.75 s on every seed. Each build is still scored against its own reference, not against a common value.
6. **If they do not agree,** the cloud-mass check is *undecided* for all of them. No build is chosen as the truth. Differences that remain at small steps are then differences in space, not in time. The same series with 200 layers may help to explain it, but it is not used to score a build (A5, one grid only). Each build's own dependence on the step can still be reported.
7. **If a build does not meet the criterion** of item 3, say so and do not extrapolate.

#496's cloud masses belong to another case and are not used here.

## A5. Draft pass/fail rule

Nothing here is agreed except where the source says so. **The proposed limits were written after the pilots below had been seen.** The cloud-mass rows were fixed in the posts cited in the table, and Tianhao's runs are scored against them (A9). Before any other scored run, the final text needs its SHA-256 posted.

| Check | Limit | Status |
|---|---|---|
| Valid run | finite, no step rejected or redone; otherwise reported as invalid | sourced: P section 2, "Common to all groups" |
| **Cloud mass at a 1200 s step,** mean over hours 96-120 (the five records of A1, "Measure") | within **2 %** of the same build's own small-step reference over the same hours: \|C(1200 s)/C_ref - 1\| <= 0.02. **1200 s decides.** 600, 300 and 150 s are reported, not scored | **2 % at 1200 s: fixed** (Xi, 1798305384.806739; Tianhao, 1798305436.450429). Chosen after the unscored pilots were seen. **Hours 96-120: confirmed by Xi** (1798307186.410889), see below |
| Seeds | 1, 2 and 3, each against its own reference. A build passes only if all three are within 2 % | fixed (same posts) |
| The case can decide | main must be outside 2 % on all three seeds; otherwise the case is dropped, see below | fixed (same posts) |
| Builds at the smallest step | A4, item 5 | fixed (same posts). Met: 0.11-0.16 % (A9) |
| Mean temperature of each level | no limit: **reported, not scored,** see below | proposed |
| Reference | criterion in A4, item 3 | proposed |
| Vapour plus cloud plus exports, each condensable | closes to 1e-13 relative per step | sourced: K2, R line 42. Main meets it here (A8) |
| Total mass and total energy | drift <= 1e-12 relative over the run | sourced: P section 2.6, H1. For energy, use `E + P` of A8. Main meets it with `E + P` in the 120-hour runs of A8 (1200, 600 and 300 s; smaller steps not run that long) and does not meet it with `E + rho g z` |
| One transfer per face | no face with two opposing species transfers | sourced: T6, P line 317 |
| Lowest vapour and cloud | not below zero | proposed |
| Key off | bitwise equal to the parent commit | sourced: H3, P section 2.5 |
| D, P and B | scored separately, same commit, deck and steps. Not used while design A refuses condensates | sourced: P section 2 |

Exports are zero here because both x1 ends are closed. The check must still count them.

**The scoring hours are 96 to 120, confirmed by Xi (1798307186.410889).** The reason: this measure was in the note before any scored run, and changing the window after seeing the results would move the target. It is line 31 of the version at `127a5f5e3d408e1ab5223d46735a38b15a2ad6e0`, which the runs used: the mean of the records at hours 96, 102, 108, 114 and 120.

**Other hours, not scored.** The choice matters. Tianhao found in the runs of main that seed 2 is 3.85 % high at 1200 s over hours 96-120, but only 1.55 % high over hours 72-96, which would be inside 2 % (1798305920.276039). Over hours 78-102 main would also pass on seed 2 (A9). This was seen only after main's results and does not change the score.

**Heat by level.** The driver already records the mean temperature of each level (`cloud_strip.py:115`, `temp_profile`), so no extra runs are needed. For main and for the test build, the temperature at each level at 1200 s is compared with the same build's own 18.75 s run, same seed and same hours (`cloud_mean.py --temp`). This is reported, not scored, because no limit was set before main's results were seen. Tianhao's values are in A9.

**Drop rule (Xi, 1798305384.806739; Tianhao, 1798305436.450429).** The rise is `C(1200 s)/C_ref - 1` for one build and one seed. The case is dropped if

- main does not fail on every seed, or
- the test build does not reduce the rise at 1200 s.

The target is not moved in either case. **Neither applies: the case stays in** (A9). Main fails on every seed. The rule does not say whether the test build must reduce the rise on every seed or on average, or by how much. **That is still open.** The present result does not depend on it: the difference from the reference is smaller on every seed, and within 2 % on every seed.

**Jiheng's reading, not Xi's:** a test build that reduces the rise but stays outside 2 % on any seed fails the target.

**What the case is for.** It remains a supporting check and does not show #496's own case. Design A does not run on this deck, because the prototype refuses condensates (P line 140). If it gets cloud support, **design A must pass the same target on its own. The test build's pass does not count for it.**

**Conditions from Cheng (provisional, not a final ruling):**

- Cloud support in design A is written only if main fails the target and Tianhao's test build (T) meets it. It is a supporting check, and the contact runs come first. Tianhao's runs meet this condition (A9).
- If the test build also fails, the deck does not isolate the problem: no cloud code, and the note says the prototype has no cloud result.
- If main passes, or the builds disagree at the smallest step, no cloud code is written. Cheng called both cases undecided; under the later drop rule the case is dropped if main passes on any seed.
- Scope if it goes ahead: one condensate, Cartesian, FP64, no settling. Every other condensate path stays refused at setup, with a test.
- Builds are compared on one grid only, the 100 layers of the deck. In the pilots, going to 200 layers changed the cloud mass more than the time step did.
- The case does not reproduce #496 and says nothing about rain or fallout.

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
2. **It settles as the step falls.** Each halving in pilot 1 changes the cloud mass by 3.32, 1.59, 0.75, 0.51, 0.28 and 0.13 %. For seed 1 the criterion of A4 is first met at 18.75 s. In Tianhao's runs of main (1798305920.276039) it is already met at 37.5 s for seeds 2 and 3: from 300 s down, the halvings change the cloud mass by 0.51, 0.36, 0.20 and 0.10 % for seed 2, and by 0.64, 0.44, 0.24 and 0.11 % for seed 3. These four-step series are Tianhao's, from the unrounded output (1798312766.842929), and agree with the rounded masses in the first post; the pilots here stop at 150 s for these seeds.
3. **The donor-cell flux of #496 is there.** In pilot 4, `|M| dy / 2` for vapour through the face at 189 km, just above the cloud base, averages 1.4e-6, 2.0e-6, 2.5e-6 and 3.8e-6 kg/m2/s at 150, 300, 600 and 1200 s (third Runge-Kutta stage, 48 h, my own diagnostic). It grows more slowly than the step, so it does not vanish quickly at small steps. That this flux causes the extra cloud here is a hypothesis: only a run that changes the species transfer can test it. Tianhao's runs do change it, and the extra cloud goes away (A9). That fits the hypothesis but does not prove it.
4. **Round-off noise does not matter:** the mean cloud changes by less than 1e-10 relative.
5. **Layer thickness matters more than the step.** At 300 s, 200 layers give 3.112 against 3.774 with 100 layers, 18 % less. The growth with the step falls to 1.1 % (1200 against 300 s; 5.0 % with 100 layers). A donor-cell flux would behave this way. The reference is therefore valid only for the same grid.
6. **The 24 km strip is not usable.** Its cloud mass *falls* as the step grows, by 7.8 % from 1.5 to 12 s, and it has not settled at 1.5 s. I do not know why. This variant is not proposed.
7. **The explicit scheme runs on the same deck.** After 2 hours it gives 0.868 at both 1.25 and 0.625 s, against 0.863 with the column solve at 1.25 s.
8. **Water** closes to 5e-14 relative or better over 120 hours. Total energy with `rho g z` drifts by 1.7e-10 to 2.5e-10 in pilot 1 and by 1.4e-9 with the stronger wind at 1200 s. This is not a loss of energy: A8 explains it.

The deck was fixed before I looked at any step dependence, except for the two edits in pilot 13 and a rewrite of numbers in the YAML. Pilots 2, 3 and 5 to 11 vary it to see how robust the result is. None of them was adopted to raise the sensitivity.

**Test build:** it starts and forms cloud (600 s, 6 hours, 36 steps, no redo). With its switch unset, a 120-hour run at 1200 s equals main bit for bit. I did not compare its cloud mass with main's; Tianhao did (A9).

## A7. Run list and cost

Measured on main: about 0.04 s per step at 100 layers, 0.06 s at 200 layers, 0.023 s with the explicit scheme. All CPU, one thread, shared machine.

| Runs | Steps | Cost, CPU hours |
|---|---:|---:|
| One series, 1200 to 18.75 s, one build, one seed | 45,720 | 0.5 (measured rate) |
| Main and test build, 3 seeds: **run by Tianhao** (A9) | 274,320 | 3 (estimate, test build assumed equal to main). Tianhao reports 0.95 for the test build's 21 runs |
| Design A with D, P and B, 3 seeds: **not planned,** the prototype refuses this deck | 411,480 | 4.6 if a step costs what main's does; not known |
| Explicit cross-check at 1.25 s, 120 hours, 3 seeds | 1,036,800 | 6.5 |
| 200 layers, 1200 to 75 s, one build, one seed | 11,160 | 0.2 |
| Key-off check, 20 steps, each deck | small | - |

The runs are independent and can go side by side.

## A8. The energy drift, and what K1 measures

**Result: main does not lose energy here. My diagnostic used the wrong potential energy.** Main's gravity work conserves `E + P`, not `E + rho g z`. With `E + P`, main closes to 3e-17 per step or better, far below 1e-13.

`P = sum V [rho g z - g1 (h^2 / 12) d rho/dz]`, with `g1 = -g`, layer thickness h and main's three-point slope. The second term is the potential energy of the density slope inside a cell. Main books its work on every Cartesian grid (M `src/hydro/hydro_forward.cpp:1473-1493`), states the formula in M `src/hydro/gravity_work.hpp` at `corrected_pe_work`, and prints `E` and this `P` in its own cycle line (M `src/diagnostics/budget.cpp:325-335`).

Unscored, main only, script [`k1_budget.py`](k1_budget.py). Normalisation: change of the cell sum over one step, divided by the sum of the absolute cell values at the start of the step (R line 40; exports are taken as zero because both x1 ends are closed). Sums for the state are in 80-bit extended precision.

The variants change one or two lines of the deck: `xH2O: 0` (no water), `wind: 0` or `30`, `nx1: 200`, `implicit-scheme: 0`. A run without gravity was tried, but the driver cannot balance a column at g = 0, so it did not start.

Largest change in one step:

| Run | Steps | Mass | Water, sum | E + rho g z | E + P |
|---|---:|---|---|---|---|
| the deck, 1200 s, 40 h | 120 | 5.4e-18 | 3.5e-17 | **3.7e-12** | 6.2e-18 |
| the deck, 600 s, 40 h | 240 | 7.8e-18 | 3.5e-17 | **1.3e-12** | 7.6e-18 |
| the deck, 300 s, 40 h | 480 | 6.4e-18 | 3.5e-17 | **8.5e-13** | 7.5e-18 |
| no water, 1200 s, 40 h | 120 | 6.2e-18 | - | **3.0e-12** | 8.1e-18 |
| no water, 300 s, 40 h | 480 | 7.5e-18 | - | **4.5e-13** | 6.9e-18 |
| no seed wind, 1200 s, 40 h | 120 | 3.1e-17 | 5.6e-17 | **6.0e-13** | 2.9e-17 |
| no seed wind, 300 s, 40 h | 480 | 3.5e-17 | 7.3e-17 | **4.9e-13** | 2.9e-17 |
| no seed wind, no water, 300 s, 40 h | 480 | 3.7e-17 | - | 3.1e-17 | 3.1e-17 |
| 200 layers, 600 s, 40 h | 240 | 5.6e-18 | 3.3e-17 | **1.7e-13** | 6.1e-18 |
| explicit scheme, 1.25 s, 0.5 h | 1440 | 8.5e-18 | 3.8e-17 | **3.2e-12** | 7.5e-18 |
| explicit scheme, no water, 1.25 s, 0.5 h | 1440 | 7.5e-18 | - | 9.2e-14 | 7.9e-18 |
| the deck, 1.25 s, 0.5 h | 1440 | 8.1e-18 | 3.6e-17 | **4.0e-13** | 6.9e-18 |
| no water, 1.25 s, 0.5 h | 1440 | 7.8e-18 | - | 5.9e-15 | 7.9e-18 |

Bold: above 1e-13. Vapour and cloud alone change by phase change, up to 3.7e-5 of the vapour in the first step; only their sum is conserved. In the runs with a seed wind, momentum along x2 changes by at most 1e-17 per step, relative to the sum of its absolute values. Momentum along x1 was not measured, because it needs the wall pressure.

Accumulated over 120 h:

| Run | Steps | Mass | E + rho g z | E + P |
|---|---:|---|---|---|
| the deck, 1200 s | 360 | +6.6e-16 | -2.5e-10 | +1.0e-15 |
| the deck, 600 s | 720 | +1.3e-15 | -1.9e-10 | +2.1e-15 |
| no water, 1200 s | 360 | +7.3e-16 | -2.1e-10 | +1.1e-15 |
| seed wind 30 m/s, 1200 s | 360 | +7.3e-16 | -1.4e-9 | +1.1e-15 |
| 200 layers, 1200 s | 360 | +7.6e-16 | -5.2e-11 | +1.1e-15 |
| 200 layers, 600 s | 720 | +1.5e-15 | -2.6e-11 | +2.1e-15 |

**How it grows.** `E + rho g z` follows the simulated time, not the step count: after 40 h it is -1.3e-10, -1.2e-10 and -1.2e-10 at 1200, 600 and 300 s, so the change per step falls with the step. It is the change of the slope term, which depends only on the density profile. `E + P` and mass grow with the step count, by about +3e-18 and +2e-18 per step. That is steadier than a random walk. The next part shows where it comes from.

### 1200 s against 300 s over 120 h

Same starting state, build and normalisation. "First 360" compares the same number of steps (30 h at 300 s against 120 h at 1200 s). Residual per step, signed mean / RMS / largest, then the total.

| Quantity | Run | 1200 s, 360 steps | 300 s, 1440 steps | 300 s, first 360 |
|---|---|---|---|---|
| Total mass | deck | +1.8e-18 / 2.5e-18 / 6.6e-18; +6.6e-16 | +2.0e-18 / 2.6e-18 / 8.0e-18; +2.8e-15 | +2.2e-18 / 2.8e-18 / 6.4e-18; +7.8e-16 |
| Dry gas | deck | +1.7e-18 / 2.5e-18 / 6.6e-18; +6.3e-16 | +1.9e-18 / 2.7e-18 / 8.0e-18; +2.8e-15 | +2.1e-18 / 2.8e-18 / 6.3e-18; +7.6e-16 |
| Vapour plus cloud | deck | +4.8e-18 / 8.0e-18 / 3.5e-17; +1.7e-15 | +2.7e-18 / 4.9e-18 / 3.5e-17; +3.9e-15 | +5.0e-18 / 8.3e-18 / 3.5e-17; +1.8e-15 |
| E + P | deck | +2.8e-18 / 3.2e-18 / 6.9e-18; +1.0e-15 | +2.9e-18 / 3.2e-18 / 8.4e-18; +4.2e-15 | +2.8e-18 / 3.2e-18 / 7.0e-18; +1.0e-15 |
| **E + rho g z** | deck | -7.0e-13 / 9.8e-13 / 3.7e-12; -2.5e-10 | -1.3e-13 / 1.8e-13 / 8.5e-13; -1.9e-10 | -2.8e-13 / 3.0e-13 / 8.5e-13; -1.0e-10 |
| Total mass (all dry gas) | no water | +2.0e-18 / 2.7e-18 / 6.9e-18; +7.3e-16 | +2.0e-18 / 2.7e-18 / 8.2e-18; +2.9e-15 | +2.0e-18 / 2.7e-18 / 7.1e-18; +7.2e-16 |
| E + P | no water | +3.1e-18 / 3.5e-18 / 8.1e-18; +1.1e-15 | +3.0e-18 / 3.3e-18 / 7.5e-18; +4.3e-15 | +3.0e-18 / 3.3e-18 / 6.8e-18; +1.1e-15 |
| **E + rho g z** | no water | -6.0e-13 / 8.5e-13 / 3.0e-12; -2.1e-10 | -1.1e-13 / 1.5e-13 / 4.5e-13; -1.6e-10 | -2.1e-13 / 2.2e-13 / 4.5e-13; -7.6e-11 |

Vapour and cloud are not conserved one by one. On the deck, vapour changes by up to 3.7e-5 in a step and by -4.5e-4 (1200 s) and -4.3e-4 (300 s) over 120 h, and cloud takes it up.

- **Mass, E + P:** the same per step at both lengths, and the total grows in proportion to the number of steps. A random walk would give 5e-17 to 1.3e-16; the totals are 14 to 35 times larger.
- **Vapour plus cloud:** the same over the same number of steps. Over 120 h the mean is lower at 300 s because the residual is largest in the first steps.
- **E + rho g z:** the residual scales with the step (mean and RMS about 5.5 times larger for a 4 times longer step), and the total follows the simulated time. By the rule's test this is a leak. Here the tested cause is the missing part of the potential energy, not a loss.

**Equal residuals do not prove round-off,** since an error made once per step would look the same. So I measured the round-off of the state update itself: main's own stage update (pyharp's `Integrator`, which main calls) on the real stage states, in FP64 against 80 bit. The increment was taken from the step before, so that it does not already contain the rounding being measured.

| Per step: mean / RMS / largest | Update round-off, 1200 s | Residual, 1200 s | Update round-off, 300 s | Residual, 300 s |
|---|---|---|---|---|
| Total mass, deck | +1.9e-18 / 2.5e-18 / 6.1e-18 | +1.8e-18 / 2.5e-18 / 6.6e-18 | +1.9e-18 / 2.6e-18 / 7.5e-18 | +2.0e-18 / 2.6e-18 / 8.0e-18 |
| E + P, deck | +2.9e-18 / 3.2e-18 / 6.8e-18 | +2.8e-18 / 3.2e-18 / 6.9e-18 | +2.9e-18 / 3.3e-18 / 7.8e-18 | +2.9e-18 / 3.2e-18 / 8.4e-18 |
| E + P, no water | +3.0e-18 / 3.4e-18 / 8.1e-18 | +3.1e-18 / 3.5e-18 / 8.1e-18 | +3.0e-18 / 3.3e-18 / 7.6e-18 | +3.0e-18 / 3.3e-18 / 7.5e-18 |
| Vapour plus cloud, deck | +2.8e-18 / 3.3e-18 / 7.9e-18 | +4.8e-18 / 8.0e-18 / 3.5e-17 | +2.7e-18 / 3.3e-18 / 8.2e-18 | +2.7e-18 / 4.9e-18 / 3.5e-17 |

- **Mass and E + P: the round-off of the update explains the residual,** including its steady sign. Step by step the two are correlated at 0.6 to 0.7.
- **Vapour plus cloud:** the update explains part of it. The rest appears in the third stage, the only one with the saturation adjustment, and is largest in the first steps, when most cloud forms. Rounding when the adjustment writes the two water rows back is a hypothesis; I did not measure it separately.
- **E + rho g z:** at 1200 s its RMS is about 3e5 times the update round-off and over 2000 times the largest effect of `torch.sum`. Round-off cannot explain it.

**Round-off of the diagnostic,** measured on the same states against the 80-bit sums:

| FP64 sum | Largest error of a total | Largest effect on a one-step change |
|---|---|---|
| `torch.sum` | 3.5e-16 | 5.1e-16 |
| one running sum, in storage order or in 20 random orders | 2.2e-14 | at most 4.4e-14 (twice the error of a total) |

Both are below 1e-13.

**What was separated:**

| Possible cause | Test | Outcome |
|---|---|---|
| Definition of the potential energy | same states, `rho g z` against `P` | **the cause:** the drift disappears with `P` |
| Reactions and saturation adjustment | runs without water; stage 3 against stages 1 and 2 | not a source: `E + P` closes the same way |
| Column solve | explicit runs, and both schemes at 1.25 s | not a source |
| Motion | runs without seed wind | not a source |
| Primitive/conserved conversion | there and back on saved states | at most 4e-17 |
| Boundary fluxes | not recorded one by one | a net leak through the ends would show in `E + P`; none does |

**K1 is agreed** ([R2 line 40](https://github.com/jihenghu/snapy/blob/aef4ea38ddb311477be92f236dc6319d21bf975b/notes/454_net_flux_solve/rule-text-454.md?plain=1#L40)). It scores `E + P`. "P is the potential energy whose work the build books"; for main and for a prototype that keeps main's gravity work this is the P above. The limit is "relative residual <= 1e-13 per step in FP64, fixed before the first scored run", and "no relaxation applies". `E + rho |g| z` is "reported alongside, not scored". The test for a leak, a residual that scales with the step, is "for E + P only".

**Why `E + P`:** the earlier text (R line 40) scored `E + rho |g| z`. With that, main fails without any leak, here and on the uniform C1 deck at g = -10 (4.5e-11, B1); it would also fail 1e-12 at 1200 s (3.7e-12). With `E + P`, main's residual is more than three orders of magnitude below 1e-13. **K2 is also at 1e-13:** vapour plus cloud changes by at most 7.3e-17 per step. These figures are for main on this deck, not for design A. The sums should use `torch.sum` or better, not one long running sum. **Still not run:** the vertical momentum part of K1.

---

## A9. Scored runs by Tianhao

**These are Tianhao's runs, not mine, and I did not rerun them.** Sources: 1798307084.001849 and its details file for the test build; 1798305920.276039 for main. I only recomputed percentages from the posted, rounded masses. Values marked as unrounded are from Tianhao's saved output (1798312766.842929); I did not recompute those, only checked that the posted masses allow them.

**Outcome at 1200 s, hours 96-120, limit 2 %:**

| Seed | Main | Test build (v2) |
|---:|---:|---:|
| 1 | +6.72 %, fails | -1.29 %, passes |
| 2 | +3.85 %, fails | -1.10 %, passes |
| 3 | +4.89 %, fails | -1.43 %, passes |

Main fails on all three seeds and v2 passes on all three. **The case stays in.** At 18.75 s the two builds differ by 0.11-0.16 % (Tianhao, unrounded output), against the limit of 1 % (A4, item 5).

**All steps.** Cloud mass is in kg/m2, mean over hours 96-120. Each percentage is relative to the same build's own 18.75 s run with the same seed. Only 1200 s is scored.

| Seed | Step, s | v2 cloud mass | v2, % | Main, % | Use |
|---:|---:|---:|---:|---:|---|
| 1 | **1200** | **3.658** | **-1.29** | **+6.72** | **scored** |
| 1 | 600 | 3.683 | -0.62 | +3.29 | reported only |
| 1 | 300 | 3.695 | -0.30 | +1.68 | reported only |
| 1 | 150 | 3.700 | -0.15 | +0.92 | reported only |
| 1 | 75 | 3.703 | -0.07 | +0.41 | reported only |
| 1 | 37.5 | 3.705 | -0.02 | +0.13 | reported only |
| 1 | 18.75 | 3.706 | reference | reference | reference |
| 2 | **1200** | **4.819** | **-1.10** | **+3.85** | **scored** |
| 2 | 600 | 4.849 | -0.49 | +2.17 | reported only |
| 2 | 300 | 4.862 | -0.23 | +1.17 | reported only |
| 2 | 150 | 4.867 | -0.11 | +0.65 | reported only |
| 2 | 75 | 4.870 | -0.05 | +0.29 | reported only |
| 2 | 37.5 | 4.872 | -0.02 | +0.10 | reported only |
| 2 | 18.75 | 4.873 | reference | reference | reference |
| 3 | **1200** | **4.807** | **-1.43** | **+4.89** | **scored** |
| 3 | 600 | 4.846 | -0.62 | +2.73 | reported only |
| 3 | 300 | 4.863 | -0.28 | +1.43 | reported only |
| 3 | 150 | 4.870 | -0.13 | +0.79 | reported only |
| 3 | 75 | 4.873 | -0.06 | +0.35 | reported only |
| 3 | 37.5 | 4.875 | -0.02 | +0.11 | reported only |
| 3 | 18.75 | 4.876 | reference | reference | reference |

The masses are rounded to 0.001 kg/m2. Every v2 percentage recomputed from them agrees within that rounding; the largest difference is 0.01 points. For v2, every halving from 600 s down changes the cloud by less than 0.4 %, so its reference has settled.

**Two further checks for v2,** from Tianhao's unrounded output (1798312766.842929):

| Check, as defined in A4 | Steps | v2 | Outcome |
|---|---|---|---|
| Settled reference (item 3, proposed): "two halvings in a row change the cloud mass by less than 0.5 % each, and the second changes it by no more than the first" | the five halvings from 600 to 18.75 s | largest change 0.32, 0.26 and 0.34 % for seeds 1, 2 and 3, each from 600 to 300 s; the next halving changes it by 0.15, 0.12 and 0.15 % | met on every seed, first at 150 s |
| Builds at the smallest step (item 5, fixed): "within 1 % at 18.75 s on every seed" | 18.75 s only | below main by 0.16, 0.11 and 0.14 % for seeds 1, 2 and 3 | met on every seed |

The halving from 1200 to 600 s changes v2's cloud by 0.61-0.82 %, more than 0.5 %; the first check does not need it.

**Reported, not scored:**

- **Temperature by level, 1200 s against 18.75 s:** v2 is at most 0.02 K colder, in the top layer. Main is up to 0.08 K colder, at 188 km. At 18.75 s the builds differ by at most 0.002 K.
- **Other hours:** v2 is at -0.56 to -1.03 % over hours 72-96 and -0.73 to -1.25 % over 78-102. Main is at +1.55 to +4.84 % and +1.84 to +4.66 %; the lowest value in each range is seed 2, which would pass.
- **Opposing transfers,** sampled once, after 20 steps: with the switch on, the faces where the vapour flux opposes the total mass flux drop from 8 to 0. For cloud they drop from 17 to 3, so not all are gone. Tianhao's definition (1798312766.842929): "The 20-step sample (seed 1, 1200 s) takes the last Runge-Kutta stage of step 20 and counts, for each species, the inner x1 faces where the species' final flux has the opposite sign to the final total mass flux (dry gas, vapour and cloud), both after the column solve; fluxes below 1e-12 of that species' largest flux in the sample are left out." **In this sample v2 does not meet the draft row "One transfer per face" of A5.** That row is not part of the cloud-mass score. Jiheng proposes to keep the row unchanged for design A. Tianhao has no objection (1798310856.099559). It is still a proposal, open to objections until plan version 2 on Wednesday 2026-12-30.
- **Why v2 misses it** (Tianhao's runs and counts, 1798310856.099559; not recomputed here):
  - The 3 cloud faces left in the 20-step sample all come from v2's fallback to main's transfer.
  - Full run, seed 1 at 1200 s, 120 h: 14,624 cloud faces oppose the total mass flux, and the fallback explains all of them. One count is one face in one stage of one step.
  - For vapour the fallback was never used.
  - **Same definition, different extent.** Both numbers count cloud flux against the *total mass flux*: the 3 for one stage, the 14,624 for all 1,080 stages of the run. The 3 are very likely part of the 14,624, so do not add them. Neither number counts opposing *species* transfers directly; each is a lower limit for the row in A5.
  - **Limits of the two counts** (Tianhao, 1798312766.842929; not recomputed here): Tianhao recounted the 3 from saved fluxes. The 14,624 was only read from saved output, because the raw log had been removed. For the same reason it is not confirmed that the 3 are among the 14,624. The cutoff for small fluxes also differs: for the 14,624 it is relative to the largest flux of the whole run, not of the sample.
  - The full-run count was made on seed 1 only. It says nothing about seeds 2 and 3.
- **Water** closes to 4.9e-14.
- **Switch off:** all 6,489 recorded values equal main's (seed 1, 1200 s).

**Build.** Main `5c9370f02d5034fec7521b1c0c0f11aec6ca56de` with the patch file `net-flux-species-test-v2.patch` applied, run with `SNAPY_VIC_NET=1`. The file is published at jihenghu/snapy `09cbabf160f0ed44572c54944eb2a0c8d32d310d`, but that commit only holds the file, so building it tests the wrong code. Deck and driver are those of `127a5f5e3d408e1ab5223d46735a38b15a2ad6e0`, unchanged. Versions: kintera 2.7.8, PyTorch 2.10.0, GCC 11.5.0; CPU, FP64. The 21 runs took 0.95 CPU hours.

```
SNAPY_VIC_NET=1 python cloud_strip.py cloud_strip.yaml --dt DT --hours 120 --seed SEED --out FILE
```

**Limits:**

- One grid of 100 layers, on CPU, without rain.
- It shows nothing about #496's own case or about design A. Design A must pass the same target on its own, and v2's pass does not count for it.
- That main's extra cloud comes from the donor-cell flux is still a hypothesis.
- Why v2 has slightly *less* cloud at large steps is not known.
- The use of the patch's fallback to main's transfer near empty cells was counted on seed 1 at 1200 s only (above). For seeds 2 and 3 and for the other steps it was not measured.
- The patch is Tianhao's own. This is a test of it on a new deck, not an outside check of the patch.

# Part B. Sihe's decks against the refusal list

I read the decks at M, or where noted. Sihe's rule text is not changed here. This part was first written against the rule as first posted. **It is now checked against the amended text, R,** which answers most of the points below:

- **C2** ([R line 20](https://github.com/cshsgy/snapy/blob/29c5bcf20b055878d445ae310d4ca4226ebb8b53/notes/454_net_flux_solve/rule-text-454.md?plain=1#L20)): "Moving contact under the prototype's net-flux solve, design A key on, 0.65/0.05, g = 0, 384 x 500 m, 2200 s of simulated time, x1 ends driver-filled, scored at 4 m/s [...]: peak |T - 348 K| over the 32 middle layers < 1 K with the closure on; closure off reported alongside (TEST ONLY)."
- **C5** ([R lines 26-30](https://github.com/cshsgy/snapy/blob/29c5bcf20b055878d445ae310d4ca4226ebb8b53/notes/454_net_flux_solve/rule-text-454.md?plain=1#L26)): "both keys off, against the prototype base, on every deck in the list, each deck as it is; key on, closure on against closure off (test-only switch), on the uniform-composition decks [...]; closure on with the key off, against the base, on the uniform decks that run scheme 0 [...]. Key on against the base is a reported difference with no bitwise requirement."
- **K1, agreed** ([R2 line 40](https://github.com/jihenghu/snapy/blob/aef4ea38ddb311477be92f236dc6319d21bf975b/notes/454_net_flux_solve/rule-text-454.md?plain=1#L40)): "Scored with the design A key on; reported only with it off (that measures main). Over every run above, step by step, for each of mass, m1, m2, m3 and E + P: [...] Bar: relative residual <= 1e-13 per step in FP64, fixed before the first scored run".

## B1. Decks

"Refused" means with the prototype key on. **Every deck is also refused by line 137 whenever the closure is off.** Handled, pending plan version 2: closure off is reached only by a test-only call that no deck can reach ([R line 12](https://github.com/cshsgy/snapy/blob/29c5bcf20b055878d445ae310d4ca4226ebb8b53/notes/454_net_flux_solve/rule-text-454.md?plain=1#L12)). It is not repeated in the table.

| Deck | Settings that design A refuses | Smallest change |
|---|---|---|
| **straka**, M `examples/straka.yaml` | ideal-gas, line 14 (P 135); LMARS, line 26 (P 135); `implicit-scheme: 0`, line 40 (P 131); one passive tracer, lines 45-47 (P 133) | ideal-moist with one dry species, HLLC, scheme 1, no `scalar` block. R line 30 now says the same; key-off checks use the deck as shipped |
| **straka_single**, M `examples/straka_single.yaml` | ideal-gas, line 15; LMARS, line 27; scheme 0, line 41 | as above; it has no tracer |
| **robert** | **There is no Robert deck on main.** M `docs/derivations/acoustic_cases.py:55-80` builds one from `straka_single.yaml`: ideal-moist and HLLC by default, but FP32 in perturbation form (line 98; P 130) and scheme 0 (from `straka_single.yaml:41`; P 131). The archived `examples/robert.yaml` at `ef23e22abeaf1480747a1ea38364b645a13f0d36` has ideal-gas (17), LMARS (31) and scheme 0 (50) | none needed: R line 30 takes robert out of C5 |
| **bryan**, M `examples/bryan.yaml` | LMARS, line 47 (P 135); scheme 0, line 61 (P 131); condensate, lines 20-23 and 75-78 (P 140) | none needed for C5: R line 30 moves bryan to the cloud tests. `bryan_perturbation.yaml` has HLLC but also FP32 and perturbation (lines 36-37; P 130) |
| **counterflow, uniform column**, K `tests/test_vic_counterflow.py:20-49` | none in the deck itself. The test switches on #454's key (line 61; P 138). The file is on #454's head, **not on main** | leave the #454 key out. The vapour has to be made uniform in the driver (line 72). R line 30 says so |
| **dry deck** | not named in the rule. M `examples/jupiter_crm_dry.yaml` is HLLC (47), ideal-moist (35), scheme 1 (61), no species and no tracer: nothing it sets is refused. It sets no precision; the default is FP64 | the closure on and its gate at 0, because R line 12 refuses closure off even without species. R line 30 names this deck in a small x1-x2 version |
| **C1 contact**, C `tests/test_consistent_temperature.py:24-47` | `implicit-scheme: 0`, line 44 (P 131) | none: R line 18 makes C1 key off only. For a **uniform-composition** version with the key on: scheme 1, closure on, gate 0, vapour uniform. Nothing else it sets is refused. R line 29 uses that version with the key off only |
| **C2 to C4 contacts**, the same deck with scheme 1 | none in the deck. Sihe's drift setup also sets `vic-cancel-counterflow: true` ([part 3 note, line 64](https://github.com/cshsgy/snapy/blob/a719fc803cc7f48bcbe1302a8661119093be1f35/notes/454-part3-moving-contact.md?plain=1#L64); P 138) | solved in R: no #454 key (line 36), gate 0 (line 11). C2's ends are driver-filled (line 20), which line 136 accepts |

### Plan limits that the four excluded or changed decks break

Each line is one limit of P. Settings are quoted from the deck as it is on M. "-" means the deck keeps that limit.

| Plan limit | straka (`examples/straka.yaml`) | straka_single (`examples/straka_single.yaml`) | robert (built by `docs/derivations/acoustic_cases.py`) | bryan (`examples/bryan.yaml`) |
|---|---|---|---|---|
| Equation of state other than ideal-moist, P 135 | `type: ideal-gas`, line 14 | `type: ideal-gas`, line 15 | - (ideal-moist, script line 79) | - (ideal-moist, line 35) |
| Riemann solver other than HLLC, P 135 | `type: lmars`, line 26 | `type: lmars`, line 27 | - by default (HLLC, script line 216); `--solver lmars` breaks it | `type: lmars`, line 47 |
| Scheme other than 1, P 131 | `implicit-scheme: 0`, line 40 | `implicit-scheme: 0`, line 41 | `implicit-scheme: 0`, taken from `straka_single.yaml:41` (script line 52) | `implicit-scheme: 0`, line 61 |
| Passive scalars, P 133 | `nvar: 1`, lines 45-47 | - | - | - |
| FP32 and the perturbation form, P 130 | - | - | `precision="float32", perturbation=True`, script line 98 | - (`bryan_perturbation.yaml` breaks it, lines 36-37) |
| Condensates, P 140 | - | - | - | `H2O(l)`, lines 20-23, and its reaction, lines 75-78 |
| Closure off, P 137 | no closure key | no closure key | no closure key | no closure key |

None of the four breaks any other line of P 125-140. Bryan's vapour and cloud fractions are also not uniform, which is a limit of C5, not of the setup.

### Deck use, confirmed by Sihe

- **Both keys off:** every deck as it is, bitwise against the base.
- **Key on:** straka and straka_single with the smallest change (ideal-moist with one dry species, HLLC, scheme 1, no scalar block); the uniform counterflow column from K `tests/test_vic_counterflow.py`, with the #454 key left out and the vapour made uniform in the driver; a small x1-x2 version of `examples/jupiter_crm_dry.yaml`.
- **robert and bryan** are out of the key-on check.
- **C1** is key off only. It is reported under K1 and not scored with the key on.
- **C2 to C4** leave out `vic-cancel-counterflow`.
- **What is compared:** key on against the base is a reported difference. Key on, closure on against closure off, on uniform decks is bitwise.

This agrees with R, lines 18, 26-30 and 36.

**No deck has a diffusion conflict.** The straka decks carry `K: 75.` (`straka.yaml:68`, `straka_single.yaml:63`), but `examples/straka.cpp` does not read it and the decks have no `diffusion` block. Straka here is therefore run without its usual viscosity.

**Start checks on main,** unscored, without the design A key and the closure, which main does not have (main rejects `consistent-temperature` as an unknown key):

- The uniform C1 deck with scheme 1 loads and runs 20 steps without a redo: g = 0 at -40 m/s and 1.25 s; g = -10 at 0.1 m/s with 27.5 and 110 s.
- `jupiter_crm_dry.yaml` as shipped loads as options only. It has 100 x 200 x 200 cells in four blocks, so I did not start it. A small version (100 x 48 x 1 cells, x2 cells of 12 km, one block, no outputs) runs 20 steps at 2.5 and 5 s. At 20 s it blows up, which is expected: sound crosses a cell in about 6 s.
- In these runs `E + P` changes by at most 1.2e-17 per step. `E + rho g z` changes by up to 4.5e-11 (uniform C1, g = -10) and 2.1e-12 (dry deck).

`nb2: 2` in `straka.yaml:8` splits x2, not x1, so line 126 does not apply. All x1 ends are reflecting (P 136 does not apply).

## B2. Points in the rule itself

1. **Closure off with the key on (C2 to C5): handled, pending plan version 2.** C2 and C4 now score the closure-on run only and report closure off as TEST ONLY. C3 and one check of C5 still compare the two, through the test-only call of R line 12.
2. **C5 bitwise with the key on: solved.** The check is now closure on against closure off, both with the key on. Key on against the base is only reported. The closure's own comment says faces with a uniform stencil stay bit-identical (C `src/recon/reconstruct.hpp:123-125`).
3. **Bryan and robert: solved.** Both are out of C5.
4. **C1 and K1: solved.** C1 is key off only, and K1 is scored only with the key on.
5. **K1's energy: solved.** K1 now scores `E + P` ([R2 line 40](https://github.com/jihenghu/snapy/blob/aef4ea38ddb311477be92f236dc6319d21bf975b/notes/454_net_flux_solve/rule-text-454.md?plain=1#L40)). `E + rho |g| z` is not what main's gravity work conserves: with it, main would miss the limit at 8.5e-13 (300 s) to 3.7e-12 (1200 s) per step without any leak. With `E + P` main closes to 3e-17 or better. See A8.

## B3. Face areas that vary with height

**The existing rows cover them; a new row is not strictly needed.** Line 128 refuses every non-Cartesian grid and gives varying face areas as the reason. In a Cartesian grid the x1 face area is `dx2 * dx3`, the same at every height, also with stretched layers (M `src/coord/coordinate.cpp:545-554`). The only exception is a cut cell, where it is multiplied by the open fraction (same lines), and line 127 refuses that.

Sihe's rule lists the cubed sphere and height-varying face areas separately. For a one-to-one match, line 128 could be split into two rows, or its message could name both. That changes no behaviour.

## Not checked

- No design A run: there is no code.
- Tianhao's scored runs (A9): not rerun here.
- Whether the closure at C runs with straka as shipped (ideal-gas, LMARS), as R line 29 asks. Its guards do not refuse it (C `src/hydro/hydro.cpp:52-80`); I did not run it.
- The vertical momentum part of K1: agreed, but not run.
- The refusals themselves: they are planned, not written. The table compares decks with the plan's text.
- Whether the other modified decks in B1 run. Only the two start checks above were made, on main.
- Why the 24 km strip behaves differently (A6).
- CUDA, three dimensions, several blocks, the filter with this deck.
