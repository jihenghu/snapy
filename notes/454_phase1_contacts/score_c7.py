#!/usr/bin/env python
"""DRAFT scoring script for C7 of the #454 study. It reads what run.py's cost() saved.

usage: python score_c7.py SESSION [--repeat SESSION2] [--slab SLAB]

SESSION, SESSION2 and SLAB are directories written by run.py --case C7. SESSION2
is the one repeat that R line 37 asks for; the slab is reported, never scored.
R = notes/454_net_flux_solve/rule-text-454.md at
cshsgy/snapy 1c5baffb5b4365cf1d99574cc988b9d203dfab9d.
Every choice that R does not make is marked "proposed" below. SCORE_C7.md explains.

exit: 0 pass, 10 fail, 11 undecided (not passed), 12 marked (not a pass),
13 the repeat session is needed, 2 refused: nothing scored.
"""
import argparse
import hashlib
import json
import os
import sys
from fractions import Fraction

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PASS, REFUSED, FAIL, UNDECIDED, MARKED, REPEAT = 0, 2, 10, 11, 12, 13

# R line 37
ROUNDS = 20
LIMIT = Fraction(15, 100)  # closure on within +15 % of closure off
COPIES = Fraction(2, 100)  # the medians of the two closure-off copies

# PROPOSED, not agreed yet: the 1-minute load average must be below START_LOAD at
# the first round, and a session with any recorded value above MAX_LOAD is invalid.
START_LOAD, MAX_LOAD = 2.0, 4.0

# the files of jihenghu/snapy b5e7f6d1bde874696659804cf96f7d3b82bd3413; a new deck commit changes them
PROTOTYPE = "f3ced0af4fbdfe593174af89bb7ae1f2b8123c47"
DRIVER = "ac7f2806f506c067ff249587871e505abb73f00fc62e8a32e0afd35dabdbca58"
DECKS = {"c7.yaml": "a20e4f4889df57e8930f144f4d1a947cd400fefa0788e54caa2e8d2d77faac2b",
         "c7_slab.yaml": "cd1ee568be0f99cb3d35515809f67a007ff4d090f563d4446725077a0fc8d6ff"}
# README.md, "Build"
KINTERA, BUILD = "2.7.8", "CMAKE_BUILD_TYPE=Release CUDA=OFF NETCDF=ON BUILD_TESTS=OFF"
# the C2 column at -4 m/s, rule D, and the agreed answers Q1 and Q8 of README.md
SETTINGS = {"case": "C7", "rule": "D", "closure": "on", "lower": 0.65, "g": 0.0, "wind": -4.0, "dt": 27.5,
            "seed": None, "ends": "hold", "warm": 10, "warm_arm": "on", "other_build": False}
ARMS = ["on", "off_1", "off_2"]
STEPS = {"on": 10 + 1 + ROUNDS, "off_1": 1 + ROUNDS, "off_2": 1 + ROUNDS}  # warm-up, one untimed step, rounds

COLUMNS = ("nan density temperature species species_roundoff w_density w_pressure w_species forcing dry_clamp "
           "face_density face_pressure face_species species_clamp").split()
PARTIAL = ("density", "species", "species_roundoff", "w_species")  # one floor type (R line 61)
ROUND_OFF = 1e-13  # F3, R lines 53 to 57
FLOORS = {"totals": (2, 4, 14), "amount_totals": (2, 4, 14), "step_totals": (2, 14, 5), "partial_totals": (2, 3),
          "attempts": (2,), "reference": (3,)}


class Refused(Exception):
    pass


