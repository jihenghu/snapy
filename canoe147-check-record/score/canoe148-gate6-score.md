# Gate 6: the one score (CANOE-148)

**Gate 6 passed.** All 24 FP32 checks are within their limits, and all 12 convergence orders are at least 0.5. The scorer lists no miss and flags no case for Cheng. The order verdicts keep the label provisional, as the rules require.

The scorer ran once on the real runs, from 2026-12-26 17:14:19 to 17:14:40 UTC, with exit code 0. The score numbers below come from its output, mostly rounded to four digits. Verdicts use full precision.

- **Closest FP32 check:** v850 at C48, day 3, 0.007612 against a limit of 0.03341 (22.8 % of the limit).
- **Lowest order that decides a verdict** (day-1 rms): 2.028, storage-only u850. Lowest of all 48 orders: 1.612, P32 u850, day 1 max. The limit is 0.5.
- **Excluded columns:** 0 at every grid and time.

## 1. Steps

| Step | Result | UTC, 2026-12-26 |
|---|---|---|
| Scripts, 10 local inputs and environment files against their recorded hashes | all match | 17:13:42 |
| Download, and check of all 72 files | ALL OK: 72 files, 830548877 bytes; exit 0 | ended 17:14:04 |
| Scorer's input check, no differences computed | CHECK PASSED; exit 0 | 17:14:09 to 17:14:17 |
| Score, once | written; exit 0 | 17:14:19 to 17:14:40 |

## 2. FP32 rule, on the maximum

max |P32 - P64| must be at most 3 x the largest of: max |storage-only - P64|, 8 eps32 x max departure, and for T850 the rounding-bound floor.

| Grid, day | Field | max \|P32 - P64\| | Limit | Value / limit | Result |
|---|---|---:|---:|---:|---|
| C24, day 1 | column weight (Pa) | 0.1527 | 2.284 | 0.067 | PASS |
| C24, day 1 | T850 (K) | 0.0017 | 0.02301 | 0.074 | PASS |
| C24, day 1 | u850 (m/s) | 0.0009991 | 0.01635 | 0.061 | PASS |
| C24, day 1 | v850 (m/s) | 0.001333 | 0.01189 | 0.112 | PASS |
| C48, day 1 | column weight (Pa) | 0.1267 | 3.616 | 0.035 | PASS |
| C48, day 1 | T850 (K) | 0.001778 | 0.02877 | 0.062 | PASS |
| C48, day 1 | u850 (m/s) | 0.00118 | 0.02012 | 0.059 | PASS |
| C48, day 1 | v850 (m/s) | 0.0007916 | 0.0156 | 0.051 | PASS |
| C96, day 1 | column weight (Pa) | 0.1489 | 3.678 | 0.040 | PASS |
| C96, day 1 | T850 (K) | 0.001718 | 0.02718 | 0.063 | PASS |
| C96, day 1 | u850 (m/s) | 0.001025 | 0.01947 | 0.053 | PASS |
| C96, day 1 | v850 (m/s) | 0.0007638 | 0.0223 | 0.034 | PASS |
| C24, day 3 | column weight (Pa) | 1.304 | 6.683 | 0.195 | PASS |
| C24, day 3 | T850 (K) | 0.00947 | 0.06744 | 0.140 | PASS |
| C24, day 3 | u850 (m/s) | 0.005802 | 0.03104 | 0.187 | PASS |
| C24, day 3 | v850 (m/s) | 0.005714 | 0.02543 | 0.225 | PASS |
| C48, day 3 | column weight (Pa) | 1.178 | 8.165 | 0.144 | PASS |
| C48, day 3 | T850 (K) | 0.008285 | 0.09162 | 0.090 | PASS |
| C48, day 3 | u850 (m/s) | 0.007617 | 0.04428 | 0.172 | PASS |
| C48, day 3 | v850 (m/s) | 0.007612 | 0.03341 | 0.228 | PASS |
| C96, day 3 | column weight (Pa) | 1.089 | 8.894 | 0.122 | PASS |
| C96, day 3 | T850 (K) | 0.008954 | 0.087 | 0.103 | PASS |
| C96, day 3 | u850 (m/s) | 0.007297 | 0.05341 | 0.137 | PASS |
| C96, day 3 | v850 (m/s) | 0.007061 | 0.03499 | 0.202 | PASS |

