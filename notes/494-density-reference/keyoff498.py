"""#498: key off against main, bit for bit. usage: keyoff498.py MAIN PR OUT [device] [parallel runs]
MAIN and PR: folders from `pip install --no-build-isolation --no-deps --target DIR .` in the two trees. OUT: folder for the saved arrays.
Each of the ten runs is made twice with MAIN and once with PR. "main repeats" says whether two runs of main are equal; where they are not, a difference
between main and the PR proves nothing. Run on the CPU only so far; cuda:0 has NOT been run."""
import os, subprocess, sys, torch
from concurrent.futures import ThreadPoolExecutor
RUNS = """seed=64 Tl=200 Th=500 yl=.45 yh=.45 V=-80
seed=64 Tl=230 Th=400 yl=.60 yh=.15 V=45
seed=64 Tl=300 Th=300 yl=.95 yh=.05 V=-0.5 steps=300
seed=64 Tl=tanh Tb=200 Tt=500 V=0 q=1.005 dz=350 dt=0.15625 steps=200
seed=64 Tl=260 Th=300 nx2=32 amp=2
seed=64 Tl=200 Th=500 V=-80 nb1=4
seed=64 Tl=260 Th=300 nx2=32 amp=2 nb2=2
seed=64 Tl=220 Th=420 V=-80 scheme=1 dt=1.25 steps=20
seed=64 Tl=300 Th=300 yl=.70 yh=.10 V=0 scheme=1 dt=27.5 n=48 steps=20
seed=64 Tl=220 Th=420 V=-80 scheme=9 dt=1.25 steps=20""".splitlines()
main, pr, out = map(os.path.abspath, sys.argv[1:4]); device = sys.argv[4] if len(sys.argv) > 4 else "cpu"; par = int(sys.argv[5]) if len(sys.argv) > 5 else 1
here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True)
def one(job):
    i, tag, folder = job; f = f"{out}/{i}-{tag}.pt"
    if os.path.exists(f): os.remove(f)
    env = dict(os.environ, PYTHONPATH=folder, ISSUE=f"{here}/issue_repro.py")
    r = subprocess.run([sys.executable, f"{here}/jr.py", f"save={f}", f"device={device}", *RUNS[i - 1].split()], env=env, capture_output=True, text=True)
    res = [l for l in r.stdout.splitlines() if l.startswith("RES ")]
    ok = r.returncode == 0 and res and '"status": "ok"' in res[0] and f'"build": "{os.path.basename(folder)}"' in res[0]
    return None if ok else f"run {i} {tag}: {(res or [r.stderr[-400:]])[0]}"
jobs = [(i, *t) for i in range(1, len(RUNS) + 1) for t in (("main", main), ("main2", main), ("pr", pr))]
with ThreadPoolExecutor(par) as ex: errors = [e for e in ex.map(one, jobs) if e]
print("\n".join(errors)); load = lambda i, t: torch.load(f"{out}/{i}-{t}.pt", weights_only=True); differ = 0
for i in range(1, len(RUNS) + 1):
    try: a, b, c = (load(i, t) for t in ("main", "main2", "pr"))
    except FileNotFoundError: differ += 1; print(f"{i:2d} not complete"); continue
    eq = lambda x, y: all(torch.equal(x[k], y[k]) and bool(torch.isfinite(x[k]).all()) for k in x); gap = lambda x, y: float((x["T"] - y["T"]).abs().max())
    differ += not eq(a, c); print(f"{i:2d} main repeats: {eq(a, b)} ({gap(a, b):.3g} K) | PR equals main: {eq(a, c)} ({gap(a, c):.3g} K) | {RUNS[i - 1]}")
print(f"device {device}: {len(RUNS) - differ} of {len(RUNS)} equal to main"); sys.exit(1 if differ or errors else 0)
