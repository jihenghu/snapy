"""Scores the runs with rule 4 (rule-4.md). usage: jrscore.py FILES..."""
import json, math, sys
from collections import defaultdict
R, bad = {}, 0; K = ("case", "Tl", "Th", "Tb", "Tt", "yl", "yh", "g", "V", "ct", "nx2", "n")
for f in sys.argv[1:]:
    for l in open(f):
        if not l.startswith("RES"): print("NOT RUN", l.strip()[:200]); bad += 1; continue
        d = json.loads(l[4:]); R[tuple(d[k] for k in K) + (d["seed"], d["key"])] = d
def valid(d): return d["status"] == "ok" and d["done"] == int(d["steps"]) and d["init_err"] <= 1e-6 and not (d["case"] in ("a", "b", "ea") and d["near"] > 1)
def grows(d): return d["seed"] != "0" and float(d["V"]) == 0 and d["ulast"] > 2 * d["uhalf"] and d["ulast"] > 2e-4
G = defaultdict(list); S = defaultdict(lambda: [0, 0]); miss, listed, weak = [], 0, []
for k in list(R):
    if k[-1] == "1" and k[0] != "S": G[k[:-2]].append(k[-2])
p = lambda v: " to ".join(dict.fromkeys(f"{x:.3g}" for x in (min(v), max(v))))
def score(name, ok, k, s, text):
    S[name][1] += 1; S[name][0] += ok
    if not ok: miss.append(f"MISS {name}: {k[1]}/{k[2]} Tb/Tt {k[3]}/{k[4]} vapour {k[5]}/{k[6]} g {k[7]} V {k[8]} closure {k[9]} seed {s}: {text}")
    return ok
print("| Group | T below/above, K | Vapour | g | Wind | Closure | Key off: peak / last, K | Key on: peak / last, K | Limit on peak, K | Temperature score | Last u, off / on, m/s | Last-u score |\n" + "|---" * 12 + "|")
for k in sorted(G):
    c, Tl, Th, Tb, Tt, yl, yh, g, V, ct, n2, n = k; TT, JJ, LL, a1, a2 = [], [], [], [], []
    for s in sorted(G[k]):
        t, j = R[k + (s, "0")], R[k + (s, "1")]; z = R.get(k[:7] + ("0",) + k[8:] + (s, "0")); TT.append(t); JJ.append(j); lu = None
        if c in ("a", "b", "ea", "f"):
            lim = 1.1 * z["peak"] + (.5 if c == "f" else .1); ok = j["peak"] <= lim and not (g == "0" and any(j[q] != t[q] for q in ("peak", "last", "umax", "ulast", "near", "spread")))
        elif c in ("c", "ec", "G"): lim = t["peak"] + .05; ok = j["peak"] <= lim; lu = c != "G" and j["ulast"] <= 1.1 * t["ulast"] + 1e-5 and not grows(j)
        elif c in ("d", "ed") and s == "0": lim = 1e-5; ok = j["peak"] <= lim and j["umax"] <= 1e-6
        elif c in ("d", "ed"): lim = t["peak"] + .001; ok = j["peak"] <= lim; lu = j["ulast"] <= 1.1 * t["ulast"] + 1e-6 and not grows(j)
        else: lim = 0; o = R[k[:10] + ("1", n, s, "1")]; ok = j["spread"] <= 1e-9 and abs(j["peak"] - o["peak"]) <= 1e-9
        LL.append(lim); m = c + (" rest" if c in ("c", "ec") and V == "0" else " drift" if c in ("c", "ec") else "")
        if not valid(t): listed += 1; a1.append("not scored, key off invalid"); continue
        ok = ok and valid(j)
        if c == "G":
            U = lambda d, i: d["uq"][i]; q = U(j, 3) <= 1.1 * U(j, 1) and U(j, 3) <= 1.1 * U(t, 3) + 1e-5; a1.append(score("G temperature", ok, k, s, f"peak {j['peak']:.4g} limit {lim:.4g}"))
            a2.append(score("G growth", q, k, s, f"U2 {U(j,1):.3g} U4 {U(j,3):.3g}, key off U2 {U(t,1):.3g} U4 {U(t,3):.3g}")); weak += [k + (s,)] if U(t, 3) > 1.1 * U(t, 1) else []; continue
        a1.append(score(m + " temperature", ok, k, s, f"peak {j['peak']:.4g} last {j['last']:.4g} limit {lim:.4g} {j['status']}; key off {t['peak']:.4g} / {t['last']:.4g}"))
        if lu is not None: a2.append(score(m + " last u", lu, k, s, f"last u {j['ulast']:.3g}, key off {t['ulast']:.3g}, half time {j['uhalf']:.3g}" + (" grows" if grows(j) else ""))); weak += [k + (s,)] if grows(t) else []
    q = lambda D, x: p([d[x] for d in D]); w = lambda A: "" if not A else ("pass" if all(x is True for x in A) else A[0] if isinstance(A[0], str) else f"**{A.count(False)} MISS**, {A.count(True)} pass") + f" x{len(A)}"
    T = "300 +- 30, wave" if Tl == "sine" else f"{Tb} to {Tt}, {'linear' if Tl == 'grad' else '4 km step'}" if Tl in ("grad", "tanh") else f"{Tl}/{Th}"; y = ".60 to .05, linear" if yl == "grad" else f"{yl}/{yh}"
    us = "" if not a2 else (f"last quarter {p([d['uq'][3] for d in TT])} / {p([d['uq'][3] for d in JJ])}; second quarter on {p([d['uq'][1] for d in JJ])}" if c == "G" else f"{q(TT,'ulast')} / {q(JJ,'ulast')}")
    print(f"| {c}{' '+n2+' columns' if c in ('f','f0') else ''} | {T} | {y} | {g} | {V} | {'on' if ct == '1' else 'off'} | {q(TT,'peak')} / {q(TT,'last')} | {q(JJ,'peak')} / {q(JJ,'last')} | {p(LL) if c != 'f0' else 'equal to 1-D'} | {w(a1)} | {us} | {w(a2)} |")
