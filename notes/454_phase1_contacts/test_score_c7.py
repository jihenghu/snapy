#!/usr/bin/env python
"""Tests of score_c7.py on MADE-UP records only; no file of a real run is read.

usage: python test_score_c7.py            the tests
       python test_score_c7.py --broken   each guard broken in turn; a test must fail each time
"""
import ast
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile
import types

import numpy as np
import torch
import yaml

yaml.safe_load = lambda f: yaml.load(f, getattr(yaml, "CSafeLoader", yaml.SafeLoader))  # the same loader, faster

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE, DRIVER = os.path.join(HERE, "score_c7.py"), os.path.join(HERE, "run.py")
with open(SOURCE) as f, open(DRIVER) as g:
    TEXT, DRIVER_TEXT = f.read(), g.read()


def load(text, source=SOURCE):
    m = types.ModuleType(os.path.basename(source)[:-3])
    m.__file__ = source
    exec(compile(text, source, "exec"), m.__dict__)
    return m


ORIGINAL = load(TEXT)
S, D = ORIGINAL, load(DRIVER_TEXT, DRIVER)
ARMS = ("on", "off_1", "off_2")
NAMES = ORIGINAL.COLUMNS
TEXTS = {}  # the unedited decks of each arm, as run.py writes them


def record(tmp, on=1_100_000, off_1=1_000_000, off_2=1_000_000, slab=False, meta=None, data=None, deck=None):
    """A made-up session. The edits meta(m), data(a) and deck(dict of decks) change it."""
    record.n += 1
    path = os.path.join(tmp, f"s{record.n}")
    os.makedirs(path)
    name, nx2 = ("c7_slab.yaml", 70) if slab else ("c7.yaml", 1)
    if name not in TEXTS or deck:
        with open(os.path.join(HERE, "decks", name)) as f:
            base = yaml.safe_load(f)
        decks = {arm: ORIGINAL.arm_deck(copy.deepcopy(base), arm) for arm in ARMS}
        if deck:
            deck(decks)
        texts = {arm: yaml.safe_dump(d, sort_keys=False) for arm, d in decks.items()}
        if not deck:
            TEXTS[name] = texts
    else:
        texts = TEXTS[name]
    for arm, text in texts.items():
        with open(os.path.join(path, f"deck-used-{arm}.yaml"), "w") as f:
            f.write(text)
    m = dict(status="DRAFT. FULL length, 20 rounds after 10 warm-up steps: no score computed by the driver", ended="all rounds taken",
             prototype=ORIGINAL.PROTOTYPE, build_options=ORIGINAL.BUILD, deck=name, deck_sha256=ORIGINAL.DECKS[name], driver_sha256=ORIGINAL.DRIVER,
             package=dict(snapy="3.2.18.dev18+gf3ced0a", kintera="2.7.8", torch="made up", numpy="", python="", libraries_sha256={"made-up.so": "0"}),
             deck_used={f"deck-used-{a}.yaml": ORIGINAL.sha256(os.path.join(path, f"deck-used-{a}.yaml")) for a in ARMS},
             acoustic_filter="absent", threads=1, pinned_cpus=[3], cpus=32, load_start=[0.5] * 3, load_end=[0.5] * 3, columns=list(ARMS), settings=dict(ORIGINAL.SETTINGS, rounds=20))
    # an even spread about each median, so that the medians are exact
    spread = np.array([k * s for k in range(1, 11) for s in (-1, 1)])
    a = dict(stage_ns=np.stack([v + spread for v in (on, off_1, off_2)], 1).astype(np.int64), redo=np.zeros((20, 3), np.int64), load=np.full((20, 3), 0.5))
    a.update(saved_u=np.ones((7, 1, nx2, 390)), saved_w=np.ones((7, 1, nx2, 390)))
    for arm in ARMS:
        a.update({f"floor_{k}_{arm}": np.zeros(s, np.int64 if k in ("totals", "attempts") else float) for k, s in ORIGINAL.FLOORS.items()})
        a[f"floor_attempts_{arm}"][0] = ORIGINAL.STEPS[arm]
        a[f"floor_reference_{arm}"][:] = 1.0
    if data:
        data(a)
    np.savez(os.path.join(path, "cost.npz"), **a)
    if meta:
        meta(m)
    with open(os.path.join(path, "meta.json"), "w") as f:
        json.dump(m, f)
    return path


record.n = 0


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = S.main(list(args))
    return code, out.getvalue()


def expect(code, text, *args):
    got, out = run(*args)
    assert got == code, f"exit {got}, not {code}: {out}"
    assert text in out, f"{text!r} is not in: {out}"
    return out


