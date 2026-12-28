"""Checks of l4.py on made-up results only; no model step and no real result. usage: python judge4.py DIR [--part1]   (DIR holds l4.py)
Part 1: each made-up set against the wanted exit code and text. Part 2: each guard is broken in a copy of the script held in memory, and
the check that belongs to it must then fail. Cases named "point N: ..." belong to the six agreed changes after 31592e7a."""
import contextlib, copy, io, json, math, os, shutil, subprocess, sys, tempfile, types

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import numpy as np
import l4, ltest
from ltest import BUILDS, LIBS, MARK, ROW, TOTALS

SOURCE = open(l4.__file__).read()
ROUND_MARK = "marked: round-off repair, size not checked against F3 by this script; does not pass unless a reviewer's F3 check is posted on PR #454"
NO_MISS, END, FLOOR = "this is not an L4 miss", "and the table of steps disagree", "the floor record and the table of steps disagree"
BAD, ERROR = "non-finite value at step 21", "error at step 21: RuntimeError: made up"
START = [0, 3.0, 2.0, 5.0, 10.0, 0.0, 0.1, -0.1, 7.0e6, 9.0e5, -3.0e3]  # made up, in the order of TOTALS
CASE = list(l4.CASES)[1]
nan = float("nan")


def results():
    """A clean made-up set: every total stays at its start within 1e-15, both builds."""
    out = {}
    for b in BUILDS:
        meta = dict(mark=MARK, test="L3", build=b, commit=BUILDS[b], plan=l4.PLAN + ":made up", row=ROW, totals_row=TOTALS, script_sha256=dict(l4.SCRIPTS), libraries_sha256=LIBS[b])
        runs = [dict(mark=MARK, case=c, dt=q["dt"], steps_asked=40, ended="all steps taken", floor_log=[], rows=[[k, 0, 0.1, 0.1, 0.0, 0.0, 0, 0, 0, 0] for k in range(1, 41)],
                     totals=[[k] + [x * (1 + 1e-15 * (k % 3)) for x in START[1:]] for k in range(41)]) for c, q in l4.CASES.items()]
        out[b] = dict(meta=meta, runs=runs)
    return out


def run(change, code=SOURCE, pins=True, agreed=True, only="NT", twice=False, lose=None, adder=None):
    """Writes the changed set, judges it with the script text `code`; returns exit code and output."""
    s = results()
    change(s)
    m = types.ModuleType("l4_copy")
    m.__file__ = l4.__file__
    exec(compile(code, "l4_copy", "exec"), m.__dict__)
    if adder:  # takes the place of Python's own sum() in the script
        m.sum = adder
    with tempfile.TemporaryDirectory() as D:
        dirs = []
        for b in only:
            d = os.path.join(D, b)
            os.mkdir(d)
            dirs.append(d)
            with open(d + "/meta.json", "w") as f:
                json.dump(s[b]["meta"], f)
            with open(d + "/runs.jsonl", "w") as f:
                f.writelines(json.dumps(r) + "\n" for r in s[b]["runs"])
            if pins:  # the made-up files take the place of the published ones
                m.RESULTS[b] = {n: m.sha(f"{d}/{n}") for n in ("meta.json", "runs.jsonl")}
            if lose:
                os.remove(f"{d}/{lose}")
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            try:
                m.main(["--judge", *dirs, *(dirs[:1] if twice else [])] + (["--agreed", "made up"] if agreed else []))
            except SystemExit as e:
                got = e.code
            except Exception as e:
                got = type(e).__name__  # its message can hold folder names
        return got, text.getvalue().replace(D, "DIR")


def rec(s, b="N"):
    return next(r for r in s[b]["runs"] if r["case"] == CASE)


def scale(name, k, by, b="N", steps=None):
    """Change of the set: total `name` of step k (or steps) is its start value times 1 + by."""
    def f(s):
        i, t = TOTALS.index(name), rec(s, b)["totals"]
        for j in steps or [k]:
            t[j][i] = t[0][i] * (1 + by)
    return f


def energy(by, k=17):  # E + P leaves its start by the share `by`, through the internal energy
    def f(s):
        t = rec(s)["totals"]
        t[k][8:11] = [START[8] + by * sum(START[8:11]), *START[9:11]]
    return f


def three(first, later, k=17):
    """E, P_potential and P_slope are `first` in every step and `later` in step k."""
    def f(s):
        for q in rec(s)["totals"]:
            q[8:11] = later if q[0] == k else first
    return f


