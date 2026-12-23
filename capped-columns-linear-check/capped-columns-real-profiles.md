# Linear check on the 567 real capped Jupiter columns, day 6

Offline linear algebra only. No snapy run.

This version corrects the second version, sha256 `98ea70aef29f0c51f2dde2695e4f089cd9fa14e79e4e24061b9627e7247532c0`. Text only; no new runs. Changes:
- The vertical wind of the 8-16 cell wave peaks at level 80, about 12 levels below the cap base, not at level 67. Level 67 came from a density-weighted profile. The argument that the wave's position rules out a cap origin is withdrawn.
- Added where the wave's kinetic energy sits and how it responds to removing or adding top levels. Whether the model lid or the cap drives it is stated as a hypothesis.
- Added the 200 random columns: the 8-16 cell growth is about as common there, so it is not specific to capped columns. The filter/control ratio of 0.95 to 1.00 is marked as a 2-6 cell figure.
- Fourth version, replacing sha256 `5c2b4d65aa3970f3d371f50bb609e6b3727f3ac5dbd6ce3988c4f4b2449fd360` (the changes above are the third version's). Two corrections in section 5. The filter/control ratio at 8-16 cells stays below 1; the 1.01 came from dividing the growth per step by the step length, which ignores compounding. The non-oscillating growth peaks at levels 44 to 85 in the four sampled columns; the earlier 43 to 83 came from a density-weighted profile.

The second version added section 7 (where the profiles come from, and where the fastest columns sit) and the script location. Its results were unchanged from the first version, sha256 `1828a3659607f5891e548b5471652fec8e76b1d053b59471f523a7cccbb91da1`; the table of all columns is section 8.

**Scripts:** jihenghu/snapy at `9c1cb9d99e791cc0da3f828cc5c1ea01a89a358c`, folder `capped-columns-linear-check/`. `run.py` is the main scan, `run2.py` and `longchk.py` the follow-ups, `locate.py` the panel mapping and `mk.py` the tables. The README lists the inputs. The raw per-wave output is not committed; the scripts regenerate it.

## Answer

- **At 2 to 6 cells, none of the 567 columns has a growing oscillating wave** at 1188 s, 1235 s or 412 s. With the filter, the closest is -0.013% per step at both steps, at 6 cells.
- **At 8 to 16 cells, outside the three bands asked for, yes.** A slow oscillating wave grows with the filter and decays in the 412 s control: 315 columns at 1188 s and 324 at 1235 s. The fastest found is 0.0025% per 1188 s step and 0.0029% per 1235 s step, near 10 cells.
- **So columns do grow at 1188 and 1235 s but not at 412 s. By Xi's rule that reopens the Jupiter row.** It is not the fast growth seen on JW06. At 0.0029% per step, the wave takes about 490 days to grow by a factor e.
- **This 8-16 cell growth is not specific to capped columns.** In 200 random day-6 columns, about half grow at the same wavelength points (see section 4).
- **Every column also has non-oscillating growth, in the control too,** at nearly the same rate per second. The filter does not cause it.

**Coverage: these 567 columns only,** picked for seven or more levels at N2 > 1e-5 s^-2, from one dump. The 5,494 columns at 0.5e-5 s^-2 are not covered.

## 1. Inputs and checks

cshsgy/snapy at `602434cd41a4a49b5de353f226953b026d2afe63`, `figs/advlim/column/day6_capped_profiles.npz`, sha256 `d82076d2c6f90d304e410c3e4780025ed840f620b20af398769aeedba41dd64c`.

- **Index:** depth and position match for all 567 columns. Depths recomputed from the stored N2 all match: 7 levels (3 columns), 8 (253), 9 (298), 10 (8), 11 (2), 12 (3).
- **Grid:** 100 levels, same heights as the day-6 mean column. The spacing alternates between 2.992 and 3.008 km because the radius is stored in single precision. The mean is 3.000 km, which is my grid. With exactly 3 km spacing, three columns change depth; one of them drops to no cap, because its top level sits at the threshold.
- **Against the mean column:** p/rho is within -1.3% to +3.1% at every level.

## 2. Method

Each profile is used as given at all 100 levels, through its own p/rho and bottom pressure. Nothing is filled from the mean. The model rebalances the column at rest, which changes p and rho by at most 7.6e-5 (15 columns sampled).

- **Settings:** A12 deck, 100 x 3 km, g = 22 m/s2. Filter at cfl 1.35 strength at 1188 and 1235 s; no filter at 412 s.
- **Main scan:** C48 corner cell, 11 wavelengths from 2 to 6 cells, directions 0, 45, 105 and 135 degrees.
- **"Growing"** means more than 0.0001% per step.
- **Classes, as in my earlier report:** *oscillating wave* (period under 175 h); *real* growth (no oscillation); *very slow pairs* (period over 175 h). I group the last two as non-oscillating. In four sampled columns, every growing slow pair had a period above 3,000 h, so the cut-off does not decide the result.
- **Controls:** the same code reproduces four earlier constructed-column rates, including growth of 0.146% and 0.684% per 1235 s step.

## 3. Oscillating waves, 2 to 6 cells

Rates in % per step. Negative means decay. The last column gives depth, N2 just under the cap (1e-5 s^-2), latitude and longitude of the fastest column.

| Band (cells) | Step | Growing | Fastest | Wavelength | Column |
|---|---|---:|---:|---:|---|
| 2-2.5 | 1188 s | 0 of 567 | -0.0808 | 2.25 | 9 levels, 0.70, 24.5, 105.9 |
| 2-2.5 | 1235 s | 0 of 567 | -0.0836 | 2.25 | 9 levels, 0.70, 24.5, 105.9 |
| 2-2.5 | 412 s | 0 of 567 | -0.0316 | 2.25 | 8 levels, 0.86, -3.6, 229.7 |
| 2.5-4 | 1188 s | 0 of 567 | -0.0889 | 2.51 | 9 levels, 0.82, -53.4, 88.7 |
| 2.5-4 | 1235 s | 0 of 567 | -0.0920 | 2.51 | 9 levels, 0.82, -53.4, 88.7 |
| 2.5-4 | 412 s | 0 of 567 | -0.0345 | 2.51 | 9 levels, 0.82, -53.4, 88.7 |
| 4-6 | 1188 s | 0 of 567 | -0.0134 | 6.00 | 9 levels, 0.73, 35.5, 15.9 |
| 4-6 | 1235 s | 0 of 567 | -0.0129 | 6.00 | 9 levels, 0.73, 35.5, 15.9 |
| 4-6 | 412 s | 0 of 567 | -0.0114 | 6.00 | 9 levels, 0.34, -28.8, 317.8 |

Largest rate per column over all three bands:

| Step | Min | 5% | 25% | Median | 75% | 95% | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1188 s | -0.0336 | -0.0272 | -0.0237 | -0.0221 | -0.0204 | -0.0172 | -0.0134 |
| 1235 s | -0.0347 | -0.0280 | -0.0242 | -0.0225 | -0.0205 | -0.0171 | -0.0129 |
| 412 s | -0.0139 | -0.0134 | -0.0130 | -0.0124 | -0.0119 | -0.0116 | -0.0114 |

Two follow-ups agree, with no growing wave:
- **Each column's own cell shape** (all 567; six wavelength and direction pairs): closest -0.020% per step.
- **Finer directions** (the 28 columns closest to growth; every 15 degrees, seven wavelengths): closest -0.013%.

## 4. Oscillating waves, 8 to 16 cells

This was a side check. These waves are outside the requested bands.

| Wavelength (cells) | Step | Growing | Fastest, % per step |
|---:|---|---:|---:|
| 8 | 1188 s | 0 of 567 | -0.00016 |
| 8 | 1235 s | 2 of 567 | 0.00062 |
| 8 | 412 s | 0 of 567 | -0.00223 |
| 12 | 1188 s | 266 of 567 | 0.00191 |
| 12 | 1235 s | 294 of 567 | 0.00214 |
| 12 | 412 s | 0 of 567 | -0.00022 |
| 16 | 1188 s | 314 of 567 | 0.00083 |
| 16 | 1235 s | 322 of 567 | 0.00091 |
| 16 | 412 s | 0 of 567 | -0.00004 |

- **Fastest column:** 8 levels, N2 under the cap 0.96e-5 s^-2, 30.8 S, 276.6 E. A finer scan of three columns puts the peak near 10 cells: 0.0025% at 1188 s and 0.0029% at 1235 s.
- **Same wave in the control:** at 12 cells it grows 0.0019% per 1188 s step and decays 0.0007% per 412 s step, with the same period (54.8 h) and structure.
- **Where the wave sits.** In that column its vertical wind peaks at level 80, about 12 levels below the cap base. (The first two versions said level 67, more than 20 levels below the cap; that figure came from a density-weighted profile.) Most of its kinetic energy is near the top of the column. Removing the top 8 levels makes it decay; adding 10 levels triples it. Its position therefore does not rule out a cap origin. Whether the model lid or the cap drives it is a hypothesis; I have not separated the two.
- **Depth does not select it:** 199 of 253 columns at 8 levels grow, 120 of 298 at 9, and 5 of the other 16. Median N2 under the cap is 0.79e-5 s^-2 in the growing columns and 0.71e-5 in the others.
- **Own cell shape** (12 and 16 cells): 270 columns grow at 1188 s and 289 at 1235 s, at most 0.0013%. None grows at 412 s.
- **Other storage path** (static reference; three columns): same sign near the peak, and faster, up to 0.0042% at 1235 s.
- **The day-6 mean column behaves similarly but more weakly:** at most 0.00006% per step on the main path and 0.0004% on the static one. This growth is therefore not special to capped columns.
- **200 random columns agree.** In the later run on 200 random day-6 columns (scripts and outputs in jihenghu/snapy at `ddfc32d6df01b3ebc2464bbde4f2a73cbd54b3b2`, same folder), 51.5% grow at 1188 s and 53.0% at 1235 s at the same wavelength points, against 55.6% and 57.1% of the 567. 66 of the 119 random columns with no cap grow too. The 8-16 cell growth needs the filter and the longer step, not a cap.
- **Size:** over one day the fastest wave would grow by about 0.2%. The one-day pair could not show it.
- **Not modelled:** wind, rotation, moisture and damping by the real flow. At rates this small they could easily decide the sign. That is a judgement, not a tested result.

## 5. Non-oscillating growth

**Real growth**

| Band (cells) | Step | Growing | Fastest, % per step | Wavelength | Column |
|---|---|---:|---:|---:|---|
| 2-2.5 | 1188 s | 567 of 567 | 4.3095 | 2.49 | 8 levels, 0.99, 23.5, 23.4 |
| 2-2.5 | 1235 s | 567 of 567 | 4.4739 | 2.49 | 8 levels, 0.99, 23.5, 23.4 |
| 2-2.5 | 412 s | 567 of 567 | 1.5555 | 2.49 | 8 levels, 0.99, 23.5, 23.4 |
| 2.5-4 | 1188 s | 567 of 567 | 7.4129 | 3.99 | 8 levels, 0.99, 23.5, 23.4 |
| 2.5-4 | 1235 s | 567 of 567 | 7.7087 | 3.99 | 8 levels, 0.99, 23.5, 23.4 |
| 2.5-4 | 412 s | 567 of 567 | 2.5825 | 3.99 | 8 levels, 0.99, 23.5, 23.4 |
| 4-6 | 1188 s | 567 of 567 | 7.4088 | 4.01 | 8 levels, 0.99, 23.5, 23.4 |
| 4-6 | 1235 s | 567 of 567 | 7.7045 | 4.01 | 8 levels, 0.99, 23.5, 23.4 |
| 4-6 | 412 s | 567 of 567 | 2.5800 | 4.01 | 8 levels, 0.99, 23.5, 23.4 |

Largest rate per column over the three bands:

| Step | Min | 5% | 25% | Median | 75% | 95% | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1188 s | 0.0386 | 0.0646 | 0.2980 | 2.0135 | 4.4133 | 6.6647 | 7.4129 |
| 1235 s | 0.0402 | 0.0671 | 0.3096 | 2.0929 | 4.5884 | 6.9301 | 7.7087 |
| 412 s | 0.0135 | 0.0225 | 0.1041 | 0.7008 | 1.5368 | 2.3224 | 2.5825 |

| Largest real growth, % per step | 0-0.1 | 0.1-0.5 | 0.5-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | 6-8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Columns at 1188 s | 81 | 97 | 29 | 75 | 70 | 59 | 41 | 42 | 73 |
| Columns at 1235 s | 80 | 96 | 29 | 70 | 63 | 64 | 40 | 33 | 92 |

Filter over control, rate per second (min / median / max over columns):

| Band (cells) | 1188 s | 1235 s |
|---|---:|---:|
| 2-2.5 | 0.948 / 0.991 / 0.997 | 0.946 / 0.990 / 0.997 |
| 2.5-4 | 0.973 / 0.989 / 0.997 | 0.972 / 0.988 / 0.997 |
| 4-6 | 0.973 / 0.991 / 0.997 | 0.972 / 0.991 / 0.997 |

The filter runs grow slightly slower per second than the control in every column, at 2-6 cells (ratio 0.95 to 1.00) and at 8-16 cells (0.984 / 0.998 / 0.998 at 1188 s and 0.983 / 0.997 / 0.998 at 1235 s, min / median / max). The ratio is that of ln(1 + growth per step) / step, using each column's largest real growth in the band at each step. All 567 columns contain at least one slightly unstable layer (N2 < 0), and growth is faster where that layer is more unstable (rank correlation -0.96). In four sampled columns (62, 192, 244 and 544 in section 8) its vertical wind peaks at levels 66-67, 44, 50 and 85, below the cap. This looks like dry convection in a model with no moist physics; I have not tested that further.

**Very slow pairs**

| Band (cells) | Step | Growing | Fastest, % per step | Wavelength | Column |
|---|---|---:|---:|---:|---|
| 2-2.5 | 1188 s | 567 of 567 | 0.0462 | 2.49 | 8 levels, 0.75, 37.8, 131.2 |
| 2-2.5 | 1235 s | 567 of 567 | 0.0479 | 2.49 | 8 levels, 0.75, 37.8, 131.2 |
| 2-2.5 | 412 s | 567 of 567 | 0.0163 | 2.49 | 8 levels, 0.75, 37.8, 131.2 |
| 2.5-4 | 1188 s | 567 of 567 | 0.0492 | 3.00 | 8 levels, 0.75, 37.8, 131.2 |
| 2.5-4 | 1235 s | 567 of 567 | 0.0511 | 3.00 | 8 levels, 0.75, 37.8, 131.2 |
| 2.5-4 | 412 s | 567 of 567 | 0.0174 | 3.00 | 8 levels, 0.75, 37.8, 131.2 |
| 4-6 | 1188 s | 567 of 567 | 0.0752 | 6.00 | 8 levels, 0.75, 37.8, 131.2 |
| 4-6 | 1235 s | 567 of 567 | 0.0780 | 6.00 | 8 levels, 0.75, 37.8, 131.2 |
| 4-6 | 412 s | 567 of 567 | 0.0270 | 6.00 | 8 levels, 0.75, 37.8, 131.2 |

Filter over control, rate per second (min / median / max):

| Band (cells) | 1188 s | 1235 s |
|---|---:|---:|
| 2-2.5 | 0.631 / 0.968 / 1.041 | 0.630 / 0.966 / 1.040 |
| 2.5-4 | 0.755 / 0.985 / 1.025 | 0.754 / 0.984 / 1.023 |
| 4-6 | 0.938 / 0.981 / 0.991 | 0.934 / 0.980 / 0.990 |

In the 2-2.5 and 2.5-4 cell bands, one column runs up to 4% faster per second with the filter, an excess of at most 1.1e-8 per second. It also grows in the control. All other columns are slower with the filter.

## 6. Limits

- One capped column is repeated horizontally. Real neighbours differ, so these are not rates for the planet.
- Left out: moisture and latent heat, wind and shear, rotation, horizontal temperature gradients, panel seams, single-precision rounding, sedimentation and nonlinear effects.
- The long-wave check covers 8, 12 and 16 cells at 45 and 135 degrees for all columns. The count of growing columns is therefore a lower bound.
- The filter and the longer step change together between the two arms.
- These numbers have not been checked by anyone else.

## 7. Provenance and position of the fastest columns

### Which dump the profiles come from

**They come from the day-6 start state that both arms share, not from the output of the 412 s control or of the filter arm.** Paths are in cshsgy/snapy at `602434cd41a4a49b5de353f226953b026d2afe63`:

- `figs/advlim/column/capped_columns.py:1`: the script that wrote the profiles describes them as "Capped columns in the Jupiter day-6 start dump".
- `figs/advlim/column/day6_percolumn_top.json:25`: the companion per-column file gives its source as "day-6 start dump of the A12 record (dev6a / dev6g32 start)".
- `figs/advlim/jupiter_pair_bands.py:1-3`: the filter run (dev6g32) and the 412 s control (dev6b) start "from the same day-6 dump".
- `figs/advlim/step1_advlim.py:4-5`: the A12 run is "one day from the day-6 control dump". So the files call the shared start the "control" state.

**What the files do not settle:**

- The profile file and its index record no dump name or hash. The script takes the dump as an argument (`capped_columns.py:13`), so the source rests on the descriptions above. `figs/advlim/dump_sha256.txt:1` lists a `state_ctl_day6.pt`, but nothing ties the profiles to that hash.
- I found no statement of how days 0 to 6 were run, including the step and whether the filter was on. Sihe can confirm both.

### Where the ten fastest columns sit

Ranked by the largest rate at 8, 12 or 16 cells, 1235 s. The order at 1188 s is the same. Rates are % per step. Indices start at 0 and run to 47 within a panel. A distance of 0 means the cell touches the panel edge.

| Rank | Column | Lat, lon | Panel | i, j in panel | i, j in dump | Cells to nearest edge | Cells to nearest corner (i, j; straight line) | 1188 s | 1235 s | 1235 s, own cell shape |
|---:|---:|---|---|---|---|---:|---|---:|---:|---:|
| 1 | 341 | -30.8, 276.6 | 4 (-Y) | 27, 7 | 75, 55 | 7 | 20, 7; 21.2 | 0.00191 | 0.00214 | 0.00108 |
| 2 | 244 | 35.5, 15.9 | 0 (+X) | 32, 43 | 32, 43 | 4 | 15, 4; 15.5 | 0.00174 | 0.00196 | 0.00122 |
| 3 | 4 | -43.8, 188.4 | 2 (-X) | 28, 0 | 124, 0 | 0 | 19, 0; 19.0 | 0.00155 | 0.00174 | 0.00123 |
| 4 | 458 | 2.4, 237.2 | 4 (-Y) | 6, 25 | 54, 73 | 6 | 6, 22; 22.8 | 0.00148 | 0.00168 | 0.00082 |
| 5 | 83 | -21.4, 130.3 | 1 (+Y) | 45, 9 | 93, 9 | 2 | 2, 9; 9.2 | 0.00147 | 0.00167 | 0.00126 |
| 6 | 44 | -36.6, 180.9 | 2 (-X) | 24, 4 | 120, 4 | 4 | 23, 4; 23.3 | 0.00146 | 0.00166 | 0.00086 |
| 7 | 364 | -44.4, 242.4 | 5 (-Z) | 1, 10 | 97, 58 | 1 | 1, 10; 10.0 | 0.00142 | 0.00160 | 0.00125 |
| 8 | 555 | 41.7, 259.7 | 4 (-Y) | 18, 46 | 66, 94 | 1 | 18, 1; 18.0 | 0.00138 | 0.00157 | 0.00105 |
| 9 | 7 | -42.2, 0.9 | 0 (+X) | 24, 1 | 24, 1 | 1 | 23, 1; 23.0 | 0.00136 | 0.00155 | 0.00094 |
| 10 | 245 | 34.2, 23.4 | 0 (+X) | 36, 43 | 36, 43 | 4 | 11, 4; 11.7 | 0.00136 | 0.00155 | 0.00102 |

- **The fastest column is not near a corner.** It is on panel 4 (-Y), 7 cells from the nearest edge and about 21 from the nearest corner. Of the ten, only column 83 is within 9.5 cells of a corner.
- **Edges:** five of the ten are within 2 cells of one. Over all 567, edges do not favour growth: 31% of the 324 growing columns (1235 s) are that close, against 42% of the 243 others.
- **Capped columns themselves are more common near panel edges.** 202 of 567 (36%) are within 2 cells of an edge, where 23% of a panel's cells are. 88 (16%) touch an edge, against 8%. I have not tested why. Neighbouring columns are not independent, so I give no significance.
- **The model cannot show a panel effect.** It has no seams. The main scan also uses the C48 corner cell shape for every column, so those rates depend on the profile, not the position. The last column uses each column's real cell shape, at 12 and 16 cells. On that measure column 83 is the fastest of all 567, at 0.00126, and column 341 drops to 0.00108.

### How the mapping was derived

- The published row j (0-95) and column i (0-143) index a 96 x 144 array holding six 48 x 48 panels. Panel number is 3 x (j div 48) + (i div 48); the panel indices are i mod 48 and j mod 48.
- For each panel I placed the cells on an equal-angle cube face, tried all 48 axis orientations, and compared the result with the published latitudes and longitudes. One orientation fits every column to within 0.00003 degrees. The next best is at least 68 degrees off.
- The panel centres found this way match snapy's own face order, +X, +Y, -X, +Z, -Y, -Z (`src/layout/cubed_sphere_layout.cpp:246`, same commit).
- Edge distance is the number of cells between the column and the nearest panel edge. Corner distance is given along i and j to the nearest corner cell, then as a straight line in cells. `locate.py` does all of this.

## 8. All 567 columns

Every column has real (non-oscillating) growth at every step, so all are listed. Rates are % per step. "Wave" is the largest oscillating rate at 2-6 cells. "Long wave" is the largest at 8, 12 or 16 cells, with its wavelength after @; above 0.0001 counts as growing. N2 is just under the cap, in 1e-5 s^-2. "Column" is the row in the published file, from 0.

| Column | Depth | N2 | Lat | Lon | Wave 1235 s | Real 1188 s | Real 1235 s | Real 412 s | Slow pair 1235 s | Long wave 1188 s | Long wave 1235 s |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 12 | 0.94 | -34.8 | 134.1 | -0.0203 | 3.248 | 3.376 | 1.132 | 0.0479 | -0.00002 @16 | -0.00001 @16 |
| 1 | 9 | 0.82 | -34.8 | 135.9 | -0.0245 | 3.120 | 3.243 | 1.087 | 0.0585 | -0.00029 @16 | -0.00030 @16 |
| 2 | 9 | 0.70 | -39.7 | 149.1 | -0.0186 | 6.948 | 7.225 | 2.420 | 0.0151 | 0.00091 @12 | 0.00105 @12 |
| 3 | 9 | 0.68 | -40.2 | 150.9 | -0.0225 | 5.032 | 5.232 | 1.753 | 0.0460 | 0.00001 @16 | 0.00002 @16 |
| 4 | 8 | 0.99 | -43.8 | 188.4 | -0.0145 | 6.127 | 6.371 | 2.135 | 0.0159 | 0.00155 @12 | 0.00174 @12 |
| 5 | 8 | 0.79 | -33.9 | 317.8 | -0.0247 | 0.563 | 0.585 | 0.196 | 0.0306 | 0.00024 @16 | 0.00027 @16 |
| 6 | 9 | 0.61 | -42.2 | 359.1 | -0.0233 | 2.468 | 2.566 | 0.857 | 0.0437 | -0.00027 @16 | -0.00028 @16 |
| 7 | 9 | 0.78 | -42.2 | 0.9 | -0.0163 | 6.772 | 7.042 | 2.360 | 0.0134 | 0.00136 @12 | 0.00155 @12 |
| 8 | 8 | 0.83 | -41.1 | 74.1 | -0.0262 | 0.749 | 0.779 | 0.261 | 0.0501 | -0.00014 @16 | -0.00014 @16 |
| 9 | 8 | 0.92 | -41.3 | 75.9 | -0.0271 | 0.924 | 0.960 | 0.321 | 0.0395 | -0.00028 @16 | -0.00028 @16 |
| 10 | 9 | 0.50 | -41.5 | 77.8 | -0.0227 | 2.669 | 2.775 | 0.926 | 0.0233 | -0.00003 @16 | -0.00001 @16 |
| 11 | 9 | 0.46 | -33.1 | 135.9 | -0.0268 | 2.885 | 3.000 | 1.004 | 0.0656 | -0.00042 @16 | -0.00044 @16 |
| 12 | 9 | 0.58 | -33.9 | 137.8 | -0.0280 | 3.753 | 3.901 | 1.307 | 0.0643 | -0.00064 @16 | -0.00067 @16 |
| 13 | 9 | 0.65 | -37.3 | 147.2 | -0.0240 | 4.300 | 4.471 | 1.497 | 0.0319 | -0.00021 @16 | -0.00021 @16 |
| 14 | 9 | 0.60 | -42.1 | 175.3 | -0.0244 | 1.626 | 1.690 | 0.564 | 0.0352 | -0.00017 @16 | -0.00017 @16 |
| 15 | 9 | 0.66 | -32.2 | 317.8 | -0.0191 | 1.387 | 1.442 | 0.481 | 0.0178 | 0.00052 @12 | 0.00064 @12 |
| 16 | 9 | 0.43 | -40.3 | 359.1 | -0.0242 | 0.335 | 0.348 | 0.117 | 0.0252 | -0.00003 @16 | -0.00002 @16 |
| 17 | 8 | 0.82 | -40.2 | 4.7 | -0.0234 | 0.277 | 0.288 | 0.096 | 0.0209 | 0.00030 @16 | 0.00039 @12 |
| 18 | 9 | 0.66 | -40.0 | 8.4 | -0.0261 | 1.550 | 1.611 | 0.538 | 0.0580 | -0.00008 @16 | -0.00007 @16 |
| 19 | 8 | 0.82 | -36.0 | 30.9 | -0.0170 | 6.158 | 6.403 | 2.146 | 0.0148 | 0.00121 @12 | 0.00138 @12 |
| 20 | 9 | 0.63 | -32.9 | 49.7 | -0.0252 | 4.021 | 4.181 | 1.400 | 0.0195 | -0.00037 @16 | -0.00039 @16 |
| 21 | 9 | 0.44 | -33.6 | 51.6 | -0.0300 | 1.896 | 1.971 | 0.660 | 0.0623 | -0.00002 @16 | -0.00001 @16 |
| 22 | 9 | 0.68 | -34.3 | 53.4 | -0.0237 | 2.000 | 2.079 | 0.695 | 0.0547 | -0.00016 @16 | -0.00015 @16 |
| 23 | 8 | 0.88 | -39.2 | 74.1 | -0.0238 | 0.320 | 0.332 | 0.111 | 0.0203 | 0.00014 @16 | 0.00016 @16 |
| 24 | 8 | 0.77 | -39.5 | 75.9 | -0.0222 | 0.056 | 0.058 | 0.020 | 0.0197 | 0.00053 @12 | 0.00064 @12 |
| 25 | 9 | 0.77 | -31.4 | 134.1 | -0.0230 | 1.647 | 1.712 | 0.571 | 0.0423 | -0.00014 @16 | -0.00013 @16 |
| 26 | 9 | 0.97 | -31.4 | 135.9 | -0.0224 | 4.430 | 4.606 | 1.543 | 0.0327 | -0.00025 @16 | -0.00024 @12 |
| 27 | 9 | 0.48 | -32.2 | 137.8 | -0.0242 | 3.964 | 4.121 | 1.380 | 0.0198 | -0.00021 @16 | -0.00021 @16 |
| 28 | 7 | 0.99 | -39.9 | 190.3 | -0.0294 | 2.013 | 2.093 | 0.701 | 0.0425 | 0.00008 @16 | 0.00010 @16 |
| 29 | 10 | 0.99 | -39.7 | 192.2 | -0.0205 | 2.626 | 2.730 | 0.912 | 0.0449 | -0.00003 @16 | -0.00003 @16 |
| 30 | 9 | 0.62 | -30.5 | 317.8 | -0.0237 | 5.948 | 6.185 | 2.073 | 0.0346 | 0.00048 @12 | 0.00060 @12 |
| 31 | 8 | 0.92 | -38.3 | 4.7 | -0.0210 | 6.415 | 6.670 | 2.235 | 0.0170 | 0.00079 @12 | 0.00094 @12 |
| 32 | 8 | 0.88 | -37.6 | 14.1 | -0.0227 | 6.165 | 6.410 | 2.149 | 0.0301 | 0.00080 @12 | 0.00094 @12 |
| 33 | 9 | 0.83 | -32.5 | 53.4 | -0.0191 | 1.626 | 1.690 | 0.564 | 0.0262 | 0.00018 @12 | 0.00026 @12 |
| 34 | 9 | 0.55 | -38.3 | 83.4 | -0.0218 | 2.958 | 3.075 | 1.026 | 0.0174 | 0.00011 @16 | 0.00013 @16 |
| 35 | 9 | 0.52 | -29.7 | 135.9 | -0.0265 | 3.863 | 4.016 | 1.345 | 0.0554 | -0.00051 @12 | -0.00053 @12 |
| 36 | 8 | 0.98 | -38.4 | 179.1 | -0.0180 | 0.931 | 0.967 | 0.324 | 0.0220 | 0.00068 @12 | 0.00080 @12 |
| 37 | 9 | 0.83 | -33.7 | 212.8 | -0.0247 | 2.692 | 2.799 | 0.934 | 0.0457 | -0.00031 @16 | -0.00032 @16 |
| 38 | 9 | 0.34 | -28.8 | 317.8 | -0.0262 | 3.024 | 3.144 | 1.054 | 0.0650 | -0.00053 @12 | -0.00055 @12 |
| 39 | 8 | 0.83 | -36.6 | 359.1 | -0.0236 | 0.364 | 0.378 | 0.126 | 0.0203 | 0.00026 @16 | 0.00029 @16 |
| 40 | 9 | 0.63 | -36.5 | 4.7 | -0.0216 | 0.272 | 0.283 | 0.095 | 0.0209 | 0.00014 @16 | 0.00016 @16 |
| 41 | 9 | 0.65 | -36.5 | 92.8 | -0.0212 | 2.617 | 2.721 | 0.908 | 0.0169 | 0.00019 @16 | 0.00025 @12 |
| 42 | 9 | 0.81 | -36.4 | 173.4 | -0.0174 | 6.974 | 7.252 | 2.429 | 0.0144 | 0.00105 @12 | 0.00120 @12 |
| 43 | 8 | 0.92 | -36.5 | 175.3 | -0.0211 | 0.301 | 0.313 | 0.105 | 0.0262 | 0.00024 @12 | 0.00033 @12 |
| 44 | 8 | 0.87 | -36.6 | 180.9 | -0.0171 | 6.399 | 6.654 | 2.230 | 0.0132 | 0.00146 @12 | 0.00166 @12 |
| 45 | 12 | 0.84 | -31.9 | 212.8 | -0.0174 | 1.225 | 1.273 | 0.426 | 0.0344 | 0.00048 @12 | 0.00058 @12 |
| 46 | 7 | 0.95 | -26.4 | 315.9 | -0.0306 | 3.571 | 3.712 | 1.244 | 0.0506 | -0.00009 @16 | -0.00008 @16 |
| 47 | 9 | 0.72 | -34.4 | 8.4 | -0.0210 | 2.911 | 3.027 | 1.010 | 0.0259 | 0.00002 @16 | 0.00003 @16 |
| 48 | 9 | 0.99 | -33.4 | 17.8 | -0.0170 | 2.046 | 2.127 | 0.710 | 0.0259 | 0.00061 @12 | 0.00073 @12 |
| 49 | 8 | 0.79 | -29.6 | 34.7 | -0.0226 | 0.066 | 0.068 | 0.023 | 0.0207 | 0.00046 @12 | 0.00057 @12 |
| 50 | 12 | 0.95 | -26.4 | 45.9 | -0.0170 | 2.843 | 2.956 | 0.987 | 0.0429 | 0.00037 @12 | 0.00047 @12 |
| 51 | 9 | 0.67 | -34.5 | 173.4 | -0.0272 | 3.438 | 3.574 | 1.198 | 0.0586 | -0.00047 @16 | -0.00049 @16 |
| 52 | 9 | 0.49 | -24.9 | 315.9 | -0.0253 | 2.364 | 2.458 | 0.821 | 0.0549 | -0.00030 @16 | -0.00031 @16 |
| 53 | 10 | 0.95 | -32.4 | 10.3 | -0.0220 | 4.519 | 4.699 | 1.574 | 0.0493 | -0.00007 @16 | -0.00007 @16 |
| 54 | 11 | 0.96 | -31.5 | 17.8 | -0.0207 | 4.894 | 5.088 | 1.704 | 0.0267 | -0.00006 @16 | -0.00006 @16 |
| 55 | 9 | 0.85 | -31.3 | 19.7 | -0.0255 | 3.010 | 3.129 | 1.049 | 0.0532 | -0.00040 @16 | -0.00042 @16 |
| 56 | 9 | 0.82 | -28.9 | 30.9 | -0.0234 | 3.331 | 3.463 | 1.160 | 0.0343 | -0.00024 @16 | -0.00025 @16 |
| 57 | 8 | 0.94 | -28.5 | 32.8 | -0.0236 | 0.298 | 0.310 | 0.104 | 0.0289 | -0.00007 @16 | -0.00006 @16 |
| 58 | 8 | 0.68 | -27.9 | 34.7 | -0.0249 | 0.151 | 0.157 | 0.053 | 0.0257 | 0.00026 @16 | 0.00030 @16 |
| 59 | 9 | 0.51 | -30.6 | 113.4 | -0.0228 | 6.113 | 6.357 | 2.131 | 0.0309 | 0.00049 @12 | 0.00061 @12 |
| 60 | 9 | 0.45 | -25.5 | 137.8 | -0.0273 | 1.476 | 1.535 | 0.513 | 0.0547 | 0.00001 @16 | 0.00002 @16 |
| 61 | 8 | 0.84 | -26.8 | 141.6 | -0.0187 | 6.614 | 6.878 | 2.304 | 0.0165 | 0.00098 @12 | 0.00113 @12 |
| 62 | 10 | 0.99 | -32.7 | 175.3 | -0.0149 | 4.622 | 4.806 | 1.610 | 0.0177 | 0.00084 @12 | 0.00098 @12 |
| 63 | 8 | 0.85 | -32.8 | 179.1 | -0.0228 | 0.448 | 0.466 | 0.156 | 0.0223 | 0.00025 @16 | 0.00028 @12 |
| 64 | 9 | 0.47 | -27.7 | 330.9 | -0.0206 | 1.674 | 1.740 | 0.581 | 0.0191 | 0.00039 @12 | 0.00049 @12 |
| 65 | 8 | 0.87 | -28.1 | 332.8 | -0.0199 | 0.041 | 0.042 | 0.014 | 0.0195 | 0.00079 @12 | 0.00093 @12 |
| 66 | 10 | 0.99 | -26.2 | 124.7 | -0.0212 | 1.933 | 2.009 | 0.672 | 0.0542 | -0.00000 @16 | 0.00001 @16 |
| 67 | 9 | 0.91 | -23.3 | 135.9 | -0.0232 | 1.913 | 1.988 | 0.665 | 0.0545 | -0.00025 @16 | -0.00026 @16 |
| 68 | 9 | 0.60 | -23.9 | 137.8 | -0.0162 | 5.616 | 5.840 | 1.957 | 0.0145 | 0.00133 @12 | 0.00151 @12 |
| 69 | 8 | 0.82 | -25.1 | 141.6 | -0.0217 | 0.286 | 0.297 | 0.100 | 0.0200 | 0.00056 @12 | 0.00068 @12 |
| 70 | 9 | 0.65 | -29.7 | 162.2 | -0.0204 | 6.439 | 6.696 | 2.243 | 0.0157 | 0.00030 @12 | 0.00040 @12 |
| 71 | 8 | 0.90 | -30.0 | 164.1 | -0.0211 | 0.309 | 0.321 | 0.108 | 0.0224 | 0.00024 @12 | 0.00033 @12 |
| 72 | 9 | 0.52 | -29.1 | 201.6 | -0.0269 | 2.683 | 2.790 | 0.931 | 0.0535 | -0.00043 @16 | -0.00045 @16 |
| 73 | 8 | 0.74 | -23.5 | 321.6 | -0.0248 | 0.212 | 0.220 | 0.074 | 0.0221 | 0.00013 @16 | 0.00015 @16 |
| 74 | 9 | 0.81 | -24.6 | 325.3 | -0.0230 | 4.679 | 4.864 | 1.629 | 0.0314 | -0.00022 @16 | -0.00023 @16 |
| 75 | 9 | 0.48 | -27.9 | 17.8 | -0.0248 | 1.314 | 1.366 | 0.456 | 0.0363 | -0.00027 @16 | -0.00027 @16 |
| 76 | 8 | 0.96 | -24.1 | 36.6 | -0.0266 | 1.930 | 2.006 | 0.671 | 0.0601 | -0.00035 @16 | -0.00036 @16 |
| 77 | 8 | 0.99 | -29.1 | 179.1 | -0.0199 | 5.833 | 6.065 | 2.033 | 0.0149 | 0.00075 @12 | 0.00089 @12 |
| 78 | 9 | 0.83 | -27.3 | 201.6 | -0.0196 | 4.215 | 4.382 | 1.468 | 0.0190 | 0.00008 @12 | 0.00016 @12 |
| 79 | 9 | 0.78 | -27.0 | 203.4 | -0.0245 | 4.048 | 4.208 | 1.410 | 0.0577 | -0.00040 @12 | -0.00041 @12 |
| 80 | 9 | 0.82 | -26.7 | 205.3 | -0.0238 | 2.358 | 2.452 | 0.819 | 0.0528 | -0.00021 @16 | -0.00021 @16 |
| 81 | 9 | 0.81 | -21.9 | 321.6 | -0.0212 | 2.214 | 2.302 | 0.769 | 0.0316 | -0.00002 @16 | -0.00001 @16 |
| 82 | 9 | 0.57 | -26.8 | 100.3 | -0.0207 | 5.467 | 5.684 | 1.904 | 0.0243 | 0.00012 @16 | 0.00017 @12 |
| 83 | 8 | 0.98 | -21.4 | 130.3 | -0.0153 | 5.794 | 6.024 | 2.019 | 0.0151 | 0.00147 @12 | 0.00167 @12 |
| 84 | 9 | 0.91 | -20.3 | 134.1 | -0.0165 | 2.062 | 2.144 | 0.716 | 0.0230 | 0.00077 @12 | 0.00091 @12 |
| 85 | 9 | 0.45 | -21.4 | 139.7 | -0.0233 | 1.245 | 1.295 | 0.433 | 0.0373 | -0.00014 @16 | -0.00013 @16 |
| 86 | 9 | 0.52 | -21.9 | 141.6 | -0.0258 | 1.213 | 1.261 | 0.421 | 0.0372 | -0.00024 @16 | -0.00024 @16 |
| 87 | 7 | 1.00 | -24.9 | 205.3 | -0.0328 | 3.100 | 3.222 | 1.080 | 0.0633 | -0.00017 @16 | -0.00017 @16 |
| 88 | 9 | 0.67 | -19.8 | 319.7 | -0.0223 | 3.831 | 3.983 | 1.332 | 0.0187 | 0.00019 @16 | 0.00022 @16 |
| 89 | 8 | 1.00 | -23.1 | 334.7 | -0.0226 | 3.165 | 3.291 | 1.098 | 0.0170 | 0.00017 @16 | 0.00019 @16 |
| 90 | 8 | 0.99 | -20.3 | 141.6 | -0.0193 | 5.297 | 5.508 | 1.846 | 0.0148 | 0.00093 @12 | 0.00108 @12 |
| 91 | 9 | 0.76 | -25.2 | 175.3 | -0.0210 | 6.725 | 6.993 | 2.342 | 0.0161 | 0.00008 @16 | 0.00010 @16 |
| 92 | 8 | 0.97 | -25.3 | 177.2 | -0.0230 | 0.220 | 0.229 | 0.077 | 0.0285 | 0.00009 @16 | 0.00012 @16 |
| 93 | 8 | 0.96 | -17.3 | 315.9 | -0.0187 | 4.471 | 4.649 | 1.558 | 0.0152 | 0.00083 @12 | 0.00098 @12 |
| 94 | 9 | 0.70 | -18.8 | 38.4 | -0.0205 | 3.904 | 4.059 | 1.360 | 0.0173 | 0.00014 @16 | 0.00019 @12 |
| 95 | 8 | 0.76 | -23.4 | 89.1 | -0.0220 | 0.073 | 0.076 | 0.026 | 0.0200 | 0.00054 @12 | 0.00066 @12 |
| 96 | 9 | 0.75 | -22.8 | 104.1 | -0.0191 | 5.831 | 6.063 | 2.031 | 0.0162 | 0.00050 @12 | 0.00061 @12 |
| 97 | 9 | 0.57 | -21.1 | 207.2 | -0.0258 | 1.953 | 2.031 | 0.679 | 0.0394 | -0.00029 @16 | -0.00029 @16 |
| 98 | 9 | 0.78 | -19.9 | 113.4 | -0.0219 | 1.686 | 1.752 | 0.586 | 0.0274 | 0.00004 @16 | 0.00006 @16 |
| 99 | 8 | 0.79 | -19.5 | 351.6 | -0.0225 | 0.077 | 0.080 | 0.027 | 0.0200 | 0.00046 @12 | 0.00057 @12 |
| 100 | 9 | 0.55 | -19.6 | 353.4 | -0.0246 | 3.155 | 3.281 | 1.094 | 0.0256 | -0.00015 @16 | -0.00015 @16 |
| 101 | 8 | 0.76 | -19.0 | 74.1 | -0.0217 | 0.068 | 0.071 | 0.024 | 0.0198 | 0.00057 @12 | 0.00069 @12 |
| 102 | 8 | 0.79 | -19.1 | 75.9 | -0.0211 | 0.082 | 0.085 | 0.029 | 0.0201 | 0.00064 @12 | 0.00077 @12 |
| 103 | 9 | 0.83 | -16.0 | 126.6 | -0.0222 | 2.416 | 2.512 | 0.839 | 0.0500 | -0.00021 @16 | -0.00021 @16 |
| 104 | 9 | 0.87 | -15.7 | 128.4 | -0.0226 | 2.044 | 2.125 | 0.710 | 0.0472 | -0.00024 @16 | -0.00025 @16 |
| 105 | 9 | 0.61 | -15.3 | 130.3 | -0.0157 | 5.885 | 6.119 | 2.051 | 0.0152 | 0.00131 @12 | 0.00149 @12 |
| 106 | 9 | 0.88 | -17.7 | 152.8 | -0.0217 | 1.583 | 1.646 | 0.549 | 0.0300 | -0.00005 @16 | -0.00005 @16 |
| 107 | 9 | 0.91 | -18.2 | 203.4 | -0.0210 | 4.483 | 4.661 | 1.561 | 0.0185 | -0.00003 @16 | -0.00002 @16 |
| 108 | 9 | 0.84 | -14.8 | 325.3 | -0.0214 | 3.274 | 3.403 | 1.140 | 0.0496 | -0.00008 @16 | -0.00008 @16 |
| 109 | 9 | 0.64 | -13.4 | 42.2 | -0.0190 | 4.782 | 4.972 | 1.666 | 0.0201 | 0.00056 @12 | 0.00067 @12 |
| 110 | 8 | 0.85 | -14.8 | 124.7 | -0.0296 | 4.951 | 5.147 | 1.723 | 0.0704 | -0.00079 @16 | -0.00084 @16 |
| 111 | 8 | 0.84 | -12.9 | 36.6 | -0.0278 | 3.287 | 3.417 | 1.145 | 0.0561 | -0.00062 @16 | -0.00065 @16 |
| 112 | 8 | 0.85 | -15.0 | 199.7 | -0.0231 | 0.135 | 0.140 | 0.047 | 0.0201 | 0.00029 @16 | 0.00039 @12 |
| 113 | 8 | 0.99 | -14.3 | 207.2 | -0.0296 | 0.999 | 1.038 | 0.348 | 0.0493 | 0.00003 @16 | 0.00004 @16 |
| 114 | 9 | 0.43 | -10.2 | 45.9 | -0.0259 | 3.924 | 4.080 | 1.367 | 0.0413 | -0.00002 @16 | -0.00001 @16 |
| 115 | 8 | 0.76 | -14.1 | 89.1 | -0.0227 | 0.078 | 0.081 | 0.027 | 0.0212 | 0.00044 @12 | 0.00055 @12 |
| 116 | 8 | 0.78 | -12.9 | 203.4 | -0.0222 | 0.076 | 0.079 | 0.027 | 0.0198 | 0.00051 @12 | 0.00062 @12 |
| 117 | 9 | 0.79 | -12.6 | 207.2 | -0.0246 | 2.769 | 2.878 | 0.961 | 0.0473 | -0.00033 @16 | -0.00034 @16 |
| 118 | 8 | 0.87 | -9.1 | 47.8 | -0.0283 | 1.378 | 1.432 | 0.479 | 0.0641 | -0.00026 @16 | -0.00027 @16 |
| 119 | 9 | 0.95 | -8.8 | 135.9 | -0.0216 | 2.480 | 2.578 | 0.861 | 0.0445 | -0.00003 @16 | -0.00002 @16 |
| 120 | 8 | 0.80 | -12.2 | 180.9 | -0.0224 | 0.124 | 0.128 | 0.043 | 0.0204 | 0.00047 @12 | 0.00059 @12 |
| 121 | 8 | 0.96 | -9.8 | 342.2 | -0.0237 | 0.133 | 0.138 | 0.046 | 0.0279 | -0.00003 @16 | -0.00002 @16 |
| 122 | 8 | 0.77 | -9.8 | 107.8 | -0.0229 | 0.078 | 0.081 | 0.027 | 0.0227 | 0.00040 @12 | 0.00050 @12 |
| 123 | 8 | 0.82 | -8.0 | 342.2 | -0.0211 | 0.069 | 0.072 | 0.024 | 0.0199 | 0.00063 @12 | 0.00075 @12 |
| 124 | 8 | 0.89 | -7.5 | 62.8 | -0.0230 | 0.671 | 0.698 | 0.233 | 0.0193 | 0.00014 @16 | 0.00016 @16 |
| 125 | 9 | 0.86 | -6.8 | 126.6 | -0.0225 | 3.296 | 3.426 | 1.148 | 0.0372 | -0.00024 @16 | -0.00024 @12 |
| 126 | 9 | 0.65 | -5.1 | 321.6 | -0.0246 | 2.396 | 2.490 | 0.832 | 0.0398 | -0.00034 @16 | -0.00036 @16 |
| 127 | 8 | 0.80 | -6.3 | 342.2 | -0.0222 | 0.076 | 0.079 | 0.027 | 0.0200 | 0.00051 @12 | 0.00063 @12 |
| 128 | 8 | 0.81 | -5.7 | 60.9 | -0.0223 | 0.074 | 0.076 | 0.026 | 0.0197 | 0.00049 @12 | 0.00061 @12 |
| 129 | 10 | 0.99 | -4.9 | 222.2 | -0.0184 | 3.012 | 3.132 | 1.045 | 0.0299 | 0.00017 @12 | 0.00025 @12 |
| 130 | 8 | 0.76 | -4.5 | 14.1 | -0.0216 | 0.074 | 0.077 | 0.026 | 0.0199 | 0.00059 @12 | 0.00072 @12 |
| 131 | 9 | 0.59 | -3.4 | 44.1 | -0.0180 | 5.999 | 6.237 | 2.091 | 0.0129 | 0.00130 @12 | 0.00149 @12 |
| 132 | 8 | 0.92 | -4.0 | 59.1 | -0.0205 | 4.982 | 5.179 | 1.736 | 0.0151 | 0.00063 @12 | 0.00076 @12 |
| 133 | 8 | 0.79 | -3.9 | 122.8 | -0.0225 | 0.055 | 0.057 | 0.019 | 0.0197 | 0.00048 @12 | 0.00059 @12 |
| 134 | 8 | 0.88 | -2.0 | 315.9 | -0.0229 | 0.238 | 0.248 | 0.083 | 0.0253 | 0.00018 @16 | 0.00020 @16 |
| 135 | 9 | 0.58 | -2.5 | 25.3 | -0.0257 | 2.376 | 2.471 | 0.825 | 0.0398 | -0.00032 @16 | -0.00033 @16 |
| 136 | 9 | 0.39 | -2.5 | 27.2 | -0.0272 | 1.818 | 1.890 | 0.632 | 0.0443 | -0.00037 @16 | -0.00039 @16 |
| 137 | 8 | 0.98 | -2.0 | 44.1 | -0.0227 | 0.280 | 0.291 | 0.097 | 0.0195 | 0.00024 @16 | 0.00027 @16 |
| 138 | 8 | 0.69 | -2.7 | 107.8 | -0.0232 | 0.077 | 0.080 | 0.027 | 0.0247 | 0.00039 @12 | 0.00050 @12 |
| 139 | 9 | 0.52 | -0.7 | 321.6 | -0.0176 | 5.412 | 5.627 | 1.885 | 0.0162 | 0.00086 @12 | 0.00100 @12 |
| 140 | 9 | 0.68 | -0.9 | 23.4 | -0.0230 | 1.221 | 1.269 | 0.424 | 0.0215 | -0.00006 @16 | -0.00005 @16 |
| 141 | 8 | 0.82 | 0.8 | 323.4 | -0.0289 | 3.080 | 3.202 | 1.073 | 0.0734 | -0.00061 @16 | -0.00065 @16 |
| 142 | 9 | 0.59 | 0.8 | 327.2 | -0.0270 | 3.174 | 3.300 | 1.106 | 0.0522 | -0.00045 @16 | -0.00048 @16 |
| 143 | 8 | 0.91 | 0.7 | 40.3 | -0.0201 | 5.332 | 5.544 | 1.858 | 0.0153 | 0.00079 @12 | 0.00093 @12 |
| 144 | 8 | 0.79 | 2.5 | 330.9 | -0.0224 | 0.068 | 0.071 | 0.024 | 0.0198 | 0.00047 @12 | 0.00058 @12 |
| 145 | 9 | 0.60 | 2.6 | 21.6 | -0.0189 | 5.847 | 6.079 | 2.037 | 0.0156 | 0.00073 @12 | 0.00087 @12 |
| 146 | 9 | 0.59 | 2.5 | 29.1 | -0.0211 | 3.038 | 3.159 | 1.054 | 0.0162 | 0.00040 @12 | 0.00050 @12 |
| 147 | 9 | 0.58 | 3.8 | 323.4 | -0.0236 | 1.796 | 1.867 | 0.624 | 0.0347 | -0.00012 @16 | -0.00011 @16 |
| 148 | 8 | 0.96 | 3.7 | 141.6 | -0.0159 | 6.043 | 6.283 | 2.105 | 0.0159 | 0.00124 @12 | 0.00141 @12 |
| 149 | 8 | 0.80 | 4.7 | 182.8 | -0.0229 | 0.081 | 0.085 | 0.028 | 0.0200 | 0.00040 @12 | 0.00051 @12 |
| 150 | 9 | 0.50 | 5.7 | 330.9 | -0.0199 | 6.895 | 7.170 | 2.402 | 0.0147 | 0.00077 @12 | 0.00091 @12 |
| 151 | 9 | 0.70 | 4.9 | 42.2 | -0.0213 | 0.214 | 0.223 | 0.075 | 0.0245 | 0.00014 @16 | 0.00016 @16 |
| 152 | 8 | 0.75 | 5.6 | 120.9 | -0.0347 | 2.776 | 2.887 | 0.966 | 0.0597 | -0.00035 @16 | -0.00036 @16 |
| 153 | 9 | 0.30 | 5.3 | 143.4 | -0.0275 | 0.312 | 0.324 | 0.109 | 0.0317 | 0.00001 @16 | 0.00003 @16 |
| 154 | 8 | 0.74 | 6.5 | 184.7 | -0.0231 | 0.079 | 0.082 | 0.027 | 0.0231 | 0.00040 @12 | 0.00051 @12 |
| 155 | 9 | 0.75 | 7.0 | 145.3 | -0.0167 | 7.192 | 7.478 | 2.505 | 0.0147 | 0.00123 @12 | 0.00140 @12 |
| 156 | 9 | 0.57 | 7.0 | 214.7 | -0.0176 | 3.938 | 4.094 | 1.372 | 0.0170 | 0.00080 @12 | 0.00093 @12 |
| 157 | 9 | 0.97 | 6.1 | 224.1 | -0.0228 | 1.264 | 1.314 | 0.440 | 0.0512 | 0.00007 @16 | 0.00009 @16 |
| 158 | 8 | 0.77 | 8.1 | 141.6 | -0.0237 | 0.045 | 0.046 | 0.016 | 0.0200 | 0.00033 @12 | 0.00043 @12 |
| 159 | 9 | 0.51 | 7.7 | 222.2 | -0.0255 | 0.447 | 0.464 | 0.156 | 0.0479 | 0.00004 @16 | 0.00006 @16 |
| 160 | 8 | 0.99 | 10.1 | 124.7 | -0.0305 | 1.310 | 1.361 | 0.455 | 0.0506 | -0.00009 @16 | -0.00008 @16 |
| 161 | 8 | 0.97 | 9.6 | 141.6 | -0.0191 | 5.157 | 5.362 | 1.797 | 0.0140 | 0.00108 @12 | 0.00125 @12 |
| 162 | 9 | 0.69 | 11.9 | 32.8 | -0.0214 | 2.079 | 2.161 | 0.722 | 0.0247 | 0.00007 @16 | 0.00008 @16 |
| 163 | 8 | 1.00 | 11.4 | 216.6 | -0.0180 | 6.649 | 6.914 | 2.317 | 0.0143 | 0.00112 @12 | 0.00128 @12 |
| 164 | 8 | 0.80 | 11.6 | 315.9 | -0.0231 | 0.336 | 0.350 | 0.117 | 0.0217 | 0.00020 @16 | 0.00023 @16 |
| 165 | 9 | 0.87 | 13.5 | 32.8 | -0.0228 | 2.537 | 2.637 | 0.881 | 0.0310 | -0.00016 @16 | -0.00016 @16 |
| 166 | 8 | 0.99 | 11.6 | 134.1 | -0.0192 | 0.782 | 0.813 | 0.272 | 0.0257 | 0.00043 @12 | 0.00054 @12 |
| 167 | 9 | 0.54 | 12.9 | 216.6 | -0.0239 | 0.297 | 0.309 | 0.103 | 0.0282 | -0.00007 @16 | -0.00006 @16 |
| 168 | 8 | 0.99 | 14.8 | 325.3 | -0.0261 | 0.147 | 0.153 | 0.052 | 0.0319 | 0.00007 @16 | 0.00008 @16 |
| 169 | 9 | 0.87 | 15.4 | 30.9 | -0.0229 | 3.193 | 3.319 | 1.112 | 0.0407 | -0.00023 @16 | -0.00024 @16 |
| 170 | 8 | 0.88 | 17.8 | 94.7 | -0.0249 | 0.612 | 0.636 | 0.213 | 0.0331 | -0.00017 @16 | -0.00017 @16 |
| 171 | 8 | 0.62 | 13.8 | 139.7 | -0.0268 | 0.229 | 0.238 | 0.080 | 0.0380 | 0.00020 @16 | 0.00023 @16 |
| 172 | 9 | 0.56 | 16.6 | 158.4 | -0.0195 | 6.878 | 7.152 | 2.396 | 0.0151 | 0.00079 @12 | 0.00093 @12 |
| 173 | 9 | 0.72 | 17.4 | 330.9 | -0.0183 | 5.462 | 5.679 | 1.903 | 0.0165 | 0.00049 @12 | 0.00060 @12 |
| 174 | 9 | 0.65 | 17.4 | 29.1 | -0.0279 | 5.563 | 5.784 | 1.935 | 0.0419 | -0.00066 @16 | -0.00070 @16 |
| 175 | 9 | 0.83 | 15.7 | 38.4 | -0.0195 | 1.420 | 1.476 | 0.493 | 0.0306 | 0.00017 @12 | 0.00025 @12 |
| 176 | 9 | 0.38 | 18.4 | 158.4 | -0.0241 | 1.205 | 1.253 | 0.419 | 0.0286 | -0.00017 @16 | -0.00017 @16 |
| 177 | 9 | 0.68 | 18.7 | 329.1 | -0.0214 | 5.325 | 5.537 | 1.854 | 0.0179 | -0.00002 @16 | -0.00002 @16 |
| 178 | 9 | 0.81 | 19.1 | 29.1 | -0.0249 | 4.379 | 4.553 | 1.525 | 0.0269 | -0.00040 @12 | -0.00041 @12 |
| 179 | 9 | 0.54 | 18.7 | 59.1 | -0.0277 | 4.502 | 4.681 | 1.567 | 0.0521 | -0.00061 @16 | -0.00065 @16 |
| 180 | 8 | 0.93 | 19.4 | 62.8 | -0.0240 | 0.229 | 0.239 | 0.080 | 0.0256 | 0.00020 @16 | 0.00022 @16 |
| 181 | 9 | 0.37 | 19.7 | 64.7 | -0.0224 | 0.329 | 0.342 | 0.114 | 0.0271 | -0.00003 @16 | -0.00002 @16 |
| 182 | 9 | 0.71 | 20.4 | 329.1 | -0.0211 | 5.964 | 6.202 | 2.077 | 0.0200 | 0.00008 @16 | 0.00010 @16 |
| 183 | 9 | 0.72 | 21.4 | 334.7 | -0.0230 | 3.087 | 3.210 | 1.071 | 0.0373 | -0.00019 @16 | -0.00019 @16 |
| 184 | 9 | 0.65 | 21.4 | 25.3 | -0.0272 | 4.269 | 4.439 | 1.487 | 0.0525 | -0.00055 @12 | -0.00057 @12 |
| 185 | 9 | 0.75 | 20.8 | 29.1 | -0.0229 | 4.900 | 5.095 | 1.706 | 0.0230 | -0.00022 @16 | -0.00023 @16 |
| 186 | 8 | 0.77 | 23.1 | 100.3 | -0.0219 | 0.069 | 0.071 | 0.024 | 0.0198 | 0.00056 @12 | 0.00068 @12 |
| 187 | 9 | 0.87 | 20.4 | 149.1 | -0.0235 | 2.923 | 3.039 | 1.014 | 0.0537 | -0.00028 @16 | -0.00029 @16 |
| 188 | 8 | 0.93 | 20.8 | 150.9 | -0.0288 | 2.693 | 2.799 | 0.935 | 0.0697 | -0.00050 @16 | -0.00052 @16 |
| 189 | 9 | 0.39 | 25.2 | 355.3 | -0.0235 | 0.789 | 0.821 | 0.274 | 0.0237 | -0.00003 @16 | -0.00001 @16 |
| 190 | 8 | 0.74 | 25.0 | 10.3 | -0.0227 | 0.109 | 0.114 | 0.038 | 0.0206 | 0.00046 @12 | 0.00057 @12 |
| 191 | 8 | 0.93 | 24.8 | 12.2 | -0.0192 | 5.781 | 6.011 | 2.014 | 0.0153 | 0.00085 @12 | 0.00100 @12 |
| 192 | 8 | 0.99 | 23.5 | 23.4 | -0.0181 | 7.413 | 7.709 | 2.583 | 0.0133 | 0.00121 @12 | 0.00139 @12 |
| 193 | 9 | 0.70 | 24.5 | 105.9 | -0.0226 | 4.896 | 5.090 | 1.705 | 0.0270 | -0.00011 @16 | -0.00011 @16 |
| 194 | 8 | 0.72 | 24.2 | 107.8 | -0.0324 | 1.263 | 1.313 | 0.439 | 0.0599 | -0.00014 @16 | -0.00014 @16 |
| 195 | 8 | 0.99 | 22.1 | 149.1 | -0.0244 | 0.331 | 0.344 | 0.115 | 0.0273 | 0.00004 @16 | 0.00006 @16 |
| 196 | 8 | 0.98 | 23.5 | 156.6 | -0.0193 | 6.703 | 6.970 | 2.336 | 0.0135 | 0.00098 @12 | 0.00113 @12 |
| 197 | 8 | 0.81 | 24.0 | 160.3 | -0.0219 | 0.066 | 0.069 | 0.023 | 0.0197 | 0.00053 @12 | 0.00065 @12 |
| 198 | 8 | 0.84 | 24.2 | 162.2 | -0.0207 | 0.070 | 0.073 | 0.024 | 0.0199 | 0.00067 @12 | 0.00080 @12 |
| 199 | 9 | 0.57 | 24.5 | 164.1 | -0.0230 | 3.258 | 3.388 | 1.130 | 0.0210 | 0.00001 @16 | 0.00002 @16 |
| 200 | 8 | 0.77 | 25.3 | 177.2 | -0.0226 | 0.076 | 0.078 | 0.026 | 0.0199 | 0.00046 @12 | 0.00057 @12 |
| 201 | 9 | 0.84 | 18.8 | 224.1 | -0.0223 | 3.629 | 3.773 | 1.264 | 0.0355 | -0.00020 @16 | -0.00020 @16 |
| 202 | 8 | 0.79 | 25.2 | 336.6 | -0.0213 | 0.068 | 0.070 | 0.024 | 0.0197 | 0.00061 @12 | 0.00073 @12 |
| 203 | 8 | 0.77 | 25.5 | 338.4 | -0.0209 | 0.064 | 0.066 | 0.022 | 0.0198 | 0.00068 @12 | 0.00081 @12 |
| 204 | 8 | 0.76 | 26.5 | 345.9 | -0.0223 | 0.064 | 0.067 | 0.022 | 0.0198 | 0.00050 @12 | 0.00062 @12 |
| 205 | 9 | 0.93 | 23.8 | 149.1 | -0.0204 | 2.343 | 2.436 | 0.814 | 0.0349 | -0.00000 @16 | 0.00001 @16 |
| 206 | 8 | 0.95 | 24.6 | 152.8 | -0.0218 | 0.324 | 0.336 | 0.113 | 0.0212 | 0.00043 @12 | 0.00054 @12 |
| 207 | 8 | 0.82 | 26.1 | 162.2 | -0.0237 | 0.095 | 0.099 | 0.033 | 0.0218 | 0.00026 @16 | 0.00030 @16 |
| 208 | 9 | 0.71 | 24.9 | 205.3 | -0.0258 | 1.733 | 1.801 | 0.603 | 0.0512 | -0.00015 @16 | -0.00015 @16 |
| 209 | 8 | 0.83 | 29.0 | 2.8 | -0.0234 | 0.191 | 0.199 | 0.067 | 0.0204 | 0.00028 @16 | 0.00034 @12 |
| 210 | 8 | 0.82 | 28.7 | 10.3 | -0.0240 | 0.328 | 0.341 | 0.114 | 0.0271 | -0.00003 @16 | -0.00001 @16 |
| 211 | 8 | 0.80 | 28.5 | 12.2 | -0.0220 | 0.062 | 0.065 | 0.022 | 0.0197 | 0.00054 @12 | 0.00066 @12 |
| 212 | 8 | 0.77 | 28.3 | 14.1 | -0.0212 | 0.066 | 0.068 | 0.023 | 0.0199 | 0.00067 @12 | 0.00080 @12 |
| 213 | 9 | 0.59 | 28.1 | 15.9 | -0.0212 | 3.648 | 3.793 | 1.266 | 0.0176 | 0.00013 @16 | 0.00016 @16 |
| 214 | 9 | 0.56 | 26.3 | 152.8 | -0.0211 | 7.002 | 7.282 | 2.439 | 0.0181 | 0.00048 @12 | 0.00059 @12 |
| 215 | 8 | 0.85 | 30.4 | 12.2 | -0.0214 | 0.092 | 0.096 | 0.032 | 0.0199 | 0.00057 @12 | 0.00069 @12 |
| 216 | 9 | 0.48 | 29.4 | 19.7 | -0.0215 | 4.351 | 4.524 | 1.516 | 0.0171 | 0.00019 @16 | 0.00024 @12 |
| 217 | 8 | 0.96 | 27.7 | 29.1 | -0.0184 | 6.480 | 6.738 | 2.259 | 0.0125 | 0.00128 @12 | 0.00147 @12 |
| 218 | 9 | 0.51 | 30.0 | 105.9 | -0.0231 | 0.743 | 0.772 | 0.258 | 0.0326 | -0.00016 @16 | -0.00016 @16 |
| 219 | 8 | 0.97 | 26.7 | 147.2 | -0.0204 | 2.188 | 2.274 | 0.759 | 0.0263 | 0.00011 @16 | 0.00013 @16 |
| 220 | 9 | 0.58 | 27.2 | 149.1 | -0.0234 | 1.106 | 1.150 | 0.385 | 0.0353 | -0.00015 @16 | -0.00015 @16 |
| 221 | 9 | 0.88 | 27.7 | 150.9 | -0.0174 | 4.963 | 5.160 | 1.728 | 0.0189 | 0.00039 @12 | 0.00049 @12 |
| 222 | 9 | 0.73 | 28.1 | 152.8 | -0.0141 | 6.397 | 6.652 | 2.228 | 0.0161 | 0.00131 @12 | 0.00149 @12 |
| 223 | 8 | 0.90 | 32.8 | 359.1 | -0.0232 | 0.169 | 0.175 | 0.059 | 0.0297 | 0.00014 @16 | 0.00016 @16 |
| 224 | 8 | 0.83 | 32.8 | 0.9 | -0.0213 | 0.060 | 0.062 | 0.021 | 0.0197 | 0.00060 @12 | 0.00072 @12 |
| 225 | 8 | 0.82 | 31.8 | 15.9 | -0.0213 | 0.057 | 0.059 | 0.020 | 0.0197 | 0.00061 @12 | 0.00073 @12 |
| 226 | 8 | 0.85 | 31.5 | 17.8 | -0.0202 | 0.062 | 0.064 | 0.022 | 0.0197 | 0.00073 @12 | 0.00086 @12 |
| 227 | 9 | 0.53 | 30.9 | 21.6 | -0.0171 | 6.790 | 7.060 | 2.365 | 0.0147 | 0.00130 @12 | 0.00148 @12 |
| 228 | 9 | 0.65 | 32.2 | 102.2 | -0.0220 | 2.799 | 2.910 | 0.971 | 0.0208 | -0.00000 @16 | 0.00001 @16 |
| 229 | 8 | 0.85 | 31.8 | 105.9 | -0.0235 | 0.228 | 0.237 | 0.079 | 0.0201 | 0.00028 @16 | 0.00032 @12 |
| 230 | 9 | 0.66 | 31.5 | 162.2 | -0.0203 | 0.333 | 0.346 | 0.116 | 0.0306 | 0.00007 @16 | 0.00009 @16 |
| 231 | 9 | 0.48 | 31.8 | 164.1 | -0.0248 | 0.616 | 0.640 | 0.214 | 0.0295 | -0.00020 @16 | -0.00020 @16 |
| 232 | 8 | 0.70 | 34.4 | 81.6 | -0.0241 | 0.730 | 0.758 | 0.253 | 0.0281 | 0.00001 @16 | 0.00003 @16 |
| 233 | 9 | 0.58 | 34.1 | 102.2 | -0.0239 | 0.726 | 0.755 | 0.252 | 0.0342 | -0.00012 @16 | -0.00012 @16 |
| 234 | 8 | 0.79 | 32.4 | 113.4 | -0.0217 | 0.061 | 0.063 | 0.021 | 0.0197 | 0.00056 @12 | 0.00068 @12 |
| 235 | 8 | 0.79 | 32.0 | 115.3 | -0.0212 | 0.061 | 0.064 | 0.021 | 0.0199 | 0.00063 @12 | 0.00076 @12 |
| 236 | 8 | 0.84 | 33.1 | 160.3 | -0.0216 | 0.063 | 0.066 | 0.022 | 0.0197 | 0.00056 @12 | 0.00068 @12 |
| 237 | 8 | 0.87 | 33.4 | 162.2 | -0.0230 | 0.223 | 0.232 | 0.078 | 0.0252 | 0.00020 @16 | 0.00023 @16 |
| 238 | 8 | 0.88 | 34.6 | 175.3 | -0.0232 | 0.101 | 0.105 | 0.035 | 0.0214 | 0.00025 @16 | 0.00028 @16 |
| 239 | 8 | 0.68 | 34.7 | 177.2 | -0.0236 | 0.072 | 0.075 | 0.025 | 0.0270 | 0.00036 @12 | 0.00047 @12 |
| 240 | 9 | 0.66 | 31.9 | 327.2 | -0.0208 | 5.774 | 6.004 | 2.011 | 0.0204 | 0.00012 @16 | 0.00014 @16 |
| 241 | 8 | 0.80 | 32.5 | 329.1 | -0.0252 | 0.724 | 0.752 | 0.252 | 0.0334 | -0.00018 @16 | -0.00018 @16 |
| 242 | 8 | 0.95 | 35.9 | 12.2 | -0.0227 | 0.571 | 0.594 | 0.198 | 0.0201 | 0.00019 @16 | 0.00022 @16 |
| 243 | 9 | 0.64 | 35.7 | 14.1 | -0.0206 | 3.028 | 3.148 | 1.050 | 0.0178 | 0.00009 @16 | 0.00011 @16 |
| 244 | 9 | 0.73 | 35.5 | 15.9 | -0.0129 | 6.985 | 7.264 | 2.433 | 0.0145 | 0.00174 @12 | 0.00196 @12 |
| 245 | 8 | 0.95 | 34.2 | 23.4 | -0.0156 | 4.688 | 4.874 | 1.634 | 0.0144 | 0.00136 @12 | 0.00155 @12 |
| 246 | 8 | 0.95 | 33.8 | 25.3 | -0.0179 | 6.584 | 6.846 | 2.295 | 0.0125 | 0.00134 @12 | 0.00152 @12 |
| 247 | 8 | 0.95 | 31.9 | 32.8 | -0.0195 | 5.650 | 5.875 | 1.969 | 0.0130 | 0.00112 @12 | 0.00129 @12 |
| 248 | 9 | 0.65 | 28.1 | 44.1 | -0.0222 | 2.161 | 2.246 | 0.751 | 0.0291 | -0.00000 @16 | -0.00000 @16 |
| 249 | 9 | 0.49 | 28.1 | 45.9 | -0.0281 | 2.440 | 2.537 | 0.847 | 0.0515 | -0.00045 @16 | -0.00047 @16 |
| 250 | 8 | 0.95 | 36.1 | 100.3 | -0.0213 | 0.247 | 0.256 | 0.086 | 0.0226 | 0.00030 @12 | 0.00040 @12 |
| 251 | 8 | 0.89 | 34.9 | 160.3 | -0.0248 | 0.224 | 0.233 | 0.079 | 0.0312 | 0.00006 @16 | 0.00008 @16 |
| 252 | 9 | 0.70 | 34.2 | 329.1 | -0.0196 | 1.355 | 1.409 | 0.471 | 0.0316 | 0.00003 @16 | 0.00005 @16 |
| 253 | 11 | 0.80 | 34.8 | 330.9 | -0.0196 | 3.555 | 3.696 | 1.238 | 0.0582 | -0.00003 @16 | -0.00002 @16 |
| 254 | 9 | 0.78 | 35.2 | 332.8 | -0.0233 | 2.705 | 2.812 | 0.939 | 0.0375 | -0.00024 @16 | -0.00025 @16 |
| 255 | 9 | 0.74 | 35.7 | 334.7 | -0.0234 | 1.821 | 1.893 | 0.633 | 0.0424 | -0.00012 @16 | -0.00012 @16 |
| 256 | 8 | 0.80 | 37.8 | 12.2 | -0.0214 | 0.062 | 0.065 | 0.022 | 0.0196 | 0.00060 @12 | 0.00072 @12 |
| 257 | 9 | 0.69 | 33.7 | 57.2 | -0.0226 | 2.243 | 2.332 | 0.779 | 0.0313 | -0.00017 @16 | -0.00017 @16 |
| 258 | 8 | 0.80 | 35.2 | 117.2 | -0.0214 | 0.061 | 0.063 | 0.021 | 0.0197 | 0.00061 @12 | 0.00074 @12 |
| 259 | 8 | 0.98 | 34.8 | 119.1 | -0.0209 | 0.174 | 0.180 | 0.061 | 0.0231 | 0.00035 @12 | 0.00045 @12 |
| 260 | 9 | 0.62 | 36.8 | 160.3 | -0.0235 | 6.235 | 6.483 | 2.171 | 0.0200 | -0.00006 @16 | -0.00005 @16 |
| 261 | 9 | 0.69 | 38.0 | 190.3 | -0.0272 | 4.828 | 5.020 | 1.681 | 0.0396 | -0.00057 @12 | -0.00059 @12 |
| 262 | 10 | 0.86 | 37.8 | 192.2 | -0.0234 | 4.677 | 4.863 | 1.628 | 0.0560 | -0.00033 @12 | -0.00033 @12 |
| 263 | 8 | 0.64 | 30.5 | 222.2 | -0.0273 | 0.100 | 0.104 | 0.035 | 0.0407 | 0.00019 @16 | 0.00022 @16 |
| 264 | 9 | 0.75 | 33.6 | 321.6 | -0.0235 | 3.316 | 3.447 | 1.155 | 0.0275 | -0.00026 @16 | -0.00027 @16 |
| 265 | 8 | 0.78 | 34.9 | 325.3 | -0.0242 | 0.284 | 0.295 | 0.099 | 0.0216 | 0.00026 @16 | 0.00029 @16 |
| 266 | 9 | 0.35 | 37.9 | 336.6 | -0.0265 | 1.366 | 1.420 | 0.475 | 0.0621 | -0.00040 @16 | -0.00042 @16 |
| 267 | 8 | 0.99 | 38.3 | 338.4 | -0.0218 | 2.986 | 3.104 | 1.036 | 0.0243 | 0.00009 @16 | 0.00011 @16 |
| 268 | 8 | 0.66 | 31.4 | 44.1 | -0.0266 | 0.439 | 0.456 | 0.153 | 0.0651 | -0.00006 @16 | -0.00005 @16 |
| 269 | 8 | 0.71 | 31.4 | 135.9 | -0.0299 | 1.612 | 1.675 | 0.561 | 0.0582 | 0.00008 @16 | 0.00010 @16 |
| 270 | 9 | 0.46 | 40.1 | 338.4 | -0.0229 | 1.245 | 1.294 | 0.432 | 0.0344 | -0.00009 @16 | -0.00008 @16 |
| 271 | 9 | 0.52 | 42.2 | 0.9 | -0.0267 | 1.734 | 1.803 | 0.603 | 0.0443 | -0.00038 @16 | -0.00039 @16 |
| 272 | 9 | 0.66 | 41.7 | 10.3 | -0.0221 | 1.619 | 1.683 | 0.561 | 0.0221 | -0.00007 @16 | -0.00007 @16 |
| 273 | 9 | 0.48 | 33.1 | 44.1 | -0.0209 | 5.776 | 6.005 | 2.012 | 0.0168 | 0.00013 @16 | 0.00016 @12 |
| 274 | 9 | 0.69 | 33.1 | 45.9 | -0.0219 | 6.260 | 6.509 | 2.180 | 0.0169 | -0.00001 @16 | -0.00001 @16 |
| 275 | 8 | 0.84 | 41.7 | 100.3 | -0.0241 | 2.415 | 2.511 | 0.838 | 0.0256 | -0.00008 @16 | -0.00007 @16 |
| 276 | 8 | 0.88 | 40.5 | 109.7 | -0.0178 | 4.349 | 4.521 | 1.515 | 0.0153 | 0.00101 @12 | 0.00116 @12 |
| 277 | 8 | 0.86 | 39.3 | 115.3 | -0.0234 | 0.350 | 0.364 | 0.122 | 0.0225 | 0.00021 @16 | 0.00025 @16 |
| 278 | 9 | 0.75 | 38.4 | 119.1 | -0.0201 | 3.060 | 3.181 | 1.063 | 0.0419 | -0.00001 @16 | -0.00001 @16 |
| 279 | 8 | 0.99 | 33.1 | 135.9 | -0.0268 | 0.489 | 0.508 | 0.170 | 0.0482 | -0.00019 @16 | -0.00019 @16 |
| 280 | 9 | 0.74 | 40.8 | 162.2 | -0.0195 | 5.045 | 5.246 | 1.757 | 0.0203 | 0.00017 @12 | 0.00026 @12 |
| 281 | 9 | 0.64 | 39.1 | 327.2 | -0.0181 | 4.789 | 4.979 | 1.668 | 0.0152 | 0.00086 @12 | 0.00100 @12 |
| 282 | 9 | 0.80 | 42.0 | 338.4 | -0.0238 | 4.331 | 4.503 | 1.508 | 0.0525 | -0.00036 @12 | -0.00036 @12 |
| 283 | 8 | 0.97 | 42.3 | 340.3 | -0.0278 | 2.915 | 3.030 | 1.016 | 0.0716 | -0.00039 @16 | -0.00040 @16 |
| 284 | 9 | 0.87 | 37.2 | 38.4 | -0.0234 | 0.902 | 0.938 | 0.314 | 0.0414 | -0.00004 @16 | -0.00003 @16 |
| 285 | 8 | 0.90 | 36.4 | 40.3 | -0.0252 | 0.101 | 0.105 | 0.035 | 0.0351 | 0.00002 @16 | 0.00003 @16 |
| 286 | 9 | 0.78 | 34.8 | 45.9 | -0.0256 | 5.330 | 5.541 | 1.855 | 0.0198 | -0.00042 @16 | -0.00044 @12 |
| 287 | 8 | 0.81 | 39.1 | 57.2 | -0.0220 | 0.300 | 0.312 | 0.105 | 0.0207 | 0.00018 @16 | 0.00021 @16 |
| 288 | 9 | 0.60 | 43.8 | 81.6 | -0.0281 | 0.593 | 0.617 | 0.207 | 0.0523 | 0.00013 @16 | 0.00016 @16 |
| 289 | 9 | 0.59 | 42.9 | 105.9 | -0.0207 | 6.033 | 6.273 | 2.103 | 0.0268 | 0.00092 @12 | 0.00107 @12 |
| 290 | 8 | 0.98 | 42.3 | 109.7 | -0.0227 | 0.282 | 0.293 | 0.098 | 0.0223 | 0.00019 @16 | 0.00022 @16 |
| 291 | 8 | 0.86 | 42.0 | 111.6 | -0.0296 | 1.584 | 1.646 | 0.551 | 0.0709 | -0.00002 @16 | -0.00001 @16 |
| 292 | 9 | 0.46 | 40.7 | 152.8 | -0.0264 | 1.346 | 1.399 | 0.467 | 0.0344 | -0.00024 @16 | -0.00024 @16 |
| 293 | 8 | 0.78 | 43.6 | 190.3 | -0.0225 | 0.057 | 0.059 | 0.020 | 0.0198 | 0.00048 @12 | 0.00060 @12 |
| 294 | 9 | 0.55 | 43.2 | 194.1 | -0.0192 | 5.753 | 5.982 | 2.004 | 0.0157 | 0.00071 @12 | 0.00084 @12 |
| 295 | 9 | 0.59 | 45.2 | 12.6 | -0.0195 | 6.217 | 6.465 | 2.167 | 0.0127 | 0.00115 @12 | 0.00132 @12 |
| 296 | 9 | 0.58 | -34.8 | 225.9 | -0.0288 | 2.358 | 2.451 | 0.819 | 0.0548 | -0.00024 @16 | -0.00025 @16 |
| 297 | 9 | 0.63 | -39.1 | 237.2 | -0.0191 | 2.279 | 2.369 | 0.792 | 0.0225 | 0.00037 @12 | 0.00048 @12 |
| 298 | 9 | 0.53 | -41.6 | 246.6 | -0.0264 | 3.481 | 3.619 | 1.213 | 0.0710 | -0.00020 @16 | -0.00020 @16 |
| 299 | 9 | 0.78 | -42.0 | 248.4 | -0.0211 | 3.190 | 3.316 | 1.111 | 0.0192 | -0.00001 @16 | -0.00001 @16 |
| 300 | 8 | 0.95 | -43.2 | 284.1 | -0.0193 | 6.307 | 6.558 | 2.199 | 0.0121 | 0.00116 @12 | 0.00133 @12 |
| 301 | 9 | 0.80 | -45.2 | 192.6 | -0.0208 | 1.494 | 1.553 | 0.518 | 0.0225 | 0.00002 @16 | 0.00003 @16 |
| 302 | 8 | 0.95 | -45.9 | 182.9 | -0.0183 | 5.871 | 6.105 | 2.046 | 0.0138 | 0.00109 @12 | 0.00125 @12 |
| 303 | 9 | 0.53 | 47.2 | 348.6 | -0.0222 | 6.360 | 6.613 | 2.215 | 0.0157 | 0.00020 @16 | 0.00024 @12 |
| 304 | 9 | 0.67 | -33.1 | 225.9 | -0.0269 | 2.518 | 2.618 | 0.875 | 0.0570 | -0.00028 @16 | -0.00029 @16 |
| 305 | 8 | 0.84 | -40.1 | 248.4 | -0.0225 | 6.445 | 6.701 | 2.246 | 0.0241 | 0.00085 @12 | 0.00100 @12 |
| 306 | 9 | 0.50 | -37.0 | 226.9 | -0.0228 | 4.294 | 4.464 | 1.495 | 0.0187 | -0.00014 @16 | -0.00014 @16 |
| 307 | 8 | 0.86 | -47.4 | 170.7 | -0.0224 | 0.360 | 0.374 | 0.125 | 0.0211 | 0.00022 @16 | 0.00025 @16 |
| 308 | 9 | 0.53 | -47.2 | 168.6 | -0.0198 | 5.252 | 5.461 | 1.830 | 0.0164 | 0.00061 @12 | 0.00073 @12 |
| 309 | 8 | 0.92 | 49.1 | 347.9 | -0.0220 | 0.234 | 0.243 | 0.081 | 0.0201 | 0.00032 @12 | 0.00042 @12 |
| 310 | 9 | 0.76 | -31.4 | 225.9 | -0.0232 | 2.889 | 3.003 | 1.003 | 0.0536 | -0.00020 @16 | -0.00020 @16 |
| 311 | 8 | 0.66 | -39.8 | 225.0 | -0.0302 | 1.016 | 1.056 | 0.353 | 0.0612 | -0.00001 @16 | 0.00000 @16 |
| 312 | 8 | 0.97 | -49.7 | 181.1 | -0.0215 | 1.097 | 1.141 | 0.381 | 0.0188 | 0.00018 @16 | 0.00022 @12 |
| 313 | 9 | 0.60 | -49.7 | 178.9 | -0.0182 | 6.628 | 6.892 | 2.310 | 0.0132 | 0.00120 @12 | 0.00137 @12 |
| 314 | 9 | 0.64 | -49.3 | 170.1 | -0.0184 | 4.844 | 5.036 | 1.688 | 0.0159 | 0.00081 @12 | 0.00095 @12 |
| 315 | 9 | 0.71 | 50.2 | 342.5 | -0.0192 | 7.201 | 7.488 | 2.508 | 0.0151 | 0.00052 @12 | 0.00063 @12 |
| 316 | 9 | 0.50 | 50.6 | 344.8 | -0.0217 | 0.280 | 0.291 | 0.097 | 0.0269 | 0.00030 @12 | 0.00040 @12 |
| 317 | 8 | 0.80 | 50.8 | 347.1 | -0.0216 | 0.051 | 0.053 | 0.018 | 0.0196 | 0.00059 @12 | 0.00072 @12 |
| 318 | 9 | 0.66 | -29.7 | 225.9 | -0.0197 | 6.053 | 6.294 | 2.109 | 0.0162 | 0.00031 @12 | 0.00040 @12 |
| 319 | 9 | 0.64 | -38.4 | 269.1 | -0.0225 | 0.487 | 0.506 | 0.170 | 0.0252 | 0.00008 @16 | 0.00010 @16 |
| 320 | 8 | 0.79 | -40.7 | 226.9 | -0.0229 | 0.063 | 0.065 | 0.022 | 0.0198 | 0.00042 @12 | 0.00053 @12 |
| 321 | 8 | 0.97 | -51.6 | 181.2 | -0.0186 | 5.796 | 6.026 | 2.020 | 0.0154 | 0.00094 @12 | 0.00109 @12 |
| 322 | 8 | 0.87 | 50.0 | 332.0 | -0.0221 | 0.366 | 0.381 | 0.128 | 0.0211 | 0.00027 @12 | 0.00037 @12 |
| 323 | 9 | 0.69 | 50.5 | 334.2 | -0.0201 | 5.971 | 6.208 | 2.080 | 0.0161 | 0.00036 @12 | 0.00046 @12 |
| 324 | 9 | 0.51 | 51.9 | 341.3 | -0.0256 | 1.579 | 1.641 | 0.548 | 0.0312 | -0.00034 @16 | -0.00036 @16 |
| 325 | 8 | 0.92 | 52.3 | 343.8 | -0.0245 | 0.090 | 0.094 | 0.031 | 0.0304 | 0.00013 @16 | 0.00016 @16 |
| 326 | 9 | 0.49 | -28.1 | 225.9 | -0.0265 | 3.675 | 3.820 | 1.279 | 0.0423 | -0.00052 @12 | -0.00054 @12 |
| 327 | 8 | 0.98 | 43.5 | 311.1 | -0.0207 | 5.195 | 5.401 | 1.810 | 0.0162 | 0.00050 @12 | 0.00061 @12 |
| 328 | 9 | 0.63 | 52.7 | 24.9 | -0.0259 | 2.000 | 2.079 | 0.695 | 0.0545 | -0.00027 @16 | -0.00028 @16 |
| 329 | 9 | 0.55 | 51.4 | 29.7 | -0.0246 | 1.644 | 1.709 | 0.570 | 0.0384 | -0.00027 @16 | -0.00028 @16 |
| 330 | 8 | 0.93 | -34.6 | 274.7 | -0.0181 | 2.379 | 2.473 | 0.826 | 0.0159 | 0.00094 @12 | 0.00109 @12 |
| 331 | 9 | 0.72 | -41.2 | 232.6 | -0.0262 | 2.385 | 2.479 | 0.829 | 0.0234 | -0.00044 @16 | -0.00046 @16 |
| 332 | 9 | 0.60 | -42.4 | 230.8 | -0.0201 | 6.778 | 7.048 | 2.361 | 0.0143 | 0.00071 @12 | 0.00084 @12 |
| 333 | 8 | 0.98 | -40.0 | 125.6 | -0.0243 | 4.761 | 4.950 | 1.658 | 0.0238 | 0.00003 @16 | 0.00005 @16 |
| 334 | 9 | 0.45 | 47.6 | 45.0 | -0.0249 | 6.436 | 6.693 | 2.242 | 0.0224 | 0.00011 @16 | 0.00013 @16 |
| 335 | 8 | 0.83 | 42.0 | 54.6 | -0.0233 | 0.191 | 0.198 | 0.067 | 0.0200 | 0.00031 @16 | 0.00041 @12 |
| 336 | 8 | 0.97 | -25.5 | 227.8 | -0.0327 | 3.382 | 3.516 | 1.178 | 0.0653 | -0.00035 @16 | -0.00036 @16 |
| 337 | 8 | 0.91 | -26.2 | 229.7 | -0.0189 | 5.444 | 5.661 | 1.897 | 0.0158 | 0.00073 @12 | 0.00086 @12 |
| 338 | 9 | 0.59 | -32.6 | 276.6 | -0.0199 | 1.065 | 1.107 | 0.370 | 0.0176 | 0.00046 @12 | 0.00057 @12 |
| 339 | 8 | 0.78 | -55.3 | 158.8 | -0.0220 | 0.062 | 0.065 | 0.022 | 0.0197 | 0.00056 @12 | 0.00068 @12 |
| 340 | 9 | 0.79 | 42.6 | 56.5 | -0.0157 | 6.487 | 6.745 | 2.259 | 0.0160 | 0.00093 @12 | 0.00107 @12 |
| 341 | 8 | 0.96 | -30.8 | 276.6 | -0.0137 | 6.041 | 6.281 | 2.105 | 0.0132 | 0.00191 @12 | 0.00214 @12 |
| 342 | 9 | 0.65 | -23.3 | 314.1 | -0.0192 | 6.673 | 6.939 | 2.324 | 0.0159 | 0.00050 @12 | 0.00061 @12 |
| 343 | 9 | 0.77 | -41.3 | 238.2 | -0.0266 | 1.877 | 1.951 | 0.653 | 0.0562 | -0.00006 @16 | -0.00005 @16 |
| 344 | 8 | 0.80 | -42.6 | 236.5 | -0.0217 | 0.069 | 0.071 | 0.024 | 0.0198 | 0.00053 @12 | 0.00065 @12 |
| 345 | 9 | 0.85 | -57.9 | 163.1 | -0.0220 | 2.315 | 2.407 | 0.804 | 0.0363 | -0.00018 @16 | -0.00018 @16 |
| 346 | 9 | 0.84 | 44.6 | 56.8 | -0.0171 | 6.414 | 6.670 | 2.234 | 0.0153 | 0.00087 @12 | 0.00101 @12 |
| 347 | 9 | 0.81 | 43.2 | 58.5 | -0.0198 | 3.642 | 3.787 | 1.269 | 0.0296 | 0.00007 @16 | 0.00010 @12 |
| 348 | 10 | 0.83 | -23.0 | 229.7 | -0.0253 | 4.396 | 4.571 | 1.531 | 0.0473 | -0.00043 @12 | -0.00044 @12 |
| 349 | 9 | 0.64 | -27.3 | 248.4 | -0.0167 | 3.856 | 4.010 | 1.341 | 0.0151 | 0.00112 @12 | 0.00128 @12 |
| 350 | 8 | 0.85 | -60.1 | 165.1 | -0.0210 | 0.069 | 0.071 | 0.024 | 0.0199 | 0.00061 @12 | 0.00073 @12 |
| 351 | 9 | 0.61 | -59.2 | 158.8 | -0.0244 | 6.281 | 6.531 | 2.187 | 0.0180 | -0.00020 @16 | -0.00021 @16 |
| 352 | 10 | 0.98 | -48.4 | 128.8 | -0.0218 | 2.767 | 2.877 | 0.961 | 0.0513 | -0.00004 @16 | -0.00004 @16 |
| 353 | 8 | 0.75 | 56.1 | 319.8 | -0.0242 | 0.201 | 0.209 | 0.070 | 0.0249 | 0.00015 @16 | 0.00018 @16 |
| 354 | 9 | 0.77 | 57.1 | 322.4 | -0.0174 | 1.998 | 2.077 | 0.694 | 0.0260 | 0.00043 @12 | 0.00054 @12 |
| 355 | 9 | 0.59 | 43.8 | 60.5 | -0.0225 | 0.102 | 0.106 | 0.036 | 0.0294 | 0.00019 @16 | 0.00022 @16 |
| 356 | 9 | 0.79 | 42.4 | 62.0 | -0.0231 | 2.219 | 2.307 | 0.771 | 0.0368 | -0.00017 @16 | -0.00017 @16 |
| 357 | 9 | 0.73 | -49.2 | 126.6 | -0.0293 | 3.884 | 4.038 | 1.353 | 0.0572 | -0.00046 @16 | -0.00049 @16 |
| 358 | 8 | 0.81 | 53.9 | 49.6 | -0.0215 | 0.067 | 0.070 | 0.023 | 0.0197 | 0.00060 @12 | 0.00072 @12 |
| 359 | 9 | 0.50 | 48.7 | 57.5 | -0.0233 | 3.388 | 3.523 | 1.175 | 0.0188 | 0.00009 @16 | 0.00011 @16 |
| 360 | 9 | 0.70 | -19.3 | 227.8 | -0.0241 | 1.051 | 1.092 | 0.365 | 0.0458 | -0.00028 @16 | -0.00029 @16 |
| 361 | 9 | 0.46 | -19.8 | 229.7 | -0.0233 | 0.679 | 0.705 | 0.236 | 0.0328 | -0.00006 @16 | -0.00005 @16 |
| 362 | 8 | 0.95 | -24.0 | 250.3 | -0.0191 | 3.794 | 3.945 | 1.320 | 0.0164 | 0.00061 @12 | 0.00073 @12 |
| 363 | 9 | 0.91 | -42.9 | 244.0 | -0.0183 | 4.160 | 4.325 | 1.449 | 0.0301 | 0.00028 @12 | 0.00037 @12 |
| 364 | 9 | 0.73 | -44.4 | 242.4 | -0.0137 | 6.894 | 7.169 | 2.400 | 0.0166 | 0.00142 @12 | 0.00160 @12 |
| 365 | 8 | 1.00 | -51.4 | 126.3 | -0.0274 | 2.990 | 3.108 | 1.042 | 0.0524 | -0.00054 @16 | -0.00056 @12 |
| 366 | 9 | 0.86 | -17.8 | 227.8 | -0.0162 | 5.711 | 5.938 | 1.990 | 0.0154 | 0.00101 @12 | 0.00116 @12 |
| 367 | 8 | 0.82 | -18.3 | 229.7 | -0.0213 | 0.073 | 0.076 | 0.026 | 0.0196 | 0.00060 @12 | 0.00072 @12 |
| 368 | 9 | 0.69 | -19.6 | 235.3 | -0.0185 | 3.414 | 3.550 | 1.184 | 0.0166 | 0.00065 @12 | 0.00077 @12 |
| 369 | 8 | 0.97 | -22.4 | 252.2 | -0.0213 | 4.674 | 4.859 | 1.628 | 0.0153 | 0.00051 @12 | 0.00063 @12 |
| 370 | 9 | 0.72 | -43.3 | 245.9 | -0.0187 | 3.395 | 3.529 | 1.183 | 0.0186 | 0.00023 @12 | 0.00032 @12 |
| 371 | 8 | 0.90 | -50.8 | 237.9 | -0.0181 | 6.400 | 6.655 | 2.230 | 0.0154 | 0.00100 @12 | 0.00116 @12 |
| 372 | 8 | 1.00 | -53.5 | 125.9 | -0.0245 | 0.541 | 0.563 | 0.188 | 0.0252 | -0.00007 @16 | -0.00007 @16 |
| 373 | 9 | 0.54 | -15.9 | 225.9 | -0.0230 | 3.386 | 3.521 | 1.174 | 0.0227 | -0.00010 @16 | -0.00009 @16 |
| 374 | 9 | 0.57 | -16.3 | 227.8 | -0.0221 | 4.938 | 5.134 | 1.720 | 0.0273 | -0.00009 @16 | -0.00009 @16 |
| 375 | 8 | 0.76 | -19.4 | 242.8 | -0.0219 | 0.039 | 0.040 | 0.013 | 0.0196 | 0.00057 @12 | 0.00069 @12 |
| 376 | 9 | 0.56 | -18.0 | 304.7 | -0.0158 | 7.113 | 7.397 | 2.477 | 0.0150 | 0.00133 @12 | 0.00151 @12 |
| 377 | 9 | 0.74 | -15.9 | 314.1 | -0.0196 | 3.322 | 3.454 | 1.155 | 0.0191 | 0.00017 @12 | 0.00025 @12 |
| 378 | 8 | 0.99 | -43.7 | 247.8 | -0.0232 | 1.535 | 1.595 | 0.533 | 0.0368 | -0.00004 @16 | -0.00003 @16 |
| 379 | 9 | 0.62 | -45.3 | 246.4 | -0.0178 | 6.271 | 6.520 | 2.185 | 0.0149 | 0.00098 @12 | 0.00113 @12 |
| 380 | 9 | 0.34 | -59.6 | 132.4 | -0.0282 | 0.653 | 0.679 | 0.228 | 0.0416 | 0.00002 @16 | 0.00004 @16 |
| 381 | 8 | 0.85 | -57.1 | 127.6 | -0.0213 | 0.300 | 0.312 | 0.104 | 0.0205 | 0.00021 @16 | 0.00029 @12 |
| 382 | 8 | 0.79 | 49.0 | 294.3 | -0.0236 | 0.101 | 0.105 | 0.035 | 0.0225 | 0.00035 @12 | 0.00045 @12 |
| 383 | 9 | 0.85 | -15.3 | 229.7 | -0.0220 | 4.458 | 4.635 | 1.552 | 0.0416 | -0.00005 @16 | -0.00005 @16 |
| 384 | 9 | 0.55 | -15.7 | 231.6 | -0.0168 | 6.606 | 6.869 | 2.301 | 0.0145 | 0.00121 @12 | 0.00138 @12 |
| 385 | 9 | 0.74 | -17.4 | 240.9 | -0.0190 | 3.131 | 3.255 | 1.086 | 0.0162 | 0.00061 @12 | 0.00073 @12 |
| 386 | 9 | 0.77 | -14.8 | 312.2 | -0.0239 | 2.889 | 3.004 | 1.002 | 0.0462 | -0.00029 @16 | -0.00030 @16 |
| 387 | 9 | 0.40 | -47.4 | 247.1 | -0.0245 | 0.407 | 0.423 | 0.142 | 0.0310 | -0.00007 @16 | -0.00007 @16 |
| 388 | 8 | 0.82 | 51.1 | 293.4 | -0.0223 | 0.340 | 0.353 | 0.118 | 0.0199 | 0.00049 @12 | 0.00060 @12 |
| 389 | 8 | 0.79 | 68.8 | 33.9 | -0.0225 | 0.066 | 0.069 | 0.023 | 0.0198 | 0.00047 @12 | 0.00058 @12 |
| 390 | 9 | 0.71 | 52.7 | 65.1 | -0.0238 | 4.816 | 5.008 | 1.677 | 0.0223 | -0.00033 @16 | -0.00034 @12 |
| 391 | 8 | 0.99 | -17.5 | 259.7 | -0.0264 | 0.333 | 0.346 | 0.116 | 0.0304 | -0.00014 @16 | -0.00014 @16 |
| 392 | 8 | 0.91 | -14.5 | 306.6 | -0.0226 | 0.217 | 0.226 | 0.076 | 0.0290 | -0.00001 @16 | 0.00000 @16 |
| 393 | 9 | 0.81 | -13.4 | 312.2 | -0.0238 | 2.913 | 3.029 | 1.011 | 0.0429 | -0.00026 @16 | -0.00027 @16 |
| 394 | 8 | 0.92 | -51.1 | 246.6 | -0.0181 | 5.549 | 5.769 | 1.933 | 0.0137 | 0.00118 @12 | 0.00135 @12 |
| 395 | 8 | 0.72 | -52.7 | 245.1 | -0.0238 | 0.053 | 0.055 | 0.019 | 0.0243 | 0.00033 @16 | 0.00043 @12 |
| 396 | 8 | 0.76 | 62.6 | 303.4 | -0.0224 | 0.078 | 0.081 | 0.027 | 0.0200 | 0.00048 @12 | 0.00060 @12 |
| 397 | 8 | 0.97 | 71.3 | 32.5 | -0.0238 | 0.148 | 0.154 | 0.052 | 0.0268 | -0.00007 @16 | -0.00006 @16 |
| 398 | 9 | 0.34 | 68.0 | 45.0 | -0.0233 | 1.192 | 1.239 | 0.414 | 0.0233 | 0.00002 @16 | 0.00003 @16 |
| 399 | 9 | 0.53 | 66.7 | 48.4 | -0.0232 | 1.255 | 1.305 | 0.436 | 0.0196 | 0.00005 @16 | 0.00007 @16 |
| 400 | 8 | 0.68 | 48.2 | 71.4 | -0.0236 | 0.071 | 0.074 | 0.025 | 0.0270 | 0.00038 @12 | 0.00049 @12 |
| 401 | 8 | 0.78 | -12.3 | 229.7 | -0.0220 | 0.070 | 0.073 | 0.025 | 0.0200 | 0.00052 @12 | 0.00063 @12 |
| 402 | 9 | 0.69 | -13.2 | 235.3 | -0.0172 | 6.599 | 6.861 | 2.300 | 0.0128 | 0.00132 @12 | 0.00150 @12 |
| 403 | 8 | 0.90 | -14.3 | 297.2 | -0.0220 | 0.301 | 0.312 | 0.105 | 0.0229 | 0.00025 @16 | 0.00033 @12 |
| 404 | 8 | 0.89 | -12.3 | 310.3 | -0.0186 | 6.630 | 6.894 | 2.311 | 0.0134 | 0.00115 @12 | 0.00132 @12 |
| 405 | 8 | 0.80 | -11.6 | 314.1 | -0.0221 | 0.059 | 0.062 | 0.021 | 0.0197 | 0.00053 @12 | 0.00064 @12 |
| 406 | 8 | 0.84 | -54.8 | 246.1 | -0.0232 | 0.337 | 0.350 | 0.117 | 0.0201 | 0.00029 @16 | 0.00037 @12 |
| 407 | 9 | 0.41 | -56.4 | 244.5 | -0.0236 | 0.286 | 0.297 | 0.100 | 0.0310 | -0.00005 @16 | -0.00004 @16 |
| 408 | 8 | 0.75 | 46.8 | 285.4 | -0.0224 | 0.052 | 0.054 | 0.018 | 0.0197 | 0.00050 @12 | 0.00062 @12 |
| 409 | 9 | 0.75 | 60.3 | 296.0 | -0.0192 | 3.563 | 3.705 | 1.236 | 0.0187 | 0.00032 @12 | 0.00042 @12 |
| 410 | 8 | 0.79 | 61.8 | 297.9 | -0.0218 | 0.068 | 0.071 | 0.024 | 0.0199 | 0.00056 @12 | 0.00068 @12 |
| 411 | 9 | 0.64 | 72.8 | 36.0 | -0.0259 | 2.943 | 3.060 | 1.022 | 0.0487 | -0.00043 @16 | -0.00045 @12 |
| 412 | 9 | 0.62 | 71.7 | 40.8 | -0.0217 | 2.748 | 2.857 | 0.954 | 0.0173 | 0.00013 @16 | 0.00015 @16 |
| 413 | 9 | 0.61 | -12.1 | 239.1 | -0.0228 | 0.892 | 0.928 | 0.310 | 0.0332 | -0.00008 @16 | -0.00007 @16 |
| 414 | 9 | 0.48 | -55.3 | 248.8 | -0.0168 | 7.349 | 7.642 | 2.560 | 0.0137 | 0.00133 @12 | 0.00151 @12 |
| 415 | 8 | 0.83 | -61.8 | 117.9 | -0.0242 | 0.131 | 0.136 | 0.046 | 0.0250 | 0.00013 @16 | 0.00015 @16 |
| 416 | 8 | 0.82 | 71.7 | 49.2 | -0.0244 | 0.562 | 0.584 | 0.195 | 0.0235 | -0.00003 @16 | -0.00002 @16 |
| 417 | 9 | 0.69 | 55.8 | 71.5 | -0.0222 | 1.033 | 1.074 | 0.359 | 0.0247 | -0.00011 @16 | -0.00011 @16 |
| 418 | 9 | 0.77 | -10.5 | 239.1 | -0.0190 | 2.154 | 2.239 | 0.748 | 0.0210 | 0.00036 @12 | 0.00046 @12 |
| 419 | 9 | 0.73 | 49.1 | 282.1 | -0.0198 | 3.976 | 4.133 | 1.385 | 0.0166 | 0.00036 @12 | 0.00046 @12 |
| 420 | 9 | 0.45 | 54.4 | 284.7 | -0.0235 | 0.440 | 0.458 | 0.154 | 0.0273 | -0.00011 @16 | -0.00010 @16 |
| 421 | 8 | 0.79 | 61.4 | 289.5 | -0.0217 | 0.065 | 0.068 | 0.023 | 0.0198 | 0.00059 @12 | 0.00071 @12 |
| 422 | 9 | 0.44 | 69.7 | 60.5 | -0.0222 | 0.268 | 0.278 | 0.093 | 0.0273 | 0.00004 @16 | 0.00005 @16 |
| 423 | 9 | 0.50 | 57.9 | 73.1 | -0.0196 | 6.790 | 7.060 | 2.365 | 0.0183 | 0.00096 @12 | 0.00111 @12 |
| 424 | 8 | 0.79 | 50.8 | 77.1 | -0.0215 | 0.075 | 0.078 | 0.026 | 0.0200 | 0.00057 @12 | 0.00069 @12 |
| 425 | 9 | 0.42 | -52.6 | 256.2 | -0.0220 | 1.322 | 1.374 | 0.459 | 0.0176 | 0.00019 @16 | 0.00022 @16 |
| 426 | 8 | 0.92 | -75.6 | 225.0 | -0.0260 | 0.805 | 0.836 | 0.280 | 0.0357 | -0.00023 @16 | -0.00024 @16 |
| 427 | 9 | 0.79 | 45.6 | 278.7 | -0.0219 | 2.886 | 3.000 | 1.001 | 0.0416 | -0.00021 @16 | -0.00022 @12 |
| 428 | 8 | 0.92 | 65.4 | 288.9 | -0.0258 | 0.403 | 0.418 | 0.140 | 0.0268 | -0.00019 @16 | -0.00019 @16 |
| 429 | 9 | 0.80 | -7.0 | 235.3 | -0.0189 | 3.204 | 3.331 | 1.114 | 0.0201 | 0.00018 @12 | 0.00026 @12 |
| 430 | 8 | 0.80 | -81.5 | 173.7 | -0.0228 | 0.234 | 0.243 | 0.082 | 0.0234 | 0.00023 @16 | 0.00026 @16 |
| 431 | 9 | 0.40 | 45.7 | 276.8 | -0.0228 | 0.242 | 0.251 | 0.084 | 0.0337 | 0.00007 @16 | 0.00009 @16 |
| 432 | 9 | 0.65 | -54.9 | 260.6 | -0.0237 | 0.569 | 0.591 | 0.198 | 0.0322 | -0.00005 @16 | -0.00004 @16 |
| 433 | 9 | 0.50 | -49.4 | 97.7 | -0.0214 | 3.472 | 3.611 | 1.204 | 0.0201 | 0.00044 @12 | 0.00055 @12 |
| 434 | 8 | 0.73 | 57.0 | 277.2 | -0.0232 | 0.075 | 0.078 | 0.026 | 0.0236 | 0.00041 @12 | 0.00051 @12 |
| 435 | 8 | 0.78 | 66.2 | 280.7 | -0.0214 | 0.073 | 0.076 | 0.026 | 0.0199 | 0.00062 @12 | 0.00074 @12 |
| 436 | 9 | 0.44 | 68.0 | 281.7 | -0.0256 | 0.694 | 0.721 | 0.241 | 0.0322 | -0.00017 @16 | -0.00017 @16 |
| 437 | 8 | 0.80 | 57.0 | 82.8 | -0.0232 | 0.212 | 0.220 | 0.074 | 0.0285 | 0.00010 @16 | 0.00012 @16 |
| 438 | 8 | 0.86 | -3.6 | 229.7 | -0.0238 | 0.122 | 0.127 | 0.043 | 0.0251 | 0.00015 @16 | 0.00018 @16 |
| 439 | 9 | 0.48 | -3.4 | 314.1 | -0.0208 | 6.459 | 6.716 | 2.251 | 0.0142 | 0.00081 @12 | 0.00095 @12 |
| 440 | 8 | 0.91 | -57.0 | 262.8 | -0.0198 | 5.795 | 6.026 | 2.019 | 0.0156 | 0.00074 @12 | 0.00087 @12 |
| 441 | 9 | 0.61 | 66.4 | 276.5 | -0.0230 | 1.811 | 1.883 | 0.628 | 0.0264 | -0.00006 @16 | -0.00005 @16 |
| 442 | 8 | 0.90 | 57.1 | 85.6 | -0.0272 | 2.322 | 2.414 | 0.806 | 0.0499 | -0.00048 @16 | -0.00050 @16 |
| 443 | 8 | 0.92 | 45.9 | 87.1 | -0.0280 | 2.019 | 2.099 | 0.702 | 0.0576 | -0.00049 @16 | -0.00052 @16 |
| 444 | 8 | 0.90 | -2.5 | 240.9 | -0.0192 | 6.509 | 6.768 | 2.269 | 0.0150 | 0.00122 @12 | 0.00139 @12 |
| 445 | 9 | 0.61 | 66.5 | 272.2 | -0.0195 | 6.920 | 7.196 | 2.410 | 0.0152 | 0.00061 @12 | 0.00074 @12 |
| 446 | 8 | 0.75 | 64.7 | 88.0 | -0.0227 | 0.076 | 0.079 | 0.027 | 0.0210 | 0.00045 @12 | 0.00056 @12 |
| 447 | 9 | 0.51 | 45.9 | 89.0 | -0.0251 | 1.802 | 1.874 | 0.626 | 0.0406 | -0.00034 @16 | -0.00036 @16 |
| 448 | 8 | 0.70 | -0.7 | 225.9 | -0.0241 | 0.285 | 0.297 | 0.099 | 0.0290 | 0.00014 @16 | 0.00017 @16 |
| 449 | 8 | 0.76 | -0.9 | 246.6 | -0.0231 | 0.182 | 0.189 | 0.064 | 0.0255 | 0.00012 @16 | 0.00014 @16 |
| 450 | 8 | 0.72 | -0.8 | 295.3 | -0.0241 | 0.127 | 0.132 | 0.044 | 0.0236 | 0.00032 @16 | 0.00040 @12 |
| 451 | 8 | 0.77 | 0.8 | 240.9 | -0.0221 | 0.044 | 0.046 | 0.015 | 0.0199 | 0.00055 @12 | 0.00067 @12 |
| 452 | 9 | 0.60 | 0.9 | 246.6 | -0.0231 | 1.490 | 1.549 | 0.517 | 0.0272 | -0.00016 @16 | -0.00016 @16 |
| 453 | 8 | 0.92 | 0.7 | 310.3 | -0.0315 | 2.310 | 2.401 | 0.803 | 0.0676 | -0.00028 @16 | -0.00028 @16 |
| 454 | 8 | 0.99 | -62.8 | 271.8 | -0.0201 | 5.585 | 5.807 | 1.946 | 0.0162 | 0.00048 @12 | 0.00060 @12 |
| 455 | 9 | 0.49 | -64.7 | 272.0 | -0.0248 | 0.701 | 0.728 | 0.244 | 0.0287 | -0.00015 @16 | -0.00014 @16 |
| 456 | 9 | 0.82 | -53.4 | 88.7 | -0.0243 | 1.976 | 2.054 | 0.687 | 0.0427 | -0.00030 @16 | -0.00031 @16 |
| 457 | 8 | 0.96 | -51.6 | 88.8 | -0.0258 | 1.135 | 1.180 | 0.394 | 0.0406 | -0.00013 @16 | -0.00012 @16 |
| 458 | 8 | 0.95 | 2.4 | 237.2 | -0.0166 | 6.755 | 7.024 | 2.354 | 0.0130 | 0.00148 @12 | 0.00168 @12 |
| 459 | 8 | 0.81 | 2.5 | 242.8 | -0.0258 | 0.186 | 0.193 | 0.065 | 0.0280 | 0.00015 @16 | 0.00018 @16 |
| 460 | 9 | 0.55 | 2.5 | 244.7 | -0.0208 | 6.972 | 7.250 | 2.429 | 0.0148 | 0.00063 @12 | 0.00075 @12 |
| 461 | 8 | 0.78 | -70.1 | 277.8 | -0.0235 | 0.086 | 0.089 | 0.030 | 0.0226 | 0.00033 @12 | 0.00044 @12 |
| 462 | 9 | 0.88 | 47.7 | 264.8 | -0.0227 | 1.163 | 1.209 | 0.404 | 0.0364 | -0.00011 @16 | -0.00011 @16 |
| 463 | 9 | 0.65 | 53.1 | 98.8 | -0.0209 | 1.695 | 1.763 | 0.589 | 0.0387 | 0.00004 @16 | 0.00005 @16 |
| 464 | 9 | 0.83 | -53.1 | 81.2 | -0.0165 | 5.998 | 6.237 | 2.090 | 0.0161 | 0.00106 @12 | 0.00122 @12 |
| 465 | 8 | 0.94 | 54.7 | 102.1 | -0.0319 | 2.232 | 2.320 | 0.776 | 0.0521 | -0.00000 @16 | 0.00001 @16 |
| 466 | 9 | 0.80 | -61.9 | 286.1 | -0.0206 | 1.141 | 1.186 | 0.396 | 0.0290 | -0.00001 @16 | -0.00000 @16 |
| 467 | 9 | 0.71 | -45.6 | 81.3 | -0.0174 | 6.656 | 6.921 | 2.319 | 0.0143 | 0.00104 @12 | 0.00120 @12 |
| 468 | 8 | 0.91 | 49.1 | 257.9 | -0.0226 | 2.946 | 3.063 | 1.022 | 0.0230 | 0.00035 @12 | 0.00046 @12 |
| 469 | 9 | 0.92 | 54.4 | 104.7 | -0.0220 | 2.083 | 2.165 | 0.724 | 0.0462 | -0.00017 @16 | -0.00017 @16 |
| 470 | 8 | 0.97 | 50.6 | 254.8 | -0.0190 | 5.962 | 6.199 | 2.078 | 0.0245 | 0.00119 @12 | 0.00137 @12 |
| 471 | 8 | 0.81 | 50.6 | 105.2 | -0.0211 | 0.056 | 0.058 | 0.020 | 0.0185 | 0.00068 @12 | 0.00081 @12 |
| 472 | 8 | 0.77 | 10.1 | 304.7 | -0.0224 | 0.074 | 0.077 | 0.026 | 0.0201 | 0.00047 @12 | 0.00059 @12 |
| 473 | 9 | 0.63 | 50.2 | 252.5 | -0.0253 | 0.298 | 0.310 | 0.104 | 0.0334 | 0.00005 @16 | 0.00006 @16 |
| 474 | 9 | 0.66 | -45.0 | 284.5 | -0.0179 | 5.424 | 5.639 | 1.890 | 0.0148 | 0.00120 @12 | 0.00138 @12 |
| 475 | 8 | 0.83 | 15.5 | 284.1 | -0.0255 | 0.261 | 0.271 | 0.091 | 0.0238 | 0.00020 @16 | 0.00023 @16 |
| 476 | 9 | 0.63 | 11.6 | 314.1 | -0.0186 | 7.064 | 7.346 | 2.460 | 0.0153 | 0.00079 @12 | 0.00093 @12 |
| 477 | 8 | 0.84 | -49.9 | 70.2 | -0.0246 | 0.199 | 0.207 | 0.069 | 0.0207 | 0.00026 @16 | 0.00030 @16 |
| 478 | 9 | 0.79 | 55.8 | 241.8 | -0.0198 | 3.766 | 3.915 | 1.312 | 0.0249 | 0.00013 @12 | 0.00022 @12 |
| 479 | 8 | 0.84 | 63.0 | 230.9 | -0.0233 | 0.261 | 0.271 | 0.091 | 0.0271 | 0.00015 @16 | 0.00018 @16 |
| 480 | 8 | 0.77 | 67.8 | 217.9 | -0.0221 | 0.066 | 0.069 | 0.023 | 0.0198 | 0.00052 @12 | 0.00064 @12 |
| 481 | 8 | 0.79 | 71.7 | 194.3 | -0.0216 | 0.080 | 0.083 | 0.028 | 0.0199 | 0.00055 @12 | 0.00067 @12 |
| 482 | 8 | 0.81 | 17.4 | 282.2 | -0.0234 | 0.289 | 0.301 | 0.101 | 0.0213 | 0.00035 @12 | 0.00045 @12 |
| 483 | 9 | 0.52 | -47.8 | 290.7 | -0.0204 | 6.399 | 6.653 | 2.229 | 0.0170 | 0.00074 @12 | 0.00088 @12 |
| 484 | 8 | 0.81 | 64.3 | 138.1 | -0.0231 | 0.087 | 0.091 | 0.030 | 0.0205 | 0.00037 @12 | 0.00047 @12 |
| 485 | 8 | 0.85 | -66.5 | 335.3 | -0.0223 | 0.212 | 0.220 | 0.074 | 0.0213 | 0.00024 @16 | 0.00028 @12 |
| 486 | 8 | 0.79 | 19.6 | 304.7 | -0.0222 | 0.077 | 0.080 | 0.027 | 0.0199 | 0.00049 @12 | 0.00060 @12 |
| 487 | 9 | 0.74 | 44.4 | 242.4 | -0.0204 | 4.656 | 4.841 | 1.621 | 0.0343 | 0.00006 @16 | 0.00008 @16 |
| 488 | 9 | 0.77 | 50.0 | 235.7 | -0.0206 | 2.097 | 2.181 | 0.728 | 0.0178 | 0.00014 @16 | 0.00017 @12 |
| 489 | 8 | 0.86 | 49.2 | 233.4 | -0.0247 | 0.103 | 0.107 | 0.036 | 0.0312 | 0.00011 @16 | 0.00013 @16 |
| 490 | 8 | 0.95 | 62.7 | 185.5 | -0.0258 | 1.130 | 1.174 | 0.393 | 0.0321 | -0.00036 @16 | -0.00037 @16 |
| 491 | 8 | 0.77 | 23.8 | 300.9 | -0.0224 | 0.076 | 0.079 | 0.026 | 0.0211 | 0.00048 @12 | 0.00059 @12 |
| 492 | 9 | 0.62 | 23.3 | 302.8 | -0.0232 | 2.439 | 2.536 | 0.847 | 0.0246 | -0.00011 @16 | -0.00011 @16 |
| 493 | 9 | 0.67 | -43.8 | 60.5 | -0.0235 | 1.786 | 1.856 | 0.621 | 0.0325 | -0.00014 @16 | -0.00014 @16 |
| 494 | 9 | 0.58 | -42.4 | 62.0 | -0.0293 | 1.428 | 1.485 | 0.496 | 0.0503 | -0.00004 @16 | -0.00003 @16 |
| 495 | 8 | 0.90 | 25.5 | 239.1 | -0.0254 | 0.273 | 0.284 | 0.095 | 0.0259 | -0.00001 @16 | 0.00000 @16 |
| 496 | 9 | 0.58 | 28.7 | 259.7 | -0.0250 | 1.454 | 1.512 | 0.505 | 0.0401 | -0.00018 @16 | -0.00018 @16 |
| 497 | 9 | 0.62 | -56.5 | 32.8 | -0.0211 | 6.538 | 6.799 | 2.277 | 0.0157 | 0.00019 @16 | 0.00028 @12 |
| 498 | 8 | 0.83 | -55.7 | 35.4 | -0.0230 | 0.333 | 0.346 | 0.116 | 0.0211 | 0.00013 @16 | 0.00015 @16 |
| 499 | 8 | 0.78 | -54.8 | 38.0 | -0.0225 | 0.056 | 0.059 | 0.020 | 0.0197 | 0.00048 @12 | 0.00060 @12 |
| 500 | 9 | 0.58 | 56.4 | 205.5 | -0.0235 | 3.282 | 3.412 | 1.138 | 0.0179 | -0.00010 @16 | -0.00009 @16 |
| 501 | 8 | 0.98 | 42.6 | 123.5 | -0.0185 | 6.468 | 6.725 | 2.253 | 0.0147 | 0.00097 @12 | 0.00112 @12 |
| 502 | 8 | 0.94 | 30.2 | 255.9 | -0.0268 | 0.123 | 0.128 | 0.043 | 0.0389 | -0.00011 @16 | -0.00010 @16 |
| 503 | 9 | 0.60 | 30.7 | 261.6 | -0.0255 | 0.836 | 0.869 | 0.291 | 0.0369 | 0.00007 @16 | 0.00009 @16 |
| 504 | 8 | 0.89 | 30.9 | 267.2 | -0.0209 | 0.472 | 0.490 | 0.164 | 0.0212 | 0.00023 @12 | 0.00032 @12 |
| 505 | 8 | 0.97 | 30.9 | 269.1 | -0.0275 | 2.197 | 2.284 | 0.763 | 0.0560 | -0.00030 @16 | -0.00031 @16 |
| 506 | 9 | 0.70 | 29.1 | 291.6 | -0.0203 | 5.898 | 6.133 | 2.055 | 0.0161 | 0.00024 @12 | 0.00033 @12 |
| 507 | 9 | 0.59 | -58.6 | 349.1 | -0.0207 | 4.663 | 4.848 | 1.625 | 0.0161 | 0.00057 @12 | 0.00069 @12 |
| 508 | 8 | 0.73 | -58.6 | 10.9 | -0.0224 | 0.066 | 0.069 | 0.023 | 0.0198 | 0.00048 @12 | 0.00060 @12 |
| 509 | 8 | 0.86 | -53.5 | 35.9 | -0.0233 | 0.375 | 0.390 | 0.130 | 0.0233 | 0.00021 @16 | 0.00024 @16 |
| 510 | 8 | 0.82 | -43.9 | 54.8 | -0.0320 | 3.634 | 3.778 | 1.266 | 0.0652 | -0.00040 @16 | -0.00042 @16 |
| 511 | 8 | 0.83 | 54.8 | 156.1 | -0.0229 | 0.245 | 0.255 | 0.085 | 0.0231 | 0.00019 @16 | 0.00022 @16 |
| 512 | 9 | 0.67 | 51.4 | 143.7 | -0.0217 | 3.765 | 3.915 | 1.311 | 0.0205 | 0.00005 @16 | 0.00007 @16 |
| 513 | 9 | 0.67 | 26.2 | 229.7 | -0.0197 | 3.602 | 3.745 | 1.252 | 0.0280 | 0.00025 @12 | 0.00035 @12 |
| 514 | 8 | 0.93 | 32.5 | 261.6 | -0.0194 | 6.367 | 6.621 | 2.219 | 0.0193 | 0.00120 @12 | 0.00137 @12 |
| 515 | 8 | 0.78 | 32.7 | 265.3 | -0.0207 | 0.061 | 0.063 | 0.021 | 0.0199 | 0.00070 @12 | 0.00083 @12 |
| 516 | 8 | 0.79 | 32.8 | 267.2 | -0.0213 | 0.054 | 0.056 | 0.019 | 0.0197 | 0.00065 @12 | 0.00078 @12 |
| 517 | 8 | 0.97 | 32.8 | 270.9 | -0.0165 | 6.828 | 7.100 | 2.379 | 0.0133 | 0.00129 @12 | 0.00147 @12 |
| 518 | 9 | 0.59 | -49.6 | 319.2 | -0.0219 | 6.627 | 6.891 | 2.308 | 0.0158 | 0.00015 @16 | 0.00018 @16 |
| 519 | 8 | 0.86 | -52.2 | 326.1 | -0.0226 | 0.146 | 0.151 | 0.051 | 0.0206 | 0.00036 @12 | 0.00047 @12 |
| 520 | 9 | 0.44 | -52.9 | 328.5 | -0.0261 | 1.234 | 1.282 | 0.429 | 0.0346 | -0.00034 @16 | -0.00035 @16 |
| 521 | 8 | 0.86 | 50.0 | 145.7 | -0.0243 | 0.179 | 0.186 | 0.063 | 0.0301 | -0.00008 @16 | -0.00008 @16 |
| 522 | 9 | 0.81 | 33.4 | 252.2 | -0.0194 | 1.844 | 1.917 | 0.641 | 0.0347 | 0.00007 @16 | 0.00012 @12 |
| 523 | 9 | 0.75 | 34.3 | 280.3 | -0.0236 | 1.725 | 1.794 | 0.598 | 0.0312 | -0.00022 @16 | -0.00022 @16 |
| 524 | 9 | 0.39 | 30.2 | 302.8 | -0.0277 | 3.548 | 3.689 | 1.236 | 0.0634 | -0.00064 @16 | -0.00068 @16 |
| 525 | 8 | 0.95 | -48.4 | 321.2 | -0.0202 | 0.235 | 0.244 | 0.082 | 0.0223 | 0.00040 @12 | 0.00050 @12 |
| 526 | 9 | 0.63 | -50.8 | 327.9 | -0.0211 | 5.669 | 5.894 | 1.975 | 0.0165 | 0.00013 @16 | 0.00016 @12 |
| 527 | 9 | 0.61 | -55.1 | 6.8 | -0.0194 | 4.670 | 4.855 | 1.627 | 0.0165 | 0.00073 @12 | 0.00086 @12 |
| 528 | 9 | 0.83 | -53.6 | 19.9 | -0.0242 | 3.585 | 3.727 | 1.249 | 0.0427 | -0.00032 @16 | -0.00033 @16 |
| 529 | 9 | 0.62 | -53.2 | 22.4 | -0.0237 | 0.993 | 1.033 | 0.345 | 0.0352 | -0.00017 @16 | -0.00017 @16 |
| 530 | 9 | 0.62 | -46.6 | 43.0 | -0.0186 | 2.935 | 3.052 | 1.018 | 0.0167 | 0.00049 @12 | 0.00060 @12 |
| 531 | 9 | 0.80 | -45.6 | 45.0 | -0.0157 | 6.402 | 6.657 | 2.230 | 0.0158 | 0.00103 @12 | 0.00118 @12 |
| 532 | 9 | 0.45 | 39.4 | 127.5 | -0.0225 | 2.196 | 2.283 | 0.762 | 0.0273 | -0.00005 @16 | -0.00004 @16 |
| 533 | 8 | 0.96 | 30.2 | 231.6 | -0.0249 | 0.085 | 0.088 | 0.030 | 0.0246 | 0.00018 @16 | 0.00021 @16 |
| 534 | 9 | 0.59 | -47.2 | 36.8 | -0.0170 | 6.536 | 6.796 | 2.278 | 0.0140 | 0.00132 @12 | 0.00150 @12 |
| 535 | 9 | 0.73 | 51.4 | 174.1 | -0.0176 | 6.400 | 6.654 | 2.230 | 0.0136 | 0.00120 @12 | 0.00137 @12 |
| 536 | 9 | 0.63 | 32.5 | 233.4 | -0.0162 | 5.855 | 6.088 | 2.040 | 0.0159 | 0.00121 @12 | 0.00138 @12 |
| 537 | 8 | 0.86 | 37.3 | 254.1 | -0.0321 | 1.986 | 2.064 | 0.690 | 0.0593 | -0.00008 @16 | -0.00008 @16 |
| 538 | 8 | 0.96 | 37.8 | 257.8 | -0.0198 | 7.060 | 7.342 | 2.460 | 0.0299 | 0.00116 @12 | 0.00133 @12 |
| 539 | 9 | 0.54 | 38.3 | 265.3 | -0.0187 | 6.504 | 6.763 | 2.267 | 0.0135 | 0.00112 @12 | 0.00128 @12 |
| 540 | 9 | 0.52 | 38.4 | 267.2 | -0.0245 | 1.296 | 1.347 | 0.450 | 0.0303 | 0.00008 @16 | 0.00010 @16 |
| 541 | 8 | 0.96 | -51.4 | 354.1 | -0.0209 | 0.350 | 0.364 | 0.122 | 0.0200 | 0.00051 @12 | 0.00062 @12 |
| 542 | 8 | 0.82 | 41.6 | 221.2 | -0.0271 | 3.848 | 4.001 | 1.337 | 0.0267 | 0.00014 @16 | 0.00016 @16 |
| 543 | 9 | 0.69 | 38.9 | 133.1 | -0.0229 | 0.177 | 0.184 | 0.062 | 0.0323 | 0.00000 @16 | 0.00002 @16 |
| 544 | 8 | 0.75 | 37.8 | 131.2 | -0.0319 | 2.567 | 2.669 | 0.891 | 0.0780 | -0.00023 @16 | -0.00024 @16 |
| 545 | 9 | 0.55 | 31.4 | 225.9 | -0.0214 | 7.169 | 7.455 | 2.496 | 0.0151 | 0.00040 @12 | 0.00050 @12 |
| 546 | 8 | 0.77 | 34.9 | 235.3 | -0.0228 | 0.468 | 0.487 | 0.163 | 0.0229 | 0.00021 @16 | 0.00024 @16 |
| 547 | 9 | 0.59 | 40.3 | 269.1 | -0.0222 | 1.155 | 1.201 | 0.401 | 0.0185 | 0.00016 @16 | 0.00019 @16 |
| 548 | 9 | 0.86 | -46.4 | 332.9 | -0.0188 | 4.238 | 4.406 | 1.476 | 0.0199 | 0.00020 @12 | 0.00029 @12 |
| 549 | 9 | 0.46 | -48.2 | 341.4 | -0.0255 | 0.678 | 0.705 | 0.236 | 0.0316 | -0.00026 @16 | -0.00026 @16 |
| 550 | 9 | 0.59 | 47.0 | 193.4 | -0.0251 | 2.255 | 2.344 | 0.783 | 0.0469 | -0.00023 @16 | -0.00023 @16 |
| 551 | 9 | 0.80 | 46.8 | 164.6 | -0.0209 | 4.111 | 4.274 | 1.432 | 0.0181 | -0.00001 @16 | -0.00000 @16 |
| 552 | 8 | 0.72 | 38.0 | 135.0 | -0.0252 | 0.081 | 0.084 | 0.028 | 0.0296 | 0.00028 @16 | 0.00032 @16 |
| 553 | 9 | 0.56 | 33.9 | 227.8 | -0.0236 | 1.154 | 1.200 | 0.401 | 0.0279 | -0.00012 @16 | -0.00012 @16 |
| 554 | 8 | 0.76 | 40.8 | 252.2 | -0.0233 | 0.045 | 0.046 | 0.016 | 0.0223 | 0.00039 @12 | 0.00050 @12 |
| 555 | 9 | 0.52 | 41.7 | 259.7 | -0.0174 | 6.669 | 6.934 | 2.324 | 0.0135 | 0.00138 @12 | 0.00157 @12 |
| 556 | 9 | 0.53 | 41.3 | 284.1 | -0.0212 | 7.134 | 7.419 | 2.485 | 0.0145 | 0.00059 @12 | 0.00071 @12 |
| 557 | 9 | 0.85 | 36.1 | 306.6 | -0.0248 | 5.086 | 5.288 | 1.770 | 0.0211 | -0.00038 @16 | -0.00039 @12 |
| 558 | 9 | 0.80 | -44.9 | 334.4 | -0.0184 | 2.939 | 3.056 | 1.020 | 0.0331 | 0.00033 @12 | 0.00043 @12 |
| 559 | 9 | 0.68 | -47.8 | 3.1 | -0.0255 | 1.150 | 1.195 | 0.400 | 0.0423 | 0.00008 @16 | 0.00010 @16 |
| 560 | 9 | 0.52 | 45.4 | 169.4 | -0.0249 | 0.361 | 0.375 | 0.126 | 0.0285 | -0.00002 @16 | -0.00001 @16 |
| 561 | 9 | 0.66 | 45.0 | 165.5 | -0.0247 | 2.715 | 2.823 | 0.942 | 0.0424 | -0.00031 @16 | -0.00032 @16 |
| 562 | 9 | 0.73 | 43.6 | 259.7 | -0.0219 | 2.124 | 2.208 | 0.737 | 0.0223 | -0.00000 @16 | 0.00000 @16 |
| 563 | 8 | 0.72 | 44.0 | 265.3 | -0.0284 | 1.727 | 1.795 | 0.601 | 0.0649 | -0.00038 @16 | -0.00039 @16 |
| 564 | 9 | 0.54 | 43.2 | 284.1 | -0.0194 | 6.870 | 7.144 | 2.393 | 0.0152 | 0.00071 @12 | 0.00084 @12 |
| 565 | 9 | 0.46 | -43.7 | 337.8 | -0.0246 | 1.201 | 1.249 | 0.417 | 0.0385 | -0.00019 @16 | -0.00019 @16 |
| 566 | 8 | 0.62 | -45.9 | 359.0 | -0.0265 | 0.094 | 0.098 | 0.033 | 0.0325 | 0.00023 @16 | 0.00027 @16 |
