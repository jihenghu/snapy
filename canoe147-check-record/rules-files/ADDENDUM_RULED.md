# CANOE-147 addendum to the frozen gate-6 rules

**RULED by Cheng, 2026-12-22 (Ev0D0CGW155W).** The ruling covers revision 3d plus the fixes agreed in the thread, with one change: all nine scored runs come from Zoey's RTX 5090.

It supplements `RULES.md`, SHA-256 `dc1ca59dfc8b2e935e696903024c4db0f118a971d1162064c34bf14d2b8f922b`, which stays unchanged. Where the two differ, this addendum applies. Head for every run: chengcli/snapy `899c6d70e8f02446a47e56688a22d42b55929ae8`. No score, full or partial, has been computed from the new runs.

**Start.** No scored day-3 run starts before this addendum is posted with its SHA-256. Just before launch, Zoey confirms that no day-3 run has started.

Sources: Cheng's posts Ev0CV0NWJHS8, Ev0D0C32N44Q, Ev0CURF2RM0T, Ev0CURGA4SJF, Ev0CURF7S97V, Ev0D0C6GAQD6, Ev0D0C6U3V08, Ev0CUGEUJ8SK, Ev0CUVTKSF62 and the ruling Ev0D0CGW155W; Zoey's posts Ev0CV1FL0WTE (decks and run times), Ev0CUGDRPSMV (C24 P64 deck), Ev0CUGF4LDAT (library hashes) and message 1797969750 (launch plan).

**Revision history**

| Revision | SHA-256 | Status |
|---|---|---|
| 2 | `81e1f5c5b8cfcf1a6c7138fdd6801123eaf21d0cb64277352dbd69ab3d4a7dd1` | draft, posted |
| 3 | `e380145244b1938ed3754fd11935bebca1b7893ef393b742a171c937e5d10b94` | draft, posted as reported by Cheng in Ev0CUGEUJ8SK |
| 3b | `b077e586b3610d1201139fcadad3312381c6b6c7549198642423aad2e07a4bb8` | draft, posted (message 1797967174) |
| 3c | `bdd4e092fa6d4fd4518790d775207a6335b3217db63847aef0c07464a5c79ce7` | draft, posted (message 1797967258) |
| 3d | `58d9c56e41e739cc3e37fca33fe4c2f2e002c13af9e89a1337854809ca37c00d` | draft, posted (message 1797967343); the revision Cheng ruled on |
| 3e | `03bd751aa2bc0b9376a2d89713453e36a710a68caf1f48da1cf2d875cc780bca` | draft with the agreed fixes; this version is built from it |
| **Ruled** | posted with the file | **this version** |

## B1. Which runs count

**All nine scored runs come from Zoey's RTX 5090, on one build.**

| Arm | C24 | C48 | C96 |
|---|---|---|---|
| P64 | RTX 5090 | RTX 5090 | RTX 5090 |
| P32 | RTX 5090 | RTX 5090 | RTX 5090 |
| Storage-only | RTX 5090 | RTX 5090 | RTX 5090 |

So no scored order, and no P32 - P64 or storage-only - P64 difference, crosses cards.

**Cross-card checks, not scored:** Jiheng's GTX 1080 Ti runs of all three arms at C24 and C48. They continue to day 3. The report gives, for them:

- the cross-card difference for each arm, at C24 and C48, at days 1 and 3;
- whether any order would change with Jiheng's runs in place of Zoey's.

**These comparisons open nothing, and the score does not wait for them.** Any that is not in yet is marked **pending** and added later.

Both sides keep the day-1 and day-3 states of their runs.

## B2. The nine runs, their order and their decks

- All nine run to day 3, one at a time, with nothing else on the card.
- **C96 may start first.** This deviates from the frozen rules, which run C24 and C48 first. It cannot change a result, because each arm is a separate run.
- No order is computed until all nine are finished.