def end(text, n, redo=1, b="N", row=True):
    """The run ends after n accepted steps. row: the attempt that stopped it has a row (an error can come before it)."""
    def f(s):
        r = rec(s, b)
        r.update(ended=text, rows=r["rows"][:n + row], totals=r["totals"][:n + 1])
        if row:
            r["rows"][n][1] = redo
    return f


def floor(*names, b="N", k=5, log=True, redo=0):
    def f(s):
        r = rec(s, b)
        r["rows"][k - 1][9] = len(names)
        r["rows"][k - 1][1] = redo
        if log:
            r["floor_log"].append(dict(step=k, counts=[[0] * 14, [int(q in names) for q in l4.FLOORS], [0] * 14, [0] * 14]))
    return f


def row(k, col, x, b="N"):
    return lambda s: rec(s, b)["rows"][k - 1].__setitem__(ROW.index(col), x)


def last_case(f):
    """The change f on the last run of the limit-off build, the one that is judged last."""
    return lambda s: f(s["T"]["runs"][-1])


def total(k, i, x):
    return lambda s: rec(s)["totals"][k].__setitem__(i, x)


def both(*fs):
    return lambda s: [f(s) for f in fs]


def meta(b="N", **v):
    return lambda s: s[b]["meta"].update(v)


def script(name, x="0" * 64):
    return lambda s: s["N"]["meta"]["script_sha256"].__setitem__(name, x)


