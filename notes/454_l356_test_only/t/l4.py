"""L4 (PART2.md line 761 at 3ab83656): total mass, each gas and the energy E + P of L3's runs, conserved to 1e-12 relative.
It takes no step and reads only what was saved with L3's runs.
Rule: prototype-plan-454-v2.md line 185 at 7626cf7354f93faadc00edc82724c9d5cb879e57 and the
part "L4." of the CRITERIA.md beside this script (its hash is CRITERIA_NOW below).
usage: python l4.py --judge L3_N L3_T --agreed MESSAGES
exit: 0 passed; 1 missed, stopped early or marked; 2 wrong command line; 3 refused, or the judge could not finish; 4 a run is missing.
Every run is checked before any result is printed. 2, 3 and 4 say nothing about conservation: they are not an L4 miss."""
import argparse
import hashlib
import json
import math
import os
import re
import sys

NO_MISS = "nothing was judged, and this is not an L4 miss"


def refuse(text):
    print(f"REFUSED: {text}; {NO_MISS}", flush=True)
    sys.exit(3)


def unfinished(e):
    """Any Python error ends with 3, never with Python's own 1. Its message can hold folder names, so only type and place are printed."""
    t = e.__traceback__
    while t and t.tb_next:
        t = t.tb_next
    where = f" at {os.path.basename(t.tb_frame.f_code.co_filename)}:{t.tb_lineno}" if t else ""
    try:
        refuse(f"the judge could not finish: {type(e).__name__}{where}")
    except OSError:  # the output is closed
        os._exit(3)


try:
    from l3 import CASES
    from ltest import BUILDS, LIBS, MARK, ROW, TOTALS
except Exception as e:
    unfinished(e)

# ---- the rule, from the agreed text
LIMIT = 1.0e-12  # abs(Q_k - Q_0) / abs(Q_0) after every accepted step k; Q_0 is the start state of the same run
QUANTITIES = {"total mass": ["mass"], "H2": ["H2"], "He": ["He"], "H2O": ["H2O"], "E + P": ["energy", "P_potential", "P_slope"]}
STEPS = 40  # PART2.md line 760

# A run with any floor in an accepted step is marked and does not pass. This script does not compare the size of a round-off repair with F3.
ROUND_OFF = "species_roundoff"
ROUND_OFF_MARK = ("marked: round-off repair, size not checked against F3 by this script; "
                  "does not pass unless a reviewer's F3 check is posted on PR #454")
SCORED = "N"  # the build that decides (limit on); the other one is printed for information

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
# The runs carry CRITERIA.md of b6e9e686, whose L4 text was not yet agreed. The agreed text came later, without a new run. So the
# runs must carry the old hash (SCRIPTS), and the file beside this script must be the agreed text that this script follows:
CRITERIA_NOW = "b084fd1b1ae150940cbf56eeab7b426c86fc9ac111d8437d94ea81cf17cca599"  # its L4 part follows the plan line cited at the top
FLOORS = ["nan", "density", "temperature", "species", "species_roundoff", "w_density", "w_pressure", "w_species", "forcing", "dry_clamp",
          "face_density", "face_pressure", "face_species", "species_clamp"]  # src/eos/ef_status.hpp, floor_name() at f3ced0af


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def load(d):
    """One result directory: (build, {case: record}). Refuses anything but L3's published files."""
    label = os.path.basename(os.path.normpath(d))  # messages name the directory without its path
    meta = json.load(open(os.path.join(d, "meta.json")))
    b = meta["build"]
    if meta["test"] != "L3" or meta["mark"] != MARK or meta["commit"] != BUILDS[b] or meta["libraries_sha256"] != LIBS[b]:
        refuse(f"{label}: not a result of L3 with a known build")
    if meta["script_sha256"] != SCRIPTS:
        refuse(f"{label}: made with other scripts or another CRITERIA.md: " + ", ".join(k for k in {**SCRIPTS, **meta["script_sha256"]} if SCRIPTS.get(k) != meta["script_sha256"].get(k)))
    if meta["plan"].partition(":")[0] != PLAN:
        refuse(f"{label}: made with plan {meta['plan'].partition(':')[0]}, not {PLAN}")
    if meta["totals_row"] != TOTALS or meta["row"] != ROW:
        refuse(f"{label}: other columns than this script reads")
    runs = {}
    for r in map(json.loads, open(os.path.join(d, "runs.jsonl"))):
        if r["case"] in runs or r["case"] not in CASES:
            refuse(f"{label}: {r['case']} is there twice or is not a case of L3")
        runs[r["case"]] = r
    for name, want in RESULTS[b].items():
        if sha(os.path.join(d, name)) != want:
            refuse(f"{label}/{name}: not the published file")
    return b, runs


