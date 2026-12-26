"""Split column against the unsplit one: largest difference over the column at the last step. usage: splitcmp.py DIR"""
import sys, torch
L = lambda n: torch.load(f"{sys.argv[1]}/{n}.pt", weights_only=True)
print("| Case | Density reference | Blocks | max dT, K | max dw, m/s | max drho/rho |\n|---|---|---|---|---|---|")
for c, name in (("M", "280/330 K jump, -80 m/s, 80 steps"), ("C", "0.70/0.10 contact at rest, 640 steps")):
    for k, ref in (("k0", "today"), ("k1", "jump-free, mean per block"), ("fix", "jump-free, one given constant")):
        a = L(f"{c}-{k}-nb1")
        for nb in (2, 4):
            b = L(f"{c}-{k}-nb{nb}"); print(f"| {name} | {ref} | {nb} | {(a['T']-b['T']).abs().max():.3g} | {(a['w'][1]-b['w'][1]).abs().max():.3g} | {((a['w'][0]-b['w'][0])/a['w'][0]).abs().max():.3g} |")