def put(key, value):
    return lambda a: a.__setitem__(key, value)


def at(key, index, value):
    return lambda a: a[key].__setitem__(index, value)


def floor(name, arm="on", kept=0, change=1e-14, amount=1e-15, partial=None, value=None, lost=0.0, own_lost=None):
    """A floor `name` that acted once, with its largest sum per cell over a step."""
    i = NAMES.index(name)

    def edit(a):
        a[f"floor_totals_{arm}"][kept, 1, i] += 1
        a[f"floor_amount_totals_{arm}"][kept, 1, i] += amount
        a[f"floor_step_totals_{arm}"][kept, i] = [1.0, change, change if value is None else value, *[lost if own_lost is None else own_lost] * 2]
        if name in ORIGINAL.PARTIAL:
            a[f"floor_partial_totals_{arm}"][kept] = [1.0, change if partial is None else partial, lost]
    return edit


def both(*edits):
    return lambda a: [e(a) for e in edits]


# ------------------------------------------------------------------ verdicts
def test_pass(t):
    out = expect(0, "C7 PASS", record(t))
    assert "median closure on: 1100000.0 ns" in out and "exactly 1/10" in out, out


def test_limit(t):
    expect(0, "C7 PASS", record(t, on=1_150_000))  # exactly +15 %
    expect(10, "C7 FAIL", record(t, on=1_150_001))  # just above
    expect(10, "C7 FAIL", record(t, on=1_500_000))


def test_off_median_is_over_both_copies(t):
    # The copies' medians are 1000000 and 1019000, their mean is 1009500, the median
    # of all 40 is 1001000. Closure on at +15 % of the mean must fail.
    def edit(a):
        a["stage_ns"][:, 1] = 1_000_000
        a["stage_ns"][:, 2] = [1_002_000] * 9 + [1_019_000] * 11
        a["stage_ns"][:, 0] = 1_152_000
    out = expect(10, "C7 FAIL", record(t, data=edit))
    assert "both copies: 1001000.0 ns" in out, out


def test_two_percent(t):
    expect(0, "C7 PASS", record(t, off_2=1_020_000))  # exactly 2 % of the smaller
    out = expect(13, "NOT SCORED YET", record(t, off_2=1_020_001))
    assert "median closure on" not in out and "not shown" in out, out
    expect(13, "NOT SCORED YET", record(t, off_1=1_020_001))
    expect(13, "NOT SCORED YET", record(t, off_2=1_020_300))  # below 2 % of the larger


def test_repeat_decides(t):
    noisy = record(t, on=1_500_000, off_2=1_100_000)
    out = expect(0, "C7 PASS", noisy, record(t))
    assert "session 1:" in out and "session 2, the repeat, decides" in out and out.count("median closure on:") == 2, out
    expect(10, "C7 FAIL", record(t, off_2=1_100_000), record(t, on=1_200_000))


def test_repeat_undecided(t):
    noisy = record(t, off_2=1_100_000)
    expect(11, "UNDECIDED, NOT PASSED", noisy, record(t, off_2=1_020_001))


def test_repeat_not_allowed(t):
    bad = record(t, data=put("stage_ns", np.zeros((20, 3), np.int64)))  # its times must not be reached
    expect(2, "allows no repeat", record(t), bad)


def test_repeat_must_match(t):
    noisy = record(t, off_2=1_100_000)
    expect(2, "the first session again", noisy, noisy)
    expect(2, "differ in saved_u", noisy, record(t, data=at("saved_u", (0, 0, 0, 9), 2.0)))
    expect(2, "differ in saved_w", noisy, record(t, data=at("saved_w", (0, 0, 0, 9), 2.0)))
    expect(2, "differ in package", noisy, record(t, meta=lambda m: m["package"].update(libraries_sha256={"made-up.so": "1"})))
    expect(2, "differ in cpus", noisy, record(t, meta=put("cpus", 8)))
    expect(2, "session 2: 19 rounds", noisy, record(t, meta=lambda m: m["settings"].update(rounds=19)))
    expect(2, "session 2: stage_ns has", noisy, record(t, data=at("stage_ns", (0, 0), 0)))


# ------------------------------------------------------------------ slab
def test_slab(t):
    ok, slab = record(t), record(t, on=1_900_000, off_2=1_200_000, slab=True, data=floor("nan"))
    out = expect(0, "REPORTED, NOT SCORED", ok, "--slab", slab)
    assert out.count("C7 PASS") == 1 and "FAIL" not in out and "would mark a scored run: {'on': {'nan': 1}}" in out, out
    expect(0, "2-D slab not reported: slab: the deck is c7.yaml", ok, "--slab", ok)
    expect(2, "session 1: the deck is c7_slab.yaml", slab)
    expect(10, "REPORTED, NOT SCORED", record(t, on=1_200_000), "--slab", record(t, slab=True))
    expect(0, "2-D slab not reported: slab: stage_ns has", ok, "--slab", record(t, slab=True, data=at("stage_ns", (0, 0), 0)))