def accepted(name, r):
    """Number of accepted steps, from how the run ended. The table of steps and the saved totals must say the same.
    What ltest.py's march() can write (at b6e9e686): one row per attempt; no attempt after a stop, so only the last row can have redo set;
    at an error the last row may be missing."""
    if r["ended"].startswith("error at the set-up"):  # ltest.py's safely(): no step table and no start state
        refuse(f"{name}: the run never started, so there is no start state to compare with")
    if r["mark"] != MARK or r["steps_asked"] != STEPS or r["dt"] != CASES[name]["dt"]:
        refuse(f"{name}: not the planned run")
    if any(len(q) != len(ROW) for q in r["rows"]):
        refuse(f"{name}: a row of the table of steps is not whole")
    step, redo, acted = ([q[ROW.index(k)] for q in r["rows"]] for k in ("step", "redo", "floors_all"))
    if step != list(range(1, len(step) + 1)) or not all(map(number, redo + acted)):
        refuse(f"{name}: the table of steps is not 1, 2, 3, ... with a redo and a floor count each")
    end = re.fullmatch(r"(rejected|non-finite value) at step (\d+)(, also rejected by snapy)?|(error) at step (\d+): .*", r["ended"], re.S)
    if r["ended"] == "all steps taken":
        n, fits = STEPS, len(step) == STEPS
    elif not end or end[1] == "rejected" and end[3]:
        refuse(f"{name}: unknown end: {r['ended']}")
    else:
        n = int(end[2] or end[5]) - 1
        if end[4]:
            fits = len(step) in (n, n + 1)
        else:
            fits = len(step) == n + 1 and bool(redo[n]) == (end[1] == "rejected" or bool(end[3]))
    if not 0 <= n <= STEPS or n == STEPS and end or not fits or any(redo[:n]):
        refuse(f"{name}: the end of the run ({r['ended']}) and the table of steps disagree")
    if [q[0] for q in r["totals"]] != list(range(n + 1)):
        refuse(f"{name}: the saved steps are not 0 to {n}")
    if any(len(q) != len(TOTALS) or not all(map(number, q)) for q in r["totals"]):
        refuse(f"{name}: a saved total is missing or not finite")
    return n


def floors(name, r, n):
    """{floor: cells} over the n accepted steps. The two places that record a floor must agree on the steps and on the cells, also for the
    step that stopped the run; that step was never accepted, so its floors are checked and then left out."""
    log, acted = {}, {}
    for q in r["floor_log"]:
        if q["step"] in log:
            refuse(f"{name}: step {q['step']} is twice in the floor record")
        if any(len(stage) != len(FLOORS) or not all(number(x) and x >= 0 for x in stage) for stage in q["counts"]):
            refuse(f"{name}: unknown floor columns or counts")
        log[q["step"]] = [sum(x) for x in zip(*q["counts"])]
    table = {q[ROW.index("step")]: q[ROW.index("floors_all")] for q in r["rows"] if q[ROW.index("floors_all")] and not q[ROW.index("redo")]}
    if r["ended"].startswith("error") and n + 1 not in log:
        table.pop(n + 1, None)  # the error can come between the row and the floor record
    if list(log) != list(table) or any(sum(log[k]) != table[k] for k in log):
        refuse(f"{name}: the floor record and the table of steps disagree")
    for k, cells in log.items():
        if k <= n:
            for f, x in zip(FLOORS, cells):
                if x:
                    acted[f] = acted.get(f, 0) + x
    return acted