In all 24 checks the storage-only term sets the limit, and the P32 error is also below max |storage-only - P64| itself, without the factor 3.

### T850 against the rounding-bound floor

| Grid, day | max \|P32 - P64\| (K) | Floor (K) | Storage-only term (K) | Limit (K) | rms ratio | Columns over limit |
|---|---:|---:|---:|---:|---:|---:|
| C24, day 1 | 0.0017 | 9.164e-05 | 0.007671 | 0.02301 | 0.0584 | 0 |
| C48, day 1 | 0.001778 | 9.167e-05 | 0.00959 | 0.02877 | 0.0582 | 0 |
| C96, day 1 | 0.001718 | 9.167e-05 | 0.00906 | 0.02718 | 0.0562 | 0 |
| C24, day 3 | 0.00947 | 9.149e-05 | 0.02248 | 0.06744 | 0.1320 | 0 |
| C48, day 3 | 0.008285 | 9.155e-05 | 0.03054 | 0.09162 | 0.1302 | 0 |
| C96, day 3 | 0.008954 | 9.157e-05 | 0.029 | 0.087 | 0.1282 | 0 |

There is no day-3 T850 miss, so nothing goes to Cheng under that rule. The P32 error is larger than the floor alone in every case; the limit comes from the storage-only run. The verdict is on the maximum. The rms ratio is rms(P32 - P64) / (3 x rms(storage-only - P64)) and does not gate.

## 3. Surface pressure, P32 - P64

Column weight gates. The bottom cell is recorded beside it and does not gate.

| Grid, day | Quantity | max (Pa) | rms (Pa) | mean (Pa) |
|---|---|---:|---:|---:|
| C24, day 1 | column weight | 0.1527 | 0.03716 | 0.000235 |
| C24, day 1 | bottom cell | 0.1574 | 0.04257 | -0.005866 |
| C48, day 1 | column weight | 0.1267 | 0.02771 | -0.004651 |
| C48, day 1 | bottom cell | 0.1743 | 0.03853 | -0.008999 |
| C96, day 1 | column weight | 0.1489 | 0.0211 | -0.007205 |
| C96, day 1 | bottom cell | 0.2042 | 0.03963 | -0.01118 |
| C24, day 3 | column weight | 1.304 | 0.4524 | 0.005227 |
| C24, day 3 | bottom cell | 1.275 | 0.4408 | -0.01187 |
| C48, day 3 | column weight | 1.178 | 0.3619 | -0.001517 |
| C48, day 3 | bottom cell | 1.1 | 0.3509 | -0.01758 |
| C96, day 3 | column weight | 1.089 | 0.2731 | -0.005613 |
| C96, day 3 | bottom cell | 1.016 | 0.2577 | -0.01983 |

## 4. Each arm's own convergence over C24, C48 and C96

The order must be at least 0.5. The day-1 rms order decides, provisionally. All four readings agree in every row.

| Arm | Field | Day 1 rms | Day 1 max | Day 3 rms | Day 3 max | Result |
|---|---|---:|---:|---:|---:|---|
| P64 | column weight | 2.105 | 1.925 | 2.033 | 1.889 | PASS (provisional) |
| P64 | T850 | 2.036 | 1.939 | 2.154 | 2.102 | PASS (provisional) |
| P64 | u850 | 2.048 | 1.620 | 2.086 | 1.828 | PASS (provisional) |
| P64 | v850 | 2.162 | 2.406 | 2.138 | 1.937 | PASS (provisional) |
| P64 | bottom cell | 2.049 | 1.932 | 2.002 | 1.815 | recorded, not gating |
| P32 | column weight | 2.107 | 1.921 | 2.049 | 1.915 | PASS (provisional) |
| P32 | T850 | 2.034 | 1.939 | 2.159 | 2.079 | PASS (provisional) |
| P32 | u850 | 2.042 | 1.612 | 2.077 | 1.689 | PASS (provisional) |
| P32 | v850 | 2.153 | 2.403 | 2.138 | 1.914 | PASS (provisional) |
| P32 | bottom cell | 2.051 | 1.933 | 2.013 | 1.886 | recorded, not gating |
| storage-only | column weight | 2.085 | 1.935 | 2.042 | 1.957 | PASS (provisional) |
| storage-only | T850 | 2.040 | 1.939 | 2.159 | 2.076 | PASS (provisional) |
| storage-only | u850 | 2.028 | 1.613 | 2.070 | 1.628 | PASS (provisional) |
| storage-only | v850 | 2.148 | 2.396 | 2.132 | 1.920 | PASS (provisional) |
| storage-only | bottom cell | 2.028 | 1.979 | 2.007 | 1.889 | recorded, not gating |