# ------------------------------------------------------------------ refusals
def refuse(text, t, **edit):
    expect(2, text, record(t, **edit))


def test_missing_files(t):
    for name in ("meta.json", "cost.npz"):
        path = record(t)
        os.remove(os.path.join(path, name))
        expect(2, f"{name} is missing", path)
    path = record(t)
    with open(os.path.join(path, "cost.npz"), "wb") as f:
        f.write(b"broken")
    expect(2, "cannot be read as a C7 record", path)


def test_deck_and_driver(t):
    refuse("wrong deck", t, meta=put("deck_sha256", "0" * 64))
    refuse("wrong driver", t, meta=put("driver_sha256", "0" * 64))
    refuse("the acoustic filter", t, meta=put("acoustic_filter", "present"))
    refuse("an arm's deck is missing", t, meta=lambda m: m["deck_used"].pop("deck-used-off_2.yaml"))
    refuse("deck-used-on.yaml is missing or not", t, meta=lambda m: m["deck_used"].update({"deck-used-on.yaml": "0"}))
    path = record(t)
    os.remove(os.path.join(path, "deck-used-off_1.yaml"))
    expect(2, "deck-used-off_1.yaml is missing", path)
    refuse("is not the deck of arm off_1", t, deck=lambda d: d.update(off_1=d["on"]))
    refuse("is not the deck of arm on", t, deck=lambda d: d.update(on=d["off_1"]))
    refuse("is not the deck of arm on", t, deck=lambda d: d["on"]["dynamics"].update(precision="float32"))
    refuse("is not the deck of arm off_2", t, deck=lambda d: d["off_2"]["dynamics"].update({"face-event-counts": False}))


def test_deck_beside_the_script(t):
    path, old = record(t), S.HERE
    S.HERE = os.path.join(t, "elsewhere")
    os.makedirs(os.path.join(S.HERE, "decks"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "decks", "c7_slab.yaml"), os.path.join(S.HERE, "decks", "c7.yaml"))
    try:
        expect(2, "beside this script is not", path)
    finally:
        S.HERE = old


def test_length(t):
    refuse("19 rounds, not 20", t, meta=lambda m: m["settings"].update(rounds=19))
    refuse("21 rounds, not 20", t, meta=lambda m: m["settings"].update(rounds=21))
    refuse("not complete", t, meta=put("status", "DRAFT. SHORT run, 2 rounds: unscored"))
    refuse("not complete", t, meta=put("ended", "stopped"))
    refuse("a round or an arm is missing", t, data=lambda a: a.update(stage_ns=a["stage_ns"][:19]))
    refuse("a round or an arm is missing", t, data=lambda a: a.update(redo=a["redo"][:19]))


def test_settings(t):
    other = {"case": "C2", "rule": "P", "closure": "off", "lower": 0.8, "g": -10.0, "wind": 4.0, "dt": 110.0, "seed": 1,
             "ends": "copy", "warm": 9, "warm_arm": "off_1", "other_build": True}
    assert set(other) == set(ORIGINAL.SETTINGS)
    for key, value in other.items():
        refuse(f"setting {key} is", t, meta=lambda m: m["settings"].update({key: value}))


def test_build(t):
    for version in ("3.2.18.dev18+gb5e7f6d", "3.2.18.dev18+gf3ced0a.d20261228", "3.2.18", "3.2.18+gf3c"):
        refuse("not a clean build of the prototype", t, meta=lambda m: m["package"].update(snapy=version))
    refuse("not a clean build of the prototype", t, meta=put("prototype", "0" * 40))
    refuse("kintera 2.7.7", t, meta=lambda m: m["package"].update(kintera="2.7.7"))
    refuse("build options", t, meta=put("build_options", "CMAKE_BUILD_TYPE=Release CUDA=ON NETCDF=ON BUILD_TESTS=OFF"))
    refuse("no library hashes", t, meta=lambda m: m["package"].update(libraries_sha256={}))


def test_pinned_and_one_thread(t):
    refuse("2 threads", t, meta=put("threads", 2))
    for cpus in ([1, 2], [], None):
        refuse("not pinned", t, meta=put("pinned_cpus", cpus))


