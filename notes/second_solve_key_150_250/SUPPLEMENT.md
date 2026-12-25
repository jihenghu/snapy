# Counterflow key in both solves: 150 s and 250 s steps, clamp meters, exact rms errors

Supplement to the note "Counterflow key in both solves: heat and stability with the filter on"
(chengcli/snapy#454). Private test, not proposed for merge.

- **250 s: both solves grows faster** than first solve only (2.12-2.22 against 1.61-1.63 per step). Rule: both worse.
- **150 s: no difference** (2.02-2.09 against 2.02-2.05 per step). Rule: no difference.
- With the earlier 200 s point, "both" is worse at two of these three steps and better at none.
- Neither choice is stable at any of the three steps.

Code: `03020267e440cf296843a3660e35461813f8b988`, built from clean source; the finished CPU build was reused. FP64, one thread per run.

## Rule

`RULE-150-250.md`, SHA-256 `6fe87596e7255f402ab6c88bb4497d9acf12e9878e6c0258cd86bda200efeafd`, recorded
2026-12-25T19:19:10Z, before any new run and not changed since. It keeps the earlier limits and judges each step size alone.
The 200 s results were known when it was written.

## Growth per step

Contact at rest, water 0.80 below and 0.05 above, 10 m/s2, filter on. 500 steps, mean of the last 400, seeds 12, 13, 14.

| step | key off | first solve only | both solves | both minus first (means) | excess growth, both / first | rule |
|---|---:|---:|---:|---:|---:|---|
| 150 s | 1613-1615 | 2.021-2.048 | 2.021-2.087 | 0.013 | 1.01 | no difference (ranges overlap) |
| 200 s, repeat | 3414-3417 | 1.086-1.117 | 1.235-1.274 | 0.162 | 2.67 | both worse |
| 250 s | 4887-4893 | 1.615-1.626 | 2.118-2.220 | 0.565 | 1.91 | both worse |

- The 200 s repeat with the earlier script gives the earlier values to all printed digits.
- No case is void: every run finished 500 steps; the state at rest moves by at most 1.3e-5 of the perturbation per step;
  the second-solve key changes the water flux by at least 1.2e-3 of its maximum (limit 1e-6).
- At 200 and 250 s the factor swings from step to step (250 s: 0.83-3.4 first only, 0.29-16 both), so only long means are given.
- Growth is not monotonic in the step size: for first only it is 2.03, 1.10 and 1.62. The cause is not known.

**Added later, not part of the rule.** Six more seeds (15-20), and one batch whose start differs by round-off:

| step | first only, seeds 15-20 | both, seeds 15-20 | first only, round-off batch | both, round-off batch |
|---|---:|---:|---:|---:|
| 150 s | 2.049-2.088 | 2.051-2.088 | 2.021-2.048 | 2.021-2.087 |
| 200 s | 1.086-1.123 | 1.225-1.293 | 1.077-1.117 | 1.151-1.280 |
| 250 s | 1.611-1.623 | 2.210-2.220 | 1.605-1.621 | 2.118-2.220 |

These agree with the verdicts. The round-off batch was an accident: a molar mass in the first version of the new script
differed in its last digit. At 200 s that alone moved one "both" run from 1.24 to 1.15, so the three-seed range at 200 s
understates the scatter.

## Clamp meters

Both were read after each step. `clamp_residual` is a running maximum that no solver code reads, so it was zeroed before each
step. With this reading in place, the growth factors equal those of the earlier script to all printed digits (checked bit for
bit on one 200 s run).

| meter, 150, 200 and 250 s | key off | first solve only | both solves |
|---|---:|---:|---:|
| `dry_clamp_step`, steps above zero | 0 of 4500 | 0 of 4500 | 0 of 4500 |
| `clamp_residual`, largest | 7.5e-16 | 9.7e-16 | 9.8e-16 |

One step from the same state with each arm, 1350 states:

| pair | `dry_clamp_step` differs | `clamp_residual` differs | largest difference |
|---|---:|---:|---:|
| first only against off | 0 | 1275 | 5.0e-16 |
| both against off | 0 | 1267 | 5.0e-16 |
| both against first only | 0 | 1094 | 4.3e-16 |

No clamp acted in any arm, and the residual differs only by round-off. The perturbation is kept near 1e-3 K, so these runs
do not press the clamps. They do not show what happens where a clamp does act.

## Rms errors behind "5 % and 8 % larger"

Recomputed from the saved temperatures of the earlier heat runs: final time, filter on at the full step, against a filter-off run with
a 4 times smaller step.

| case | first solve only (K) | both solves (K) | both larger by |
|---|---:|---:|---:|
| 10 s | 0.0677947512 | 0.0713538679 | 5.25 % |
| 60 s | 0.2565060661 | 0.2762444924 | 7.70 % |

"5 % and 8 %" is right. 4.4 % and 7.4 % come from dividing values already rounded to three decimals
(0.071/0.068 and 0.276/0.257). Against a step 8 times smaller the figures are 3.23 % and 7.05 %. The reference is not converged, so this
shows no accuracy gain for "both"; it does not establish a loss.

## Why the heat result is not a gain

The earlier rule needs the largest temperature difference from the filter-off run to fall by at least 20 %, both at its
peak and at the final time, at both step sizes.

| case | quantity | first only (K) | both (K) | fall | 20 % met |
|---|---|---:|---:|---:|---|
| 10 s | peak | 0.3726 | 0.3172 | 14.9 % | **no** |
| 10 s | final | 0.2054 | 0.0941 | 54.2 % | yes |
| 60 s | peak | 0.2524 | 0.1790 | 29.1 % | yes |
| 60 s | final | 0.2484 | 0.1051 | 57.7 % | yes |

One of the four fails, so the rule is not met.

## Difference between 03020267 and b495250d

`git diff --numstat b495250d46ffa780a8ea830daa4243a84991971e 03020267e440cf296843a3660e35461813f8b988`:

```text
88	0	notes/second_solve_key_test/README.md
70	0	notes/second_solve_key_test/second_solve_key.py
6	1	src/implicit/implicit_hydro.cpp
```

It is one commit. The whole source change:

```diff
+#include <cstdlib>
...
-  bool cancel = !base.defined() && counterflow_enabled(du.scalar_type());
+  // DIAGNOSTIC ONLY: SNAP_DIAG_SECOND=1 also pairs the filter's second solve
+  // with the net transfer already in the register (A + B of the first solve).
+  auto* second = std::getenv("SNAP_DIAG_SECOND");
+  bool cancel = (!base.defined() || (second && second[0] == '1')) &&
+                counterflow_enabled(du.scalar_type());
```

With the variable unset or not starting with `1`, the condition is the one at `b495250d`.

## Limits

- H2O only, CPU only, FP64, one contact (0.80/0.05), contacts at rest. No moving contact with the filter on, no CUDA.
- The cost of the key in the second solve was not timed.
- Growth is that of a small perturbation; it says nothing about the size a disturbance finally reaches.
- Why "both" is worse at 200 and 250 s but not at 150 s is not known.

## Files and commands

`results.csv` has every run: `rule`, `later_seeds` and `first_batch_roundoff_different`. The later seeds and the repeat
used the earlier `grow.py`, printed in the earlier note, without clamp meters.

```bash
export PYTHONPATH=<installed build> TESTS=<repository>/tests OMP_NUM_THREADS=1
python contact_growth_clamp.py {a,b,c} {150,200,250} {12,13,14} > run_<step>_<arm>_<seed>.json
python summarize.py run_*.json
LAST=400 python grow.py {b,c} 0.8 {150,200,250} 10 500 0 {15..20}     # later seeds
```
