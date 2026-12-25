"""Scores the runs with rule 2 (RULE-494-jump-free-reference.md). usage: jfscore.py FILES..."""
import json, sys
from collections import defaultdict
R = {}; bad = 0
K = ("case", "Tl", "Th", "yl", "yh", "g", "V", "steps", "scheme", "ct")
for f in sys.argv[1:]:
    for l in open(f):
        if not l.startswith("RES"): print("NOT RUN", l.strip()[:200]); bad += 1; continue
        d = json.loads(l[4:]); R[tuple(d[k] for k in K) + (d["seed"], d["wb"])] = d
def valid(d): return d["status"] == "ok" and d["done"] == int(d["steps"]) and d["init_err"] <= 1e-6 and not (d["case"] in "abef" and d["near"] > 1)
G = defaultdict(list)
for k, d in R.items():
    if k[-1] == "5": G[k[:-2]].append(k[-2])
cause, miss, n = [], defaultdict(list), defaultdict(int)
p = lambda v: "/".join(sorted({f"{x:.3g}" for x in (min(v), max(v))}, key=float)).replace("/", " to ")
print("| Group | T below/above, K | Vapour | g | Wind | Closure | Today: peak / last, K | Jump-free: peak / last, K | Limit on peak, K | Last u, today / jump-free, m/s | Score |\n|---|---|---|---|---|---|---|---|---|---|---|")
for k in sorted(G, key=lambda k: (k[0], k[1] == "grad", k[1:])):
    c, Tl, Th, yl, yh, g, V, steps, sch, ct = k; res = []; TT, JJ, LL = [], [], []
    for s in sorted(G[k]):
        t, j = R[k + (s, "0")], R[k + (s, "5")]; ok, why = True, ""
        if not valid(t): why = "T invalid"
        z = R.get(k[:5] + ("0",) + k[6:] + (s, "0"))
        if c in "abe": lim = 1.1 * z["peak"] + .1; ok = j["peak"] <= lim
        elif c == "f": lim = .01; ok = max(j["peak"], t["peak"]) <= lim
        elif c == "c": lim = t["peak"] + .05; ok = j["peak"] <= lim and j["ulast"] <= 1.1 * t["ulast"] + 1e-5
        elif c == "d" and float(V): lim = t["peak"] + .01; ok = j["peak"] <= lim
        elif c == "d" and s == "0": lim = 1e-5; ok = j["peak"] <= lim and j["umax"] <= 1e-6
        elif c == "d": lim = t["peak"] + .001; ok = j["peak"] <= lim and j["ulast"] <= 1.1 * t["ulast"] + 1e-6
        else: lim = t["peak"] + .05; ok = j["peak"] <= lim and (float(V) != 0 or j["growth"] <= 1.001)
        if not valid(j): ok = False; why += " J invalid: " + j["status"] + f" at {j['done']}"
        if c in "ab" and g != "0" and t["peak"] - z["peak"] >= 1: cause.append((ok, (j["peak"] - z["peak"]) / (t["peak"] - z["peak"])))
        n[c] += 1; res.append(("pass" if ok else "MISS") + (f" ({why.strip()})" if why else "") + (f" growth {t['growth']:.4f} / {j['growth']:.4f}" if c == "g" else ""))
        if not ok: miss[c].append(k + (s,))
        TT.append(t); JJ.append(j); LL.append(lim)
    col = lambda D, q: p([d[q] for d in D]); r = sorted(set(res)); 
    print(f"| {c} | {'400 to 250, linear' if Tl == 'grad' else Tl + '/' + Th} | {yl}/{yh} | {g} | {V} | {'on' if ct == '1' else 'off'} | {col(TT,'peak')} / {col(TT,'last')} | {col(JJ,'peak')} / {col(JJ,'last')} | {p(LL)} | {col(TT,'ulast') + ' / ' + col(JJ,'ulast') if c in 'cdg' else ''} | {'; '.join(r) if len(r) > 1 else r[0] + f' x{len(res)}'} |")
print("\nruns not done:", bad, " pairs:", dict(n), " misses:", {k: len(v) for k, v in miss.items()})
if cause: print("CAUSE cases", len(cause), "J meets limit in", sum(o for o, _ in cause), "largest share of the excess left", max(x for _, x in cause))
for v in miss.values():
    for x in v: print("MISS", x)