def test_arrays(t):
    refuse("an arm is missing", t, meta=put("columns", ["on", "off_1"]))
    refuse("an arm is missing", t, data=lambda a: a.pop("stage_ns"))
    refuse("an arm is missing", t, data=lambda a: a.pop("redo"))
    refuse("a round or an arm is missing", t, data=lambda a: a.update(stage_ns=a["stage_ns"][:, :2]))
    refuse("a round or an arm is missing", t, data=lambda a: a.update(stage_ns=a["stage_ns"].astype(float)))
    refuse("not positive", t, data=at("stage_ns", (4, 1), 0))
    refuse("a timed step was rejected", t, data=at("redo", (4, 1), 1))
    for key in ("saved_u", "saved_w"):
        refuse("the saved state is missing", t, data=lambda a: a.pop(key))
        refuse("wrong precision", t, data=lambda a: a.update({key: a[key].astype(np.float32)}))
        refuse("is not the saved state of this deck", t, data=at(key, (0, 0, 0, 5), np.nan))
        refuse("is not the saved state of this deck", t, data=lambda a: a.update({key: a[key][..., :389]}))


def test_floor_record_is_there(t):
    for arm in ARMS:
        for k in ORIGINAL.FLOORS:
            refuse("the floor record is missing", t, data=lambda a: a.pop(f"floor_{k}_{arm}"))
        refuse(f"the floor record of {arm} does not cover", t, data=at(f"floor_attempts_{arm}", 0, 20))
        refuse(f"the floor record of {arm} does not cover", t, data=at(f"floor_attempts_{arm}", 1, 1))
    refuse("is not a floor record of the prototype", t, data=put("floor_totals_on", np.zeros((2, 4, 13), np.int64)))


# ------------------------------------------------------------------ load
UNREAD = np.zeros((20, 3), np.int64)  # times the script refuses as soon as it reads them


def busy(t, where="load_end", value=9.0, **times):
    """An invalid session. Its times must not be reached unless given."""
    data = None if times else put("stage_ns", UNREAD)
    return record(t, meta=put(where, [value, 0.5, 0.5]), data=data, **times)


def test_load_samples_are_needed(t):
    refuse("load samples are missing", t, data=lambda a: a.pop("load"))
    for key in ("load_start", "load_end"):
        refuse("load samples are missing", t, meta=lambda m: m.pop(key))
        refuse("the load samples are not complete", t, meta=put(key, [0.5]))
        refuse("the load samples are not complete", t, meta=put(key, None))
        refuse("a load sample is not a load", t, meta=put(key, [-1.0, 0.5, 0.5]))
    refuse("the load samples are not complete", t, data=lambda a: a.update(load=a["load"][:19]))
    refuse("a load sample is not a load", t, data=at("load", (3, 0), np.nan))


def test_load_limits(t):
    invalid = lambda text, **k: expect(14, text, record(t, **k))
    invalid("2.0, is not below 2.0", meta=put("load_start", [2.0, 0.5, 0.5]))  # exactly 2
    expect(0, "C7 PASS", record(t, meta=put("load_start", [float(np.nextafter(2.0, 0)), 0.5, 0.5])))
    expect(0, "C7 PASS", record(t, data=at("load", (0, 0), 3.0)))  # 2 is for the start only
    high = float(np.nextafter(4.0, 5))
    for i in (0, 10, 19):
        expect(0, "C7 PASS", record(t, data=at("load", (i, 0), 4.0)))  # exactly 4
        invalid("is above 4.0", data=at("load", (i, 0), high))
    expect(0, "C7 PASS", record(t, meta=put("load_end", [4.0, 0.5, 0.5])))
    invalid("is above 4.0", meta=put("load_end", [high, 0.5, 0.5]))
    expect(0, "C7 PASS", record(t, data=at("load", (slice(None), slice(1, 3)), 50.0), meta=put("load_start", [0.5, 50.0, 50.0])))  # the 1-minute value only


def test_invalid_is_decided_before_the_times(t):
    for where in ("load_start", "load_end"):
        out = expect(14, "session 1 INVALID", busy(t, where))
        assert "stage_ns" not in out and " ns" not in out and "no valid session" in out, out
    out = expect(14, "no valid session", busy(t), busy(t))
    assert "session 2 INVALID" in out, out
    out = expect(0, "slab: INVALID, its times are not read", record(t), "--slab", record(t, slab=True, meta=put("load_end", [9.0] * 3), data=put("stage_ns", UNREAD)))


