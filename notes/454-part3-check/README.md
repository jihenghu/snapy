# Evidence for the check of the part 3 note (#454)

These are the runs behind `454-part3-note-check-c531ee86.md`, which checks `notes/454-part3-moving-contact.md` at cshsgy/snapy `f44aa670b25dae29819a8f36a92ecdce83118106` and `c531ee864af06f2386a9dcc0f59c05231e52f95c`.

**Result for line 128.** The 7.2e-9 K values (-40 m/s, 50 s, g = 0) are the -6.41e-9 K start offset plus -8.3e-10 K from an end-wall disturbance. The disturbance is at most 2.6e-9 K inside the measuring window, at the window's last layer, where its sign is opposite to the offset.

## Common setup

- Build: `bede14e9930a65ac6919b5128e00b9555191436a`, CPU, FP64, one thread, torch 2.10.0, Python 3.11. No GPU was used.
- Explicit scheme, rk3, HLLC, WENO5, closed column, 500 m layers, time step 0.3125 s, unless a row says otherwise.
- The deck is the `DECK` string in `explicit.py`, a copy of `notes/454-part3-logs/explicit.py` at `c531ee86`. The other scripts import it and change only cells, height, gravity (0) and the closure key.
- "Raw density": density from the script's own gas constant. "EOS density": density from the EOS's own temperature, which removes the start offset.
- The measuring window is the 32 middle layers, -16 to +15; layer +15 is nearest the upper wall.
- `$BUILD` is the install directory of that build. Every command was run in this directory with
  `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$BUILD`.

## Runs

Every row used build commit `bede14e9930a65ac6919b5128e00b9555191436a`. Dates are US Eastern.

| # | case | script | log file | command | build commit | result | original or rerun |
|---|---|---|---|---|---|---|---|
| 1 | **edit 4:** 0.65/0.05, -40 m/s, 50 s, raw density | `chk.py` | `contact.original.log` | `python chk.py contact` | `bede14e9` | 7.2481e-09 K | original, 2026-12-25 |
| 2 | **edit 4:** same, EOS density (offset removed) | `chk.py` | `contact.original.log` | `python chk.py contact` | `bede14e9` | 2.5778e-09 K | original, 2026-12-25 |
| 3 | **edit 4:** uniform gas 0.05, EOS density, closure on and off | `rem.py` | `rem_a.rerun.log` | `python rem.py a` | `bede14e9` | 2.58e-09 K at layer +15, on and off | rerun, 2026-12-25; same digits as the original output in `rem.original-stdout.log` |
| 4 | **edit 4:** double-height column (768 layers), 0.65/0.05 and 0.80/0.05, EOS density | `rem.py` | `rem_b.rerun.log` | `python rem.py b` | `bede14e9` | 8.53e-13 K and 1.02e-12 K (largest of steps 80, 120, 140, 160) | rerun, 2026-12-25; same digits as the original output in `rem.original-stdout.log` |
| 5 | start offset, raw density | `chk.py` | `contact.original.log` | `python chk.py contact` | `bede14e9` | -6.4140977e-09 to -6.4138703e-09 K | original, 2026-12-25 |
| 6 | start offset, EOS density | `chk.py` | `contact.original.log` | `python chk.py contact` | `bede14e9` | -1.1368684e-13 to -5.6843419e-14 K | original, 2026-12-25 |
| 7 | order test, EOS density, 192 to 1536 layers, 10 s | `chk.py` | `fixed.original.log` | `python chk.py fixed` | `bede14e9` | gain 71.5, 71.6, 71.6, 71.6; order 2.00 | original, 2026-12-25 |
| 8 | order test, raw density, 192 to 1536 layers, 10 s | `chk.py` | `raw.original.log` | `python chk.py raw` | `bede14e9` | gain 72.4, 75.2, 87.6, 165.9 | original, 2026-12-25 |
| 9 | density error ratio on/off, 768 layers of 250 m, 50 s | `r50.py` | `r50_768_50.rerun.log` | `python r50.py 768 50` | `bede14e9` | 61.4 | rerun, 2026-12-25; same digits as `r50.original-stdout.log` |
| 10 | density error ratio on/off, 1536 layers of 125 m, 50 s | `r50.py` | `r50_1536_50.rerun.log` | `python r50.py 1536 50` | `bede14e9` | 61.4 | rerun, 2026-12-25; same digits as `r50.original-stdout.log` |
| 11 | density error ratio on/off, 768 layers of 250 m, 10 s | `r50.py` | `r50_768_10.rerun.log` | `python r50.py 768 10` | `bede14e9` | 727.5 | rerun, 2026-12-25; same digits as `r50.original-stdout.log` |
| 12 | signed profiles for edit 4 | `signed.py` | `signed.log` | `python signed.py` | `bede14e9` | see below | new run, 2026-12-25; not in the original check |
| 13 | row 12 on a second, separate build | `signed.py` | `signed.second-build.log` | `python signed.py` | `bede14e9` | byte-identical to `signed.log` | new run, 2026-12-25; not in the original check |

The original runs of `rem.py` and `r50.py` printed to the screen and no log file was kept. The two `*.original-stdout.log` files are that printed output, copied from the check job's session record. It had been filtered to the result lines.

## What the signed profiles add (`signed.log`)

| contrast, -40 m/s | peak, raw density | layer | offset part | disturbance part | largest disturbance in the window |
|---|---|---|---|---|---|
| 0.65/0.05 | -7.2481e-09 K | +13 | -6.4131e-09 K | -8.3497e-10 K | +2.5778e-09 K at +15 |
| 0.80/0.05 | -7.2480e-09 K | +13 | -6.4140e-09 K | -8.3401e-10 K | +2.5772e-09 K at +15 |
| 0.90/0.05 | -7.2481e-09 K | +13 | -6.4137e-09 K | -8.3440e-10 K | +2.5773e-09 K at +15 |

The three peaks equal the committed values in `notes/454-part3-logs/xmoving.log` at `c531ee86` (7.2481e-09, 7.2480e-09, 7.2481e-09 K).

- **Shown:** the disturbance does not need the contact or the closure (row 3). It is gone, down to about 1e-12 K, when both walls are twice as far away (row 4; 1.14e-12 and 1.08e-12 K over all steps in `signed.log`). It grows towards the upper wall (profiles in `rem_a.rerun.log`).
- **Hypothesis, not tested:** how it forms and travels. The likely cause is the uniform wind starting against the closed upper wall, with a small numerical signal running ahead of the main wave. No run changed the wall type or moved only one wall.

## Edits to the files

No log line was edited. The original logs were only renamed (`contact.out` to `contact.original.log`, and likewise `raw` and `fixed`). The scripts are unchanged. The write-up has one section added at its end, "Corrections added after the check".
