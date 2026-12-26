import itertools as it
J = {}; S = (51, 52, 53)
def add(k, base, seeds=S, cts=(0, 1)):
    for s, key, c in it.product(seeds, (0, 1), cts): J.setdefault(k, []).append(f"case={k} key={key} seed={s} ct={c} {base}")
ST = "q=1.003 dz=350 dt=0.15625"
P = (("280", "330"), ("330", "280")); Q = P + (("200", "500"), ("500", "200"))
for (l, u), V, g in it.product(Q, (-80, 20), (0, -10)): add("a", f"Tl={l} Th={u} V={V} g={g}")
for y, V in it.product((".70 yh=.10", ".95 yh=.05"), (0, -0.2)): add("b", f"Tl=300 Th=300 yl={y} V={V} steps=7040")
for (l, u), g in it.product(P + (Q[3],), (0, -10)): add("c", f"Tl={l} Th={u} yl=.70 yh=.10 g={g}")
for c in ("Tl=300 Th=300", "Tl=grad", "Tl=grad yl=grad"): add("d", f"{c} V=0 steps=7040", (0,) + S, (0,))
for (l, u), g in it.product(P, (0, -10)): add("ea", f"Tl={l} Th={u} g={g} {ST} steps=160"); add("f", f"Tl={l} Th={u} g={g} nx2=32 amp=2")
for V in (0, -0.2): add("eb", f"Tl=300 Th=300 yl=.70 yh=.10 V={V} {ST} steps=7040")
add("ed", f"Tl=grad yl=grad V=0 {ST} steps=7040", (0,) + S, (0,))
for l, u in P: add("f0", f"Tl={l} Th={u} nx2=32", (0,)); add("f0", f"Tl={l} Th={u}", (0,))
for k, v in J.items(): open(f"jq/{k}.jobs", "w").write("\n".join(v) + "\n"); print(k, len(v))