def test_invalid_then_valid(t):
    """The rerun is scored as the first session, not as a repeat."""
    out = expect(0, "C7 PASS", busy(t), record(t))
    assert "session 1 INVALID" in out and "session 2:" in out and "the repeat, decides" not in out, out
    expect(10, "C7 FAIL", busy(t), record(t, on=1_200_000))
    expect(0, "C7 PASS", record(t), busy(t))
    expect(2, "session 1: load samples are missing", record(t, meta=lambda m: m.pop("load_end")), record(t))
    expect(12, "C7 MARKED", busy(t), record(t, data=floor("dry_clamp")))


def test_invalid_does_not_use_up_the_repeat(t):
    noisy = record(t, on=1_500_000, off_2=1_100_000)
    out = expect(0, "C7 PASS", busy(t), noisy, record(t))
    assert "session 3, the repeat, decides" in out, out
    out = expect(13, "NOT SCORED YET", busy(t), noisy)
    assert "median closure on" not in out, out
    expect(13, "NOT SCORED YET", noisy, busy(t))
    expect(0, "C7 PASS", noisy, busy(t), record(t))
    expect(11, "UNDECIDED", noisy, busy(t), record(t, off_2=1_100_000))
    expect(2, "more than one repeat", noisy, record(t, off_2=1_100_000), record(t))
    expect(2, "allows no repeat", busy(t), record(t), record(t, data=put("stage_ns", UNREAD)))


# ------------------------------------------------------------------ the driver, with a stand-in for snapy
class Stub:
    """Stands in for run.py's Column: no snapy, no stage."""
    warm_up, timed = None, None  # edits of the floor record in the 5th warm-up step and in the 10th round, closure on

    def __init__(self, cfg, path, test_only, w, args):
        with open(path, "w") as f:
            yaml.safe_dump(cfg, f, sort_keys=False)
        self.arm, self.steps, self.mesh = os.path.basename(path)[10:-5], 0, self
        self.state = [{k: w.clone() for k in ("hydro_u", "hydro_w")}]
        self.buf = {f"floor_{k}": torch.from_numpy(np.zeros(s, np.int64 if k in ("totals", "attempts") else float)) for k, s in ORIGINAL.FLOORS.items()}
        self.buf["floor_reference"][:] = 1.0
        self.buf.update({f"floor_{k}": torch.zeros(1) for k in ("size_totals", "cell_totals")})

    set_cycle = fill = stage = lambda self, *a: None

    def forward(self, state, dt, stage):
        Stub.clock += 1_100_000 if self.arm == "on" else 1_000_000

    def check_redo(self, state):
        self.buf["floor_attempts"][0] += 1
        edit = {5: Stub.warm_up, 21: Stub.timed}.get(int(self.buf["floor_attempts"][0])) if self.arm == "on" else None
        if edit:
            edit({f"{k}_on": q.numpy() for k, q in self.buf.items()})  # shares the memory
        return 0


def drive(t, loads, rounds="20"):
    """run.py --case C7 with made-up loads, clock and package. Returns its directory."""
    record.n += 1
    path, loads, Stub.clock = os.path.join(t, f"d{record.n}"), iter(loads), 0
    old = os.getloadavg, os.sched_getaffinity, sys.argv
    D.Column, D.time = Stub, types.SimpleNamespace(perf_counter_ns=lambda: Stub.clock)
    D.start = lambda cfg, args: torch.ones(7, 1, 1, 390, dtype=torch.float64)
    D.package = lambda: dict(snapy="3.2.18.dev18+gf3ced0a", kintera="2.7.8", libraries_sha256={"made-up.so": "0"})
    os.getloadavg, os.sched_getaffinity = lambda: (next(loads), 0.5, 0.5), lambda pid: {3}
    sys.argv = ["run.py", "--case", "C7", "--rule", "D", "--rounds", rounds, "--out", path]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            D.main()
    finally:
        os.getloadavg, os.sched_getaffinity, sys.argv = old
    return path


def test_driver_saves_the_load(t):
    """At the start, before each of the 20 rounds and after the last one."""
    path = drive(t, [1.5] + [1.0 + 0.01 * k for k in range(20)] + [3.0])
    with open(os.path.join(path, "meta.json")) as f:
        m = json.load(f)
    assert (m["load_start"], m["load_end"]) == ([1.5, 0.5, 0.5], [3.0, 0.5, 0.5]), m
    with np.load(os.path.join(path, "cost.npz")) as a:
        assert a["load"].tolist() == [[1.0 + 0.01 * k, 0.5, 0.5] for k in range(20)]
    out = expect(0, "C7 PASS", path)  # the script reads what the driver writes
    assert "1-minute load 1.5 at the start, largest 3.0" in out, out
    expect(14, "is above 4.0", drive(t, [1.5] + [1.0] * 20 + [4.5]))


