# Correction of the stage scale: counts and changed cases

Case lists behind the scale-error sentence in [prototype-plan-454-v2.md](prototype-plan-454-v2.md) (section 1.3) and [rule-draft-454-v2.md](rule-draft-454-v2.md) (section 6). Written on 2026-12-28 by reading saved records. **Nothing was run again and no limit was changed.**

**These are column-model tests on CPU, FP64, not snapy runs of design A.** "Old" is with two mean-flow terms 4 times too large in Runge-Kutta stage 2 and 1.5 times in stage 3; "corrected" is without that error.

**Rule names.** D is the old rule, B and P are the two tested alternatives. "Rule D's" and "the old rule's" mean the same: `PART2.md` lines 118 and 131 at jihenghu/snapy `3ab83656dab2479698166d341f8fc9bcfbdd134d` say "This is the **old rule**, `RULE=D`" and "**old rule (D)**".

## Counts

| count | limit | old | corrected | recounted |
|---|---|---:|---:|---|
| rule B, limit 6 | new extreme of a gas at most 0.1 % of its jump beyond D's, at any time in a step | 13 of 38 cases | 14 of 38 | yes |
| rule P, limit 6 | the same | 4 of 38 | 4 of 38, the same cases | yes |
| rule B, limit 3 | last and peak error at most 1e-9 K above K's | 10 of 51 cases | 9 of 51 | yes |
| rule D, limit 3 | the same | 24 of 51 | 24 of 51, the same cases | yes |
| rule D, limit 2 | bound on the heat left by the limit below 0.1 K, per solve and per run | 4 contacts | 4, two of them different | yes |
| rule P, limit 2 | the same | 4 contacts | 4, two of them different | yes |
| rule B, limit 2 | the same | 8 contacts | 8, the same | yes |
| S2, smooth profiles | order at gate 0 at most 0.5 below the order without the closure | 11 misses, 1 not resolved | 9 misses, 2 not resolved; **still not passed** | yes |
| S1, smooth profiles | order at gate 0 at least 1.8 | 0 misses, 3 not resolved | 0 misses, 6 not resolved | yes |

"Recounted" means counted again from the record of each case, not taken from an earlier summary. **No test changed its result as a whole:** each limit above that was missed is still missed, and none is newly missed. Limits 1, 4 and 5 keep their results in the published tables (`rule_k/tables_p.py` on both sets of records); they were not recounted case by case.

## Runs and records