W = defaultdict(dict)
for k, d in R.items():
    if d["case"] == "S": W[(d["yl"], d["ct"])][(d["key"], int(d["n"]))] = d
print("\n## S, smooth wave: mean error, order from the finest two, order fitted over four\n\n| Vapour | Closure | Quantity | Density | 192 | 384 | 768 | 1536 layers | Largest error at 1536 | Order, finest two | Order, fitted | Score |\n" + "|---" * 12 + "|")
def fit(e): x = range(len(e)); y = [-math.log2(v) for v in e]; mx, my = sum(x) / len(e), sum(y) / len(e); return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
for (y, ct), D in sorted(W.items()):
    if len(D) < 8: print("S incomplete", y, ct, len(D)); bad += 8 - len(D); continue
    for q in ("T", "rho"):
        E = {k: [D[(k, n)][q + "_l1"] for n in (192, 384, 768, 1536)] for k in "01"}; o = {k: (math.log2(E[k][2] / E[k][3]), fit(E[k])) for k in "01"}
        ok1 = all(o["1"][i] >= o["0"][i] - .1 for i in (0, 1)); ok2 = all(b <= 1.2 * a for a, b in zip(E["0"], E["1"])); kk = ("S", "wave", "", "", "", y, "", "-10", "-80", ct)
        score("S order", ok1, kk, 0, f"{q} order on {o['1'][0]:.3f}, {o['1'][1]:.3f}, off {o['0'][0]:.3f}, {o['0'][1]:.3f}"); score("S size", ok2, kk, 0, f"{q} ratio " + ", ".join(f"{b/a:.3g}" for a, b in zip(E["0"], E["1"])))
        for k in "01": print(f"| {'.30' if y == '.30' else '.30 +- .10'} | {'on' if ct == '1' else 'off'} | {'T, K' if q == 'T' else 'density, kg/m3'} | {'today' if k == '0' else 'R'} | " + " | ".join(f"{v:.3g}" for v in E[k]) + f" | {D[(k,1536)][q+'_max']:.3g} | {o[k][0]:.2f} | {o[k][1]:.2f} | {'' if k == '0' else ('order pass' if ok1 else '**order MISS**') + (', size pass' if ok2 else ', **size MISS**')} |")
print("\n## Totals\n\n| Score | Met | Of |\n|---|---|---|"); [print(f"| {k} | {a} | {b} |") for k, (a, b) in sorted(S.items())]
print(f"| **all** | {sum(a for a, _ in S.values())} | {sum(b for _, b in S.values())} |\n\nruns not done: {bad}; comparisons not scored (key off invalid): {listed}; key off itself breaks a growth limit: {len(weak)}\n")
for x in miss: print("- " + x)
for x in weak: print("- key off breaks the growth limit:", x)
