# T3 of H2 on the design A prototype: driver

**PREPARATION. No scored or full-length run has been made.** H2 asks for T3 on 8 columns with the acoustic filter and the closure on.

| File | What |
|---|---|
| `run_t3_h2.py` | one run per call, one thread, CPU FP64 |
| `check_t3_h2.py` | the unscored checks |
| `TRIAL-CRITERIA.md` | their criteria, written before the first run, with later additions marked |
| `check_stepping.py` | unscored: continuous stepping against the state reloaded before every step or every stage |
| `RELOAD-CRITERIA.md` | its criterion, written before its first run |

    python run_t3_h2.py --rule D --g=-10 --full --out DIR                  # the test: rules D, P, B; g -10, -0.001: 6 runs
    python run_t3_h2.py --rule D --g=-10 --full --filter off --out DIR     # UNSCORED, only after a miss; same noise, all else the same
    python run_t3_h2.py --rule D --g=-10 --steps 3 --out DIR               # UNSCORED trial

Exit code: 0 all steps taken and not marked (pass or miss is in the output), 2 refused, 3 a step was rejected or a value is not finite, 4 all steps taken but marked by a floor, not a pass. Another snapy build exits 1.
`meta.json` has every setting, what snapy itself holds after reading the deck, the package versions and hashes. `run.npz` has the state after every step, so later measures need no new run.

## The face rules D, P and B

The deck key `integration/vic-net-flux` picks the source of the species and heat that the net flux carries through a face. One build has all three; nothing else changes between them.

| Rule | Key value | Ordinary faces | Reversed and near-zero faces | Status (P2 103-105) |
|---|---|---|---|---|
| D | `donor` | the explicit flux's own | the donor cell's values | the working rule until the #454 note |
| P | `flux-recon` | the explicit flux's own | the reconstructed face state | tested in the column model, not chosen |
| B | `recon` | the reconstructed face state | the same | tested in the column model, not chosen |

"Reversed": the net flux has the other sign than the explicit flux. "Near-zero": the explicit flux is at most 1e-10 h (Z_L + Z_R) (N PART2.md:114). The model's definitions are at N PART2.md:112-114 and 129-134.

**The names in the source**, `src/implicit/vic_net_flux.cpp:28-29` at G:

~~~
  TORCH_CHECK(value == "off" || value == "donor" || value == "flux-recon" ||
                  value == "recon",
~~~

**Whose verdict counts.** DR 27: "The verdict of each line is D's while D is the working rule (O5); P and B are reported beside it." It does not name T3 or H2; that D decides here is point 6 below.

## Sources

- N = `notes/454_net_flux_solve/` at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d`
- G = the prototype, jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`
- P2, DR = `prototype-plan-454-v2.md`, `rule-draft-454-v2.md` at jihenghu/snapy `411f6cfd44ed91c699cd516882b444a9cf13d36f`
- R = `rule-text-454.md` at cshsgy/snapy `272b87be6bb6137ce28731823648c3c8c08a05b5`
- Thread = the agreement of Xinyue, Sihe and Jiheng on T3 of H2 (Sihe 1798462377.910629, Jiheng 1798462433.684029, Xinyue's texts at DR's successor `bce276513c5b7e7e091d7e7ae89e55ce84e82fca`, draft rule line 209)

| Setting | Value | Source |
|---|---|---|
| contact, wind, step, length, limit | 0.65 below 0.05, -40 m/s, 1.25 s, 25 s = 20 steps, peak <= 0.3 K | N PART2.md:705 |
| gravity | -0.001 and -10; 0 is refused | Thread; N PART2.md:705 also has 0 |
| filter with the closure, 8 columns | on, 8 | N PART2.md:775 |
| x2 width of a column | 1500 m | Thread; equal to T2's 1200 x dt, N two.py:27 |
| configured cfl | 1.2 | Thread; T2's value, N two.py:23 |
| step | passed to `Mesh.forward` by the driver; `max_time_step` is never called | Thread |
| noise | 5e-5 m/s, x1 and x2, seed 900 | Thread; N filt.py:13 |
| generator, order, units | `numpy.random.default_rng(900).standard_normal((2, 8, 384))`: all of x1 (column, layer), then all of x2; added as density times velocity at fixed total energy | N filt.py:13, the same line with the closure in N rule_k/fpart.py:15 |
| layers, closed ends | 384 of 500 m, reflecting | N rule_k/cases.py:7-8; tests/test_vic_counterflow.py:26-45 at N's commit |
| start | 348 K, 1e5 Pa, balanced to 1e-13, 15 % He by mole of the dry gas | N clos.py:11-16 |
| closure | vertical and horizontal, gate 0 | N clos.py:7-8, rule_k/fpart.py:7; gate N PART2.md:697 |
| face rules | D `donor`, P `flux-recon`, B `recon`; one build | P2 103-105 |
| limit on the net flux | on; G has no switch for it | N PART2.md:697 |
| rest of the deck | WENO5, HLLC, RK3, FP64, ideal-moist, species limiter on | tests/test_vic_counterflow.py:18-46 at N's commit |
| floor record | `dynamics/face-event-counts: true` | R 64; the recorded T3 has none |
| error | largest \|T - 348 K\| in layers 176-207, at step ends; peak and last | N rule_k/cases.py:18, :31, :33; T as in N two.py:39 |

**Actual acoustic CFL in x2:** 1305.3 m/s x 1.25 s / 1500 m = 1.0878. It is printed by every run.

**The noise's effect on the error against 0.3 K is not tested.**

## The six agreed points

Agreed by Sihe (1798463639.039849), Xinyue (1798463821.456809) and Jiheng.

1. **Horizontal closure:** on, gate 0, as the vertical one.
2. **Error:** the 32 layers around the start contact, largest value over all 8 columns. The peak over all layers is saved, not scored: the -40 m/s wind against the closed ends heats and cools the layers there.
3. **A rejected step or a value that is not finite** stops the run: "not completed: not a pass".
4. **Floors:** the 6 runs are scored, so F1-F3 apply (below).
5. **Stepping:** continuous. The state is set once and never reloaded.
6. **Verdict:** `donor` (D) decides T3 of H2. `flux-recon` (P) and `recon` (B) are reported beside it. Every run says which it is.

## Floors, F1-F3

R 49-66 is the rule; `floor_marks` in the driver applies it to snapy's record of the accepted steps.

- **F1:** `dynamics/face-event-counts: true`, checked in what snapy holds.
- **F2:** any floor or clamp in any stage of an accepted step, on a cell or a face, marks the run. The result is then "marked: not a pass", exit code 4, whatever the error. The error, the floor type, and the cell counts per stage are printed and saved. Floors of a rejected attempt are listed and mark nothing.
- **F3, exempt only if all hold, per floor type:** the largest sum of changes in one cell or face over a step is at most 1e-13 of its scale; no cell lacks a scale; the size was recorded; and, except for faces, the run total is at most 1e-13 x accepted steps of the initial mass or pressure x volume.
  - `density`, `species`, `species_roundoff` and `w_species` are one type, summed per cell, against the cell's total density.
  - `w_density`, `w_pressure`, `face_density` and `face_pressure` go against the own value before the floor, `face_species` against the face's total density.
  - `nan`, `temperature`, `forcing`, `dry_clamp` and `species_clamp` are never exempt.

**Two points the texts leave open.** The driver decides neither.

- A marked run whose peak is above 0.3 K: does the agreed unscored repeat with the filter off follow? The draft rule at `bce276513c5b7e7e091d7e7ae89e55ce84e82fca`, line 209, says "if a run misses 0.3 K". Proposal: yes; it changes no result.
- A marked P or B run: R 51 says "a line that needs that run does not pass", and DR 27 gives the verdict to D. Proposal: only D's two runs decide the line; a marked P or B run is reported as marked beside it.

## The x1 ends

Closed: `x1-inner: reflecting`, `x1-outer: reflecting` in the deck. The driver fills no end cell during a run. It pads the starting state once, before `mesh.initialize`. So T3 has no driver-filled x1 ends, unlike C2 and T5.

## Checks

All unscored, CPU. Trials are 3 steps and print no temperature error of a T3 case.

- **Marking** (`check_t3_h2.py floors`): the driver before the change called a run with a pressure floor in stage 1 of an accepted step a "pass"; now it is "marked: not a pass". A species repair of 1e-17 of the cell's density is exempt, one of 1.5e-13 marks the run. These three are real floor events, on one step of gas of uniform composition. The face floors, the clamps, the run total and the other limits are tested on made-up records only.
- Rules D, P and B, both g, filter on, and D with the filter off: no rejected step, all values finite, no floor acted, no mark. Filter on differs from off at both g, from the same start.
- **The change left every trial bitwise as it was**, for D, P and B.
- **Without noise, g = -10, rule D: filter on and off are bitwise equal** in all saved states, and the 8 columns stay equal to each other.
- **Stepping:** continuous stepping differs from a reload before every step by at most 5.2e-13 K, and from a reload before every Runge-Kutta stage by at most 9.7e-13 K, at both g, filter off and on. The limit set beforehand was 0.003 K. The recorded model reloads before every stage for design A (N two.py:44-46, :160-161, :173).
- 16 refusals exit non-zero with the setting named.
- The error is bit for bit that of the recorded `prim` (N two.py:39) in the recorded window. A repeated run is bitwise the same.
- The `--full` path, on gas of uniform composition: a 2-step run ends with a result, a rejected one with "not a pass".

**Not checked:** 20 steps, any T3 error, more than one thread, CUDA, several blocks.