none = lambda s: None
JUST = 1.001e-12  # just over the limit of 1e-12
# 0.1 + 0.2 + 0.3 is 0.6000000000000001 from left to right; 0.3 + 0.2 + 0.1, and both with a compensated sum, are 0.6
UP, DOWN = [0.1, 0.2, 0.3], [0.3, 0.2, 0.1]
LEFT = f"E + P: largest relative difference {abs((0.3 + 0.2 + 0.1) - (0.1 + 0.2 + 0.3)) / (0.1 + 0.2 + 0.3):.6e} at step 17"
C = {  # name: (change, wanted exit code, wanted text, options)
    "clean pass": (none, 0, "L4: PASSED; 4 of 4 scored runs pass"),
    "just under the limit": (scale("H2", 17, 0.999e-12), 0, "L4: PASSED"),
    "over: total mass": (scale("mass", 17, JUST), 1, f"{CASE}, N: missed: total mass (all"),
    "over: H2": (scale("H2", 17, JUST), 1, f"{CASE}, N: missed: H2 (all"),
    "over: He": (scale("He", 17, JUST), 1, f"{CASE}, N: missed: He (all"),
    "over: H2O": (scale("H2O", 17, JUST), 1, f"{CASE}, N: missed: H2O (all"),
    "over: E + P": (energy(JUST), 1, f"{CASE}, N: missed: E + P (all"),
    "over, falling": (scale("H2O", 17, -JUST), 1, f"{CASE}, N: missed: H2O (all"),
    "E and P trade, E + P stays": (both(total(17, 8, START[8] + 1000.0), total(17, 9, START[9] - 900.0), total(17, 10, START[10] - 100.0)), 0, "L4: PASSED"),
    "E + P from left to right, own sum()": (three(UP, DOWN), 0, LEFT),
    "E + P from left to right, compensated sum()": (three(UP, DOWN), 0, LEFT, dict(adder=math.fsum)),
    "only the slope part moves": (total(17, 10, START[10] * 1.01), 1, f"{CASE}, N: missed: E + P (all"),
    "gone by the last step": (scale("mass", 0, 5e-12, steps=[11, 12, 13]), 1, "total mass: largest relative difference 5.0"),
    "slow drift, small in each step": (lambda s: [scale("mass", k, k * 1e-13)(s) for k in range(1, 41)], 1, "at step 40, limit 1e-12: OVER"),
    "momenta move": (scale("m2", 17, 5.0), 0, "L4: PASSED"),
    "early stop, drift within": (end("rejected at step 21", 20), 1, f"{CASE}, N: stopped early after 20 of 40 steps (rejected at step 21)"),
    "early stop, values printed": (both(end("rejected at step 21", 20), scale("He", 20, 3e-13)), 1, "He: largest relative difference 2.9998"),
    "early stop and over": (both(end("non-finite value at step 21", 20, 0), scale("He", 20, JUST)), 1, f"{CASE}, N: missed: He; stopped early after 20 of 40"),
    "stop at the first step": (end("error at step 1: RuntimeError: made up", 0, row=False), 1, "no accepted step to compare"),
    "floor mark": (floor("species"), 1, f"{CASE}, N: marked (all"),
    "floor mark, values printed": (both(floor("w_pressure"), scale("He", 9, 3e-13)), 1, "He: largest relative difference 2.9998"),
    "point 1: round-off repair alone": (floor("species_roundoff"), 1, "\n  " + ROUND_MARK + "\n"),
    "point 1: its values are printed": (both(floor("species_roundoff"), scale("He", 9, 3e-13)), 1, "He: largest relative difference 2.9998"),
    "point 1: round-off repair and another floor": (floor("species_roundoff", "species"), 1, "species 1, species_roundoff 1\n  " + ROUND_MARK),
    "point 1: in the limit-off run, not scored": (floor("species_roundoff", b="T"), 0, f"{CASE}, T: marked (all"),
    "limit-off run over": (scale("H2", 17, 1e-6, b="T"), 0, f"{CASE}, T: missed: H2 (all"),
    "limit-off run stopped and marked": (both(floor("species", b="T"), end("rejected at step 21", 20, b="T")), 0, f"{CASE}, T: stopped early after 20 of 40 steps; marked"),
    "value missing (null)": (total(17, 4, None), 3, "a saved total is missing or not finite"),
    "value missing (short entry)": (lambda s: rec(s)["totals"][17].pop(), 3, "a saved total is missing or not finite"),
    "NaN": (total(17, 5, nan), 3, "a saved total is missing or not finite"),
    "infinite": (total(17, 8, float("inf")), 3, "a saved total is missing or not finite"),
    "NaN at the start": (total(0, 1, nan), 3, "a saved total is missing or not finite"),
    "gas starts at zero": (lambda s: [q.__setitem__(3, 0.0) for q in rec(s)["totals"]], 3, "H2O starts at zero"),
    "a step is missing": (lambda s: rec(s)["totals"].pop(17), 3, "the saved steps are not 0 to 40"),
    "last step missing": (lambda s: rec(s)["totals"].pop(), 3, "the saved steps are not 0 to 40"),
    "start missing": (lambda s: rec(s)["totals"].pop(0), 3, "the saved steps are not 0 to 40"),
    "a rejected step has an entry": (both(end("rejected at step 21", 20), lambda s: rec(s)["totals"].append([21, *START[1:]])), 3, "the saved steps are not 0 to 20"),
    "no totals at all": (lambda s: rec(s).pop("totals"), 3, "could not finish: KeyError at l4_copy:"),
    "unknown end": (lambda s: rec(s).update(ended="stopped by hand"), 3, "unknown end"),
    "other number of steps planned": (lambda s: rec(s).update(steps_asked=20), 3, "not the planned run"),
    "floor record incomplete": (floor("species", log=False), 3, "the floor record and the table of steps disagree"),
    "a script hash differs": (script("ltest.py"), 3, "another CRITERIA.md: ltest.py"),
    "the runs carry the later CRITERIA.md": (script("CRITERIA.md", l4.CRITERIA_NOW), 3, "another CRITERIA.md: CRITERIA.md"),
    "an extra script hash": (script("other.py"), 3, "another CRITERIA.md: other.py"),
    "another plan": (meta(plan="0" * 40 + ":made up"), 3, "made with plan 0000"),
    "another build": (meta(commit="0" * 40), 3, "not a result of L3 with a known build"),
    "another library": (meta(libraries_sha256={}), 3, "not a result of L3 with a known build"),
    "results of another test": (meta(test="L5"), 3, "not a result of L3 with a known build"),
    "other columns": (meta(totals_row=TOTALS[::-1]), 3, "other columns"),
    "not the published files": (none, 3, "not the published file", dict(pins=False)),
    "a run is missing": (lambda s: s["N"]["runs"].pop(), 4, "INCOMPLETE: 1 runs missing"),
    "a limit-off run is missing": (lambda s: s["T"]["runs"].pop(), 4, "INCOMPLETE: 1 runs missing"),
    "limit-on directory missing": (none, 4, "INCOMPLETE: 4 runs missing", dict(only="T")),
    "a run is there twice": (lambda s: s["N"]["runs"].append(copy.deepcopy(s["N"]["runs"][0])), 3, "is there twice"),
    "a directory is given twice": (none, 3, "two result directories of build N", dict(twice=True)),
    "no --agreed": (none, 3, "--agreed is needed", dict(agreed=False)),
    # point 2: nothing is printed before every run is checked; 3 and 4 say that they are no miss
    "point 2: missing run, not a miss": (lambda s: s["T"]["runs"].pop(), 4, NO_MISS, dict(quiet=True)),
    "point 2: last run broken, no result printed": (last_case(lambda r: r["totals"].pop(17)), 3, NO_MISS, dict(quiet=True)),
    "point 2: last run without a divisor, no result printed": (last_case(lambda r: [q.__setitem__(3, 0.0) for q in r["totals"]]), 3, NO_MISS, dict(quiet=True)),
    "point 2: last run's floor record broken, no result printed": (last_case(lambda r: r["rows"][4].__setitem__(9, 1)), 3, NO_MISS, dict(quiet=True)),
    # point 4: a floor in the step that stopped the run is not a floor in an accepted step
    "point 4: floor only in the stopping step": (both(floor("species", k=21), end(BAD, 20, 0)), 1, f"{CASE}, N: stopped early after 20 of 40 steps ({BAD})"),
    "point 4: floors in an accepted and in the stopping step": (both(floor("species"), floor("w_pressure", k=21), end(BAD, 20, 0)), 1, "floors in accepted steps: species 1\n"),
    "point 4: round-off repair only in the stopping step": (both(floor("species_roundoff", k=21), end(BAD, 20, 0)), 1, f"{CASE}, N: stopped early after 20 of 40 steps ({BAD})"),
    # point 5: records that ltest.py can write are read
    "point 5, read: rejected, with a floor in the rejected attempt": (both(floor("species", k=21, log=False), end("rejected at step 21", 20)), 1, "stopped early after 20 of 40 steps (rejected"),
    "point 5, read: negative redo": (end("rejected at step 21", 20, -1), 1, "stopped early after 20 of 40 steps (rejected"),
    "point 5, read: not finite and also rejected": (end(BAD + ", also rejected by snapy", 20), 1, "stopped early after 20 of 40"),
    "point 5, read: not finite, NaN in its row": (both(row(21, "peak_all", nan), end(BAD, 20, 0)), 1, "stopped early after 20 of 40"),
    "point 5, read: stop at the last step": (end("rejected at step 40", 39), 1, "stopped early after 39 of 40"),
    "point 5, read: error inside the step, no row": (end(ERROR, 20, row=False), 1, "stopped early after 20 of 40"),
    "point 5, read: error after the row": (end(ERROR, 20, 0), 1, "stopped early after 20 of 40"),
    "point 5, read: error after a rejected attempt's row": (end(ERROR, 20, 1), 1, "stopped early after 20 of 40"),
    "point 5, read: error before the floor record": (both(floor("species", k=21, log=False), end(ERROR, 20, 0)), 1, "stopped early after 20 of 40"),
    "point 5, read: error after the floor record": (both(floor("species", k=21), end(ERROR, 20, 0)), 1, f"{CASE}, N: stopped early after 20 of 40 steps ({ERROR})"),
    # and contradictions are refused
    "point 5: all steps, but a row is missing": (lambda s: rec(s)["rows"].pop(), 3, END),
    "point 5: all steps, but one was rejected": (row(17, "redo", 1), 3, END),
    "point 5: all steps, no rows": (lambda s: rec(s)["rows"].clear(), 3, END),
    "point 5: steps of the table out of order": (lambda s: rec(s)["rows"].insert(3, rec(s)["rows"].pop(9)), 3, "table of steps is not 1, 2, 3"),
    "point 5: a step twice in the table": (row(17, "step", 16), 3, "table of steps is not 1, 2, 3"),
    "point 5: a row is cut short": (lambda s: rec(s)["rows"][16].pop(), 3, "row of the table of steps is not whole"),
    "point 5: no floor count in a row": (row(17, "floors_all", None), 3, "with a redo and a floor count each"),
    "point 5: rejected, but its row was accepted": (end("rejected at step 21", 20, 0), 3, END),
    "point 5: rejected, but no row for it": (end("rejected at step 21", 20, row=False), 3, END),
    "point 5: rejected, but rows go on": (both(end("rejected at step 21", 20), lambda s: rec(s)["rows"].append([22, *[0] * 9])), 3, END),
    "point 5: an earlier step was rejected too": (both(end("rejected at step 21", 20), row(9, "redo", 1)), 3, END),
    "point 5: not finite, row rejected, end does not say so": (end(BAD, 20, 1), 3, END),
    "point 5: not finite and also rejected, row accepted": (end(BAD + ", also rejected by snapy", 20, 0), 3, END),
    "point 5: error, but a row too few": (both(end(ERROR, 20, row=False), lambda s: rec(s)["rows"].pop()), 3, END),
    "point 5: stop after the planned end": (lambda s: rec(s).update(ended="rejected at step 41"), 3, END),
    "point 5: stop at step 0": (lambda s: rec(s).update(ended="error at step 0: made up", rows=[], totals=[]), 3, END),
    "point 5: unknown words after the stop": (end("rejected at step 21, then resumed", 20), 3, "unknown end"),
    "point 5: floor logged, table has none": (both(floor("species"), row(5, "floors_all", 0)), 3, FLOOR),
    "point 5: floor logged, other number of cells": (both(floor("species"), row(5, "floors_all", 2)), 3, FLOOR),
    "point 5: floor logged for a rejected attempt": (both(floor("species", k=21, redo=1), end("rejected at step 21", 20)), 3, FLOOR),
    "point 5: floor logged for a step without a row": (both(floor("species", k=21), end(ERROR, 20, row=False)), 3, FLOOR),
    "point 5: stopping step's floor not logged": (both(floor("species", k=21, log=False), end(BAD, 20, 0)), 3, FLOOR),
    "point 5: floors logged out of order": (both(floor("species", k=9), floor("species", k=5)), 3, FLOOR),
    "point 5: floor logged twice": (both(floor("species"), floor("species")), 3, "is twice in the floor record"),
    "point 5: negative floor count": (both(floor("species"), lambda s: rec(s)["floor_log"][0]["counts"][0].__setitem__(0, -1), row(5, "floors_all", 0)), 3, "unknown floor columns or counts"),
    "point 5: the run never started": (lambda s: rec(s).update(ended="error at the set-up or the evaluation: OSError: made up", rows=[], totals=[]), 3, "the run never started"),
    # point 6: an unexpected Python error ends with 3, without folder names
    "point 6: error no guard foresees": (none, 3, "could not finish: ZeroDivisionError at l4_copy:", dict(quiet=True, code=lambda x: x.replace("def judge(got):\n", "def judge(got):\n    1 / 0\n"))),
    "point 6: a file is not there": (none, 3, "could not finish: FileNotFoundError", dict(quiet=True, lose="runs.jsonl")),
    "point 6: CRITERIA.md is not there": (none, 3, "could not finish: FileNotFoundError", dict(quiet=True, code=lambda x: x.replace('"CRITERIA.md")) !=', '"none.md")) !='))),
    "point 6: refusals name no folder": (meta(test="L5"), 3, "REFUSED: N: not a result", dict(quiet=True)),
}
BREAK = [  # (guard, text in l4.py, broken text, the checks that must then fail)
    ("limit", "LIMIT = 1.0e-12", "LIMIT = 1.0e-11", ["over: total mass", "over: H2", "over: He", "over: H2O", "over: E + P"]),
    *((f"quantity {k}", f'"{k}": ["{p}"' + ("" if k == "E + P" else "], "), "" if k != "E + P" else f'"x": ["mass"], "{k}": ["mass"]}} or {{"{k}": ["{p}"', [f"over: {k}"]) for k, p in (("total mass", "mass"), ("H2", "H2"), ("He", "He"), ("E + P", "energy"))),
    ("quantity H2O", '"H2O": ["H2O"], ', "", ["over: H2O"]),
    ("slope part of P", ', "P_slope"]}', "]}", ["only the slope part moves", "E and P trade, E + P stays"]),
    ("addition from left to right", "        for p in parts[1:]:\n            total = total + q[TOTALS.index(p)]\n        return total\n", "        return sum(q[TOTALS.index(p)] for p in parts)\n", ["E + P from left to right, compensated sum()"]),
    ("both signs", "(abs(value(q, parts) - start) / abs(start), q[0])", "((value(q, parts) - start) / abs(start), q[0])", ["over, falling"]),
    ("every accepted step", 'for q in r["totals"][1:])', 'for q in r["totals"][-1:])', ["gone by the last step", "over: H2"]),
    ("comparison with the start, not the step before", "(abs(value(q, parts) - start) / abs(start), q[0]) for q in", '(abs(value(q, parts) - value(r["totals"][q[0] - 1], parts)) / abs(start), q[0]) for q in', ["slow drift, small in each step"]),
    ("early stop", "not over and n == STEPS and", "not over and", ["early stop, drift within", "stop at the first step"]),
    ("floor mark", "n == STEPS and not acted", "n == STEPS", ["floor mark", "point 1: round-off repair alone", "point 1: round-off repair and another floor"]),
    ("no exemption of round-off repairs", "n == STEPS and not acted", "n == STEPS and not set(acted) - {ROUND_OFF}", ["point 1: round-off repair alone"]),
    ("round-off message", "if ROUND_OFF in acted and", "if False and", ["point 1: round-off repair alone", "point 1: round-off repair and another floor"]),
    ("words of 3", 'print(f"REFUSED: {text}; {NO_MISS}"', 'print(f"REFUSED: {text}"', ["point 2: last run broken, no result printed"]),
    ("words of 4", "{'; '.join(gap)}; {NO_MISS}", "{'; '.join(gap)}", ["point 2: missing run, not a miss"]),
    ("accepted steps only", "        if k <= n:\n", "        if True:\n", ["point 4: floor only in the stopping step", "point 4: floors in an accepted and in the stopping step"]),
    ("end against table", " or not fits or any(redo[:n])", "", ["point 5: all steps, but a row is missing", "point 5: rejected, but its row was accepted", "point 5: not finite, row rejected, end does not say so", "point 5: error, but a row too few"]),
    ("no earlier rejection", " or any(redo[:n])", "", ["point 5: all steps, but one was rejected", "point 5: an earlier step was rejected too"]),
    ("stop within the plan", "if not 0 <= n <= STEPS or n == STEPS and end or", "if", ["point 5: stop at step 0"]),
    ("steps in order", "step != list(range(1, len(step) + 1)) or ", "", ["point 5: steps of the table out of order", "point 5: a step twice in the table"]),
    ("whole rows", 'if any(len(q) != len(ROW) for q in r["rows"]):', "if False:", ["point 5: a row is cut short"]),
    ("floor count there", "map(number, redo + acted)", "map(number, redo)", ["point 5: no floor count in a row"]),
    ("cells of the two floor records", " or any(sum(log[k]) != table[k] for k in log)", "", ["point 5: floor logged, other number of cells"]),
    ("floor logged once", 'if q["step"] in log:', "if False:", ["point 5: floor logged twice"]),
    ("floor counts not negative", " and x >= 0", "", ["point 5: negative floor count"]),
    ("error before the floor record", "        table.pop(n + 1, None)", "        pass", ["point 5, read: error before the floor record"]),
    ("run that never started", 'if r["ended"].startswith("error at the set-up"):', "if False:", ["point 5: the run never started"]),
    ("directory without its path", "label = os.path.basename(os.path.normpath(d))", "label = d", ["point 6: refusals name no folder"]),
    ("any other error", "    except Exception as e:\n        unfinished(e)\n    sys", "    except ImportError as e:\n        unfinished(e)\n    sys", ["point 6: error no guard foresees", "point 6: a file is not there", "point 6: CRITERIA.md is not there"]),
    ("only limit-on is scored", 'SCORED = "N"', 'SCORED = "NT"', ["limit-off run over", "limit-off run stopped and marked"]),
    ("finite values", "type(x) in (int, float) and math.isfinite(x)", "True", ["NaN", "infinite", "NaN at the start", "value missing (null)"]),
    ("all columns there", "len(q) != len(TOTALS) or ", "", ["value missing (short entry)"]),
    ("zero start", "        if start == 0:\n", "        if False:\n", ["gas starts at zero"]),
    ("all steps there", 'if [q[0] for q in r["totals"]] != list(range(n + 1)):', "if False:", ["a step is missing", "last step missing", "start missing", "a rejected step has an entry"]),
    ("known end", 'refuse(f"{name}: unknown end: {r[\'ended\']}")', "return STEPS", ["unknown end", "point 5: unknown words after the stop"]),
    ("planned run", 'r["steps_asked"] != STEPS or ', "", ["other number of steps planned"]),
    ("floor record complete", 'if list(log) != list(table) or', 'if', ["floor record incomplete"]),
    ("script hashes", 'if meta["script_sha256"] != SCRIPTS:', "if False:", ["a script hash differs", "the runs carry the later CRITERIA.md", "an extra script hash"]),
    ("plan", 'if meta["plan"].partition(":")[0] != PLAN:', "if False:", ["another plan"]),
    ("test, build and libraries", 'if meta["test"] != "L3" or', 'if False and meta["test"] != "L3" or False and', ["results of another test"]),
    ("build commit", ' or meta["commit"] != BUILDS[b]', "", ["another build"]),
    ("libraries", ' or meta["libraries_sha256"] != LIBS[b]', "", ["another library"]),
    ("columns", 'if meta["totals_row"] != TOTALS or', "if False and", ["other columns"]),
    ("published files", "if sha(os.path.join(d, name)) != want:", "if False:", ["not the published files"]),
    ("complete set", "    if gap:\n", "    if False:\n", ["a run is missing", "a limit-off run is missing", "limit-on directory missing"]),
    ("no run twice", 'r["case"] in runs or ', "", ["a run is there twice"]),
    ("no build twice", "if b in got:", "if False:", ["a directory is given twice"]),
    ("--agreed", "    if not a.agreed:\n", "    if False:\n", ["no --agreed"]),
]


