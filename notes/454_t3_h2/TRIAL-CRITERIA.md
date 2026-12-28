# Criteria of the unscored checks of run_t3_h2.py

Written before the first run. All runs here are 3 steps, on CPU, and **unscored**. No temperature error is compared with 0.3 K.

1. **Noise, both g, filter on and off, rule D** (4 runs). Pass if in every run: 3 steps are accepted, 0 rejected; every saved value is finite; the starting state is bitwise the same with the filter on and off; the states after step 3 differ in at least one value between filter on and off.
2. **No noise, g = -10, rule D, filter on and off** (2 runs, test-only option). No pass limit: reported is whether all saved states are bitwise equal, and if not, the largest difference and whether the columns are still equal to each other. Xinyue found them bitwise equal.
3. **Refusals.** Pass if each exits non-zero, names the setting, and makes no output directory: g = 0, another cfl, another step, another width, another number of columns, another seed, another noise, an unknown option, a shortened option name, an unknown face rule, `--no-noise` with `--full`, 20 steps through `--steps`, neither or both of `--full` and `--steps`, an existing output directory, a snapy that is not the prototype.
4. **Every arm starts.** Rules P and B, filter on, noise, both g (4 runs): the same conditions as in 1, without the comparison of on and off.
5. **The error formula** gives the same number, bit for bit, as `prim` of the recorded `two.py` (line 39) with the window of `cases.py` (line 18), on the saved states of 1.
6. **Repeat.** One run of 1 made twice gives bitwise the same saved arrays.

## Added after the first run

- **"Every saved value is finite" was too wide.** The first pass of the check failed in all 10 runs on one array only: `floor_cell_totals` holds `inf` in its last two entries, the smallest scale among the floored cells, when no floor acted. The model states, errors, solve counters and all other floor arrays were finite. The check now leaves out these two entries, and only where the counts and the changes beside them are 0. No run was repeated and `run_t3_h2.py` was not changed.
- **End-of-run paths**, on gas of uniform composition so that it is not a T3 case: a 2-step run through `--full` ends with exit 0 and a complete `meta.json`; a run whose wind is made far too strong ends with exit 3 and "not a pass".

## Added with the floor marks (points 1-6 agreed), written before these checks ran

- **Marks** (`check_t3_h2.py floors`). The rule is F1-F3, lines 49-66 of `rule-text-454.md` at cshsgy/snapy `272b87be6bb6137ce28731823648c3c8c08a05b5`. The check must fail on the driver of `1f6242345cf2d7e1eb207f9b19c745548d1d75a6` and pass on the changed one.
  - *Real floor events through the driver*, one step of `--full` on gas of uniform composition, which is not a T3 case. A pressure floor that acts in stage 1 or 2 only, in an accepted step: marked, not a pass. A species set to -1e-17 of the cell's density after stage 1, repaired by snapy: exempt, not marked. The same at -1.5e-13: marked, not a pass. *(First written as -1e-12 and on gas without water: snapy rejects both steps, so no accepted step had the floor. Changed before the driver was.)* No floor: not marked.
  - *Made-up records* for what is not cheap to produce: each floor type below and above 1e-13, no scale, a size that was not recorded, the run total, the types that are never exempt, two partial densities that only together pass the limit, and floors of a rejected attempt.
- **Trials.** 1, 2 and 4 to 6 are repeated with the changed driver. For rule D every saved state must be bitwise that of the earlier 3-step trials.
