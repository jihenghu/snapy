# Results of L3, L5 and L6

Saved results of the real runs, 2026-12-28, as the scripts wrote them. No verdict is given here.

- Scripts and criteria: `notes/454_l356_test_only` at `b6e9e68683d8c6f424ac1b4ed3a428efcdfbedd1`, the parent of this commit. Plan: `15c78f89052a78c84d90d3f2ad780c40e9d89b96`.
- `*_N`: build `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`, limit on. `*_T`: build `035400903936f79ec3ab66840d4259c2657db6f6`, limit off, TEST ONLY and never a scored arm of its own.
- Cases in each build: L3 4, L5 189, L6 54. Each was run once.
- `meta.json` holds the hashes of the scripts and libraries, the versions and the messages; `runs.jsonl` has one record per case.
- `sha256sum -c SHA256SUMS` in this folder checks the files.

Judges, from this folder (they need no snapy):

~~~sh
python ../454_l356_test_only/t/l3.py --judge L3_N L3_T
python ../454_l356_test_only/t/l5.py --judge L5_N L5_T
python ../454_l356_test_only/t/l6.py --judge L6_N L6_T L3_N L3_T
~~~
