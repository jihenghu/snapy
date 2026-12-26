# The one gate-6 score (CANOE-148)

Gate 6 was scored once, on 2026-12-26 from 17:14:19 to 17:14:40 UTC, and passed. The rules are the two files in `../rules-files/`. The old-value check of the scorer is in `../canoe147-old-value-check-record.md`.

| File | Bytes | SHA-256 | What it is |
|---|---|---|---|
| `canoe148-gate6-score.md` | 12521 | `e761363415e11ac9c980bff8c69bca820037b30e77607f71c5461bf292d7bfe6` | The score report: every gate line against its limit, the convergence orders, the gap to stock, the hashes of all inputs, and the limits of the score |
| `gate6_score.json` | 41359 | `4becd52e0d5c84ca4d6ae27291130f2702bc156655181cb1975835b7a34a278b` | The scorer's output at full precision |
| `SCORE-MANIFEST.md` | given in the thread | given in the thread | This list. A file cannot hold its own hash. |

**Redactions:** none. Both files are byte-identical to the originals.

**Status:** the score is final and is not repeated. The write-up is not final: the addendum also asks for the GTX 1080 Ti comparisons at C24 and C48, days 1 and 3. They are pending and cannot change the score.

**Not included:** the run files, the nine `effective.json` files, the step logs and the scorer. The scorer is `13ec8ee9ec9f34a4b6928207674e7873afe6cf6c9a0356a0872cc6422adfee66`; the scored build is chengcli/snapy `899c6d70e8f02446a47e56688a22d42b55929ae8`.