### P64 - stock gap, day 1 only, not gating

| Field | C24 max / rms | C48 max / rms | C96 max / rms | log2 ratio of rms, C24 to C48 | C48 to C96 |
|---|---|---|---|---:|---:|
| column weight (Pa) | 41.25 / 10.27 | 41.39 / 10.27 | 41.39 / 10.27 | -0.0005 | -0.0001 |
| T850 (K) | 0.0636 / 0.02308 | 0.06388 / 0.02316 | 0.06422 / 0.0232 | -0.0050 | -0.0021 |
| u850 (m/s) | 0.1363 / 0.04246 | 0.1372 / 0.04268 | 0.1373 / 0.04271 | -0.0073 | -0.0010 |
| v850 (m/s) | 0.01669 / 0.007034 | 0.0166 / 0.007065 | 0.01653 / 0.00706 | -0.0064 | 0.0010 |
| bottom cell (Pa) | 33.96 / 8.864 | 34.1 / 8.866 | 34.1 / 8.88 | -0.0004 | -0.0021 |

- **The gap does not shrink with horizontal resolution.** It is nearly the same at all three grids.
- The C96 stock record ends 1.25 s earlier than the new run. The gap is not corrected. The estimated effect, max / rms, is 0.6 / 0.32 Pa for column weight and 0.00033 / 0.00017 K for T850. This is an estimate, not a measurement and not a bound.
- The stock records were made on a GTX 1080 Ti (C24, C48) and an L40S (C96), the scored P64 on an RTX 5090. P64 is shown bitwise equal across the GTX 1080 Ti and the RTX 5090 only at C48, up to step 240.

## 5. Columns below 850 hPa

One mask per grid and time, for T850, u850 and v850: a column is dropped if any compared arm is below 850 hPa.

| Grid, day | Columns | Excluded |
|---|---:|---:|
| C24, day 1 | 3456 | 0 |
| C48, day 1 | 13824 | 0 |
| C96, day 1 | 55296 | 0 |
| C24, day 3 | 3456 | 0 |
| C48, day 3 | 13824 | 0 |
| C96, day 3 | 55296 | 0 |

The count is zero in every arm, including stock at day 1.

## 6. Statements the addendum requires

- **The C48 cross-card miss stands.** The C48 cross-card check up to step 240 stands: P32 misses 4 of 10 checks (density rms, x1-momentum max, x1-momentum rms, energy rms). The limits do not change. Range: C48 only, up to step 240. The cause is not known.

| P32 check, C48, step 240 | Value | Limit | Result |
|---|---:|---:|---|
| density max | 3.1292e-07 | 3.4318e-07 | pass |
| density rms | 1.6215e-08 | 1.4732e-08 | miss |
| x1-momentum max | 2.5967e-05 | 1.9243e-05 | miss |
| x1-momentum rms | 1.3169e-06 | 1.1515e-06 | miss |
| x2-momentum max | 1.5259e-05 | 5.7183e-05 | pass |
| x2-momentum rms | 9.6683e-07 | 4.5824e-06 | pass |
| x3-momentum max | 1.7166e-05 | 4.4250e-05 | pass |
| x3-momentum rms | 7.7196e-07 | 2.5131e-06 | pass |
| energy max | 2.4414e-02 | 2.4589e-02 | pass |
| energy rms | 1.2558e-03 | 1.1932e-03 | miss |

