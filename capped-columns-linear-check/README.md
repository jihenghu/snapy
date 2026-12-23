# Linear check on the 567 real capped Jupiter columns (day 6)

Offline linear algebra only; nothing here runs snapy. Scratch material, not meant for merging.

## Input

Put three files from cshsgy/snapy at `602434cd41a4a49b5de353f226953b026d2afe63`, `figs/advlim/column/`, in `data/`:
`day6_capped_profiles.npz`, `day6_capped_index.json`, `day6_start.json`.

## Scripts (run from this folder; needs numpy and scipy)

| File | Purpose |
|---|---|
| `run.py` | Main scan: `python run.py corner.jsonl 28 corner` (28 processes, about 17 minutes) |
| `run2.py` | Follow-ups: `python run2.py near.jsonl 28 near`, then `own.jsonl 28 own`, `long.jsonl 28 long` |
| `longchk.py` | Long waves: `fine` (finer wavelengths, storage path, mean column) and `own` (own cell shape; writes `ownlong.json`) |
| `locate.py` | Cube panel, cell indices, distance to panel edge and corner |
| `mk.py` | Tables and text of the original report, from `corner.jsonl` and `long.jsonl` |
| `ana.py`, `longana.py`, `slow.py` | Summaries, and the periods of the slow modes |
| `check.py`, `ctl.py` | Input checks, and controls against earlier constructed columns |
| `cap.py`, `fast.py`, `jcol.py`, `g_col.py`, `rc_*.py` | The one-step matrix and column set-up. Some helpers in `g_col.py` and `jcol.py` need files that are not included; the scripts above do not use them |
| `percolumn.csv` | Per-column rates at 2-6 cells |

Finished columns are saved line by line and skipped on restart.

## 200 random columns outside the 0.5e-5 set

`random200.py` runs the same model on the seed-20261223 sample. Extra inputs for `data/`, both from cshsgy/snapy:

- release `a12-day6-columns-20261223`: `day6_all13824_profiles.npz`, sha256 `8fccadc6fd55f1085a994e83b6de2b29c381f9f99eb2d6cac14eb215b36562b0` (checked by the script)
- `figs/advlim/column/` at `877e93c91d6f3b3e474c6c8af17c020eeb34a08e`: `day6_all13824_index.csv` (blob `fe4304cc4a19ebea7348ece820f24450b5fa2ecd`)
- `figs/advlim/column/` at `ffefab57902ff2fc1950a6723fe8a84d44e816b2`: `day6_random200_thr05_profiles.npz` (blob `b729185c58a31d9bbb77addfe3d0bd447faf9947`), `day6_random200_thr05_index.json` (blob `285e7bf7759bfdb477a9c82f1b5a0e4b6f9f3c31`)

Commands: `python random200.py r200_corner.jsonl 14 corner`, then the same with `own` and `near`; `ref` reruns three of the 567 as a control. `python ana200.py r200_corner.jsonl percolumn200.csv` gives the counts and the per-column table.

`follow200.py`, `cmp200.py` (against `long.jsonl` of the 567) and `resid200.py` (residual and 2x levels for the fastest column) give the remaining numbers. Outputs: `counts200.txt`, `follow200.txt`, `cmp200.txt`, `resid200.txt`, `percolumn200.csv`.
