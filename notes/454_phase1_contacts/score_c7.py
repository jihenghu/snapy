#!/usr/bin/env python
"""DRAFT scoring script for C7 of the #454 study. It reads what run.py's cost() saved.

usage: python score_c7.py SESSION [SESSION ...] [--slab SLAB]

Each is a directory written by run.py --case C7. Give every session, in the order
run. Those invalid by their load are reported and passed over; the first valid one
is scored, and a second valid one is the one repeat that R line 37 may ask for.
The slab is reported, never scored.
R = notes/454_net_flux_solve/rule-text-454.md at
cshsgy/snapy ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c, SHA-256
64efe95e6309193bcbf81d5d9f9f741ed2af1f49d8b31e589056eb66cf0a9833, agreed by Sihe,
Xinyue and Jiheng. C7 is its line 37, the test for floors its lines 53 to 66 (F3).
SCORE_C7.md quotes F3 and explains.

exit: 0 pass, 10 fail, 11 undecided (not passed), 12 marked (not a pass),
13 the repeat session is needed, 14 no valid session: run it again,
2 refused: nothing scored.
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
PASS, REFUSED, FAIL, UNDECIDED, MARKED, REPEAT, INVALID = 0, 2, 10, 11, 12, 13, 14

# R line 37
ROUNDS = 20
LIMIT = Fraction(15, 100)  # closure on within +15 % of closure off
COPIES = Fraction(2, 100)  # the medians of the two closure-off copies

# R line 37: a session starts only when the 1-minute load is below START_LOAD, the load
# samples are saved with it, and any recorded value above MAX_LOAD makes it invalid
START_LOAD, MAX_LOAD = 2.0, 4.0

# run.py as in the commit of this script; the decks are those of
# jihenghu/snapy b5e7f6d1bde874696659804cf96f7d3b82bd3413
PROTOTYPE = "f3ced0af4fbdfe593174af89bb7ae1f2b8123c47"
DRIVER = "5072cb7eba6eb1b911a9ea719e023416d4257803e593b06aa176211843ab7a7a"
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
    """R line 37: the difference of the two closure-off medians divided by the smaller one."""
    return abs(a - b) / min(a, b)


def load_problem(load):
    """Why a session is invalid, or None. load: the samples at the start, before each
    round and after the last one. R line 37: this is decided before the session's times
    are read; an invalid session is run again and does not count as the repeat."""
    if not load[0, 0] < START_LOAD:
        return f"the 1-minute load at the start, {float(load[0, 0])!r}, is not below {START_LOAD!r}"
    if load[:, 0].max() > MAX_LOAD:
        return f"a recorded 1-minute load, {float(load[:, 0].max())!r}, is above {MAX_LOAD!r}"
    return None


def arm_deck(deck, arm):
    """What run.py's deck_for() makes of the deck for this arm."""
    if arm != "on":
        for side in deck["dynamics"]["reconstruct"].values():
            side.pop("consistent-temperature", None)
    return deck