def need(ok, text):
    if not ok:
        raise Refused(text)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def median(values):
    """Exact median of whole nanoseconds."""
    v = sorted(int(x) for x in values)
    n = len(v)
    return Fraction(v[(n - 1) // 2] + v[n // 2], 2)


def copies_difference(a, b):
    """PROPOSED, not agreed yet: R line 37 does not say of what the 2 % is. Here it is
    the difference of the two closure-off medians divided by the smaller one."""
    return abs(a - b) / min(a, b)


def load_problem(load):
    """PROPOSED, not agreed yet, and decided before the times are read."""
    if not load[0, 0] < START_LOAD:
        return f"the 1-minute load at the first round, {load[0, 0]!r}, is not below {START_LOAD!r}"
    if load[:, 0].max() > MAX_LOAD:
        return f"a recorded 1-minute load, {load[:, 0].max()!r}, is above {MAX_LOAD!r}"
    return None


def arm_deck(deck, arm):
    """What run.py's deck_for() makes of the deck for this arm."""
    if arm != "on":
        for side in deck["dynamics"]["reconstruct"].values():
            side.pop("consistent-temperature", None)
    return deck


def floors(data, arm):
    """Names of the floors that mark this arm (R lines 51 to 66), and of those exempt.
    PROPOSED, not agreed yet: a floor in the untimed warm-up marks C7 like any other.
    The totals run over all accepted steps of the arm and cannot leave the warm-up out."""
    get = lambda name: data[f"floor_{name}_{arm}"]
    count, amount = get("totals")[0].sum(0), get("amount_totals")[0].sum(0)
    step, partial = get("step_totals")[0], get("partial_totals")[0]
    steps, (mass, _, work) = get("attempts")[0], get("reference")
    small = lambda x, bound=ROUND_OFF: bool(0 <= x <= bound)
    whole = lambda x, scale: bool(scale > 0) and small(x / scale, ROUND_OFF * steps)

    def exempt(name):
        i = COLUMNS.index(name)
        if name in PARTIAL:
            return small(partial[1]) and partial[2] == 0 and whole(sum(amount[COLUMNS.index(k)] for k in PARTIAL), mass)
        if name == "face_species":  # by the face's total density
            return small(step[i, 1]) and step[i, 3] == 0
        if name in ("face_density", "face_pressure", "w_density", "w_pressure"):  # by the value before the floor
            held = small(step[i, 2]) and step[i, 4] == 0
            return held and (name.startswith("face") or whole(amount[i], work if name == "w_pressure" else mass))
        return False  # nan, temperature, forcing, dry_clamp, species_clamp

    hit = [k for k, n in zip(COLUMNS, count) if n]
    return {k: int(count[COLUMNS.index(k)]) for k in hit if not exempt(k)}, {k: int(count[COLUMNS.index(k)]) for k in hit if exempt(k)}


class Session:
    """One directory of run.py. The checks here read no clock time; times() does."""

    def __init__(self, path, deck):
        self.path = path
        files = {k: os.path.join(path, k) for k in ("meta.json", "cost.npz")}
        for name, file in files.items():
            need(os.path.isfile(file), f"{name} is missing")
        self.sha = {k: sha256(v) for k, v in files.items()}
        with open(files["meta.json"]) as f:
            self.meta = m = json.load(f)
        need(m["deck"] == deck, f"the deck is {m['deck']}, not {deck}")
        need(m["deck_sha256"] == DECKS[deck], f"wrong deck: SHA-256 {m['deck_sha256']}")
        need(m["driver_sha256"] == DRIVER, f"wrong driver: SHA-256 {m['driver_sha256']}")
        s = m["settings"]
        need(s["rounds"] == ROUNDS, f"{s['rounds']} rounds, not {ROUNDS}")
        for key, value in SETTINGS.items():
            need(s[key] == value, f"setting {key} is {s[key]!r}, not {value!r}")
        need(m["status"].startswith("DRAFT. FULL length") and m["ended"] == "all rounds taken", "the session is not complete")
        self.build(m)
        need(m["threads"] == 1, f"{m['threads']} threads, not one")
        cpus = m["pinned_cpus"]
        need(cpus is not None and len(cpus) == 1, "the run was not pinned to one CPU")
        need(m["acoustic_filter"] == "absent", "the acoustic filter is not recorded as absent")
        self.decks(m, deck)
        self.data = np.load(files["cost.npz"])  # reads an array only when asked for
        self.arrays(64 if deck == "c7_slab.yaml" else 1)

    def build(self, m):
        pack = m["package"]
        local = pack["snapy"].partition("+")[2]
        need(m["prototype"] == PROTOTYPE and len(local) >= 8 and local == "g" + PROTOTYPE[: len(local) - 1],
             f"snapy {pack['snapy']} is not a clean build of the prototype {PROTOTYPE}")
        need(pack["kintera"] == KINTERA, f"kintera {pack['kintera']}, not {KINTERA}")
        need(m["build_options"] == BUILD, f"build options {m['build_options']!r}, not {BUILD!r}")
        need(pack["libraries_sha256"], "no library hashes: the build is not recorded")

    def decks(self, m, deck):
        source = os.path.join(HERE, "decks", deck)
        need(sha256(source) == DECKS[deck], f"decks/{deck} beside this script is not the deck of {DECKS[deck]}")
        names = {arm: f"deck-used-{arm}.yaml" for arm in ARMS}
        need(set(m["deck_used"]) == set(names.values()), "an arm's deck is missing or unknown")
        for arm, name in names.items():
            file = os.path.join(self.path, name)
            need(os.path.isfile(file) and sha256(file) == m["deck_used"][name], f"{name} is missing or not the file that was used")
            with open(source) as f, open(file) as g:
                need(yaml.safe_load(g) == arm_deck(yaml.safe_load(f), arm), f"{name} is not the deck of arm {arm}")

    def arrays(self, nx2):
        a, m = self.data, self.meta
        want = ["stage_ns", "redo", "load", "saved_u", "saved_w"]
        need(m["columns"] == ARMS and not set(want[:2]) - set(a.files), f"an arm is missing: {m['columns']}")
        need("load" in a.files, "the load record is missing")
        need(not set(want) - set(a.files), "the saved state is missing")
        need(not {f"floor_{k}_{arm}" for k in FLOORS for arm in ARMS} - set(a.files), "the floor record is missing")
        for key in ("saved_u", "saved_w"):
            q = a[key]
            need(q.dtype == np.float64, f"{key} is {q.dtype}, not float64: wrong precision")
            need(q.shape == (7, 1, nx2 + (6 if nx2 > 1 else 0), 390) and np.isfinite(q).all(), f"{key} is not the saved state of this deck")
        redo = a["redo"]
        need(redo.shape == (ROUNDS, 3), f"redo has shape {redo.shape}: a round or an arm is missing")
        need(not redo.any(), "a timed step was rejected")
        for arm in ARMS:
            for k, shape in FLOORS.items():
                need(a[f"floor_{k}_{arm}"].shape == shape, f"floor_{k}_{arm} is not a floor record of the prototype")
            need(a[f"floor_attempts_{arm}"].tolist() == [STEPS[arm], 0], f"the floor record of {arm} does not cover its {STEPS[arm]} steps")
        load = a["load"]
        need(load.shape == (ROUNDS, 3) and np.isfinite(load).all() and (load >= 0).all(), "the load record is not complete")
        problem = load_problem(load)
        need(problem is None, f"INVALID session, its times were not read: {problem} (proposed limits)")
        self.floors = {arm: floors(a, arm) for arm in ARMS}

    def times(self):
        ns = self.data["stage_ns"]
        need(ns.dtype == np.int64 and ns.shape == (ROUNDS, 3), f"stage_ns is {ns.dtype} {ns.shape}: a round or an arm is missing")
        need((ns > 0).all(), "stage_ns has a time that is not positive")
        self.on, self.off_1, self.off_2 = (median(ns[:, i]) for i in range(3))
        self.off = median(ns[:, 1:].ravel())  # "its median taken over both copies"
        self.copies = copies_difference(self.off_1, self.off_2)
        self.extra = self.on / self.off - 1
        return self

    def marked(self):
        return {arm: hit for arm, (hit, _) in self.floors.items() if hit}

    def show(self, name, ratio=True):
        print(f"{name}: meta.json SHA-256 {self.sha['meta.json']}, cost.npz SHA-256 {self.sha['cost.npz']}")
        print(f"  CPU {self.meta['pinned_cpus'][0]} of {self.meta['cpus']}, 1-minute load {self.data['load'][0, 0]!r} at the first round, largest {self.data['load'][:, 0].max()!r}")
        print(f"  median closure off, copy 1: {float(self.off_1)!r} ns; copy 2: {float(self.off_2)!r} ns; difference {float(self.copies)!r} of the smaller (proposed)")
        if ratio:
            print(f"  median closure on: {float(self.on)!r} ns; median closure off, both copies: {float(self.off)!r} ns")
            print(f"  closure on over closure off: {float(self.extra)!r} above 1, exactly {self.extra}")
        else:
            print("  closure on is not shown before the repeat session")
        for arm, (hit, free) in self.floors.items():
            print(f"  floors in accepted steps, {arm}: {hit or 'none that mark'}; exempt as round-off (F3): {free or 'none'}")


def open_session(name, path, deck):
    try:
        return Session(path, deck)
    except Refused as e:
        raise Refused(f"{name}: {e}") from None
    except Exception as e:  # a file that cannot be read is never scored
        raise Refused(f"{name}: cannot be read as a C7 record: {type(e).__name__}: {e}") from None


def read_times(name, session):
    try:
        return session.times()
    except Refused as e:
        raise Refused(f"{name}: {e}") from None
    except Exception as e:
        raise Refused(f"{name}: the times cannot be read: {type(e).__name__}: {e}") from None


def same_set_up(a, b):
    for key in ("package", "cpus"):
        need(a.meta[key] == b.meta[key], f"the two sessions differ in {key}: not a repeat on the same build and machine")
    need(a.sha["cost.npz"] != b.sha["cost.npz"], "the repeat is the first session again")
    for key in ("saved_u", "saved_w"):
        need(a.data[key].tobytes() == b.data[key].tobytes(), f"the two sessions differ in {key}: not the same saved state")


def score(first, repeat):
    """R line 37. Returns the exit code."""
    one = open_session("session 1", first, "c7.yaml")
    two = open_session("session 2", repeat, "c7.yaml") if repeat else None
    if two:
        same_set_up(one, two)
    read_times("session 1", one)
    again = one.copies > COPIES
    need(again or not two, "the copies of session 1 agree within 2 %, so R line 37 allows no repeat")
    if two:
        read_times("session 2", two)
    marked = one.marked() or (two.marked() if two else {})
    one.show("session 1", ratio=bool(two) or not again or bool(marked))
    if two:
        two.show("session 2, the repeat, decides")
    if marked:
        print(f"C7 MARKED, not a pass (F2): {marked}")
        return MARKED
    if again and not two:
        print("C7 NOT SCORED YET: the closure-off copies differ by more than 2 %. Repeat the session once (--repeat)")
        return REPEAT
    last = two or one
    if last.copies > COPIES:
        print("C7 UNDECIDED, NOT PASSED: the closure-off copies of the repeat also differ by more than 2 %")
        return UNDECIDED
    ok = last.extra <= LIMIT
    print(f"C7 {'PASS' if ok else 'FAIL'}: closure on is {float(last.extra)!r} above closure off, limit {float(LIMIT)!r}")
    return PASS if ok else FAIL


def report_slab(path):
    """Never changes the result of the column."""
    try:
        read_times("slab", s := open_session("slab", path, "c7_slab.yaml")).show("2-D slab, both closure keys: REPORTED, NOT SCORED")
        print(f"  floors that would mark a scored run: {s.marked() or 'none'}")
    except Refused as e:
        print(f"2-D slab not reported: {e}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("session")
    p.add_argument("--repeat")
    p.add_argument("--slab")
    args = p.parse_args(argv)
    try:
        code = score(args.session, args.repeat)
    except Refused as e:
        print(f"REFUSED, nothing scored: {e}")
        code = REFUSED
    if args.slab:
        report_slab(args.slab)
    return code


if __name__ == "__main__":
    sys.exit(main())