def warm(t, code, edit=None, timed=None):
    """A session of the driver with a made-up floor in the warm-up, and maybe one in a round."""
    Stub.warm_up, Stub.timed = edit, timed
    try:
        path = drive(t, [0.5] * 22)
    finally:
        Stub.warm_up = Stub.timed = None
    out = expect(code, "C7 PASS" if code == 0 else "C7 MARKED, not a pass", path)
    assert code or "(F3): {" in out, out


NEVER = ("nan", "temperature", "forcing", "dry_clamp", "species_clamp")
EXEMPTIBLE = [k for k in NAMES if k not in NEVER]


def test_warm_up_exempt(t):
    for name in EXEMPTIBLE:
        warm(t, 0, floor(name, change=1e-13))


def test_warm_up_over_the_limit(t):
    for name in EXEMPTIBLE:
        warm(t, 12, floor(name, change=1.01e-13))


def test_warm_up_never_exempt(t):
    for name in NEVER:
        for change in (1e-300, 1.0):
            warm(t, 12, floor(name, change=change, amount=1e-300))


def test_warm_up_counts_in_the_run_total(t):
    part = 0.6e-13 * 31  # each alone is within 1e-13 x 31 steps, both together are not
    for one, two in (("w_density", "w_density"), ("w_pressure", "w_pressure"), ("species", "w_species")):
        warm(t, 0, floor(one, amount=part))
        warm(t, 0, None, floor(two, amount=part))
        warm(t, 12, floor(one, amount=part), floor(two, amount=part))
    warm(t, 12, floor("w_density", amount=1.01e-13 * 31))
    warm(t, 0, floor("w_density", amount=1e-13 * 31))


# incomplete records, by the gap of 4e7b2d9c they show
def no_own_record(name, arm="on"):
    """The sum of the four partial densities is there, this floor's own size is not."""
    return floor(name, arm, change=np.inf, partial=1e-14, own_lost=-1.0)


def test_warm_up_incomplete_flagged(t):
    for name in EXEMPTIBLE:
        warm(t, 12, floor(name, change=np.inf, lost=-1.0))


def test_warm_up_incomplete_own_record(t):
    for name in ORIGINAL.PARTIAL:
        warm(t, 12, no_own_record(name))
        warm(t, 12, floor(name, own_lost=-1.0))
        warm(t, 12, floor(name, lost=-1.0, own_lost=0.0))  # the sum of the four is not recorded


def test_warm_up_incomplete_zero_size(t):
    for name in EXEMPTIBLE:
        warm(t, 12, floor(name, change=0.0))
        if not name.startswith("face"):
            warm(t, 12, floor(name, amount=0.0))
    warm(t, 12, both(floor("species", amount=0.0), floor("w_species")))  # one of two has no amount


def test_warm_up_incomplete_start(t):
    for name, k in (("species", 0), ("w_density", 0), ("w_pressure", 2)):
        for scale in (np.inf, np.nan, 0.0):
            warm(t, 12, both(floor(name), at("floor_reference_on", k, scale)))


def test_driver_does_not_start_at_load_2(t):
    for load in (2.0, 50.0):
        n = record.n + 1
        try:
            drive(t, [load] * 22)
        except SystemExit as e:
            assert "C7 not started" in str(e), e
        else:
            raise AssertionError("started")
        assert not os.path.exists(os.path.join(t, f"d{n}")), "a directory was made"
    drive(t, [float(np.nextafter(2.0, 0))] * 22)
    drive(t, [50.0] * 4, rounds="2")  # a short trial may run on a busy machine


# ------------------------------------------------------------------ floors
def marks(t, edit):
    out = expect(12, "C7 MARKED, not a pass", record(t, data=edit))
    assert "median closure on:" in out and "PASS" not in out, out


def exempt(t, edit):
    out = expect(0, "C7 PASS", record(t, data=edit))
    assert "(F3): {" in out, out


def test_floor_marks(t):
    for name in NAMES:
        marks(t, floor(name, change=1.0))
    for arm in ARMS:
        marks(t, floor("dry_clamp", arm))
    expect(12, "C7 MARKED", record(t, on=1_500_000, data=floor("nan")))
    expect(12, "C7 MARKED", record(t, off_2=1_100_000, data=floor("nan")))  # no repeat can remove a mark
    expect(12, "C7 MARKED", record(t, off_2=1_100_000), record(t, data=floor("nan")))
    expect(0, "C7 PASS", record(t, data=floor("nan", kept=1)))  # a rejected attempt does not mark