| Run | Deck SHA-256 | RTX 5090 deck | Time to day 3 |
|---|---|---|---|
| C96 P64 | `d2c04c8cdd5c855f324ae1ff37e47f7e8775d660a78446bcd431a629bb3853ce` | from the C96 package | in the total below |
| C96 P32 | `2d5862db3360b9c0d2b1ba93defd3dbec6ba500e6805b78a4206e638180fe602` | from the C96 package | in the total below |
| C96 storage-only | `d2c04c8cdd5c855f324ae1ff37e47f7e8775d660a78446bcd431a629bb3853ce` | from the C96 package | in the total below |
| C48 P64 | `270e155ebbb6f4eca0e4665713f55d5488aecf70658eda7379b9bfad766ca8e4` | identical | 37.7 min |
| C48 P32 | `b6e54f5d9bf81c4ac1a764a7e02d2a9772561afa91b382409612d372c7911f7f` | identical | 25.5 min |
| C48 storage-only | `270e155ebbb6f4eca0e4665713f55d5488aecf70658eda7379b9bfad766ca8e4` | Zoey to check before this run | not timed yet |
| C24 P64 | `4a9bcf557e3368ec0eb44131c0867a9416123fa97de24e837f08ead44cedf40c` | identical | 25.0 min |
| C24 P32 | `dcb1cbb2ce96439a01c6940f25d04ac8930531fdfc3dcc4449e784165837d3c3` | identical | 21.5 min |
| C24 storage-only | `4a9bcf557e3368ec0eb44131c0867a9416123fa97de24e837f08ead44cedf40c` | Zoey to check before this run | not timed yet |

Zoey expects about 8.5 h in total: about 7.5 h for the seven runs already prepared, plus Cheng's estimate of about an hour for C24 and C48 storage-only. C96 does not wait for the two storage-only deck checks.

The C24 and C48 decks are the C96 decks with only `nx2` and `nx3` changed. All six were rebuilt that way and match, byte for byte, the decks of the GTX 1080 Ti short tests.

**The storage-only deck is the same file as the P64 deck at every grid.** The deck hash therefore cannot show which of the two arms ran. The FP32 rounding of the stored state is done by the driver, through its `storage` argument. For a storage-only run, `effective.json` must show `arm` = `storage` and `fp64_rounding_to_fp32` = true; for a P64 run, `p64` and false.

## B3. The C48 cross-card result, and what the score report must say

Zoey scored the two cards against each other at C48, up to step 240. P64 is bitwise equal in the interior, storage-only is fully bitwise equal, and **P32 misses 4 of 10 checks**.

The report must state:

1. **The P32 miss stands, with all four failed checks:** density rms, x1-momentum max, x1-momentum rms, and energy rms. Their values and limits are copied from Zoey's posted score.
2. **The limits do not change.** Running all nine scored runs on one card does not turn the miss into a pass.
3. **The range of that comparison:** C48 only, up to step 240.
4. **The cross-card differences and the order comparison in B1**, or that they are pending. They cannot change the score, but the write-up is not final without them.
5. **The cause of the P32 difference is not known.** There are two hypotheses, both untested: FP32 rounding that differs by GPU architecture, and differences between the two builds (B7). Finding the cause can wait until after the score.
6. **The second-build exception** (B7) and **the run-order deviation** (B2).

## B4. Scoring points

- **Each day is judged separately**, day 1 and day 3.
- **The order is each arm's own convergence** over C24, C48 and C96. It is not computed from P64 - stock.
- **The day-1 rms order is provisional.** If it disagrees with max or with day 3, the report says so plainly and the case goes to Cheng.
- **One common 850 hPa mask per grid and output time**, for T850, u850 and v850 (B5).
- **The P64 - stock gap is day 1 only**, from the old records, and does not gate (B6).
- **The score is computed once**, after all nine scored runs are finished.
- The C48 P32 cross-card miss stands, and the limits do not change (B3).

## B5. Order and mask in detail

- Order = log2( ||f24 - R f48|| / ||f48 - R f96|| ) >= 0.5, for column weight, T850, u850 and v850. The day-1 max and both day-3 orders are reported beside the day-1 rms order.
- The provisional rms verdict applies to the order only. The FP32 rule, including T850, stays on the maximum.
- Mask: a column is dropped if its lowest-cell pressure is below 850 hPa in any compared arm. The compared arms are the scored runs at that grid and time, plus stock at day 1. The count is reported, in total and per arm.

