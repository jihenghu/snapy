"""Every refusal of density-over-reference-pressure: the deck builds with the key off; with it on the mesh is refused with that guard's own message;
with only that guard skipped (test build, SNAP_TEST_SKIP_GUARD=name) the message is gone.
usage: test_refusals.py            (the normal build: off builds, on refused)
       test_refusals.py skip       (the test build: also with the own guard skipped, one process per case)"""
import copy, importlib.util, os, subprocess, sys, tempfile, yaml, snapy
sp = importlib.util.spec_from_file_location("issue", os.environ.get("ISSUE", "issue/repro.py")); I = importlib.util.module_from_spec(sp); sp.loader.exec_module(I)
def put(path, v):
    def f(c):
        for k in path[:-1]: c = c.setdefault(k, {})
        c[path[-1]] = v
    return f
D = "dynamics"; REFCOL = {"pressure": [1.1e5, 1.e3], "temperature": [348., 348.], "height": [0., 192000.]}
CLOUD = lambda c: (c["species"].append({"name": "H2O(l)", "composition": {"H": 2, "O": 1}, "cv_R": 9., "phase": "liquid"}),
    c.__setitem__("reactions", [{"equation": "H2O <=> H2O(l)", "type": "nucleation", "rate-constant": {"formula": "h2o_ideal"}}]))
CASES = {  # guard: (text of its message, changes to the deck)
 "horizontal": ("the key belongs to vertical", []),
 "implicit": ("requires integration/implicit-scheme 0", [put(["integration", "implicit-scheme"], 1)]),
 "perturbation": ("not available with dynamics/perturbation", None),
 "perturbation-flux": ("not available with dynamics/perturbation-flux", [put([D, "anomaly"], True), put([D, "perturbation-flux"], True)]),
 "anomaly": ("not available with dynamics/anomaly", [put([D, "anomaly"], True)]),
 "float32": ("requires dynamics/precision float64", [put([D, "precision"], "float32")]),
 "conversion": ("requires dynamics/conversion-order 2", [put([D, "conversion-order"], 4)]),
 "clamp": ("requires dynamics/wb-wall-clamp true", [put([D, "wb-wall-clamp"], False)]),
 "covariance": ("not available with dynamics/x1-mass-covariance", [put([D, "x1-mass-covariance"], True)]),
 "filter": ("not available with dynamics/acoustic-filter", [put([D, "acoustic-filter"], True)]),
 "sed": ("not available with sedimentation", None),
 "eos": ("requires the ideal-moist equation of state", [put([D, "equation-of-state", "type"], "moist-mixture")]),
 "cloud": ("not available with cloud species", [CLOUD]),
 "riemann": ("requires the hllc riemann solver", [put([D, "riemann-solver", "type"], "lmars")]),
 "interp": ("requires reconstruct/vertical type weno5", [put([D, "reconstruct", "vertical", "type"], "cp5")]),
 "grid": ("requires a cartesian grid", [put(["geometry"], {"type": "spherical-polar", "bounds": {"x1min": 5e7, "x1max": 5.0192e7, "x2min": 1.52, "x2max": 1.62, "x3min": 0., "x3max": .1},
          "cells": {"nx1": 384, "nx2": 1, "nx3": 1, "nghost": 3}}), put(["boundary-condition", "external", "x2-inner"], "reflecting"), put(["boundary-condition", "external", "x2-outer"], "reflecting")]),
 "scale": ("requires reconstruct/vertical scale true", [put([D, "reconstruct", "vertical", "scale"], False)]),
 "shock": ("requires reconstruct/vertical shock true", [put([D, "reconstruct", "vertical", "shock"], False)]),
 "3d": ("requires nx3 = 1", [put(["geometry", "cells", "nx3"], 8), put(["geometry", "cells", "nx2"], 8)]),
 "scalar": ("not available with passive scalars", [put(["scalar"], {"nvar": 1, "names": ["trace"], "reconstruct": {"type": "weno5"}})]),
 "upward": ("requires grav1 <= 0", [put(["forcing", "const-gravity", "grav1"], 10.)]),
 "periodic": ("not available with periodic x1", [put(["boundary-condition", "external", "x1-inner"], "periodic"), put(["boundary-condition", "external", "x1-outer"], "periodic"), put(["distribute"], {"layout": "cubed", "backend": "gloo", "nb1": 2, "nb2": 1, "nb3": 1, "blocks_per_process": 2})]),
 "ends": ("requires reflecting x1-inner and x1-outer", [put(["boundary-condition", "external", "x1-outer"], "outflow")]),
}
CASES["sed"] = (CASES["sed"][0], [CLOUD, put(["sedimentation"], {"radius": {"H2O(l)": 1.e-5}, "density": {"H2O(l)": 1.e3}, "const-vsed": {"H2O(l)": -5.}})])
CASES["perturbation"] = (CASES["perturbation"][0], [put([D, "perturbation"], True), put([D, "reference-column"], REFCOL), put(["forcing", "const-gravity", "grav1"], -10.)])
def build(name, key):
    c = yaml.safe_load(I.DECK); c["integration"]["implicit-scheme"] = 0; c["forcing"]["const-gravity"]["grav1"] = -10.
    for f in CASES[name][1]: f(c)
    if key: c[D]["reconstruct"]["horizontal" if name == "horizontal" else "vertical"]["density-over-reference-pressure"] = True
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as f:
        yaml.safe_dump(c, f); f.flush()
        try:
            op = snapy.MeshOptions.from_yaml(f.name)
            if name == "periodic": op.blocks_per_process(2)
            snapy.Mesh(op); return "built"
        except Exception as e: return str(e).split("\n")[0][:230]
if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]: print("ONE " + build(sys.argv[2], True)); sys.exit()
    bad = 0
    for n, (msg, _) in CASES.items():
        off, on = build(n, False), build(n, True); ok = off == "built" and "density-over-reference-pressure" in on and msg in on; s = ""
        if sys.argv[1:2] == ["skip"]:
            r = subprocess.run([sys.executable, __file__, "one", n], env=dict(os.environ, SNAP_TEST_SKIP_GUARD=n), capture_output=True, text=True).stdout
            r = [l[4:] for l in r.splitlines() if l.startswith("ONE ")][-1:] or ["no output"]; s = " | own guard skipped: " + r[0]; ok &= msg not in r[0] and r[0] != "no output"
        bad += not ok; print(f"{'ok  ' if ok else 'FAIL'} {n}: key off: {off} | key on: {on}{s}", flush=True)
    print("guards", len(CASES), "bad", bad); sys.exit(bad > 0)
