"""Split column against the unsplit one, last step, over the whole column. usage: splitcmp4.py DIR"""
import os, sys, torch
L = lambda n: torch.load(f"{sys.argv[1]}/{n}", weights_only=True)
print("| Case | Density | Split | max dT, K | max dw, m/s | max drho/rho |\n|---|---|---|---|---|---|"); bad = 0
for c, name in (("M", "200/500 K jump, -80 m/s, 80 steps"), ("C", "0.95/0.05 contact at rest, 640 steps"), ("W", "smooth 200 to 500 K, stretched, -80 m/s, 80 steps")):
    for k, ref in (("k0", "today"), ("k1", "R")):
        a = L(f"{c}-{k}-nb1.pt"); B = [(f"{n} blocks", L(f"{c}-{k}-nb{n}.pt")) for n in (2, 4)]
        if k == "k1" and c != "W":
            p, q = L(f"{c}-k1-mp2-0.pt.r0"), L(f"{c}-k1-mp2-1.pt.r1"); assert not ((p["T"] != 0) & (q["T"] != 0)).any() and ((p["T"] + q["T"]) != 0).all(); B.append(("2 processes", {x: p[x] + q[x] for x in p}))
        for n, b in B:
            d = [(a["T"] - b["T"]).abs().max(), (a["w"][1] - b["w"][1]).abs().max(), ((a["w"][0] - b["w"][0]) / a["w"][0]).abs().max()]; bad += not (d[0] <= 1e-9 and d[1] <= 1e-9)
            print(f"| {name} | {ref} | {n} | {d[0]:.3g} | {d[1]:.3g} | {d[2]:.3g} |")
print("\nabove 1e-9 K or 1e-9 m/s:", bad)