## B6. P64 - stock gap: day 1 only

The gap uses the old stock records at C24, C48 and C96. No new stock run is needed, and the gap does not gate. Key-off bitwise checks, all equal, on a GTX 1080 Ti:

| Grid | Compared | Length |
|---|---|---|
| C24 | this head against the stored stock record | 6 h (13,206 steps) |
| C48 | this head against the old stock build | 240 steps |
| C96 | this head against the old stock build | 120 steps |

**The scored P64 now comes from the RTX 5090, and the stock records do not.** They were made on a GTX 1080 Ti (C24, C48) and an L40S (C96), so the gap compares runs from different cards. P64 has been shown bitwise equal across the GTX 1080 Ti and the RTX 5090 only at C48, up to step 240. The report states this beside the gap.

**Time offset at C96.** The stock record (made on an L40S) ends at 86,400.00 s; the new day-1 output is at 86,401.25 s. The gap is reported uncorrected, with the effect below beside it. **These numbers are an estimate, not a measurement and not a bound.**

| C96, max / rms | **Estimated** effect of 1.25 s | Old C96 gap (before #439) | C24 gap with the #439 fixes |
|---|---|---|---|
| Column weight (Pa) | 0.60 / 0.32 | 552 / 169 | 41.3 / 10.3 |
| T850 (K) | 3.3e-4 / 1.7e-4 | 1.24 / 0.443 | 0.064 / 0.023 |
| u850 (m/s) | 2.5e-4 / 6.5e-5 | 3.52 / 0.99 | 0.136 / 0.043 |
| v850 (m/s) | 4.2e-4 / 1.3e-4 | 3.20 / 1.02 | 0.017 / 0.0070 |

Each entry is the larger of two estimates from old records: the 18-24 h mean tendency at C24 and C48, and the C96 stock pattern moved at the local wind speed (340 m/s for pressure). Six-hour means miss fast waves.

## B7. Second CUDA build, and library hashes

The frozen rules require one CUDA build for all arms and grids. The nine scored runs do share one build, but it is not the GTX 1080 Ti build the rules were frozen with. **Cheng accepts this second build of the same head for the nine scored runs**, on three conditions:

1. All nine use the same binary.
2. The seven library hashes are recorded at the start and at the end of each run. The set must match across all nine.
3. The score report states the exception.

| Library | GTX 1080 Ti build | RTX 5090 build |
|---|---|---|
| snapy `libsnap_release.so` | `1ad392ef38219d32b2c750de05cdfab29e4f0fbf6a0ff529ce93d793b59afced` | in Ev0CUGF4LDAT |
| snapy `libsnap_cuda_release.so` | `834edb6ba969bf9afc7153dcdb112355a3b584219174b6c069336f7ac684cfa3` | in Ev0CUGF4LDAT |
| snapy `libnetcdf_fault_inject.so` | `84a217edd72b7ec984923e04ed25777ae6fa3b46dbb0270bad5f3c927bd6163a` | in Ev0CUGF4LDAT |
| snapy Python module (`snapy.cpython-*.so`) | `c400c11b80251407f97f18fa17aa4eeee0218decc59dc566458ea17e0060b27c` | in Ev0CUGF4LDAT |
| kintera 2.7.4 `libkintera_release.so` | `4aa317910aa33b77571d18b9e73617e8adeb496469ddc828c1e3d5e5e095eb29` | in Ev0CUGF4LDAT |
| kintera 2.7.4 `libkintera_cuda_release.so` | `7158c349aebb1cdd8f4a488c83bb1c5989798ac054c909d404b668b4b6ff0526` | in Ev0CUGF4LDAT |
| kintera 2.7.4 Python module (`kintera.cpython-*.so`) | `5c4f491376de002285fb49ad06e725880d2329c6d52c745fb78fcbb675b6c819` | in Ev0CUGF4LDAT |

**The RTX 5090 values are in Zoey's post Ev0CUGF4LDAT**, which is the reference for condition 2. They are not copied here. The left column is every snapy and kintera library in the GTX 1080 Ti build.

- **The two kintera 2.7.4 libraries differ between the cards**, although the version is the same. The cause has not been checked.
- **Python:** the GTX 1080 Ti build uses 3.11.13. The RTX 5090 version is in Zoey's post.
- **Different hashes do not imply different results.** They show only that the files differ.

The GTX 1080 Ti hashes were taken on 2026-12-22: the first two just after the C24 runs started, `libkintera_release.so` and `libkintera_cuda_release.so` at 19:06 UTC, and the other three at 19:21 UTC.

## B8. GTX 1080 Ti C24 checkpoints (cross-card checks, not scored)

Both C24 runs stopped at about 18:45 UTC on 2026-12-22, when the session they ran in closed. Both newest checkpoints load, match the arm, grid and head, and are finite.

| Run | Newest checkpoint | Simulated hour | SHA-256 of the `.pt` file |
|---|---|---|---|
| C24 P64 | step 72,633 | 33.0 | `1f5ee650e8bfb207de4aca0591d1f11220b6591651abee31c237040d2e5f65a4` |
| C24 P32 | step 127,658 | 58.0 | `3bd07b5d11cc6c38827efc7df7327f9141542784e0e2f7b14d03f029468fdc48` |

- **Copy before the restart.** The driver keeps only its two newest checkpoints and deletes older ones as it runs. So the newest checkpoint of each run, with its `.json` file, is copied outside the run folders first, and the copy is checked against the hash above.
- The originals stay where they are. Nothing is moved or deleted by hand.
- The runs then resume from the originals. The log must show a resume at the step above, not a start from hour 0.

## B9. What had been seen when this choice was made

**The choice to run all nine scored runs on the RTX 5090 was made after the C48 step-240 cross-card score and before any day-3 result.** That score showed P64 and storage-only matching across the cards and P32 missing 4 of 10 checks.

- **RTX 5090:** no day-3 run had started at Zoey's check at 19:23 UTC on 2026-12-22 (message 1797969750). Zoey checks again just before launch.
- **GTX 1080 Ti:** no run had reached day 3. C24 P64 had stopped at hour 33 and C24 P32 at hour 58; the other runs had not started. Both had passed day 1, but only finite state, progress and restart were checked, and no difference between them was computed.
- **No convergence order had been computed from the new runs.** The scorer refuses until all nine are finished.

What had also been run or seen:

- **Short C96 tests at this head:** P64, P32 and storage-only for 2 steps on CPU; stock for 120 steps on a GTX 1080 Ti; and Zoey's smoke test of all three arms on the RTX 5090.
- **Short C24 and C48 tests** on both cards.
- **Old day-1 orders, from before #439:** P64 and stock at C24, C48 and C96. For P64 (max / rms), column weight gave 2.14 / 1.82, T850 0.96 / 1.32, u850 1.24 / 0.81, v850 2.08 / 1.52, and the bottom cell -0.17 / -0.48.

## How this addendum changes the frozen rules

| Frozen rule | Now |
|---|---|
| Section 2: one CUDA build for all arms and grids | One build for the nine scored runs, on the RTX 5090. The GTX 1080 Ti build is used for checks only (B7) |
| Sections 1 and 2: C24 and C48 run first | C96 may start first (B2) |
| Section 5: norm and day of the order verdict left open | Day-1 rms, provisional; a disagreement with max or day 3 goes to Cheng (B4) |
| Sections 1 and 5: mask named for T850 only | One common mask for T850, u850 and v850 (B5) |
| Section 4: P64 - stock gap at each grid, no day named | Day 1 only, from the old records (B6) |
| "Not to be changed after the first run starts" | Changed by Cheng's ruling. B9 states what had been seen |

Everything else in `RULES.md` applies as written, including all formulas and limits.

## Scoring

The frozen scorer (SHA-256 `d65710478684fb3d216df1e5111b7bc76b9d336eb0bf2601cb28024314575a27`) is not altered. Before the score, a copy of it is changed to: take the nine RTX 5090 runs in B1 and refuse any other set; check that the seven library hashes match across them; label the day-1 rms order provisional and flag any disagreement; report the cross-card checks separately, as pending until they are in; and store this addendum's SHA-256 in the output. The copy must still reproduce the old recorded values.
