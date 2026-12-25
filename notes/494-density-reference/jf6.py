"""Exploratory table for the temperature-free reference (SNAP_DIAG_WB=6) beside today's (0) and the jump-free one (5), same limits as rule 2.
usage: jf6.py FILES..."""
import json, sys
K = ("case", "Tl", "Th", "yl", "yh", "g", "V", "steps", "ct", "seed"); R = {}
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith("RES"): d = json.loads(l[4:]); R[tuple(d[k] for k in K) + (d["wb"],)] = d
        else: print("NOT RUN", l.strip()[:200])
print("| Group | T below/above, K | Vapour | g | Wind | Closure | Seed | Today | Jump-free | Temperature-free | Limit | Growth today / jump-free / temperature-free | Within limits |\n|" + "---|" * 13)
def lim(k, t):
    c = k[0]; z = R.get(k[:5] + ("0",) + k[6:] + ("0",))
    if c in "abe": return 1.1 * z["peak"] + .1
    return {"f": .01, "c": t["peak"] + .05, "g": t["peak"] + .05}.get(c, t["peak"] + (.01 if float(k[6]) else .001) if c == "d" else float("nan"))
sh = lambda d: "not run" if d is None else f"{d['peak']:.3g} / {d['last']:.3g}" + ("" if d["status"] == "ok" else f" stopped after {d['done']}")
gr = lambda d: "-" if d is None or d["growth"] is None else f"{d['growth']:.3f}"
bad = tot = 0
for k in sorted(k[:-1] for k in R if k[-1] == "6"):
    t, j, x = (R.get(k + (w,)) for w in "056"); L = lim(k, t); u = ""
    ok = x["status"] == "ok" and x["peak"] <= L
    if k[0] in "cd" and k[6] == "0": ok &= x["ulast"] <= 1.1 * t["ulast"] + (1e-5 if k[0] == "c" else 1e-6)
    if k[0] == "d" and k[-1] == "0": ok = x["peak"] <= 1e-5 and x["umax"] <= 1e-6
    if k[0] == "g" and k[6] == "0": ok &= x["growth"] <= 1.001
    s = "no limit" if k[0] == "x" else "yes" if ok else "NO"; tot += k[0] != "x"; bad += s == "NO"
    print(f"| {k[0]} | {k[1]}/{k[2]} | {k[3]}/{k[4]} | {k[5]} | {k[6]} | {'on' if k[8]=='1' else 'off'} | {k[9]} | {sh(t)} | {sh(j)} | {sh(x)} | {L:.3g} | {' / '.join(gr(d) for d in (t, j, x)) if k[0] in 'gx' else ''} | {s} |")
print("\ncases", tot, "outside limits", bad)
