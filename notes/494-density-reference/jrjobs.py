import itertools as it
J = {}; S = (61, 62, 63); S0 = (0,) + S
def add(k, base, seeds=S, cts=(0, 1)):
    for s, key, c in it.product(seeds, (0, 1), cts): J.setdefault(k, []).append(f"case={k} key={key} seed={s} ct={c} {base}")
U = "yl=.45 yh=.45"; ST = "q=1.005 dz=350 dt=0.15625"; H = (("200", "500"), ("500", "200")); N = (("220", "420"), ("420", "220"))
for g in (0, -10):
    for l, u in H: add("a", f"Tl={l} Th={u} yl=.30 yh=.30 V=-80 g={g}")
    for (l, u), V in it.product(H + N, (-80, 45)): add("a", f"Tl={l} Th={u} {U} V={V} g={g}")
    for l, u in (("260", "300"), ("300", "260")): add("a", f"Tl={l} Th={u} {U} V=-120 g={g}"); add("f", f"Tl={l} Th={u} {U} V=-80 g={g} nx2=32 amp=2")
    for l, u in (("280", "330"), ("330", "280")): add("b", f"Tl={l} Th={u} yl=.70 yh=.10 V=-80 g={g}")
    for (l, u), V in it.product((("230", "400"), ("400", "230")), (-80, 45)): add("b", f"Tl={l} Th={u} yl=.60 yh=.15 V={V} g={g}")
    for l, u in N + H[:1]: add("ea", f"Tl={l} Th={u} {U} V=-80 g={g} {ST} steps=160")
C = {"95": "Tl=300 Th=300 yl=.95 yh=.05", "85": "Tl=320 Th=320 yl=.85 yh=.15", "70": "Tl=300 Th=300 yl=.70 yh=.10"}
for c in C.values(): add("c", c + " V=0 steps=7040")
for c in ("95", "85"): add("c", C[c] + " V=-0.5 steps=7040"); add("G", C[c] + " V=0 steps=28160", cts=(0,))
for x in (f"Tl=grad Tb=150 Tt=150 {U} g=-25", f"Tl=grad Tb=150 Tt=600 {U} g=-25", f"Tl=tanh Tb=200 Tt=500 {U}", "Tl=grad Tb=500 Tt=200 yl=grad"): add("d", x + " V=0 steps=7040", S0, (0,))
for V in (0, -0.5): add("ec", C["95"] + f" V={V} {ST} steps=7040", cts=(0,))
add("ed", f"Tl=tanh Tb=200 Tt=500 {U} V=0 {ST} steps=7040", S0, (0,))
for l, u in (("260", "300"), ("300", "260")):
    for n2 in ("nx2=32", "nx2=1"): add("f0", f"Tl={l} Th={u} {U} V=-80 {n2}", (0,))
for k in range(4):
    r = f"n={192*2**k} dz={1000/2**k:g} dt={.625/2**k:g} steps={40*2**k} V=-80"
    add("S", f"Tl=sine yl=.30 yh=.30 {r}", (0,), (0,)); add("S", f"Tl=sine yl=sine {r}", (0,))
for k, v in J.items(): open(f"jr/{k}.jobs", "w").write("\n".join(v) + "\n"); print(k, len(v))