def drifts(name, r):
    """{quantity: (largest relative difference from the start, its step)} over all accepted steps; None without an accepted step."""
    # E + P is added left to right as written. It must not be changed to fsum or reordered: that can change the last digits and the output hash.
    def value(q, parts):  # a + b + c from left to right; Python's own sum() of floats adds in another way since 3.12
        total = q[TOTALS.index(parts[0])]
        for p in parts[1:]:
            total = total + q[TOTALS.index(p)]
        return total

    out = {}
    for k, parts in QUANTITIES.items():
        start = value(r["totals"][0], parts)
        if start == 0:
            refuse(f"{name}: {k} starts at zero, and the rule has no divisor for that")
        out[k] = max(((abs(value(q, parts) - start) / abs(start), q[0]) for q in r["totals"][1:]), key=lambda x: x[0], default=None)
    return out


def judge(got):
    """(exit code, text). All runs of both builds are checked first, so no result is printed from an incomplete or broken set."""
    gap = [f"{c}, {b}" for b in BUILDS for c in CASES if c not in got.get(b, {})]
    if gap:
        return 4, f"INCOMPLETE: {len(gap)} runs missing: {'; '.join(gap)}; {NO_MISS}"
    steps = {(b, c): accepted(c, got[b][c]) for b in BUILDS for c in CASES}
    acts = {(b, c): floors(c, got[b][c], n) for (b, c), n in steps.items()}
    found = {(b, c): drifts(c, got[b][c]) for b, c in steps}
    verdict, out = {}, []
    for b in BUILDS:
        out.append(f"-- limit {'on (N)' if b == 'N' else 'off (T, TEST ONLY)'}: " + ("scored" if b in SCORED else "for information, not scored"))
        for c in CASES:
            n, acted = steps[b, c], acts[b, c]
            over = [k for k, x in found[b, c].items() if x and not x[0] <= LIMIT]
            why = (["missed: " + ", ".join(over)] if over else []) + ([f"stopped early after {n} of {STEPS} steps"] if n < STEPS else []) + (["marked"] if acted else [])
            out.append(f"{c}, {b}: {'; '.join(why) or ('pass' if b in SCORED else 'within the limit')} ({got[b][c]['ended']})")
            for k, x in found[b, c].items():
                out.append(f"  {k}: " + (f"largest relative difference {x[0]:.6e} at step {x[1]}, limit {LIMIT:g}: {'OVER' if k in over else 'within'}" if x else "no accepted step to compare"))
            if acted:
                out.append("  floors in accepted steps: " + ", ".join(f"{f} {x}" for f, x in acted.items()))
            if ROUND_OFF in acted and b in SCORED:
                out.append("  " + ROUND_OFF_MARK)
            if b in SCORED:
                verdict[c] = not over and n == STEPS and not acted
    bad = [c for c, ok in verdict.items() if not ok]
    out.append(f"L4: {'NOT PASSED: ' + ', '.join(bad) if bad else 'PASSED'}; {len(verdict) - len(bad)} of {len(verdict)} scored runs pass")
    return (1 if bad else 0), "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--judge", nargs="+", metavar="DIR", required=True, help="L3's result directories, N and T")
    p.add_argument("--agreed", metavar="MESSAGES", help="the messages in which Sihe and Xinyue confirm this script")
    a = p.parse_args(argv)
    try:
        print(f"L4: {MARK}")
        if not a.agreed:
            refuse("--agreed is needed: Sihe and Xinyue read this script before it reads any result")
        if sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), "CRITERIA.md")) != CRITERIA_NOW:
            refuse("the CRITERIA.md beside this script is not the agreed text it follows")
        print(f"agreed: {a.agreed}")
        got = {}
        for d in a.judge:
            b, runs = load(d)
            if b in got:
                refuse(f"two result directories of build {b}")
            got[b] = runs
        code, text = judge(got)
        print(text, flush=True)
    except Exception as e:
        unfinished(e)
    sys.exit(code)


if __name__ == "__main__":
    main()
