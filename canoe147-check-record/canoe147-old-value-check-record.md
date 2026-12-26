# CANOE-147: old-value check record

> **Status: ACCEPTED by Cheng's ruling of 2026-12-26 (Slack event Ev0D0D938T7T).** The old-value check passes with the substitute grid. The original grid is still missing (section 6), and the acceptance can be withdrawn (section 7).

Prepared 2026-12-24. Every hash and number here was recomputed from the files on that day. The commands are in section 8.

Updated 2026-12-26 for the ruling. Changed: the status, the notes on the grids, threads and tolerances, the open item and the ruling. No value in sections 3, 4 and 9 changed. The provisional version has SHA-256 `2e7c06eca049382fcf95cab2d4dc0b252ab1cedc9db32c939d0fdd46b9193ad4` and is at commit `8c1ea42bcd47909ee09c88c6d57c4faf8c7f865c`.

## 1. Result

| Question | Answer |
|---|---|
| Does the check run on the old records as they stand? | **No, it could not run.** The C24 P64 day-1 record (`c24_p64_d1`) has lost its grid file, `grid.pt` |
| Does it reproduce the old values with a substitute grid? | **Yes.** All 72 values of the check, and 46 further recorded values |
| Is the original grid shown to equal the substitute? | **No.** The original is gone, and no copy or recorded hash was found |

- **Scorer:** `score_g6_ruled_v2.py`, SHA-256 `13ec8ee9ec9f34a4b6928207674e7873afe6cf6c9a0356a0872cc6422adfee66`.
- **Format test:** Zoey reported that the `libraries.json` format test passed on this version (post Ev0CV8KLQA83). I did not rerun it.

## 2. The substitute grid

- **Source:** `grid.pt` of the C24 stock day-1 record (`c24_stock_d1`, build `61707378f9504b9d5cda9b5e4f5db32968b1a9ac`).
- **Size:** 8,357 bytes.
- **SHA-256:** `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3`

It is byte-identical to the grids of four other C24 P64 runs, all made with the same run driver (SHA-256 `582e20925fd2037500b5030c88eb6517118ba65276fd4f2a49f652044277a11c`):

| Run | How far it ran | SHA-256 of its `grid.pt` |
|---|---|---|
| `jw06_c24_p64_d1_79ec2dd7` | day 1 | `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3` |
| `jw06_c24_p64_d1_probe2` | day 1 | `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3` |
| `jw06_c24_p64_d1_probe7` | stopped after hour 12 | `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3` |
| `jw06_c24_p64_d1_probe7_paused` | stopped at step 556 | `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3` |

The SHA-256 of the substitute and of all four grids was computed again on 2026-12-26 from the files in the run folders. All five are equal.

## 3. Comparison with the output of 22 December

The frozen scorer's output of 2026-12-22 (`old_check.json`, SHA-256 `2f36e3eb58c535d47e313573f030ce9276d1a38405687c9d660dd76ee4e4daa9`) was made while the original grid still existed. It holds 490 values.