def floors(data, arm):
    """Names of the floors that mark this arm (F2), and of those exempt (F3).
    Agreed by Sihe (1798501946), Xinyue (1798501942) and Jiheng: F3 covers a floor in the
    untimed warm-up exactly as a timed one; any other warm-up floor marks C7 (R line 37),
    and so does a floor whose record cannot show that it meets F3. The totals run over all
    accepted steps of the arm, warm-up included, for the sums and for the step count."""
    get = lambda name: data[f"floor_{name}_{arm}"]
    count, amount = get("totals")[0].sum(0), get("amount_totals")[0].sum(0)
    step, partial = get("step_totals")[0], get("partial_totals")[0]
    steps, (mass, _, work) = get("attempts")[0], get("reference")
    # The recorder gives every floor that acted a size above zero, so a zero is no size.
    # A scale that is zero, negative, infinite or NaN leaves no ratio within these limits.
    small = lambda x, bound=ROUND_OFF: bool(0 < x <= bound)
    whole = lambda x, scale: small(np.divide(x, scale), ROUND_OFF * steps)

    def exempt(name):
        i = COLUMNS.index(name)
        by_density = small(step[i, 1]) and step[i, 3] == 0  # the total density of the cell or face
        by_value = small(step[i, 2]) and step[i, 4] == 0  # the value before the floor
        if name in PARTIAL:  # its own record, then the sums of the four
            four = small(partial[1]) and partial[2] == 0
            return by_density and four and amount[i] > 0 and whole(sum(amount[COLUMNS.index(k)] for k in PARTIAL), mass)
        if name == "face_species":
            return by_density
        if name in ("face_density", "face_pressure"):  # a face holds no mass: no run total
            return by_value
        if name in ("w_density", "w_pressure"):
            return by_value and whole(amount[i], work if name == "w_pressure" else mass)
        return False  # nan, temperature, forcing, dry_clamp, species_clamp

    hit = [k for k, n in zip(COLUMNS, count) if n]
    with np.errstate(all="ignore"):
        free = [k for k in hit if exempt(k)]
    number = {k: int(count[COLUMNS.index(k)]) for k in hit}
    return {k: n for k, n in number.items() if k not in free}, {k: n for k, n in number.items() if k in free}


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
        need("load" in a.files and "load_start" in m and "load_end" in m, "load samples are missing: before the start, in the rounds or after the last one")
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
        need(a["load"].shape == (ROUNDS, 3) and all(np.shape(m[k]) == (3,) for k in ("load_start", "load_end")), "the load samples are not complete")
        self.load = np.vstack([m["load_start"], a["load"], m["load_end"]]).astype(float)
        need(np.isfinite(self.load).all() and (self.load >= 0).all(), "a load sample is not a load")
        self.invalid = load_problem(self.load)
        self.floors = {arm: floors(a, arm) for arm in ARMS}

    def times(self):
        need(self.invalid is None, f"INVALID, its times are not read: {self.invalid}")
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
        print(f"  CPU {self.meta['pinned_cpus'][0]} of {self.meta['cpus']}, 1-minute load {float(self.load[0, 0])!r} at the start, largest {float(self.load[:, 0].max())!r}")
        print(f"  median closure off, copy 1: {float(self.off_1)!r} ns; copy 2: {float(self.off_2)!r} ns; difference {float(self.copies)!r} of the smaller")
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


def score(paths):
    """R line 37 for the sessions in the order run. Returns the exit code."""
    valid = []
    for i, path in enumerate(paths, 1):
        s = open_session(f"session {i}", path, "c7.yaml")
        if s.invalid:
            print(f"session {i} INVALID, its times are not read and it does not count as the repeat: {s.invalid}")
            print(f"  cost.npz SHA-256 {s.sha['cost.npz']}; floors that would mark it: {s.marked() or 'none'}")
        else:
            valid.append((f"session {i}", s))
    if not valid:
        print("C7 NOT SCORED: no valid session. Run it again when the machine is quiet")
        return INVALID
    need(len(valid) < 3, "more than one repeat: R line 37 allows one")
    (name, one), two = valid[0], valid[1][1] if len(valid) > 1 else None
    if two:
        same_set_up(one, two)
    read_times(name, one)
    again = one.copies > COPIES
    need(again or not two, f"the copies of {name} agree within 2 %, so R line 37 allows no repeat")
    if two:
        read_times(valid[1][0], two)
    marked = one.marked() or (two.marked() if two else {})
    one.show(name, ratio=bool(two) or not again or bool(marked))
    if two:
        two.show(f"{valid[1][0]}, the repeat, decides")
    if marked:
        print(f"C7 MARKED, not a pass (F2): {marked}")
        return MARKED
    if again and not two:
        print("C7 NOT SCORED YET: the closure-off copies differ by more than 2 %. Repeat the session once")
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
    p.add_argument("session", nargs="+")
    p.add_argument("--slab")
    args = p.parse_args(argv)
    try:
        code = score(args.session)
    except Refused as e:
        print(f"REFUSED, nothing scored: {e}")
        code = REFUSED
    if args.slab:
        report_slab(args.slab)
    return code


if __name__ == "__main__":
    sys.exit(main())