All records are at jihenghu/snapy: old at `0910954f50e2e5050a5729560431cb4c04a921b9`, corrected at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`, unless another commit is given.

| count | old run | corrected run |
|---|---|---|
| limit 6 | [notes/454_net_flux_solve/rule_k/limit6/limit6-signed-all-cases.csv](https://github.com/jihenghu/snapy/blob/0910954f50e2e5050a5729560431cb4c04a921b9/notes/454_net_flux_solve/rule_k/limit6/limit6-signed-all-cases.csv), SHA-256 `ecafae072ab2e206e7b788ffdfe8144cadce04e5e37d7cdcb687a10b4b058627`; total in [notes/454_net_flux_solve/rule_k/limit6/limit6-cuts-and-signs.md:16](https://github.com/jihenghu/snapy/blob/0910954f50e2e5050a5729560431cb4c04a921b9/notes/454_net_flux_solve/rule_k/limit6/limit6-cuts-and-signs.md?plain=1#L16) | [notes/454_net_flux_solve/rule_k/limit6/limit6-signed-all-cases.csv](https://github.com/jihenghu/snapy/blob/e4fbcd10fba946bf8aea8b948a3c7b365899ae73/notes/454_net_flux_solve/rule_k/limit6/limit6-signed-all-cases.csv), SHA-256 `82a5b63b2c5ffd483e61d8494f7af64afa751ae782b86b62bad15912c79c995e`; total in [notes/454_net_flux_solve/rule_k/limit6/limit6-cuts-and-signs.md:14](https://github.com/jihenghu/snapy/blob/e4fbcd10fba946bf8aea8b948a3c7b365899ae73/notes/454_net_flux_solve/rule_k/limit6/limit6-cuts-and-signs.md?plain=1#L14) |
| limit 3 | [notes/454_net_flux_solve/rule_k/records_p/contacts.jsonl](https://github.com/jihenghu/snapy/blob/0910954f50e2e5050a5729560431cb4c04a921b9/notes/454_net_flux_solve/rule_k/records_p/contacts.jsonl), SHA-256 `10b0aac673ab5f203b81e97e04ac1a92f6790703e34c51b023c6d7e31759d128` | [notes/454_net_flux_solve/rule_k/records_p/contacts.jsonl](https://github.com/jihenghu/snapy/blob/e4fbcd10fba946bf8aea8b948a3c7b365899ae73/notes/454_net_flux_solve/rule_k/records_p/contacts.jsonl), SHA-256 `d828c96b38be57a73e6c79db85040302c892fc3d5d138eff2c8e98b0bf143d3e` |
| limit 2 | [notes/454_net_flux_solve/rule_k/leftover_heat/one-pass-heat-measured.md:45-60](https://github.com/jihenghu/snapy/blob/0910954f50e2e5050a5729560431cb4c04a921b9/notes/454_net_flux_solve/rule_k/leftover_heat/one-pass-heat-measured.md?plain=1#L45-L60) | [notes/454_net_flux_solve/rule_k/scale_fix/leftover-heat-tables.md:7-22](https://github.com/jihenghu/snapy/blob/e4fbcd10fba946bf8aea8b948a3c7b365899ae73/notes/454_net_flux_solve/rule_k/scale_fix/leftover-heat-tables.md?plain=1#L7-L22) |
| S1 and S2 | [notes/454-gate0-smooth-cost/out/score.txt](https://github.com/jihenghu/snapy/blob/976f10af5bddff72af72983d7ad758aa8bd7b9d0/notes/454-gate0-smooth-cost/out/score.txt), SHA-256 `025ae4d53214918668ea62360cc66b7d84142f1fdcc9da7b0df7bdb6021d8ecb` | totals in [notes/454_net_flux_solve/rule_k/scale_fix/README.md:176-177](https://github.com/jihenghu/snapy/blob/e4fbcd10fba946bf8aea8b948a3c7b365899ae73/notes/454_net_flux_solve/rule_k/scale_fix/README.md?plain=1#L176-L177); the score file itself is not published, its S2 part is given case by case below; SHA-256 `ba0f523e0264f30b625996f8697073cb1f86a6e8295fffae86d36bc61da87945` |

- **Limits 2 and 6** come from the same 124-case set. Its raw records are not published: SHA-256 `92a818038dce1c90a02aa52d30c3639ab4131974bbe2da224a18d54c4cb67e0e` (old) and `40ad38ae17fa757983341475b3aace73a29dd7431da93184191c7f2aae4e7b2f` (corrected). The published limit 2 tables list only the cases over 0.1 K, so the values below 0.1 K given here come from the raw records.
- **Driver of the old limit 2 and 6 runs:** `two.py` with SHA-256 `0a79c94d14a881977339e32d9dec316e7d038893e2efcf180ade9b482aed175c`, from local commit `190c958f94a59355a4178cde9d67215704a320d4`, **which was never pushed**. It differs from `two.py` at `0910954f50e2e5050a5729560431cb4c04a921b9` in comments, the default rule and two error messages, not in the equations; the rule was set explicitly in each run.
- **Driver of the corrected limit 2 and 6 runs:** `two.py` as at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`; the copy used differs in one comment line.
- **Limit 3:** the old records entered the repository in `6283a1a1a7e84c0bcfe259a0c9d6feed6db156c4`. They do not name the script version that wrote them.
- **S1 and S2:** old runs with the scripts of the gate 0 test at `976f10af5bddff72af72983d7ad758aa8bd7b9d0` and `two.py` of `a9122e033beabffd78882fa0acf676d84b555027`, without the limit on the net flux. They were repeated with the limit: all 240 states are the same to the last bit, and so is the score. Corrected runs with `rule_k/smooth_limit/` at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73`, with the limit, which never acts. The 240 saved states on each side match the hashes in `rule_k/records_dl/smooth.jsonl` at `0910954f50e2e5050a5729560431cb4c04a921b9` (SHA-256 `b24b194499a734c8932ac881fe8be4b4d02347367df2c54b597b78287961b294`) and at `e4fbcd10fba946bf8aea8b948a3c7b365899ae73` (`a791e074143d3628b72c4b39b7d79153ffb014ef159fe11a5b3d8fc2e18aa564`).
- **Builds:** cshsgy/snapy `27ee739dab9da0d711c320705b80c9af6f6faf0b` for limits 2, 3 and 6, `bede14e9930a65ac6919b5128e00b9555191436a` for S1 and S2, each with recording patches.

## S2, every case

- **Profiles:** P1 is a vapour wave at 348 K. P2 has the same vapour and a temperature wave of 20 K. Column 96 km, g = 0, uniform downward wind, driver-filled ends. Definitions: [notes/454-gate0-smooth-cost/RULE5.md](https://github.com/jihenghu/snapy/blob/976f10af5bddff72af72983d7ad758aa8bd7b9d0/notes/454-gate0-smooth-cost/RULE5.md).
- **Wind and step:** 40 m/s for 20 s, 0.0025 s per m of layer; 0.1 and 0.005 m/s for 2200 s in steps of 110 s.
- **Orders** are log2 of the ratio of the space errors on the two layer thicknesses, for the closure at gate 0 / without the closure. **Loss** is the second minus the first. **Limit: loss at most 0.5.**
- **Not resolved:** the time error is too large for the order without the closure to be judged. This is not a pass. The orders are then shown for information, with the loss in brackets.
- **Not scored (a):** the order with the closure is itself not resolved, which S1 counts. **(b):** the error with the closure is at round-off.

| # | profile | wind, m/s | quantity | layers | old orders, gate 0 / no closure | old loss | old outcome | corrected orders | corrected loss | corrected outcome | changed |
|---:|---|---:|---|---|---:|---:|---|---:|---:|---|---|
| 1 | P1 | 40 | density | 500 to 250 m | 2.0007 / 4.4150 | 2.4143 | **miss** | 1.9998 / 4.4150 | 2.4152 | **miss** |  |
| 2 | P1 | 40 | density | 250 to 125 m | 2.0027 / 2.5660 | 0.5633 | **miss** | 2.0019 / 2.5660 | 0.5640 | **miss** |  |
| 3 | P1 | 40 | vapour fraction | 500 to 250 m | 2.0014 / 2.0008 | -0.0006 | pass | 2.0014 / 2.0008 | -0.0006 | pass |  |
| 4 | P1 | 40 | vapour fraction | 250 to 125 m | 2.0006 / 2.0005 | -0.0001 | pass | 2.0006 / 2.0005 | -0.0001 | pass |  |
| 5 | P1 | 40 | temperature | 500 to 250 m | not scored | - | not scored (b) | not scored | - | not scored (b) |  |
| 6 | P1 | 40 | temperature | 250 to 125 m | not scored | - | not scored (b) | not scored | - | not scored (b) |  |
| 7 | P1 | 0.1 | density | 500 to 250 m | 1.9963 / 4.4961 | 2.4998 | **miss** | 1.9962 / 4.3522 | 2.3560 | **miss** |  |
| 8 | P1 | 0.1 | density | 250 to 125 m | 2.0001 / 2.5421 | 0.5420 | **miss** | 1.9984 / 1.9031 | (-0.0953) | **not resolved** | **yes** |
| 9 | P1 | 0.1 | vapour fraction | 500 to 250 m | 2.0001 / 1.9991 | -0.0010 | pass | 2.0003 / 1.9993 | -0.0010 | pass |  |
| 10 | P1 | 0.1 | vapour fraction | 250 to 125 m | 2.0001 / 2.0000 | 0.0000 | pass | 2.0012 / 2.0012 | 0.0001 | pass |  |
| 11 | P1 | 0.1 | temperature | 500 to 250 m | not scored | - | not scored (a) | not scored | - | not scored (a) |  |
| 12 | P1 | 0.1 | temperature | 250 to 125 m | not scored | - | not scored (a) | not scored | - | not scored (a) |  |
| 13 | P1 | 0.005 | density | 500 to 250 m | 2.0031 / 4.5940 | 2.5909 | **miss** | 2.0030 / 4.5882 | 2.5852 | **miss** |  |
| 14 | P1 | 0.005 | density | 250 to 125 m | 1.9994 / 2.5889 | 0.5895 | **miss** | 1.9993 / 2.5583 | 0.5590 | **miss** |  |
| 15 | P1 | 0.005 | vapour fraction | 500 to 250 m | 2.0036 / 2.0030 | -0.0006 | pass | 2.0036 / 2.0030 | -0.0006 | pass |  |
| 16 | P1 | 0.005 | vapour fraction | 250 to 125 m | 1.9995 / 1.9994 | -0.0001 | pass | 1.9995 / 1.9994 | -0.0001 | pass |  |
| 17 | P1 | 0.005 | temperature | 500 to 250 m | not scored | - | not scored (b) | not scored | - | not scored (a) | **yes** |
| 18 | P1 | 0.005 | temperature | 250 to 125 m | not scored | - | not scored (b) | not scored | - | not scored (a) | **yes** |
| 19 | P2 | 40 | density | 500 to 250 m | 2.0046 / 4.4505 | 2.4459 | **miss** | 2.0036 / 4.4505 | 2.4468 | **miss** |  |
| 20 | P2 | 40 | density | 250 to 125 m | 2.0012 / 2.5378 | 0.5366 | **miss** | 2.0004 / 2.5378 | 0.5374 | **miss** |  |
| 21 | P2 | 40 | vapour fraction | 500 to 250 m | 2.0025 / 2.0021 | -0.0005 | pass | 2.0025 / 2.0021 | -0.0005 | pass |  |
| 22 | P2 | 40 | vapour fraction | 250 to 125 m | 1.9999 / 1.9996 | -0.0003 | pass | 1.9999 / 1.9996 | -0.0003 | pass |  |
| 23 | P2 | 40 | temperature | 500 to 250 m | 1.9542 / 1.9939 | 0.0397 | pass | 1.9542 / 1.9932 | 0.0390 | pass |  |
| 24 | P2 | 40 | temperature | 250 to 125 m | 1.9937 / 1.9999 | 0.0062 | pass | 1.9937 / 1.9992 | 0.0055 | pass |  |
| 25 | P2 | 0.1 | density | 500 to 250 m | 1.9998 / 4.3874 | 2.3876 | **miss** | 1.9993 / 4.2433 | 2.2440 | **miss** |  |
| 26 | P2 | 0.1 | density | 250 to 125 m | 1.9992 / 2.4248 | (0.4256) | **not resolved** | 1.9973 / 1.9099 | (-0.0874) | **not resolved** |  |
| 27 | P2 | 0.1 | vapour fraction | 500 to 250 m | 2.0018 / 2.0007 | -0.0011 | pass | 2.0022 / 2.0011 | -0.0011 | pass |  |
| 28 | P2 | 0.1 | vapour fraction | 250 to 125 m | 2.0003 / 2.0004 | 0.0000 | pass | 2.0014 / 2.0014 | 0.0001 | pass |  |
| 29 | P2 | 0.1 | temperature | 500 to 250 m | 1.9128 / 1.9873 | 0.0745 | pass | not scored | - | not scored (a) | **yes** |
| 30 | P2 | 0.1 | temperature | 250 to 125 m | not scored | - | not scored (a) | not scored | - | not scored (a) |  |
| 31 | P2 | 0.005 | density | 500 to 250 m | 2.0004 / 4.6111 | 2.6106 | **miss** | 2.0004 / 4.6056 | 2.6052 | **miss** |  |
| 32 | P2 | 0.005 | density | 250 to 125 m | 2.0003 / 2.5098 | 0.5094 | **miss** | 2.0003 / 2.4971 | 0.4969 | pass | **yes** |
| 33 | P2 | 0.005 | vapour fraction | 500 to 250 m | 2.0013 / 2.0002 | -0.0011 | pass | 2.0013 / 2.0002 | -0.0011 | pass |  |
| 34 | P2 | 0.005 | vapour fraction | 250 to 125 m | 2.0006 / 2.0004 | -0.0002 | pass | 2.0006 / 2.0004 | -0.0002 | pass |  |
| 35 | P2 | 0.005 | temperature | 500 to 250 m | 1.9464 / 2.0063 | 0.0598 | pass | 1.9353 / 2.0063 | 0.0710 | pass |  |
| 36 | P2 | 0.005 | temperature | 250 to 125 m | 1.9840 / 1.9999 | 0.0159 | pass | 1.9454 / 1.9999 | 0.0545 | pass |  |

| 36 pairs | miss | not resolved | pass | not scored (a) | not scored (b) |
|---|---:|---:|---:|---:|---:|
| old | 11 | 1 | 17 | 3 | 4 |
| corrected | 9 | 2 | 17 | 6 | 2 |

- **The two misses that went away:** P2, density, 0.005 m/s, 250 to 125 m now **just passes** (loss 0.5094, then 0.4969; limit 0.5). P1, density, 0.1 m/s, 250 to 125 m is now **not resolved**.
- **Three pairs changed without being a miss before or after.** All are temperature pairs that S1 now counts as not resolved. One of them, P2 at 0.1 m/s, 500 to 250 m, was a pass. S1 so has 6 pairs not resolved instead of 3, and no miss before or after.
- S3 has the same 24 misses and S4 the same 8, case by case.

## B, D and P: cases whose outcome changed

Names are `mv:below:above:g:wind:dt:steps`, with the water mass fraction below and above the contact, g in m/s2, wind in m/s and dt in s. All `mv` cases here have the closure and the limit on.

| rule | limit | case | old value | corrected value | limit value | old outcome | corrected outcome |
|---|---|---|---:|---:|---:|---|---|
| B | 6 | `mv:.95:.05:-10:40:11.25:5` | 0.0022 % (He, new maximum) | 0.4637 % (He, new minimum) | 0.1 % | pass | **miss** |
| B | 3 | `mov:.01:0`: 0.65/0.05, -40 m/s, g = 0, 1.25 s, 20 steps, gate 0.01 | 3.67e-4 K above K | 1.57e-2 K below K | 1e-9 K above K | **miss** | pass |
| D | 2 | `mv:.8:0:-10:40:11.25:5` | 0.136 / 0.0950 K | 0.0299 / 0.0203 K | 0.1 K | **miss** | pass |
| D | 2 | `mv:.8:.05:-10:40:11.25:5` | 0.103 / 0.0732 K | 0.0145 / 0.0099 K | 0.1 K | **miss** | pass |
| D | 2 | `mv:.95:.05:-10:-40:11.25:5` | 0 / 0 K | 0.167 / 0.0312 K | 0.1 K | pass | **miss** |
| D | 2 | `mv:.95:.05:0:-40:11.25:5` | 0 / 0 K | 0.231 / 0.0425 K | 0.1 K | pass | **miss** |
| P | 2 | `mv:.8:0:-10:40:11.25:5` | 0.140 / 0.0960 K | 0.0353 / 0.0240 K | 0.1 K | **miss** | pass |
| P | 2 | `mv:.8:.05:-10:40:11.25:5` | 0.108 / 0.0754 K | 0.0196 / 0.0133 K | 0.1 K | **miss** | pass |
| P | 2 | `mv:.95:.05:-10:-40:11.25:5` | 0 / 0 K | 0.167 / 0.0312 K | 0.1 K | pass | **miss** |
| P | 2 | `mv:.95:.05:0:-40:11.25:5` | 0 / 0 K | 0.231 / 0.0425 K | 0.1 K | pass | **miss** |

- Limit 2 values are the bound for one solve / for the run. Limit 3 is on the peak error here; on the last error B has no miss, before or after.
- Limit 6 values: lines 2921 of the two CSV files, columns `new_max_minus_D_pct` and `new_min_minus_D_pct`. Limit 3 values: lines 2 (K) and 3 (B) of the two `contacts.jsonl` files, field `peak`.

**Cases that miss before and after, for the totals**

- **D and P, limit 2 (2 each):** `mv:.95:.05:-10:40:11.25:5` and `mv:.95:.05:0:40:11.25:5`.
- **B, limit 2 (8):** the four 0.95/0.05 contacts at +40 and -40 m/s, g = 0 and -10; `mv:.8:0` and `mv:.8:.05` at -40 m/s, g = 0 and -10; all in 11.25 s steps.
- **B, limit 3 (9):** `dr:.8:0.02:110:22`, `dr:.8:0.02:27.5:23`, `dr:.8:0.1:110:22`, `dr:.8:0.1:27.5:23`, `dr:.9:0.02:110:22`, `dr:.9:0.02:27.5:22`, `dr:.9:0.1:110:22`, `dr:.9:0.1:110:23`, `dr:.9:0.1:27.5:22` (`dr:below:wind:dt:seed`), each at most 1.4e-8 K above K.
- **P, limit 6 (4):** `mv:.8:0` and `mv:.8:.05` at +40 m/s, g = 0 and -10, 11.25 s.
- **B, limit 6 (13):**

| case | old, % | corrected, % |
|---|---:|---:|
| `T2:.65:.05:0:-100:3:16:348:300` | 3.486 | 4.288 |
| `T2:.894:.009:0:-30.3:7.76:8:292:275` | 1.017 | 1.017 |
| `mv:.8:.05:-10:-40:11.25:5` | 2.346 | 2.841 |
| `mv:.8:.05:-10:-40:6.25:9` | 1.597 | 3.414 |
| `mv:.8:.05:-10:40:11.25:5` | 4.108 | 4.064 |
| `mv:.8:.05:0:-40:11.25:5` | 2.330 | 2.514 |
| `mv:.8:.05:0:-40:6.25:9` | 2.441 | 3.334 |
| `mv:.8:.05:0:40:11.25:5` | 4.708 | 4.548 |
| `mv:.8:0:-10:40:11.25:5` | 3.955 | 3.881 |
| `mv:.8:0:0:40:11.25:5` | 4.484 | 4.403 |
| `mv:.95:.05:-10:-40:11.25:5` | 2.631 | 1.978 |
| `mv:.95:.05:0:-40:11.25:5` | 2.732 | 2.306 |
| `mv:.95:.05:0:40:11.25:5` | 0.402 | 0.548 |

## Other single changes, not in the sentence

- **Lasting wind, closure off, 44 s, seed 13:** the runs of B and P at 0.1 and 0.02 m/s, and of the withdrawn rule K at 0.1 m/s, are now valid and were not before. All still fail, with peaks near 247 K. Records: `rule_k/records_pb/wind.jsonl` at both commits.
- **D without the limit on the net flux,** dry gas above, 8 columns, 110 s, seed 2 (`110:2:5`): one run now has short cells at the end of a step. With the limit there are none.