def check(name, code=SOURCE):
    """quiet: no result line and no folder name may be printed. code: a change of the script text itself."""
    change, want, text, *opt = C[name]
    opt = dict(opt[0]) if opt else {}
    quiet, code = opt.pop("quiet", False), opt.pop("code", lambda x: x)(code)
    got, out = run(change, code, **opt)
    return got == want and text in out and not (quiet and ("-- limit" in out or "DIR" in out)), got, out


def written(k, redo=0, bad=False, throw=None, floor=()):
    """A record written by ltest.py's own march() and stored as JSON. A stand-in takes the place of the snapy block, so no model step is
    taken: every step returns the same made-up state. In step k: redo, a NaN, an exception (throw: in the step or in one of march()'s
    functions). floor: the steps with one floored cell."""
    w = np.ones((7, 1, 40))
    w[1:4], w[4], w[5], w[6] = 0, 1e5, 0.2, 0.3
    names = ("counts", "sizes", "amounts", "cells", "steps", "partial")

    class Block:
        def __init__(self, *_):
            self.n, self.g, self.k, self.count = 40, -10.0, 0, ltest.CutSum()

        def u(self):
            return ltest.cons(w)

        def step(self, dt):
            self.k += 1
            now = self.k == k
            self.count.add([0] * 4, now and (redo or throw == "step"))
            if now and throw == "step":
                raise RuntimeError("made up")
            u, f = self.u(), {q: np.zeros((4, 14)) for q in names}
            f["counts"][1, 3] = self.k in floor
            if now and bad:
                u[0, 0, 3] = nan
            return self.u(), [u] * 3, [], [0] * 4, redo * now, f

    def broken(name, real):
        def f(*a):
            seen[0] += 1
            if seen[0] == k + (name == "totals"):  # totals() is also called for the start state
                raise RuntimeError("made up")
            return real(*a)
        return f

    seen, keep = [0], {q: getattr(ltest, q) for q in ("Block", "lowest", "finite", "totals")}
    ltest.Block = Block
    if throw in keep:
        setattr(ltest, throw, broken(throw, keep[throw]))
    try:
        with np.errstate(all="ignore"):
            q = ltest.march(CASE, None, None, l4.CASES[CASE]["dt"], 40)
    finally:
        for name, f in keep.items():
            setattr(ltest, name, f)
    return json.loads(json.dumps(dict(q, mark=MARK)))


