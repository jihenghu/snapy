# Source files for sections 4 and 9 of the check record

The check record was accepted by Cheng's ruling of 2026-12-26 (Slack event Ev0D0D938T7T) and is now SHA-256 `7ea0360a0854977093073971a7b18504ca33080d91b69a7f8342484dc274e4e4`. These files were published with its provisional version, SHA-256 `2e7c06eca049382fcf95cab2d4dc0b252ab1cedc9db32c939d0fdd46b9193ad4`. These files hold old, already scored results. Any pass or fail field in them comes from that earlier work and is not a ruling.

| File | Bytes | SHA-256 | What it supports | How it was confirmed |
|---|---|---|---|---|
| `options_eval.json` | 38873 | `dd6d0918f5d43d0c4feeb8dec5f2a17071f907b8b03e8c7234f90917afebe6ef` | Section 9 table A, 38 values (24 h and 72 h ratios, errors, T850 floor, excluded columns). Section 4 counts them in the 72. | SHA-256 is cited in section 9; all 38 cited lines hold the cited values |
| `gate6_scores.json` | 6889 | `e53a9336a6a79b95aff802cdc6a4a977368024444ca730a7ca8b8fb850a21043` | Section 9 table A, 18 values, and table B, 38 values. Section 4 counts them in the 72 and the 46. | SHA-256 is cited in section 9; all 56 cited lines hold the cited values |
| `colweight_ps.json` | 9453 | `87f1ed0552ae7586a644c94c2e171caa65ed89dcde88d920cee5879b8f804a8e` | Section 9 table A, 16 values, and table B, 8 values. Section 4 counts them in the 72 and the 46. | SHA-256 is cited in section 9; all 24 cited lines hold the cited values |
| `tables.md` | 16952 | `283273f823c888ca010cd109e1c34f2d500e3e9f2168f47e3e2785da5cd951e3` | The three tables of section 9 (A: 72, B: 46, C: 20 rounded copies). Derived from the comparison, not an original source. | The record cites no hash for it; its whole text appears unchanged in section 9 |

**Replaced lines:** none. All four files are byte-identical to the originals.

**Reading a citation:** `options_eval.json:319` in section 9 means line 319 of that file.

**The reproduced values** are in `../old-values_substitute-grid_4-threads.json`.

**Not included:** `ADDENDUM_RULED.md` and `RULES.md`. The 72 and 46 values do not cite them, but the 20 rounded copies in table C do (addendum lines 113-116 and 171, rules line 37). Without them, table C can be checked only against the printed values that it quotes.
