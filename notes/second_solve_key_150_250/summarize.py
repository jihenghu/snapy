"""Tables from the JSON lines of contact_growth_clamp.py: python summarize.py FILE..."""
import json, sys
import numpy as np
R = {}
for f in sys.argv[1:]:
    for t in open(f):  # the library also prints options to stdout
        if t.startswith('{"arm"'): o = json.loads(t); R[o["dt"], o["arm"], o["seed"]] = o
for dt in sorted({k[0] for k in R}):
    print(f"== {dt:g} s"); g = {}
    for a in "abc":
        S = [R[k] for k in sorted(R) if k[:2] == (dt, a)]; g[a] = [o["growth"] for o in S]
        o = np.array([o["own_dry_residual"] for o in S])
        print(a, "steps", [o_["steps"] for o_ in S], "growth", ["%.4f" % x for x in g[a]], "mean %.4f" % np.mean(g[a]),
              "per-step [%.3g, %.3g]" % (min(q["growth_min"] for q in S), max(q["growth_max"] for q in S)),
              "drift %.1e" % max(q["rest_drift_over_amp"] for q in S), "colvar %.1e" % min(q["column_variation"] for q in S),
              "filter %.1e key2 %.1e" % (min(q["filter_dF"] for q in S), min(q["key2_dF"] for q in S)))
        print("   own run: dry>0 in %d/%d, max %.3e; residual median %.3e max %.3e, >1e-12 in %d, >1e-6 in %d" % (
            (o[..., 0] > 0).sum(), o[..., 0].size, o[..., 0].max(), np.median(o[..., 1]), o[..., 1].max(), (o[..., 1] > 1e-12).sum(), (o[..., 1] > 1e-6).sum()))
    b, c = g["b"], g["c"]; mb, mc = np.mean(b), np.mean(c); over = min(max(b), max(c)) >= max(min(b), min(c))
    v = "NO DIFFERENCE" if over or abs(mc - mb) <= .02 else "BOTH WORSE" if mc > mb and (mc - 1 >= 1.25 * (mb - 1) or (mc > 1.001 >= mb)) \
        else "BOTH BETTER" if mc < mb and mc - 1 <= .8 * (mb - 1) else "DIFFERENT, BELOW LIMIT"
    print("RULE (after void checks):", v, "ranges overlap", over, "diff %.4f excess ratio %.3f" % (mc - mb, (mc - 1) / (mb - 1)))
    p = np.concatenate([np.array(R[k]["pair_abc_dry_residual"]) for k in sorted(R) if k[0] == dt])  # state, arm, meter
    for q, n in enumerate(("dry", "residual")):
        for x, y, l in ((1, 0, "b-a"), (2, 0, "c-a"), (2, 1, "c-b")):
            e = p[:, x, q] - p[:, y, q]
            print(f"   same state {n} {l}: differ {(e != 0).sum()}/{len(e)}, max|diff| {abs(e).max():.3e}, median|diff| {np.median(abs(e)):.3e}")
