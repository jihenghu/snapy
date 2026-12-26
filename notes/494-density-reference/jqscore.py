"""Scores the runs with rule 3 (rule-3.md). usage: jqscore.py FILES..."""
import json, sys
from collections import defaultdict
R, bad = {}, 0; K = ("case", "Tl", "Th", "yl", "yh", "g", "V", "ct", "nx2")
for f in sys.argv[1:]:
    for l in open(f):
        if not l.startswith("RES"): print("NOT RUN", l.strip()[:200]); bad += 1; continue
        d = json.loads(l[4:]); R[tuple(d[k] for k in K) + (d["seed"], d["key"])] = d
def valid(d): return d["status"] == "ok" and d["done"] == int(d["steps"]) and d["init_err"] <= 1e-6 and not (d["case"] in ("a", "c", "ea") and d["near"] > 1)
def grows(d): return d["seed"] != "0" and float(d["V"]) == 0 and d["ulast"] > 2 * d["uhalf"] and d["ulast"] > 2e-4
G = defaultdict(list); n, miss, inv, tg = defaultdict(int), [], [], []
for k in list(R):
    if k[-1] == "1": G[k[:-2]].append(k[-2])
p = lambda v: " to ".join(dict.fromkeys(f"{x:.3g}" for x in (min(v), max(v))))
print("| Group | T below/above, K | Vapour | g | Wind | Closure | Key off: peak / last, K | Key on: peak / last, K | Limit on peak, K | Last u, off / on, m/s | Score |\n" + "|---" * 11 + "|")
for k in sorted(G):
    c, Tl, Th, yl, yh, g, V, ct, n2 = k; TT, JJ, LL, res = [], [], [], []
    for s in sorted(G[k]):
        t, j = R[k + (s, "0")], R[k + (s, "1")]; ok, why = True, []
        z = R.get(k[:5] + ("0",) + k[6:] + (s, "0")); 
        if c in ("a", "c", "ea", "f"):
            lim = 1.1 * z["peak"] + (.5 if c == "f" else .1); ok = j["peak"] <= lim
            if g == "0" and any(j[q] != t[q] for q in ("peak", "last", "umax", "ulast", "near", "spread")): ok = False; why.append("differs at g = 0")
        elif c in ("b", "eb"): lim = t["peak"] + .05; ok = j["peak"] <= lim and j["ulast"] <= 1.1 * t["ulast"] + 1e-5
        elif c in ("d", "ed") and s == "0": lim = 1e-5; ok = j["peak"] <= lim and j["umax"] <= 1e-6
        elif c in ("d", "ed"): lim = t["peak"] + .001; ok = j["peak"] <= lim and j["ulast"] <= 1.1 * t["ulast"] + 1e-6
        else: lim = 0; o = R[k[:8] + ("1", s, "1")]; ok = j["spread"] <= 1e-9 and abs(j["peak"] - o["peak"]) <= 1e-9
        if grows(j): ok = False; why.append("grows")
        if grows(t): tg.append(k + (s,))
        if not valid(j): ok = False; why.append("key on invalid: " + j["status"])
        if not valid(t): inv.append(k + (s,)); why.append("key off invalid: " + t["status"])
        if not valid(t): res.append("not scored: invalid with the key off and on" if not valid(j) else "not scored: key off invalid"); TT.append(t); JJ.append(j); LL.append(lim); continue
        n[c] += 1; res.append(("pass" if ok else "MISS") + (f" ({', '.join(why)})" if why else "")); TT.append(t); JJ.append(j); LL.append(lim)
        if not ok: miss.append(k + (s, f"peak {j['peak']:.4g} limit {lim:.4g} u {j['ulast']:.3g} vs {t['ulast']:.3g}"))
    q = lambda D, x: p([d[x] for d in D]); r = sorted(set(res)); T = f"{TT[0]['Tb']} to {TT[0]['Tt']}, linear" if Tl == "grad" else f"{Tl}/{Th}"; y = ".60 to .05, linear" if yl == "grad" else f"{yl}/{yh}"
    print(f"| {c}{' '+n2+' columns' if c in ('f','f0') else ''} | {T} | {y} | {g} | {V} | {'on' if ct=='1' else 'off'} | {q(TT,'peak')} / {q(TT,'last')} | {q(JJ,'peak')} / {q(JJ,'last')} | {p(LL) if c != 'f0' else 'equal to 1-D'} | {q(TT,'ulast')+' / '+q(JJ,'ulast') if c in ('b','d','eb','ed') else ''} | {'; '.join(r) if len(r) > 1 else r[0]+f' x{len(res)}'} |")
print("\nruns not done:", bad, "| comparisons:", dict(n), "total", sum(n.values()), "| misses:", len(miss), "| not scored, key off invalid:", len(inv), "| key off breaks the growth limit:", len(tg))
for x in miss: print("MISS", x)
