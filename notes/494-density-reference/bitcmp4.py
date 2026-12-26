import sys, torch
n = bad = 0
for i in range(1, 10):
    a, b = (torch.load(f"bit4/{i}-{x}.pt", weights_only=True) for x in sys.argv[1:3]); same = all(torch.equal(a[k], b[k]) and torch.isfinite(a[k]).all() for k in a)
    n += 1; bad += not same; print("BIT case", i, "equal" if same else "DIFFERENT")
print("BIT cases", n, "different", bad)