def replaced(q):
    return lambda s: rec(s).update(rows=[], totals=[], floor_log=[], ended="") or rec(s).update(q)


W = {}  # every way in which march() can end, with and without a floor in the last attempt and in an accepted step
for at in (1, 21, 40):
    for name, how in (("rejected", dict(redo=1)), ("not finite", dict(bad=True)), ("not finite and rejected", dict(bad=True, redo=1)), ("error in the step", dict(throw="step")),
                      ("error before the row", dict(throw="lowest")), ("error after the row", dict(throw="finite")), ("error in the totals", dict(throw="totals"))):
        for floored in ((), (at,), (5, at)):
            W[f"{name}, step {at}, floors {floored}"] = (at, floored, dict(how, floor=floored))
W["all steps"], W["all steps, floors"] = (41, (), {}), (41, (5, 40), dict(floor=(5, 40)))


def read(name):
    """The record must be read (exit 0 or 1), as stopped before step `at`, and marked only for a floor in an accepted step."""
    at, floored, how = W[name]
    q = written(at, **how)
    got, out = run(replaced(q))
    n, mark = at - 1, any(k < at for k in floored)
    line = next((x for x in out.split("\n") if x.startswith(f"{CASE}, N: ")), "")
    ok = got == int(n < 40 or mark) and (f"stopped early after {n} of 40" in line) == (n < 40) and ("marked" in line) == mark
    return ok, got, q["ended"], out