def test_floor_exemption(t):
    for name in NAMES:
        (marks if name in NEVER else exempt)(t, floor(name, change=1e-13))
        if name not in NEVER:
            marks(t, floor(name, change=1.01e-13))
            marks(t, floor(name, lost=1.0))  # no scale
            marks(t, floor(name, lost=-1.0))  # not recorded
            marks(t, floor(name, change=float("nan")))
            marks(t, floor(name, change=0.0))  # a size of zero is no size


def test_floor_incomplete_in_each_arm(t):
    for arm in ARMS:
        marks(t, no_own_record("species", arm))
        marks(t, floor("w_species", arm, amount=0.0))
        marks(t, both(floor("w_pressure", arm), at(f"floor_reference_{arm}", 2, np.inf)))


def test_floor_scales(t):
    for name in ("w_density", "w_pressure", "face_density", "face_pressure"):  # the value before the floor
        exempt(t, floor(name, change=1.0, value=1e-14))
        marks(t, floor(name, change=1e-14, value=1.0))
    exempt(t, floor("face_species", change=1e-14, value=1.0))  # the face's total density
    marks(t, floor("face_species", change=1.0, value=1e-14))
    marks(t, floor("species", change=1e-14, partial=2e-13))  # the sum over the partial densities


def test_floor_run_total(t):
    limit = 1e-13 * 31
    for name in ("density", "species", "species_roundoff", "w_species", "w_density", "w_pressure"):
        exempt(t, floor(name, amount=limit))
        marks(t, floor(name, amount=1.01 * limit))
    marks(t, both(floor("species", amount=0.6 * limit), floor("w_species", amount=0.6 * limit)))  # one floor type
    exempt(t, both(floor("w_density", amount=0.6 * limit), floor("w_pressure", amount=0.6 * limit)))  # two floor types
    exempt(t, floor("face_density", amount=1.0))  # a face holds no mass
    marks(t, both(floor("w_pressure", amount=limit), at("floor_reference_on", 2, 0.5)))
    exempt(t, both(floor("w_pressure", amount=limit), at("floor_reference_on", 0, 0.5)))
    marks(t, both(floor("w_density", amount=limit), at("floor_reference_on", 0, 0.5)))
    for scale in (0.0, -1.0):  # no scale, no exemption
        marks(t, both(floor("w_density"), at("floor_reference_on", 0, scale)))


TESTS = [v for k, v in list(globals().items()) if k.startswith("test_")]


def failures(first_only=False):
    out = []
    with tempfile.TemporaryDirectory() as t:
        for test in TESTS:
            try:
                test(t)
            except (Exception, SystemExit) as e:
                out.append((test.__name__, f"{type(e).__name__}: {str(e)[:300]}"))
                if first_only:
                    break
    return out


# ------------------------------------------------------------------ broken guards
SWAPS = [
    ("ok = last.extra <= LIMIT", "ok = last.extra < LIMIT"), ("ok = last.extra <= LIMIT", "ok = True"),
    ("LIMIT = Fraction(15, 100)", "LIMIT = Fraction(16, 100)"), ("COPIES = Fraction(2, 100)", "COPIES = Fraction(3, 100)"),
    ("again = one.copies > COPIES", "again = one.copies >= COPIES"), ("again = one.copies > COPIES", "again = False"),
    ("if last.copies > COPIES", "if False"), ("if again and not two", "if False"), ("/ min(a, b)", "/ max(a, b)"),
    ("abs(a - b)", "(b - a)"), ("last = two or one", "last = one"), ("        if s.invalid:", "        if False:"), ("if not valid:", "if len(valid) < len(paths):"), ("median(ns[:, 1:].ravel())", "median(ns[:, 1])"),
    ("median(ns[:, 1:].ravel())", "(self.off_1 + self.off_2) / 2"), ("ratio=bool(two) or not again or bool(marked)", "ratio=True"),
    ("if marked:", "if False:"), ("one.marked() or (two.marked() if two else {})", "one.marked()"),
    ("one.marked() or (two.marked() if two else {})", "two.marked() if two else {}"),
    ("if not load[0, 0] < START_LOAD", "if not load[0, 0] <= START_LOAD"), ("if not load[0, 0] < START_LOAD", "if False"),
    ("if load[:, 0].max() > MAX_LOAD", "if load[:, 0].max() >= MAX_LOAD"), ("if load[:, 0].max() > MAX_LOAD", "if False"),
    ("if load[:, 0].max() > MAX_LOAD", "if load.max() > MAX_LOAD"),
    ("np.vstack([m[\"load_start\"], a[\"load\"], m[\"load_end\"]])", "np.vstack([a[\"load\"], m[\"load_end\"]])"),
    ("np.vstack([m[\"load_start\"], a[\"load\"], m[\"load_end\"]])", "np.vstack([m[\"load_start\"], a[\"load\"]])"),
    ("floors(a, arm) for arm in ARMS}", "floors(a, arm) for arm in ARMS[1:]}"),  # the warm-up is run with arm "on"
    ("self.invalid = load_problem(self.load)", "self.invalid = load_problem(self.load); a[\"stage_ns\"].min() > 0 or need(False, \"stage_ns read early\")"), ('get("totals")[0].sum(0)', 'get("totals").sum((0, 1))'),
    ("ROUND_OFF = 1e-13", "ROUND_OFF = 1e-12"), ("0 < x <= bound", "0 < x < bound"), ("ROUND_OFF * steps", "ROUND_OFF"),
    ("small(partial[1])", "True"), ("and partial[2] == 0", ""), ("small(step[i, 1]) and step[i, 3] == 0", "small(step[i, 1])"),
    ("small(step[i, 1]) and", ""), ("small(step[i, 2]) and step[i, 4] == 0", "small(step[i, 2])"), ("small(step[i, 2]) and", ""),
    ("return by_density and four", "return four"), ("four and amount[i] > 0", "four"), ("0 < x <= bound", "0 <= x <= bound"),
    ("small(np.divide(x, scale), ROUND_OFF * steps)", "bool(x / scale <= ROUND_OFF * steps)"),
    ("            return by_density\n", "            return by_value\n"), ("            return by_value\n", "            return by_density\n"),
    ("            return by_value\n", "            return by_value and whole(amount[i], mass)\n"), ("return by_value and whole", "return by_density and whole"),
    ("by_value and whole(amount[i], work if name == \"w_pressure\" else mass)", "by_value"), ("work if name", "mass if name"),
    ("sum(amount[COLUMNS.index(k)] for k in PARTIAL)", "amount[i]"),
    ("return False  # nan", "return True  # nan"),
]


