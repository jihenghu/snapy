# Rules files cited by the 20 rounded copies

The check record was accepted by Cheng's ruling of 2026-12-26 (Slack event Ev0D0D938T7T) and is now SHA-256 `7ea0360a0854977093073971a7b18504ca33080d91b69a7f8342484dc274e4e4`. These files were published with its provisional version, SHA-256 `2e7c06eca049382fcf95cab2d4dc0b252ab1cedc9db32c939d0fdd46b9193ad4`. The 20 rounded copies are table C of its section 9.

| File | Bytes | SHA-256 | What it is | How the version was confirmed |
|---|---|---|---|---|
| `ADDENDUM_RULED.md` | 14687 | `b70ee885ecc841506c83bf443f1542950651becc41b61e29da346e5b59a3d1e7` | The ruled addendum to the gate-6 rules, 22 December 2026 | The record gives this SHA-256 in section 5 |
| `RULES.md` | 6360 | `dc1ca59dfc8b2e935e696903024c4db0f118a971d1162064c34bf14d2b8f922b` | The frozen rules that the addendum supplements | The record gives no hash. The addendum gives this SHA-256 on line 5 |

**Redactions:** none. Both files are byte-identical to the originals.

## The 20 rounded copies

**20 of 20 agree.** "Agrees" means that the full value, rounded to the digits written in the source, equals the source. The record lines in the first column are those of the provisional version; in the current one, add 16. Full values and their line numbers are from `../old-values_substitute-grid_4-threads.json`.

| Record line | Quantity | As written in the source | Source | Full value | Line of full value | Agrees |
|---|---|---|---|---|---|---|
| 250 | p64 ps_cw own order max | 2.14 | `ADDENDUM_RULED.md:171` | 2.1356300972031996 | 589 | yes |
| 251 | p64 ps_cw own order rms | 1.82 | `ADDENDUM_RULED.md:171` | 1.8165261920510418 | 590 | yes |
| 252 | p64 T850 own order max | 0.96 | `ADDENDUM_RULED.md:171` | 0.9557842097228395 | 608 | yes |
| 253 | p64 T850 own order rms | 1.32 | `ADDENDUM_RULED.md:171` | 1.3177802576146742 | 609 | yes |
| 254 | p64 u850 own order max | 1.24 | `ADDENDUM_RULED.md:171` | 1.2447230306413972 | 627 | yes |
| 255 | p64 u850 own order rms | 0.81 | `ADDENDUM_RULED.md:171` | 0.8110439813801741 | 628 | yes |
| 256 | p64 v850 own order max | 2.08 | `ADDENDUM_RULED.md:171` | 2.0843745217619563 | 646 | yes |
| 257 | p64 v850 own order rms | 1.52 | `ADDENDUM_RULED.md:171` | 1.5216118644996115 | 647 | yes |
| 258 | p64 ps_cell own order max | -0.17 | `ADDENDUM_RULED.md:171` | -0.17396669376180313 | 665 | yes |
| 259 | p64 ps_cell own order rms | -0.48 | `ADDENDUM_RULED.md:171` | -0.48461463479822314 | 666 | yes |
| 260 | C96 gap ps_cw max | 552 | `ADDENDUM_RULED.md:113` | 551.9046422937827 | 688 | yes |
| 261 | C96 gap ps_cw rms | 169 | `ADDENDUM_RULED.md:113` | 168.8073463912559 | 689 | yes |
| 262 | C96 gap T850 max | 1.24 | `ADDENDUM_RULED.md:114` | 1.2421416224364918 | 713 | yes |
| 263 | C96 gap T850 rms | 0.443 | `ADDENDUM_RULED.md:114` | 0.4425646461032019 | 714 | yes |
| 264 | C96 gap u850 max | 3.52 | `ADDENDUM_RULED.md:115` | 3.522904914139332 | 738 | yes |
| 265 | C96 gap u850 rms | 0.99 | `ADDENDUM_RULED.md:115` | 0.9918159290513582 | 739 | yes |
| 266 | C96 gap v850 max | 3.20 | `ADDENDUM_RULED.md:116` | 3.2002214337567945 | 763 | yes |
| 267 | C96 gap v850 rms | 1.02 | `ADDENDUM_RULED.md:116` | 1.016959247300774 | 764 | yes |
| 268 | C48 024h T850 floor (K) | 8.967370964794e-5 | `RULES.md:37` | 8.967370964794199e-05 | 95 | yes |
| 269 | C48 072h T850 floor (K) | 1.073613320678e-4 | `RULES.md:37` | 0.0001073613320678161 | 475 | yes |

The two T850 floors are written as `8.967370964794e-5` and `1.073613320678e-4` in `RULES.md`. The record prints them with two-digit exponents (`e-05` and `e-04`), which are the same numbers.

The "C96 gap" values are in the column "Old C96 gap (before #439)" of the addendum's table.