def process(name, files, args, want, text):
    """The script as its own process, with changed files beside it: the exit code that a shell sees."""
    with tempfile.TemporaryDirectory() as D:
        for f in ("l4.py", "l3.py", "ltest.py", "CRITERIA.md"):
            shutil.copy(os.path.join(os.path.dirname(l4.__file__), f), D)
        for f, x in files.items():
            with open(f"{D}/{f}", "w") as g:
                g.write(x)
        q = subprocess.run([sys.executable, "-B", f"{D}/l4.py", *args], capture_output=True, text=True)
        ok = q.returncode == want and text in q.stdout and D not in q.stdout + q.stderr
        print(f"{'ok  ' if ok else 'FAIL'} {name}: exit {q.returncode}" + ("" if ok else f", wanted {want}: {text!r}\n" + (q.stdout + q.stderr).replace(D, "DIR")))
        return ok


bad = 0
print("== made-up results, l4.py as it is")
for name in C:
    ok, got, out = check(name)
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: exit {got}" + ("" if ok else f", wanted {C[name][1]}: {C[name][2]!r}\n{out}"))
# the agreed text beside the script
ok = run(none, SOURCE.replace(l4.CRITERIA_NOW, l4.SCRIPTS["CRITERIA.md"]))
good = ok[0] == 3 and "is not the agreed text" in ok[1]
bad += not good
print(f"{'ok  ' if good else 'FAIL'} CRITERIA.md beside the script is not the pinned one: exit {ok[0]}")
P = [("point 6: ltest.py beside it is broken", {"ltest.py": "import nothing_of_this_name\n"}, ["--judge", "x", "--agreed", "made up"], 3, "could not finish: ModuleNotFoundError at ltest.py:1"),
     ("point 6: no such results directory", {}, ["--judge", "x", "--agreed", "made up"], 3, "could not finish: FileNotFoundError")]
