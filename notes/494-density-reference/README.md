# #494: today's density reference against a jump-free one

Code: cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a`, CPU, FP64, private diagnostic build. This branch adds notes only.
It is a proposal; Cheng and the team decide.

**Latest: density / reference pressure in each cell (R), rule 4:** 410 of 415 within limits, 5 misses, so it fails the rule: four on the order of convergence on a smooth
column, one on the wind in a column at rest that the key off misses equally. It is the proposed design for the explicit scheme, and worse than today's with the column solve. See
[per-cell.md](per-cell.md), [rule-4.md](rule-4.md) (amended after scoring with the order range as a recorded exception; the verdict stays FAIL), [results-4.md](results-4.md) and [exploratory-4.md](exploratory-4.md).

**Update: the explicit-only form was tested under rule 3 and fails it** (212 of 228 within limits, 16 misses): see
[explicit-only.md](explicit-only.md) for the verdict, the refusals, the split column, the cost and the next option. The text below is the rule 2 stage;
where it proposes the explicit-only form as the next option, the update replaces it.

## Verdict (rule 2, saved before any scored run)

1. **Cause: supported.** At a moving temperature jump in uniform vapour with gravity, today's reference gives 3.7 to 28.7 K. The jump-free
   reference gives at most 0.018 K and meets its limit in 72 of 72 cases. At most 0.08 % of the gravity excess is left.
2. **Candidate as a general replacement: fails.** It meets every limit with the explicit scheme (215 of 215 comparisons) and misses
   all 9 with the column solve at 110 s steps, where contacts at rest or in slow drift go wrong by 9 to 279 K.

The verdict of rule 1 (undecided) stands unchanged.

| Column solve, #454 key on, 348 K, g = -10, 110 s | Today: peak / last, K | Jump-free: peak / last, K | Limit on peak, K |
|---|---|---|---|
| 0.80/0.05 at rest, seeds 41 / 42 / 43 | 0.0013/0.0013, 0.00028/0.00005, 0.0009/0.0009 | 9.4/9.4, 9.1/9.1, 9.4/9.4 | 0.051 |
| 0.90/0.05 at rest | 13.5/13.5, 11.7/11.7, 0.0078/0.0078 | 60.4/60.4, 279 (stops after 8 steps), 74.5/70.2 | 13.6, 11.7, 0.058 |
| 0.80/0.05 at 0.1 m/s | 1.19/1.05, 1.19/1.05, 1.19/1.09 | 10.3, 9.7, 9.6 (peak = last) | 1.24 |

Today's reference is not clean at 0.90/0.05 either. The growth limit of group g is weak: it reads the last 10 steps, where a settled run is at
round-off, so today's reference would also break it for seed 43. The nine misses all fail on peak error as well.

Files: `rule-1.md`, `results-1.md` (first test); `rule-2.md`, `results-2.md` (every scored case); `exploratory-2.md`; `runs-2-scored.txt`,
`runs-2-exploratory.txt` (K) and `runs-2-other.txt` (moving jumps with the column solve, factor on c) hold the raw output.
SHA-256 of the rules: `34926072d545b02c9d775d88170d6e7aaceb4eb3ef3218c48b979ebaf07374b5` and
`19c8c4bc20afb0aa9ef706265c40208cb700509b01968901667a13ffdd4d3efc`.

## The formula

q_i = rho_i / p_i of a cell; p_ref,i and p_f are today's hydrostatic reference pressures of cell i and face f, unchanged.

| | Today | Jump-free (J) |
|---|---|---|
| Cell | rho_ref,i = p_ref,i q_i | rho_ref,i = p_ref,i c |
| Face | linear cp5 of rho_ref, kept if between the two cells, else p_f times the mean of the two q | p_f c, both sides |

- **c** = mean of q over the interior cells of one column, computed at every stage. No ghost cell enters. The stencil is the whole column.
- **Boundaries:** p_ref and p_f are today's there. At reflecting walls the ghost departures are the even mirror of the interior ones, as today.
- **Isothermal column of one composition:** q_i = c = 1/(RT), so J equals today's reference up to round-off.
- **Smooth stratification:** the departure is p_ref,i (q_i - c): smooth, not zero, and WENO reconstructs it. At rest this gives no mass flux, and the
  pressure reference, unchanged, carries the balance. A 400 to 250 K column at rest keeps 7.4e-9 K after 7040 steps with both.
- **At a jump:** the departure contains the jump, so WENO sees it and limits it. That is the repair.

Today's code: q at [src/hydro/hydro_ref_x1_impl.h:111](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro_ref_x1_impl.h#L111), cell and face reference at [src/hydro/hydro_ref_x1_impl.h:259-260](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro_ref_x1_impl.h#L259-L260), cp5 face at
[src/recon/x1_reference.cpp:207](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L207) and [src/recon/x1_reference.cpp:228](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L228), subtraction at [src/recon/well_balanced_x1.cpp:56](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L56),
restoration at [src/recon/well_balanced_x1.cpp:199-200](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L199-L200), closure after it at [src/recon/well_balanced_x1.cpp:217-218](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/well_balanced_x1.cpp#L217-L218).

## Why it fails with the column solve

Measured: the failure needs the column solve with 110 s steps and a composition contact. Uniform vapour with a temperature jump at rest stays below
5e-6 K, and moving jumps at 1.25 s steps are repaired (27.8 to 0.013 K). Hypothesis, not tested: the solve needs face densities that match its own
contact treatment, and a limited face density breaks that. Earlier runs with no density reference grew in the same way.

## Smallest next option (proposed)

**Use J only with `implicit-scheme: 0`; keep today's reference with the column solve.** This is the set-up of groups a to f, which met every limit, and
group g would then run today's code. But the restriction was chosen after seeing the results, so it needs its own rule and unused seeds. It leaves
#494 open for the column solve.

Alternative if the column solve must be covered, **temperature-free reference (K)**: q_i replaced by q_i T_i <1/T>, with <> the interior mean. It keeps the
composition jump and drops the temperature jump, so at uniform temperature it equals today's. Exploratory: moving temperature jumps are repaired
with both schemes (at most 0.018 K), and contacts at rest mostly behave as today. Outside the limits in 4 of 82 cases: two with temperature
and composition jumping together and the closure off (63.8 and 0.59 K, against 224 and 11.8 K today), 0.90/0.05 at rest for one seed
(121 K peak against 13.5 K today), and one growth value at round-off. Not ready.

### Where the change would go

| File and function | Change |
|---|---|
| [src/recon/x1_reference.hpp:246](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.hpp#L246) `X1ReferenceConfig` | a flag for the column constant |
| [src/recon/x1_reference.cpp:75](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/recon/x1_reference.cpp#L75) `X1Reference::evaluate` | with the flag: `dref = pref c`, `dsf_lr = psf_lo c`, skipping the cp5 block |
| [src/hydro/hydro.cpp:717](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro.cpp#L717) `HydroImpl::_hydro_ref_x1` | set the flag from the deck key |
| [src/hydro/hydro.cpp:52-75](https://github.com/cshsgy/snapy/blob/bede14e9930a65ac6919b5128e00b9555191436a/src/hydro/hydro.cpp#L52-L75) construction checks | refuse the key where it is untested: `implicit-scheme` other than 0, `perturbation`, `perturbation-flux`, `float32`, `conversion-order: 4` |

- **Switch:** yes, a deck key, off by default, until CUDA, split columns and the other paths are tested. Off must stay bitwise as today.
- **Closure:** they work together. The closure sets the face density afterwards, only where composition varies; J covers uniform composition, which the
  closure does not touch. With both on, the largest error is 0.027 K at 40 m/s and 0.09 K in the 0.1 m/s drift (today 0.14 K).
- **Columns split into x1 blocks:** c needs a sum over the whole column, otherwise split and unsplit runs differ. One value taken from a single cell is not a
  safe substitute: c wrong by a factor 2 gives up to 0.40 K, a factor 0.5 up to 0.11 K (exploratory).

## RED/GREEN test

`python test_x1_temperature_jump.py` (about 10 s)

| Check | Limit | `bede14e9`, unmodified | J | K |
|---|---|---|---|---|
| 250/348 K, g = -10 | 0.1 K | **28.36, fails** | 0.0098 | 0.0098 |
| 348/250 K, g = -10 | 0.1 K | **13.18, fails** | 0.0146 | 0.0146 |
| 250/348 K, g = -0.001 | 0.1 K | **25.52, fails** | 0.0010 | 0.0010 |
| 348/250 K, g = -0.001 | 0.1 K | **11.49, fails** | 0.0008 | 0.0008 |
| 0.80/0.05 contact at rest | 0.02 K, 1e-3 m/s | 6e-9 K | 6e-9 K | 6e-9 K |

The test covers the explicit scheme only. A change that also touches the column solve needs group g of rule 2 beside it. In a pull request the test
would set the new key; here the private builds select J or K through `SNAP_DIAG_WB`.

## Key off against main (chengcli/snapy#498)

    python keyoff498.py DIR_MAIN DIR_PR OUT            # CPU: 10 of 10 equal bit for bit
    python keyoff498.py DIR_MAIN DIR_PR OUT cuda:0     # NOT RUN YET

It makes each of the ten runs twice with main and once with the PR. `jr.py` takes `device=cuda:0` for it; the default is the CPU and gives the same results as before.

## Commands

    git apply diagnostic.patch            # on bede14e9, then build
    export ISSUE=issue_repro.py           # the script of issue #494, needed by jf.py; tj.py reads it as issue/repro.py
    python jfjobs.py                      # writes the job lists, one run per line: "SNAP_DIAG_WB=.. key=value .."
    SNAP_DIAG_WB=5 python jf.py case=a Tl=250 Th=348 yl=.05 yh=.05 g=-10 V=-40 seed=41
    python jfscore.py runs-2-scored.txt   # results-2.md
    python jf6.py runs-2-scored.txt runs-2-exploratory.txt   # exploratory-2.md

`SNAP_DIAG_WB`: 0 today, 5 J, 6 K, 1 to 4 as in `results-1.md`. `SNAP_DIAG_C`: factor on c. Group g needs #454's key, absent at `bede14e9`: cshsgy/snapy
`27ee739dab9da0d711c320705b80c9af6f6faf0b` (on #454 `b495250d46ffa780a8ea830daa4243a84991971e`) with `src/recon` of `bede14e9`, plus the patch. With the switch
at 0, 9 explicit and all 9 group g runs equal the builds without the patch in every recorded number.

## Not run

CUDA, FP32, several blocks or ranks, columns split in x1, stretched or spherical layers, cut cells, the acoustic filter, `perturbation-flux`,
`conversion-order: 4`, clouds, the closure with the column solve, the column solve without #454's key in group g, steps other than 110 s there, and
the cost of J. The explicit-only option was not scored under a rule of its own.
