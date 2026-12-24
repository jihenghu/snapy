# CANOE-147: frozen rules for the new JW06 gate-6 score

Frozen before any run at the scored head. Not to be changed after the first run starts. The SHA-256 of this file is stored in every run's manifest, and the scorer refuses runs that carry another hash.

Sources: Cheng's ruling Ev0CV0949ME0 (thread message 1797958721.684959); the options note `canoe147-options-draft.md` (sha256 `f678dd53d356c1c18bc2b30cdf7f76b418f90eb99c1c3f799dcbb82b648642d6`); the gate text `docs/derivations/perturbation-form.md:2945-2953` at chengcli/snapy `899c6d70e8f02446a47e56688a22d42b55929ae8`.

## 1. The five points of the ruling

1. **Surface pressure:** column weight, g x column mass per area. The bottom-cell mean and rms are recorded beside it, and the bottom-cell order is reported.
2. **T850 floor:** the rounding bound of the options note (option 2A), scored on the maximum. If day 3 misses, the miss stands and goes to Cheng with the rms ratio and the count of columns over the limit. No switch to rms after the score is seen.
3. **Observed order:** each arm's own convergence over C24/C48/C96, with the P64 - stock gap reported beside it.
4. **Columns below 850 hPa:** a column is excluded from T850 if any arm is below 850 hPa there. The count is reported.
5. **Grids:** C24, C48 and C96, all to day 3. C24 and C48 run first; C96 P32 and C96 storage-only run last. One score, when every run is in. No rule changes from partial results.

## 2. Head, arms, times

- Head: chengcli/snapy `899c6d70e8f02446a47e56688a22d42b55929ae8`, one CUDA source build for all arms and grids.
- Arms: **P64** (`dynamics.perturbation`, `precision: float64`), the reference; **P32** (same, `precision: float32`); **storage-only** (the P64 arm with the conserved state rounded to FP32 at t = 0 and after every RK3 stage).
- Deck: `examples/jw06.yaml` and the disturbed state of `examples/jw06.py` at the head, 26 levels, and the reference column of `tests/test_pert_jw06_balance.py`. Strict cuda-graph execution.
- Fixed dt = 1.6357368 s at every grid and arm. 158,461 steps to day 3.
- Output every 6 h from 0 to 72 h, at the first step at or past the mark. Scored times: day 1 = step 52,821 (86,401.25 s) and day 3 = step 158,461 (259,200.49 s).
- Run order: C24 P64, C24 P32, C24 storage-only, C48 P64, C48 P32, C48 storage-only. Then, in a later job: C96 P64, C96 P32, C96 storage-only.

## 3. Formulas

Fields come from the accepted primitive state (total density rho and pressure p) on interior cells. i = 0 is the lowest cell; dz is the uniform cell depth; r_b = x1v_0 - dz/2 is the bottom-face radius; eps32 = 2^-23; R = 8.314462618 / (molar mass of the deck's dry species) = 287.0 J/(kg K). p_ref, rho_ref are the r-only reference column at cell centres.

- **Column weight:** ps = (g / r_b^2) * sum_i rho_i * (r_{i+1/2}^3 - r_{i-1/2}^3) / 3, with g = 9.80616 m/s^2 constant. It counts the mass below the 30 km lid.
- **Bottom-cell pressure:** p_0. Recorded, not gating.
- **T850, u850, v850:** T = p / (R rho), and the eastward and northward wind, interpolated linearly in ln p to 850 hPa in each column.
- **Excluded columns:** p_0 < 85000 Pa in any arm that has a record at that grid and time.
- **Maximum:** over the six panels. **rms and mean:** weighted by the exact equiangular solid angle, over the kept columns.
- **T850 rounding bound (2A):**
  floor = 8 * eps32 * T * ( max|p'| / 85000 Pa + max|rho'| / rho_850 ), T = max T850, rho_850 = 85000 / (R T),
  with p' = p - p_ref and rho' = rho - rho_ref of the P64 arm, each maximum over all cells of the sphere, at the same grid and time.
  Here 8 * eps32 = 9.5367431640625e-7, and T = max T850 is taken over the kept columns of the P64 arm.
  **Value on the old C48 records: 8.967370964794e-5 K at day 1 and 1.073613320678e-4 K at day 3 ("about 1e-4 K").** The gate text says the floor is re-measured at each resolution, so the formula is frozen and the number is recomputed for each grid and day from the new P64 run.

## 4. Limits

- **FP32 rule** (gate text :2945-2951). At each of C24, C48, C96, at day 1 and day 3, for ps, T850, u850 and v850:
  max|P32 - P64| <= 3 * max( max|storage-only - P64|, item-3 floor, 8 * eps32 * max|departure| ).
  The departure is P64 minus the reference-column value of the same quantity (zero for u and v).
  The item-3 floor is the 2A bound for T850. No floor is defined for ps, u or v, so that term is left out there, which can only make the limit stricter.
  24 cells in all. For column weight, the error maximum and rms are both reported.
- **T850:** the verdict is on the maximum. Reported beside it: the rms ratio rms(P32 - P64) / (3 * rms(storage-only - P64)), the count of kept columns with |P32 - P64| over the limit, and the count of excluded columns.
- **Observed order** (gate text :2952-2953, as changed by point 3): order = log2( ||f24 - R f48|| / ||f48 - R f96|| ) >= 0.5, for each arm and each of ps, T850, u850 and v850. R is the solid-angle-weighted 2x2 average onto the coarser grid. For T850 (and u850, v850) a coarse cell is dropped if it or any of its four fine columns is excluded. Three grids give one order, in the max and the rms norm.
- **Bottom-cell order:** the same formula on p_0. Reported, not gating.
- **P64 - stock gap:** max, rms and mean of P64 - stock at each grid, with log2 ratios between grids. Reported, not gating.

## 5. Points the sources leave open

No reading is chosen here. The scorer reports every reading; a verdict is stated only where all readings agree, and otherwise the case goes to Cheng.

- **Norm of the order verdict.** The options note gives both max and rms and has no case where they disagree.
- **Day of the order verdict.** The options note used day 1. The ruling runs all grids to day 3 and names no day. Orders are reported at both.
- **u850 and v850 where p_0 < 850 hPa.** Point 4 names T850 only, but the interpolation is equally undefined for u and v. If the excluded count at a scored time is zero the question does not arise. If it is not zero, u850 and v850 are reported over the kept columns and marked as needing a ruling.

## 6. Conduct

- No gate score, or part of one, is computed from the new runs before all nine are complete.
- A non-finite run counts as a miss and is reported as one.
- Allowed checks before the score: finite state, step count, precision and options in effect, restart, timing.