with open(os.path.join(os.path.dirname(l4.__file__), "CRITERIA.md")) as f:
    P.append(("CRITERIA.md beside the script has one word more", {"CRITERIA.md": f.read() + "more\n"}, ["--judge", "x", "--agreed", "made up"], 3, "is not the agreed text it follows"))
for q in P:
    bad += not process(*q)
print("== records written by ltest.py's own march() on a stand-in for the block, no model step")
ends = {}
for name in W:
    ok, got, ended, out = read(name)
    bad += not ok
    ends.setdefault((ended, got), []).append(ok)
    if not ok:
        print(f"FAIL {name}: exit {got}, end {ended!r}\n{out}")
for (ended, got), ok in ends.items():
    print(f"{'ok  ' if all(ok) else 'FAIL'} {len(ok)} records that end with {ended!r}: read, exit {got}")
total_checks = len(C) + 1 + len(P) + len(W)
if "--part1" in sys.argv:
    print(f"{total_checks} checks, {bad} not as wanted; made-up results only, no model step")
    sys.exit(bool(bad))
print("== each guard broken in turn: the named checks must fail")
for guard, old, new, names in BREAK:
    if SOURCE.count(old) != 1:
        bad += 1
        print(f"FAIL {guard}: its text is there {SOURCE.count(old)} times")
        continue
    code = SOURCE.replace(old, new)
    left = [(name, check(name, code)) for name in names]
    missed = [name for name, r in left if r[0]]
    bad += bool(missed)
    print(f"{'ok  ' if not missed else 'FAIL'} without '{guard}': " + "; ".join(f"{name}: exit {r[1]}, check {'still passes' if r[0] else 'fails'}" for name, r in left))
print("== printed for one marked run that also stops early and is over the limit")
got, out = run(both(end("rejected at step 21", 20), scale("He", 13, 2.5e-12), floor("species", "species_roundoff")))
print(out + f"exit {got}")
print(f"{total_checks} checks and {len(BREAK)} broken guards, {bad} not as wanted; made-up results only, no model step")
sys.exit(bool(bad))