| CPU threads | Bitwise equal | Different |
|---|---|---|
| 1 | **490 of 490** | 0 |
| 4 (the scorer's own setting) | 479 of 490 | 11 |

The 11 values are all C96 area averages, or C48-C96 rms orders computed from them. Only the thread count changed between the two runs.

- **Explanation:** Cheng's ruling takes the 11 differences as an effect of the order in which the sums are added.
- **What was tested:** the thread count. With the same scorer and files, one thread gives 0 differences and four threads give these 11. The frozen scorer of 22 December, forced to four threads, gives the same 11, and all its 490 values then equal the current scorer's four-thread output.
- **What was not tested:** the order of the additions itself. The thread count of the 22 December run was not logged. It is inferred to be one.

| Value | 22 December | Now, 4 threads | Abs. diff. | Rel. diff. |
|---|---|---|---|---|
| gap_p64_stock_024h/ps_cw/C96/rms | 168.80734639125592 | 168.8073463912559 | 2.8e-14 | 1.7e-16 |
| gap_p64_stock_024h/ps_cw/C96/mean | -9.103587341481977e-09 | -9.103585468488664e-09 | 1.9e-15 | 2.1e-07 |
| gap_p64_stock_024h/T850/C96/rms | 0.44256464610320195 | 0.4425646461032019 | 5.6e-17 | 1.3e-16 |
| gap_p64_stock_024h/T850/C96/mean | 0.037027046044782394 | 0.0370270460447824 | 6.9e-18 | 1.9e-16 |
| gap_p64_stock_024h/u850/C96/rms | 0.9918159290513584 | 0.9918159290513582 | 2.2e-16 | 2.2e-16 |
| gap_p64_stock_024h/u850/order_C48_C96/rms | -0.01353063537805817 | -0.013530635378057848 | 3.2e-16 | 2.4e-14 |
| gap_p64_stock_024h/v850/C96/rms | 1.0169592473007742 | 1.016959247300774 | 2.2e-16 | 2.2e-16 |
| gap_p64_stock_024h/v850/C96/mean | -4.528709337626077e-05 | -4.528709337625266e-05 | 8.1e-18 | 1.8e-13 |
| gap_p64_stock_024h/v850/order_C48_C96/rms | 0.002486673604785535 | 0.0024866736047858547 | 3.2e-16 | 1.3e-13 |
| gap_p64_stock_024h/ps_cell/C96/rms | 169.99744608584015 | 169.99744608584018 | 2.8e-14 | 1.7e-16 |
| gap_p64_stock_024h/ps_cell/order_C48_C96/rms | -0.02178165086888978 | -0.021781650868889942 | 1.6e-16 | 7.5e-15 |

The 2.1e-07 relative difference is in a mean that is itself close to zero (-9.1e-09 Pa).

## 4. Recorded and reproduced values

- **The check's 72 values:** 72 reproduced, 47 of them identical. Largest relative difference 7.3e-14 (gap ps_cell order C24-C48 rms).
- **46 further recorded values:** 46 reproduced, 32 of them identical. Largest relative difference 2.1e-14 (gap T850 order C24-C48 rms).

The full tables are in section 9. The scorer output behind them has SHA-256 `038272eeca2aa5a2a33daf7b950b524651ba8d1b4992894595daa283e2f81c71`.

## 5. Tolerances

**The ruled addendum gives none.** It says only: "The copy must still reproduce the old recorded values" (`ADDENDUM_RULED.md`, line 188, SHA-256 `b70ee885ecc841506c83bf443f1542950651becc41b61e29da346e5b59a3d1e7`). The scorer gives none either.

The tolerances used are relative. They come from the check script of 2026-12-22 (`check_old.py`, SHA-256 `b4e3723b45b96e6b54b8da50f6ed8b8c7ec8469d0fcd45c1880e81fb4810ef65`):

| Values | Tolerance | Line |
|---|---|---|
| All except the two below | 1e-9 | 7 |
| Mean errors | 1e-6 | 12 |
| Orders of the P64 - stock gap | 1e-7 | 27 |

For the 46 further values, which that script does not cover, I used 1e-7 for the gap orders and 1e-9 for the rest.

The three tolerances were compared again with the check script on 2026-12-26. They match, and they are the ones named for the ruling: 1e-9 relative, 1e-6 for mean errors and 1e-7 for gap orders.

## 6. OPEN ITEM: the original `grid.pt` is missing

- **No copy and no recorded hash or size was found.** The record's own manifest and log give only the file's name.
- **Where the search was shallow:** 12 large folders, mostly source checkouts, were searched for a recorded hash only in documents, logs, scripts and hash lists down to four levels, outside build folders. Git history, installed packages and files over 20 MB were not searched as text. For copies of the file, every folder was searched by name.
- **Cause: unknown.** The automatic clean-up of files unused for seven days is a hypothesis. The timing fits, but no log of the deletion was found. On 2026-12-24 the run `jw06_c24_p64_d1_79ec2dd7` also lost its five snapshots, within a minute of a new job starting. That fits the same hypothesis but does not prove it for this file.

**What this evidence cannot show: that the original and the substitute were the same file.** Equal results show that any difference did not change the 490 values.

**This item stays open after the ruling.** The file is still missing, and the cause is still unknown.

## 7. Ruling

| | |
|---|---|
| Substitute grid accepted? (Cheng) | **Yes.** The old-value check passes with the substitute `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3` from `c24_stock_d1` |
| Date and post | 2026-12-26, 15:45 UTC, Slack event Ev0D0D938T7T |

- **Withdrawal:** if a copy or a hash of the original `grid.pt` turns up and differs from the substitute, the acceptance is withdrawn until the difference is explained.
- **Rules:** the gate-6 rules of 2026-12-22 are unchanged (`ADDENDUM_RULED.md`, SHA-256 in section 5, with `RULES.md`).
- **Scoring:** the new runs are scored once, when all nine are in.

This section states the ruling in my words. The post itself is the reference.

## 8. Commands

File names are record names. `OLD1` and `OLD2` stand for the two folders of old records. In `OLD2`, the C24 records are copies, and the substitute stands in for the missing grid.

| Number | Command |
|---|---|
| All SHA-256 values | `sha256sum <file>` |
| Size of the substitute | `stat -c %s grid.pt` |
| "Could not run" (`FileNotFoundError`, exit 1) | `python score_g6_ruled_v2.py old --w1 OLD1 --w2 <original folder> out.json` |
| Scorer output with the substitute | `python score_g6_ruled_v2.py old --w1 OLD1 --w2 OLD2 rerun_4threads.json` |
| 72 of 72 | `python check_old.py rerun_4threads.json` |
| 490 values, 1 and 4 threads | `python compare490.py` |
| 72 and 46 values, differences, source lines | `python table.py rerun_4threads.json tables.md` |

The "could not run" result is from the first run of the day. The grid file was confirmed missing again while this record was written.

## 9. All values

Sources: `options_eval.json` (`dd6d0918f5d43d0c4feeb8dec5f2a17071f907b8b03e8c7234f90917afebe6ef`), `gate6_scores.json` (`e53a9336a6a79b95aff802cdc6a4a977368024444ca730a7ca8b8fb850a21043`) and `colweight_ps.json` (`87f1ed0552ae7586a644c94c2e171caa65ed89dcde88d920cee5879b8f804a8e`). The number after each source name is the line. "REPRODUCED" means within the tolerance of section 5.

**A. The 72 values of the existing check: 72/72 within the check script's tolerance; 47 identical; largest absolute difference 6.66e-16, largest relative 7.28e-14 (gap ps_cell order C24-C48 rms).**

| Quantity | Recorded | Reproduced | Abs. diff. | Rel. diff. | Source | Outcome |
|---|---|---|---|---|---|---|
| 024h ps_cell ratio max | 0.3882013760392217 | 0.3882013760392217 | 0 | 0 | options_eval.json:312 | REPRODUCED |
| 024h ps_cell ratio rms | 0.6762694861396796 | 0.6762694861396796 | 0 | 0 | options_eval.json:313 | REPRODUCED |
| 024h ps_cell err rms | 0.01178246971994322 | 0.01178246971994322 | 0 | 0 | options_eval.json:303 | REPRODUCED |
| 024h ps_cell err mean | -0.0028508234766862293 | -0.00285082347668623 | 8.7e-19 | 3e-16 | options_eval.json:304 | REPRODUCED |
| 024h ps_cw ratio max | 0.37606507769058944 | 0.37606507769058944 | 0 | 0 | options_eval.json:327 | REPRODUCED |
| 024h ps_cw ratio rms | 0.4066893680457794 | 0.40668936804577943 | 5.6e-17 | 1.4e-16 | options_eval.json:328 | REPRODUCED |
| 024h ps_cw err rms | 0.006118584960297494 | 0.006118584960297495 | 8.7e-19 | 1.4e-16 | options_eval.json:318 | REPRODUCED |
| 024h ps_cw err mean | -0.0006761565962571426 | -0.0006761565962571426 | 0 | 0 | options_eval.json:319 | REPRODUCED |
| 024h T850 ratio max | 0.3972441019290557 | 0.3972441019290557 | 0 | 0 | options_eval.json:357 | REPRODUCED |
| 024h T850 ratio rms | 0.4154543661933803 | 0.4154543661933803 | 0 | 0 | options_eval.json:358 | REPRODUCED |
| 024h T850 err rms | 6.609882905130889e-05 | 6.60988290513089e-05 | 1.4e-20 | 2.1e-16 | options_eval.json:348 | REPRODUCED |
| 024h T850 err mean | 7.978766290896653e-06 | 7.978766290896656e-06 | 3.4e-21 | 4.2e-16 | options_eval.json:349 | REPRODUCED |
| 024h u850 ratio max | 0.34673065200152525 | 0.34673065200152525 | 0 | 0 | gate6_scores.json:49 | REPRODUCED |
| 024h v850 ratio max | 0.4064672534455233 | 0.4064672534455233 | 0 | 0 | gate6_scores.json:59 | REPRODUCED |
| 024h T850 ratio max | 0.3972441019290557 | 0.3972441019290557 | 0 | 0 | gate6_scores.json:39 | REPRODUCED |
| 024h T850 floor (K) | 8.967370964794199e-05 | 8.967370964794199e-05 | 0 | 0 | options_eval.json:373 | REPRODUCED |
| 024h T850 columns over limit | 0 | 0 | 0 | 0 | options_eval.json:359 | REPRODUCED |
| 072h ps_cell ratio max | 0.45059532758892895 | 0.45059532758892895 | 0 | 0 | options_eval.json:1088 | REPRODUCED |
| 072h ps_cell ratio rms | 0.4782114717457619 | 0.4782114717457619 | 0 | 0 | options_eval.json:1089 | REPRODUCED |
| 072h ps_cell err rms | 0.11850952764033938 | 0.11850952764033938 | 0 | 0 | options_eval.json:1079 | REPRODUCED |
| 072h ps_cell err mean | -0.0035775211831270293 | -0.0035775211831270285 | 8.7e-19 | 2.4e-16 | options_eval.json:1080 | REPRODUCED |
| 072h ps_cw ratio max | 0.45201251801598313 | 0.45201251801598313 | 0 | 0 | options_eval.json:1103 | REPRODUCED |
| 072h ps_cw ratio rms | 0.6034926864956781 | 0.6034926864956781 | 0 | 0 | options_eval.json:1104 | REPRODUCED |
| 072h ps_cw err rms | 0.13787240722122798 | 0.137872407221228 | 2.8e-17 | 2e-16 | options_eval.json:1094 | REPRODUCED |
| 072h ps_cw err mean | -0.00016164716359953475 | -0.00016164716359953464 | 1.1e-19 | 6.7e-16 | options_eval.json:1095 | REPRODUCED |
| 072h T850 ratio max | 1.2336632887389078 | 1.2336632887389078 | 0 | 0 | options_eval.json:1133 | REPRODUCED |
| 072h T850 ratio rms | 0.727202157957033 | 0.7272021579570331 | 1.1e-16 | 1.5e-16 | options_eval.json:1134 | REPRODUCED |
| 072h T850 err rms | 0.0005179640889272312 | 0.0005179640889272313 | 1.1e-19 | 2.1e-16 | options_eval.json:1124 | REPRODUCED |
| 072h T850 err mean | -3.6966664694572256e-05 | -3.696666469457226e-05 | 6.8e-21 | 1.8e-16 | options_eval.json:1125 | REPRODUCED |
| 072h u850 ratio max | 0.5401751165486279 | 0.5401751165486279 | 0 | 0 | gate6_scores.json:89 | REPRODUCED |
| 072h v850 ratio max | 0.5296312524226465 | 0.5296312524226465 | 0 | 0 | gate6_scores.json:99 | REPRODUCED |
| 072h T850 ratio max | 1.2336632887389078 | 1.2336632887389078 | 0 | 0 | gate6_scores.json:79 | REPRODUCED |
| 072h T850 floor (K) | 0.0001073613320678161 | 0.0001073613320678161 | 0 | 0 | options_eval.json:1149 | REPRODUCED |
| 072h T850 columns over limit | 9 | 9 | 0 | 0 | options_eval.json:1135 | REPRODUCED |
| 024h columns excluded | 0 | 0 | 0 | 0 | options_eval.json:379 | REPRODUCED |
| 024h T850 ratio max, masked | 0.3972441019290557 | 0.3972441019290557 | 0 | 0 | options_eval.json:388 | REPRODUCED |
| 042h columns excluded | 416 | 416 | 0 | 0 | options_eval.json:670 | REPRODUCED |
| 042h T850 ratio max, masked | 0.44966291414313275 | 0.44966291414313275 | 0 | 0 | options_eval.json:679 | REPRODUCED |
| 054h columns excluded | 664 | 664 | 0 | 0 | options_eval.json:864 | REPRODUCED |
| 054h T850 ratio max, masked | 0.46852867774231 | 0.46852867774231 | 0 | 0 | options_eval.json:873 | REPRODUCED |
| 066h columns excluded | 800 | 800 | 0 | 0 | options_eval.json:1058 | REPRODUCED |
| 066h T850 ratio max, masked | 0.4200877867908635 | 0.4200877867908635 | 0 | 0 | options_eval.json:1067 | REPRODUCED |
| 072h columns excluded | 0 | 0 | 0 | 0 | options_eval.json:1155 | REPRODUCED |
| 072h T850 ratio max, masked | 1.2336632887389078 | 1.2336632887389078 | 0 | 0 | options_eval.json:1164 | REPRODUCED |
| stock ps_cw own order max | 1.9226265895006165 | 1.9226265895006165 | 0 | 0 | colweight_ps.json:298 | REPRODUCED |
| stock ps_cell own order max | 1.8884539891364018 | 1.8884539891364018 | 0 | 0 | colweight_ps.json:340 | REPRODUCED |
| stock T850 own order max | 1.9145773469092127 | 1.9145773469092127 | 0 | 0 | gate6_scores.json:199 | REPRODUCED |
| stock u850 own order max | 1.6120450155275667 | 1.6120450155275667 | 0 | 0 | gate6_scores.json:211 | REPRODUCED |
| stock v850 own order max | 2.4130749900082913 | 2.4130749900082913 | 0 | 0 | gate6_scores.json:223 | REPRODUCED |
| stock ps_cw own order rms | 2.1053044002865646 | 2.105304400286564 | 4.4e-16 | 2.1e-16 | colweight_ps.json:299 | REPRODUCED |
| stock ps_cell own order rms | 2.045168741932008 | 2.0451687419320077 | 4.4e-16 | 2.2e-16 | colweight_ps.json:341 | REPRODUCED |
| stock T850 own order rms | 2.024828259722899 | 2.0248282597228986 | 4.4e-16 | 2.2e-16 | gate6_scores.json:200 | REPRODUCED |
| stock u850 own order rms | 2.045505315011588 | 2.0455053150115874 | 4.4e-16 | 2.2e-16 | gate6_scores.json:212 | REPRODUCED |
| stock v850 own order rms | 2.1626460292194065 | 2.162646029219406 | 4.4e-16 | 2.1e-16 | gate6_scores.json:224 | REPRODUCED |
| p64 ps_cw own order max | 2.1356300972031996 | 2.1356300972031996 | 0 | 0 | colweight_ps.json:310 | REPRODUCED |
| p64 ps_cell own order max | -0.17396669376180313 | -0.17396669376180313 | 0 | 0 | colweight_ps.json:352 | REPRODUCED |
| p64 T850 own order max | 0.9557842097228395 | 0.9557842097228395 | 0 | 0 | gate6_scores.json:247 | REPRODUCED |
| p64 u850 own order max | 1.2447230306413972 | 1.2447230306413972 | 0 | 0 | gate6_scores.json:259 | REPRODUCED |
| p64 v850 own order max | 2.0843745217619563 | 2.0843745217619563 | 0 | 0 | gate6_scores.json:271 | REPRODUCED |
| p64 ps_cw own order rms | 1.8165261920510425 | 1.8165261920510418 | 6.7e-16 | 3.7e-16 | colweight_ps.json:311 | REPRODUCED |
| p64 ps_cell own order rms | -0.48461463479822287 | -0.48461463479822314 | 2.8e-16 | 5.7e-16 | colweight_ps.json:353 | REPRODUCED |
| p64 T850 own order rms | 1.3177802576146747 | 1.3177802576146742 | 4.4e-16 | 3.4e-16 | gate6_scores.json:248 | REPRODUCED |
| p64 u850 own order rms | 0.8110439813801744 | 0.8110439813801741 | 3.3e-16 | 4.1e-16 | gate6_scores.json:260 | REPRODUCED |
| p64 v850 own order rms | 1.521611864499612 | 1.5216118644996115 | 4.4e-16 | 2.9e-16 | gate6_scores.json:272 | REPRODUCED |
| gap ps_cw order C24-C48 max | 0.005944558875228356 | 0.005944558875228356 | 0 | 0 | colweight_ps.json:285 | REPRODUCED |
| gap ps_cell order C24-C48 max | -0.05696539675159996 | -0.05696539675159996 | 0 | 0 | colweight_ps.json:327 | REPRODUCED |
| gap ps_cw order C48-C96 max | 0.003598609892389275 | 0.003598609892389275 | 0 | 0 | colweight_ps.json:287 | REPRODUCED |
| gap ps_cell order C48-C96 max | 0.012354240343929644 | 0.012354240343929644 | 0 | 0 | colweight_ps.json:329 | REPRODUCED |
| gap ps_cw order C24-C48 rms | 0.016556534581450448 | 0.016556534581449813 | 6.3e-16 | 3.8e-14 | colweight_ps.json:286 | REPRODUCED |
| gap ps_cell order C24-C48 rms | 0.004398569973245448 | 0.004398569973245128 | 3.2e-16 | 7.3e-14 | colweight_ps.json:328 | REPRODUCED |
| gap ps_cw order C48-C96 rms | 0.005797169904585605 | 0.005797169904585924 | 3.2e-16 | 5.5e-14 | colweight_ps.json:288 | REPRODUCED |
| gap ps_cell order C48-C96 rms | -0.02178165086888978 | -0.021781650868889942 | 1.6e-16 | 7.5e-15 | colweight_ps.json:330 | REPRODUCED |

**B. Further recorded values, not in the existing check: 46/46 within the check script's tolerance; 32 identical; largest absolute difference 2.84e-14, largest relative 2.05e-14 (gap T850 order C24-C48 rms).**

| Quantity | Recorded | Reproduced | Abs. diff. | Rel. diff. | Source | Outcome |
|---|---|---|---|---|---|---|
| 024h ps_cell ratio max | 0.3882013760392217 | 0.3882013760392217 | 0 | 0 | gate6_scores.json:29 | REPRODUCED |
| 024h ps_cw ratio max | 0.37606507769058944 | 0.37606507769058944 | 0 | 0 | colweight_ps.json:258 | REPRODUCED |
| 072h ps_cell ratio max | 0.45059532758892895 | 0.45059532758892895 | 0 | 0 | gate6_scores.json:69 | REPRODUCED |
| 072h ps_cw ratio max | 0.45201251801598313 | 0.45201251801598313 | 0 | 0 | colweight_ps.json:267 | REPRODUCED |
| gap T850 order C24-C48 max | 0.03955632411868519 | 0.03955632411868519 | 0 | 0 | gate6_scores.json:135 | REPRODUCED |
| gap u850 order C24-C48 max | -0.024069570534896795 | -0.024069570534896795 | 0 | 0 | gate6_scores.json:153 | REPRODUCED |
| gap v850 order C24-C48 max | 0.08550770730782989 | 0.08550770730782989 | 0 | 0 | gate6_scores.json:171 | REPRODUCED |
| gap T850 order C48-C96 max | 0.005815147941034187 | 0.005815147941034187 | 0 | 0 | gate6_scores.json:137 | REPRODUCED |
| gap u850 order C48-C96 max | -0.009248534187132056 | -0.009248534187132056 | 0 | 0 | gate6_scores.json:155 | REPRODUCED |
| gap v850 order C48-C96 max | 0.0047547839476322655 | 0.0047547839476322655 | 0 | 0 | gate6_scores.json:173 | REPRODUCED |
| gap ps_cw C24 max (Pa) | 555.5674936456344 | 555.5674936456344 | 0 | 0 | colweight_ps.json:274 | REPRODUCED |
| gap ps_cell C24 max | 348.83736149722245 | 348.83736149722245 | 0 | 0 | gate6_scores.json:106 | REPRODUCED |
| gap T850 C24 max | 1.281826626576418 | 1.281826626576418 | 0 | 0 | gate6_scores.json:124 | REPRODUCED |
| gap u850 C24 max | 3.442477992163645 | 3.442477992163645 | 0 | 0 | gate6_scores.json:142 | REPRODUCED |
| gap v850 C24 max | 3.406840072720187 | 3.406840072720187 | 0 | 0 | gate6_scores.json:160 | REPRODUCED |
| gap ps_cw C48 max (Pa) | 553.2830130008515 | 553.2830130008515 | 0 | 0 | colweight_ps.json:278 | REPRODUCED |
| gap ps_cell C48 max | 362.8868961395201 | 362.8868961395201 | 0 | 0 | gate6_scores.json:110 | REPRODUCED |
| gap T850 C48 max | 1.247158493096066 | 1.247158493096066 | 0 | 0 | gate6_scores.json:128 | REPRODUCED |
| gap u850 C48 max | 3.500393229860033 | 3.500393229860033 | 0 | 0 | gate6_scores.json:146 | REPRODUCED |
| gap v850 C48 max | 3.210786011450755 | 3.210786011450755 | 0 | 0 | gate6_scores.json:164 | REPRODUCED |
| gap ps_cw C96 max (Pa) | 551.9046422937827 | 551.9046422937827 | 0 | 0 | colweight_ps.json:282 | REPRODUCED |
| gap ps_cell C96 max | 359.7926516823936 | 359.7926516823936 | 0 | 0 | gate6_scores.json:114 | REPRODUCED |
| gap T850 C96 max | 1.2421416224364918 | 1.2421416224364918 | 0 | 0 | gate6_scores.json:132 | REPRODUCED |
| gap u850 C96 max | 3.522904914139332 | 3.522904914139332 | 0 | 0 | gate6_scores.json:150 | REPRODUCED |
| gap v850 C96 max | 3.2002214337567945 | 3.2002214337567945 | 0 | 0 | gate6_scores.json:168 | REPRODUCED |
| gap T850 order C24-C48 rms | 0.03044073936700878 | 0.030440739367008154 | 6.2e-16 | 2.1e-14 | gate6_scores.json:136 | REPRODUCED |
| gap u850 order C24-C48 rms | -0.013436031077472328 | -0.013436031077472488 | 1.6e-16 | 1.2e-14 | gate6_scores.json:154 | REPRODUCED |
| gap v850 order C24-C48 rms | 0.04389615933923948 | 0.04389615933923948 | 0 | 0 | gate6_scores.json:172 | REPRODUCED |
| gap T850 order C48-C96 rms | 0.03209179830585941 | 0.03209179830585972 | 3.1e-16 | 9.5e-15 | gate6_scores.json:138 | REPRODUCED |
| gap u850 order C48-C96 rms | -0.013530635378058008 | -0.013530635378057848 | 1.6e-16 | 1.2e-14 | gate6_scores.json:156 | REPRODUCED |
| gap v850 order C48-C96 rms | 0.0024866736047858547 | 0.0024866736047858547 | 0 | 0 | gate6_scores.json:174 | REPRODUCED |
| gap ps_cw C24 rms (Pa) | 171.44328457572578 | 171.44328457572576 | 2.8e-14 | 1.7e-16 | colweight_ps.json:275 | REPRODUCED |
| gap ps_cell C24 rms | 167.9614317953475 | 167.96143179534747 | 2.8e-14 | 1.7e-16 | gate6_scores.json:107 | REPRODUCED |
| gap T850 C24 rms | 0.4621690803196837 | 0.46216908031968357 | 1.1e-16 | 2.4e-16 | gate6_scores.json:125 | REPRODUCED |
| gap u850 C24 rms | 0.973449224577193 | 0.9734492245771929 | 1.1e-16 | 1.1e-16 | gate6_scores.json:143 | REPRODUCED |
| gap v850 C24 rms | 1.0501858774668715 | 1.0501858774668715 | 0 | 0 | gate6_scores.json:161 | REPRODUCED |
| gap ps_cw C48 rms (Pa) | 169.4870282620655 | 169.48702826206554 | 2.8e-14 | 1.7e-16 | colweight_ps.json:279 | REPRODUCED |
| gap ps_cell C48 rms | 167.45012136529553 | 167.45012136529553 | 0 | 0 | gate6_scores.json:111 | REPRODUCED |
| gap T850 C48 rms | 0.45251951359673503 | 0.4525195135967351 | 5.6e-17 | 1.2e-16 | gate6_scores.json:129 | REPRODUCED |
| gap u850 C48 rms | 0.9825574476376533 | 0.9825574476376533 | 0 | 0 | gate6_scores.json:147 | REPRODUCED |
| gap v850 C48 rms | 1.0187136210918744 | 1.0187136210918744 | 0 | 0 | gate6_scores.json:165 | REPRODUCED |
| gap ps_cw C96 rms (Pa) | 168.80734639125592 | 168.8073463912559 | 2.8e-14 | 1.7e-16 | colweight_ps.json:283 | REPRODUCED |
| gap ps_cell C96 rms | 169.99744608584015 | 169.99744608584018 | 2.8e-14 | 1.7e-16 | gate6_scores.json:115 | REPRODUCED |
| gap T850 C96 rms | 0.44256464610320195 | 0.4425646461032019 | 5.6e-17 | 1.3e-16 | gate6_scores.json:133 | REPRODUCED |
| gap u850 C96 rms | 0.9918159290513583 | 0.9918159290513582 | 1.1e-16 | 1.1e-16 | gate6_scores.json:151 | REPRODUCED |
| gap v850 C96 rms | 1.016959247300774 | 1.016959247300774 | 0 | 0 | gate6_scores.json:169 | REPRODUCED |

**C. Rounded copies in the ruled documents: 20/20 agree at the printed precision.**

| Quantity | Printed | Reproduced | Abs. diff. | Rel. diff. | Source | Outcome |
|---|---|---|---|---|---|---|
| p64 ps_cw own order max | 2.14 | 2.1356300972031996 | 0.0044 | 0.002 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 ps_cw own order rms | 1.82 | 1.8165261920510418 | 0.0035 | 0.0019 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 T850 own order max | 0.96 | 0.9557842097228395 | 0.0042 | 0.0044 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 T850 own order rms | 1.32 | 1.3177802576146742 | 0.0022 | 0.0017 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 u850 own order max | 1.24 | 1.2447230306413972 | 0.0047 | 0.0038 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 u850 own order rms | 0.81 | 0.8110439813801741 | 0.001 | 0.0013 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 v850 own order max | 2.08 | 2.0843745217619563 | 0.0044 | 0.0021 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 v850 own order rms | 1.52 | 1.5216118644996115 | 0.0016 | 0.0011 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 ps_cell own order max | -0.17 | -0.17396669376180313 | 0.004 | 0.023 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| p64 ps_cell own order rms | -0.48 | -0.48461463479822314 | 0.0046 | 0.0096 | ADDENDUM_RULED.md:171 | AGREES as rounded |
| C96 gap ps_cw max | 552 | 551.9046422937827 | 0.095 | 0.00017 | ADDENDUM_RULED.md:113 | AGREES as rounded |
| C96 gap ps_cw rms | 169 | 168.8073463912559 | 0.19 | 0.0011 | ADDENDUM_RULED.md:113 | AGREES as rounded |
| C96 gap T850 max | 1.24 | 1.2421416224364918 | 0.0021 | 0.0017 | ADDENDUM_RULED.md:114 | AGREES as rounded |
| C96 gap T850 rms | 0.443 | 0.4425646461032019 | 0.00044 | 0.00098 | ADDENDUM_RULED.md:114 | AGREES as rounded |
| C96 gap u850 max | 3.52 | 3.522904914139332 | 0.0029 | 0.00083 | ADDENDUM_RULED.md:115 | AGREES as rounded |
| C96 gap u850 rms | 0.99 | 0.9918159290513582 | 0.0018 | 0.0018 | ADDENDUM_RULED.md:115 | AGREES as rounded |
| C96 gap v850 max | 3.20 | 3.2002214337567945 | 0.00022 | 6.9e-05 | ADDENDUM_RULED.md:116 | AGREES as rounded |
| C96 gap v850 rms | 1.02 | 1.016959247300774 | 0.003 | 0.003 | ADDENDUM_RULED.md:116 | AGREES as rounded |
| C48 024h T850 floor (K) | 8.967370964794e-05 | 8.967370964794199e-05 | 2e-18 | 2.2e-14 | RULES.md:37 | AGREES as rounded |
| C48 072h T850 floor (K) | 1.073613320678e-04 | 0.0001073613320678161 | 1.6e-17 | 1.5e-13 | RULES.md:37 | AGREES as rounded |
