# C1 to C4: deck-table rows and readings (#454 study, phase 1)

**Status of the rows and the gate note below them:** agreed by Sihe (1798506081.568669), Xinyue (1798513759.987669) and Jiheng.

**Xinyue's two points (1798504982.357539) match the files.**

- **C3:** the deck has only g = -10 ([c3.yaml:27](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L27)). `run.py` sets g = -1e-6 for the other half of the runs: [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40) lists both values, and [run.py:59](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L59) writes the chosen one into the deck.
- **C2 to C4:** the rows name the decks at jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413`.

**Separate, not changed here:** [plan:376](https://github.com/jihenghu/snapy/blob/9a08bef3d3da0d1d30e7eb6effd1753f9e9a3c2b/notes/454_net_flux_solve/prototype-plan-454-v2.md?plain=1#L376) still names the older deck commit `aee8e3d89d2aabb11ff2a87696a2c8148e9956e2`. It is due for the later edit, before the first scored contact run.

## Sources

| Name | Commit | File |
|---|---|---|
| R, the rule file | cshsgy/snapy `ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c` | `notes/454_net_flux_solve/rule-text-454.md` |
| test, reconstruct.hpp; the scored commit | jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` | `tests/test_consistent_temperature.py`, `src/recon/reconstruct.hpp` |
| decks, run.py | jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413` | `notes/454_phase1_contacts/decks/`, `notes/454_phase1_contacts/run.py` |
| draft, plan | jihenghu/snapy `9a08bef3d3da0d1d30e7eb6effd1753f9e9a3c2b` | `notes/454_net_flux_solve/rule-draft-454-v2.md`, `prototype-plan-454-v2.md` |

[R:16](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L16) asks for three things in each row: the deck's name, its full commit SHA and the state of the filter key (`dynamics/acoustic-filter`). The other lines are settings. Every scored run uses the prototype at `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47`.

## Row C1

| Item | Value | Source |
|---|---|---|
| Deck | `tests/test_consistent_temperature.py:24-81` | jihenghu/snapy `f3ced0af4fbdfe593174af89bb7ae1f2b8123c47` |
| Filter key | absent | [test:35-41](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L35-L41) |
| Grid | 384 x 500 m, one column | [test:32-33](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L32-L33) |
| x1 ends | reflecting | [test:43](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L43) |
| Gravity | g = 0 | [test:45](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L45) |
| Vapour, below/above | 0.65/0.05 | [test:65-67](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L65-L67) |
| Temperature | 348 K | [test:51](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L51) |
| Wind, steps | -40 m/s, 80 x 0.3125 s | [test:84](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L84) |
| Scheme | 0, no design A key | [test:44](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L44) |
| Gate | default 0.01 m/s, not set in the deck | [R:11](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L11), [reconstruct.hpp:130](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/src/recon/reconstruct.hpp#L130) |
| Added by the driver: closure | `consistent-temperature: true`, vertical | on: [R:21](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L21); key name: [R:11](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L11); vertical: [test:88](https://github.com/jihenghu/snapy/blob/f3ced0af4fbdfe593174af89bb7ae1f2b8123c47/tests/test_consistent_temperature.py#L88) |
| Added by the driver: floor counts | `face-event-counts: true` | [R:49](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L49), [R:64](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L64) |

## Row C2

| Item | Value | Source |
|---|---|---|
| Deck | `notes/454_phase1_contacts/decks/c2.yaml` | jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413` |
| Filter key | absent | [c2.yaml:16-23](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L16-L23) |
| Grid | 384 x 500 m, one column | [c2.yaml:13-14](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L13-L14) |
| x1 ends | `custom`, filled by the driver | [c2.yaml:25](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L25) |
| Gravity | g = 0 | [c2.yaml:27](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L27) |
| Vapour, below/above | 0.65/0.05 | [R:23](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L23), [run.py:39](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L39), [run.py:91](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L91) |
| Temperature | 348 K | [run.py:29](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L29) |
| Wind | -4 m/s (downward) scored; -40 m/s reported only | [R:23](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L23), [run.py:39](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L39) |
| Steps | 27.5 s and 110 s, 2200 s in all | [R:23](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L23), [run.py:39](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L39) |
| Scheme and face rule, as written | scheme 1, rule D (`donor`) | [c2.yaml:26](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L26) |
| Closure and gate, as written | on (vertical), gate 0 | [c2.yaml:21](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L21) |
| Floor counts | `face-event-counts: true` | [c2.yaml:18](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c2.yaml#L18) |

## Row C3

| Item | Value | Source |
|---|---|---|
| Deck | `notes/454_phase1_contacts/decks/c3.yaml` | jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413` |
| Filter key | absent | [c3.yaml:16-23](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L16-L23) |
| Grid | 384 x 500 m, one column | [c3.yaml:13-14](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L13-L14) |
| x1 ends | reflecting | [c3.yaml:25](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L25) |
| Gravity in the deck | g = -10 only | [c3.yaml:27](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L27) |
| Gravity set by `run.py` | g = -1e-6 for the other half of the runs | [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40), [run.py:59](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L59); both values: [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25) |
| Vapour, below/above | 0.80/0.05 and 0.90/0.05 | [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25), [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40), [run.py:91](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L91) |
| Temperature | 348 K | [run.py:29](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L29) |
| Wind | at rest | [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25), [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40) |
| Noise | 5e-5 m/s, seeds 1, 2 and 3 | [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25), [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40), [run.py:349](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L349) |
| Steps | 20 x 110 s | [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25), [run.py:40](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L40) |
| Scheme and face rule, as written | scheme 1, rule D (`donor`) | [c3.yaml:26](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L26) |
| Closure and gate, as written | on (vertical), gate 0 | [c3.yaml:21](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L21) |
| Floor counts | `face-event-counts: true` | [c3.yaml:18](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c3.yaml#L18) |

## Row C4

| Item | Value | Source |
|---|---|---|
| Deck | `notes/454_phase1_contacts/decks/c4.yaml` | jihenghu/snapy `b5e7f6d1bde874696659804cf96f7d3b82bd3413` |
| Filter key | absent | [c4.yaml:16-23](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L16-L23) |
| Grid | 384 x 500 m, one column | [c4.yaml:13-14](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L13-L14) |
| x1 ends | reflecting | [c4.yaml:25](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L25) |
| Gravity | g = -10 | [c4.yaml:27](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L27) |
| Vapour, below/above | 0.80/0.05 | [R:27](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L27), [run.py:41](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L41), [run.py:91](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L91) |
| Temperature | 348 K | [run.py:29](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L29) |
| Drift | 0.1 m/s, downward | speed: [R:27](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L27); downward: [run.py:41](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L41) with [run.py:343](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L343) |
| Noise | 5e-5 m/s, seed 1 | [R:27](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L27), [run.py:41](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L41), [run.py:349](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L349) |
| Steps | 27.5 s and 110 s, 2200 s in all | [R:27](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L27), [run.py:41](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/run.py#L41) |
| Scheme and face rule, as written | scheme 1, rule D (`donor`) | [c4.yaml:26](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L26) |
| Closure and gate, as written | on (vertical), gate 0 | [c4.yaml:21](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L21) |
| Floor counts | `face-event-counts: true` | [c4.yaml:18](https://github.com/jihenghu/snapy/blob/b5e7f6d1bde874696659804cf96f7d3b82bd3413/notes/454_phase1_contacts/decks/c4.yaml#L18) |

The gate is the default 0.01 m/s in C1 because it runs the explicit path, and 0 in C2 to C4 because design A requires it (R 11). With 0.01 m/s, some slow-wind cases failed (PART2.md line 35 at `371f2e3e89936131adaa6f6f600104287738482c`). Each case is scored against its own limits.

## Readings

**Agreed by Sihe** (1798504663, confirmed in 1798504882.925649), **Xinyue** (1798504597, 1798504949.931919) **and Jiheng.** R is not edited.

1. **C3, added reading of [R:25](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L25).** max |w| is the largest absolute vertical velocity over the whole column. R 25 says "whole column" for the peak only.
2. **C4, added reading of [R:27](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L27).** The limit must be met at both step lengths. R 27 names only "at 110 s and 27.5 s".
3. **Values that are not finite**
   - **3a, from [R:51](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L51) and [R:60](https://github.com/cshsgy/snapy/blob/ae3ac6e2e5a21eef3dceb389e402932ffe7aac5c/notes/454_net_flux_solve/rule-text-454.md?plain=1#L60).** A value that is not finite and is replaced by a floor in an accepted step is reported as marked, not passed. Under R 51, floors in rejected attempts do not mark a run. Under R 60, a `nan` floor is never exempt.
   - **3b, new text for [draft:22](https://github.com/jihenghu/snapy/blob/9a08bef3d3da0d1d30e7eb6effd1753f9e9a3c2b/notes/454_net_flux_solve/rule-draft-454-v2.md?plain=1#L22), NOT YET IN THE DRAFT.** If C3's closure-off arm has such a value in an accepted step without a floor, the case reads: "not scorable, closure-off arm not finite at step n". It is not a pass and not a failure of the closure. For a rejected step, the draft's own words stay: "not scorable, closure-off arm rejected at step n".

## How this was checked

Each value was compared by script with its cited line, in files fetched at the commits above. No model was run. The C1 driver's two added keys are what R asks for; they still have to be checked in Xinyue's updated script.
