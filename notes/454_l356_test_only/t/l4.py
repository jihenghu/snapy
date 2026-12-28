"""L4 (PART2.md line 761 at 3ab83656): total mass, each gas and the energy E + P of L3's runs, conserved to 1e-12 relative.
DRAFT. It takes no step and reads only the totals saved with L3's runs. Two points are PROPOSED (below).
Rule: prototype-plan-454-v2.md line 185 at 39c05b7cd4747c194a9dac243560a18c051fac01
(early stop: the same line at 5878d5f890c96599b7507dfb0ba9be622e97ca8a) and the
part "L4." of CRITERIA.md at afc479f9d9c53c9883cbec0d181b0727db47c156.
usage: python l4.py --judge L3_N L3_T --agreed MESSAGES
exit: 0 passed; 1 missed, stopped early or marked; 3 refused; 4 incomplete"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

from l3 import CASES
from ltest import BUILDS, LIBS, MARK, ROW, TOTALS, refuse

# ---- the rule, from the agreed text
LIMIT = 1.0e-12  # abs(Q_k - Q_0) / abs(Q_0) after every accepted step k; Q_0 is the start state of the same run
QUANTITIES = {"total mass": ["mass"], "H2": ["H2"], "He": ["He"], "H2O": ["H2O"], "E + P": ["energy", "P_potential", "P_slope"]}
STEPS = 40  # PART2.md line 760

# ---- PROPOSED (1), not yet agreed: a run with a floor in an accepted step is marked and does not pass, except a run in which only
# the floors named here acted. Set MARKED_FAILS to False to print the mark only.
MARKED_FAILS = True
ROUND_OFF = {"species_roundoff"}
# ---- PROPOSED (2), not yet agreed: the builds that decide (N: limit on). The other build is printed for information.
SCORED = "N"

# ---- what the results must be: L3's files at jihenghu/snapy 51262352d4e4e4bc5b4c4409e92256f066291e05
PLAN = "15c78f89052a78c84d90d3f2ad780c40e9d89b96"  # the plan the runs were made with
SCRIPTS = {  # at b6e9e68683d8c6f424ac1b4ed3a428efcdfbedd1
    "ltest.py": "522714e7deab701ca1773929948a58336d7cf1818bb8e2cb891f75e58863e84b",
    "l3.py": "4808d788e97900eba5c7990ef925de4ed28711f213e4ff448d29ef217b2a3b08",
    "l5.py": "10af602c5d5d06061dfed58616202929aa40322fb6cba2214bbb4f1bf7befd09",
    "l6.py": "35e314cbb3b11e3c28227a6ce98871d9f0f5a327888c9c4383b1c119ea8ad69c",
    "CRITERIA.md": "d579c481cab0d3617de6df6b448e665624d591816b42d395bdb160d904382988",
}
RESULTS = {  # SHA256SUMS of that commit
    "N": {"meta.json": "43da40975e60fc5929d3c39d61faf7c9bdc0cfdde7fa85468ac4f1928b8ca07f",
          "runs.jsonl": "9f2fd77876dbc5a1d267b977f2ba6f7ed3ba4cd8dec51bc4d633ab11b2dcacff"},
    "T": {"meta.json": "e0fba0672adf0c303f71b448c3572a102c6f3f8894bd5e3ae8e82caa6b5750b0",
          "runs.jsonl": "eb015a0d7643a4371fbef506d45af9d6e9863fe5c2f2255a1ec286f7fbb39b80"},
}
# The runs carry CRITERIA.md of b6e9e686, whose L4 text was not yet agreed. The agreed text came later, in a text-only commit. So the
# runs must carry the old hash (SCRIPTS), and the file beside this script must be the agreed text that this script follows:
CRITERIA_NOW = "9294e4e43c54acb4067458109551daf0673bae38b8aebfa2ef5bfd16f923b0e7"  # at afc479f9d9c53c9883cbec0d181b0727db47c156
FLOORS = ["nan", "density", "temperature", "species", "species_roundoff", "w_density", "w_pressure", "w_species", "forcing", "dry_clamp",
          "face_density", "face_pressure", "face_species", "species_clamp"]  # src/eos/ef_status.hpp, floor_name() at f3ced0af


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def load(d):
    """One result directory: (build, {case: record}). Refuses anything but L3's published files."""
    meta = json.load(open(os.path.join(d, "meta.json")))
    b = meta["build"]
    if meta["test"] != "L3" or meta["mark"] != MARK or meta["commit"] != BUILDS[b] or meta["libraries_sha256"] != LIBS[b]:
        refuse(f"{d}: not a result of L3 with a known build")
    if meta["script_sha256"] != SCRIPTS:
        refuse(f"{d}: made with other scripts or another CRITERIA.md: " + ", ".join(k for k in {**SCRIPTS, **meta["script_sha256"]} if SCRIPTS.get(k) != meta["script_sha256"].get(k)))
    if meta["plan"].partition(":")[0] != PLAN:
        refuse(f"{d}: made with plan {meta['plan'].partition(':')[0]}, not {PLAN}")
    if meta["totals_row"] != TOTALS or meta["row"] != ROW:
        refuse(f"{d}: other columns than this script reads")
    runs = {}
    for r in map(json.loads, open(os.path.join(d, "runs.jsonl"))):
        if r["case"] in runs or r["case"] not in CASES:
            refuse(f"{d}: {r['case']} is there twice or is not a case of L3")
        runs[r["case"]] = r
    for name, want in RESULTS[b].items():
        if sha(os.path.join(d, name)) != want:
            refuse(f"{d}/{name}: not the published file")
    return b, runs