- Its cause is not known. Two untested hypotheses: FP32 rounding that differs by GPU architecture, and differences between the two builds.
- **Cross-card comparisons of C24 and C48 at days 1 and 3 are pending** for all three arms. They cannot change this score, but the addendum says the write-up is not final without them.
- **Second build:** Cheng accepts a second CUDA build of the same head for the nine scored runs (B7).
- **Run order:** C96 ran before C24 and C48, according to Zoey's report of the run states. This deviates from the frozen order and is allowed by B2.
- **Driver:** as frozen in all nine runs.

## 7. Interpretation

- In all 24 checks, running the perturbation form in FP32 (P32) changes the P64 result less than rounding P64's conserved state to FP32 after every stage (storage-only). This compares maxima over three days at 26 levels. Why P32 does better was not tested here.
- A gap to stock that stays constant under horizontal refinement points to a difference that horizontal resolution does not control. The fixed 26-level vertical grid is one possible source. That is a hypothesis; no run here tests it.

## 8. Limits of this score

- **Library hashes** come from Zoey's records made before the runs. They were not compared with the original Slack post Ev0CUGF4LDAT.
- **C48 cross-card values** come from Zoey's report of 23 December. They were not compared with the original post of 22 December. They do not affect the score.
- **C24 P64 grid:** the check of the scorer against the old values used the substitute grid 614ec904, accepted by Cheng on 2026-12-26 because the original is missing. That acceptance is withdrawn if a differing original turns up. The score itself reads the C24 stock record's own grid, which is the same file.
- **Not checked:** more than three days, other vertical grids, other cases, a repeat of the nine runs, and the pending cross-card comparisons.

## 9. Files and command

| Item | SHA-256 |
|---|---|
| Score output, gate6_score.json | `4becd52e0d5c84ca4d6ae27291130f2702bc156655181cb1975835b7a34a278b` |
| Scorer | `13ec8ee9ec9f34a4b6928207674e7873afe6cf6c9a0356a0872cc6422adfee66` |
| Addendum | `b70ee885ecc841506c83bf443f1542950651becc41b61e29da346e5b59a3d1e7` |
| Rules | `dc1ca59dfc8b2e935e696903024c4db0f118a971d1162064c34bf14d2b8f922b` |
| List of the 72 run files | `268f5a56262510e5971c08b0ae2ba2d63d6037ed53e6456b3737c6631388c530` |
| List of the 10 local inputs | `ef201622047e5e72e204bac56b6773045616b18641806cf48d9caad965ab8b52` |
| 63-file archive | `f8abf525ae2480635cd3f3c894e2b958d8c50262563e6ba6552e10dc302b15fb` |
| Small archive | `7603e34e680e8806293d66a413d137a7952a8ac14f1445d9098e7f62c6f0cf11` |
| Library reference | `d283236360143daf1a24ba3777e0ed195c346e5b2422487f590c90cc6cad891c` |
| C48 cross-card file | `0160a3bc5f3f183c8dfc789c862e4c7dcf99454a6add85e6cf21859dd20e7212` |
| Log: checks before the start | `3c3f94d6fcc60ed3b41093ab0adb86d2a3ca33764b30fdeb444f6451cc5c8213` |
| Log: download and check | `ba19b312b72994539ed702a4155e65b2137bc462252cfbcf58e67f1733269085` |
| Log: input check | `a148e19e72a3093059b70c8a5263ea465143d3cfecaf1cd1c5f7b4d5a82aa720` |
| Log: score | `bad858b382683d0b3b8308a16400ae1eaaf04eed599e7eb17427a907e8724f75` |

Build: chengcli/snapy `899c6d70e8f02446a47e56688a22d42b55929ae8`.

```
python score_g6_ruled_v2.py score --runs RUNS --libs-ref libs_ref.json --addendum ADDENDUM_RULED.md --rules RULES.md --stock24 c24_stock_d1 --stock48 c48_stock_d1_r2 --stock96 c96_stock_day1_fields.pt --c48-miss c48_miss.json gate6_score.json
```

Folder and file locations are left out of the command. It ran on the CPU with four threads.
