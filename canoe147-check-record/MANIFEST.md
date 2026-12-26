# Manifest: CANOE-147 old-value check, files for review

Status: ACCEPTED by Cheng's ruling of 2026-12-26 (Slack event Ev0D0D938T7T). The original C24 P64 grid is still missing and stays an open item. Section 7 of the record gives the ruling and the condition under which it is withdrawn.

| File | Bytes | SHA-256 | What it is |
|---|---|---|---|
| `canoe147-old-value-check-record.md` | 26416 | `7ea0360a0854977093073971a7b18504ca33080d91b69a7f8342484dc274e4e4` | The check record, updated on 26 December with the ruling. It replaces the provisional version (24453 bytes, SHA-256 `2e7c06eca049382fcf95cab2d4dc0b252ab1cedc9db32c939d0fdd46b9193ad4`, commit `8c1ea42bcd47909ee09c88c6d57c4faf8c7f865c`). No value changed. |
| `old-values_2026-12-22_original-grid.json` | 19844 | `2f36e3eb58c535d47e313573f030ce9276d1a38405687c9d660dd76ee4e4daa9` | The frozen scorer's output of 22 December, made with the original C24 P64 grid. Unchanged original. |
| `old-values_substitute-grid_1-thread_regenerated.json` | 20643 | `00e6a4cb754285afe0bafc31501dba5a1f5166edf835f412f26c026efae5a4d5` | The ruled scorer's one-thread output with the substitute grid. Regenerated on 24 December, because the first one-thread output was not saved. Unchanged original. |
| `old-values_substitute-grid_4-threads.json` | 20641 | `038272eeca2aa5a2a33daf7b950b524651ba8d1b4992894595daa283e2f81c71` | The ruled scorer's four-thread output with the substitute grid. Unchanged original. |
| `queue-environment-check.md` | 23705 | `ccf5c05cb49b948fb2f76f18dcce49c3075f055afc482b54f43e1b3591608e66` | OPTIONAL reading: state of the C24/C48 queue's Python environment. Three lines changed for privacy, listed below. |
| `MANIFEST.md` | given in the thread | given in the thread | This list. A file cannot hold its own hash. |

The scorer is `13ec8ee9ec9f34a4b6928207674e7873afe6cf6c9a0356a0872cc6422adfee66`; the substitute grid is `614ec90460f4374a858cebf27e13da04e3c35f08d977c77042a3f0bafdb328c3`. Neither file is included.

## Changed for privacy

Only `queue-environment-check.md` was changed. A private local folder prefix became `<WORKSPACE>`, once on each of three lines. No number, hash, tolerance or conclusion changed.

- Original: 23753 bytes, SHA-256 `c03104e4ca747b502785c337c2e220b85dad6610132de2e4b3fd8403aa59b0ed`
- Published: 23705 bytes, SHA-256 `ccf5c05cb49b948fb2f76f18dcce49c3075f055afc482b54f43e1b3591608e66`

Changed lines, as published:

Line 62:

```
touch <WORKSPACE>/venv-k274/.fridica-keep
```

Line 68:

```
bash <WORKSPACE>/canoe147/g6/scripts/queue.sh start
```

Line 74:

```
cd <WORKSPACE>/canoe147/g6/runs && tail -n 2 queue.log && grep -HE 'RESUMED at step (72633|127658) |step (74834|129859)/' c24_p64/run.log c24_p32/run.log; wc -c c24_p64/run.err c24_p32/run.err
```

## Repeat the 490-value comparison

Save this as `compare.py`, then run `python3 compare.py old-values_2026-12-22_original-grid.json <other output>.json`.

```python
import json,sys
def leaves(x,p=""):
    if isinstance(x,dict):
        for k,v in x.items(): yield from leaves(v,p+"/"+k)
    else: yield p[1:],x
a,b=(dict(leaves(json.load(open(f)))) for f in sys.argv[1:3])
d=[k for k in a if k not in b or a[k]!=b[k]]
print(len(a),"values,",len(a)-len(d),"equal,",len(d),"differ; only in the second file:",len(set(b)-set(a)))
for k in d: print(k,repr(a[k]),repr(b[k]),"abs %.3g"%abs(b[k]-a[k]),"rel %.3g"%abs((b[k]-a[k])/a[k]))
```

Expected: 490 of 490 equal for the one-thread output, and 479 equal with 11 different for the four-thread output. The script also counts extra fields that only the ruled scorer writes.
