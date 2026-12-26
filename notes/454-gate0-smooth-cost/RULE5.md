# Rule for the two gate-0 measurements of A with the closure (saved before any scored run)

Column model of part 2 (`two.py` at jihenghu/snapy a9122e033beabffd78882fa0acf676d84b555027), closure cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a. CPU, FP64, one thread per run.

**What I had seen.** Two pilots with another profile (vapour 0.05 + 0.30, width 12 km, 48-192 cells). They showed that A needs its time error removed at -40 m/s, and second-order density with the closure against a higher order without it. So I expect S2 to fail for density; the limit is not adapted to that. Limits are mine; H8 leaves them to be agreed with Sihe and Xinyue.

## 1. Smooth profile

- Column 96 km, g = 0, 1e5 Pa, uniform downward wind V, through-flow ends filled by the driver. z0 = 48 km.
- P1: vapour y = 0.05 + 0.60 exp(-((z-z0)/8 km)^2), T = 348 K. P2: same y, T = 348 + 20 exp(-((z-z0-4 km)/8 km)^2). H2/He as in part 2.
- Exact solution: the start profile moved by V t. Start and reference are point values at cell centres.
- Cells 48, 96, 192, 384, 768 (2000 to 125 m).
- V, run length, base step: -40 m/s, 20 s, 0.0025 s per m of layer (5 s at 2000 m, 0.3125 s at 125 m); -0.1 m/s, 2200 s, 110 s; -0.005 m/s, 2200 s, 110 s (below the 0.01 m/s gate).
- Schemes: A with closure at gate 0; A with closure at gate 0.01; A without; today's column solve without the closure, #454 key off. Reported only: today's solve with the key on (27ee739dab9da0d711c320705b80c9af6f6faf0b).
- Error: mean |difference| (L1) over |z-z0| <= 32 km, for density, vapour fraction, temperature. Largest value is also saved.
- Order: log2(error at dz / error at dz/2).

**Space error.** Drift winds: A with 110 s and 27.5 s; if the two fields differ by at most 10 % of the error, the 110 s error is the space error. At -40 m/s: steps base/4, /8, /16 combined as u/3 - 2u + 8u/3 (removes first and second order in the step). It counts as resolved if the two-level value 2u(/16) - u(/8) differs from it by at most 10 % of the error. If not resolved, the explicit scheme with the same closure setting is used (same limit for a vanishing step; step 0.3 dz/1200 m/s) and marked (e), if halving its step changes the error by at most 10 %; otherwise the entry is "not resolved" and not scored.
Total error: at the base step. For today's solve only total errors are scored; its errors at base/4 are reported.

**Limits** (all winds, both profiles, all three quantities)
- S1: space order of A at gate 0 >= 1.8 on each of the two finest pairs.
- S2: that order is at most 0.5 below A without the closure, same pairs.
- S3: total error of A at gate 0 <= 1.1 x A without the closure, and <= 1.1 x today's, at every resolution.
- S4: total error of A at gate 0 <= 1.1 x A at gate 0.01, at every resolution.
- Floors: errors below 1e-9 K, 1e-12 kg/m3 and 1e-12 (vapour fraction) count as zero error, order "floor", and pass.
- The rule passes only if S1 to S4 all pass. Each is reported, with every miss.

**Case G, reported and not scored:** P1 with g = -10, balanced at 348 K, V = -0.1 m/s, 1100 s, 110 s steps. No exact solution, so the change since the start on dz is compared with the averaged change on dz/2.

## 2. Cost (no pass limit; H7 is for a snapy build)

- Setting of PART2.md line 280: one column, 48 layers, FP64, one pinned CPU thread, compiled stand-alone code (`bench.cpp`), same flags.
- Timed: today = snapy's assembly, elimination and solve, species transfer, without the #454 key. A = its assembly, elimination and solve over all passes, species and energy. Not timed: the explicit stage, input checks, tangential momentum, the filter.
- A with the closure runs the same solve on the inputs the closure produces, plus the closure's own work, timed separately in two ways: (i) a stand-alone kernel for one column, hand-written as A is, checked against snapy's face density; (ii) snapy's own closure code, as explicit-stage time with the closure at gate 0 minus without it, for 1, 64 and 1024 columns.
- Cases run in random order inside each round, at least 200 rounds; median, quartiles, load average.
- Kernels (i) and the solve are comparable with each other. (ii) is tensor code; for one column its call overhead dominates, so it is not divided by a kernel time.