def accepted(name, r):
    """Number of accepted steps, from how the run ended. The saved totals must be the start (step 0) and exactly these steps."""
    if r["mark"] != MARK or r["steps_asked"] != STEPS or r["dt"] != CASES[name]["dt"]:
        refuse(f"{name}: not the planned run")
    if r["ended"] == "all steps taken":
        n = STEPS
    else:
        at = re.match(r"(?:rejected|non-finite value|error) at step (\d+)\b", r["ended"])
        n = int(at[1]) - 1 if at else refuse(f"{name}: unknown end: {r['ended']}")
    if [q[0] for q in r["totals"]] != list(range(n + 1)):
        refuse(f"{name}: the saved steps are not 0 to {n}")
    if any(len(q) != len(TOTALS) or not all(map(number, q)) for q in r["totals"]):
        refuse(f"{name}: a saved total is missing or not finite")
    return n


def floors(name, r):
    """{floor: cells} over the accepted steps. The two places that record a floor must agree on the steps."""
    if [q["step"] for q in r["floor_log"]] != [int(q[ROW.index("step")]) for q in r["rows"] if q[ROW.index("floors_all")] and not q[ROW.index("redo")]]:
        refuse(f"{name}: the floor record and the table of steps disagree")
    out = {}
    for q in r["floor_log"]:
        for stage in q["counts"]:
            if len(stage) != len(FLOORS):
                refuse(f"{name}: unknown floor columns")
            for f, x in zip(FLOORS, stage):
                if x:
                    out[f] = out.get(f, 0) + x
    return out


def drifts(name, r):
    """{quantity: (largest relative difference from the start, its step)} over all accepted steps; None without an accepted step."""
    value = lambda q, parts: sum(q[TOTALS.index(p)] for p in parts)
    out = {}
    for k, parts in QUANTITIES.items():
        start = value(r["totals"][0], parts)
        if start == 0:
            refuse(f"{name}: {k} starts at zero, and the rule has no divisor for that")
        out[k] = max(((abs(value(q, parts) - start) / abs(start), q[0]) for q in r["totals"][1:]), key=lambda x: x[0], default=None)
    return out


def judge(got):
    gap = [(b, c) for b in BUILDS for c in CASES if c not in got.get(b, {})]
    if gap:
        print(f"INCOMPLETE: {len(gap)} runs missing, first {gap[0]}")
        return 4
    verdict = {}
    for b in BUILDS:
        print(f"-- limit {'on (N)' if b == 'N' else 'off (T, TEST ONLY)'}: " + ("scored" if b in SCORED else "for information, not scored") + " [PROPOSED 2]")
        for c in CASES:
            r = got[b][c]
            n, acted, found = accepted(c, r), floors(c, r), drifts(c, r)
            over = [k for k, x in found.items() if x and not x[0] <= LIMIT]
            marked = bool(set(acted) - ROUND_OFF)
            why = (["missed: " + ", ".join(over)] if over else []) + ([f"stopped early after {n} of {STEPS} steps"] if n < STEPS else []) + (["marked [PROPOSED 1]"] if marked else [])
            print(f"{c}, {b}: {'; '.join(why) or ('pass' if b in SCORED else 'within the limit')} ({r['ended']})")
            for k, x in found.items():
                print(f"  {k}: " + (f"largest relative difference {x[0]:.6e} at step {x[1]}, limit {LIMIT:g}: {'OVER' if k in over else 'within'}" if x else "no accepted step to compare"))
            if acted:
                print("  floors in accepted steps [PROPOSED 1]: " + ", ".join(f"{f} {x}" for f, x in acted.items()) + ("" if marked else ": round-off repairs only, not marked"))
            if b in SCORED:
                verdict[c] = not over and n == STEPS and not (marked and MARKED_FAILS)
    bad = [c for c, ok in verdict.items() if not ok]
    print(f"L4: {'NOT PASSED: ' + ', '.join(bad) if bad else 'PASSED'}; {len(verdict) - len(bad)} of {len(verdict)} scored runs pass")
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--judge", nargs="+", metavar="DIR", required=True, help="L3's result directories, N and T")
    p.add_argument("--agreed", metavar="MESSAGES", help="the messages in which Sihe and Xinyue agree to this script and its two PROPOSED points")
    a = p.parse_args(argv)
    print(f"L4, DRAFT: {MARK}")
    if not a.agreed:
        refuse("--agreed is needed: Sihe and Xinyue read this script before it reads any result")
    if sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), "CRITERIA.md")) != CRITERIA_NOW:
        refuse("the CRITERIA.md beside this script is not the agreed text it follows")
    print(f"agreed: {a.agreed}")
    try:
        got = {}
        for d in a.judge:
            b, runs = load(d)
            if b in got:
                refuse(f"two result directories of build {b}")
            got[b] = runs
        code = judge(got)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError) as e:
        refuse(f"the results cannot be read: {type(e).__name__}: {e}")
    sys.exit(code)


if __name__ == "__main__":
    main()
