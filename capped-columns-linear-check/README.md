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