DRIVER_SWAPS = [
    ("if args.rounds >= RULE_ROUNDS and not load[0] < START_LOAD:", "if False:"), ("not load[0] < START_LOAD", "not load[0] <= START_LOAD"),
    ("if args.rounds >= RULE_ROUNDS and not", "if not"), ("START_LOAD = 2.0", "START_LOAD = 4.0"),
    ("load_start=load_start, ", ""), (", load_end=load_end", ""), ("load_end = os.getloadavg()", "load_end = load[-1]"),
    ("        load.append(os.getloadavg())", "        load.append(load_start)"),
]


def broken():
    """Every need() of the script always true, every setting and the swaps above."""
    tree = ast.parse(TEXT)
    lines = TEXT.splitlines(keepends=True)
    start = lambda node: sum(len(x) for x in lines[: node.lineno - 1]) + len(lines[node.lineno - 1].encode()[: node.col_offset].decode())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "need":
            old = ast.get_source_segment(TEXT, node.args[0])
            i = start(node.args[0])
            yield f"line {node.lineno}: need({' '.join(old.split())[:70]})", TEXT[:i] + "True" + TEXT[i + len(old):]
    for key in ORIGINAL.SETTINGS:
        yield f"setting {key}", TEXT.replace("\nARMS = [", f"\ndel SETTINGS[{key!r}]\nARMS = [", 1)
    for old, new in SWAPS:
        assert TEXT.count(old) == 1, old
        yield f"{old.strip()}  ->  {new.strip() or '(removed)'}", TEXT.replace(old, new)
    for old, new in DRIVER_SWAPS:
        assert DRIVER_TEXT.count(old) == 1, old
        yield f"run.py: {old.strip()}  ->  {new.strip() or '(removed)'}", DRIVER_TEXT.replace(old, new)


def caught(text):
    global S, D
    driver = "def march(" in text
    S, D = (ORIGINAL, load(text, DRIVER)) if driver else (load(text), D)
    return failures(first_only=True)


def main():
    bad = failures()
    for name, text in bad:
        print("FAILED", name, text)
    print(f"{len(TESTS) - len(bad)} of {len(TESTS)} tests pass on made-up records")
    if bad or "--broken" not in sys.argv:
        return bool(bad)
    guards, missed = list(broken()), 0
    total = len(guards)
    with multiprocessing.get_context("spawn").Pool(6) as pool:
        for (name, _), hit in zip(guards, pool.imap(caught, [text for _, text in guards])):
            missed += not hit
            print(f"{'caught by ' + hit[0][0] if hit else 'NOT CAUGHT'} | {name}", flush=True)
    print(f"{total - missed} of {total} broken guards are caught")
    return bool(missed)


if __name__ == "__main__":
    sys.exit(main())
