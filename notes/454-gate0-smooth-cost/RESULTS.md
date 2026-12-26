# A with the closure at gate 0: smooth profile and column cost

Column model of part 2 (jihenghu/snapy `a9122e033beabffd78882fa0acf676d84b555027`), closure cshsgy/snapy `bede14e9930a65ac6919b5128e00b9555191436a`. CPU, FP64. Rule [RULE5.md](RULE5.md), SHA-256 `e6c8be0628159c2a3530ec1cc3b4704fca619267c217d5b6c51482e106ab0ff2`, saved 2026-12-26 00:58 UTC, before the scored runs and after two pilots with another profile.

## 1. Smooth profile: the rule is not passed

| | limit | result |
|---|---|---|
| S1 | space order of A at gate 0 >= 1.8, two finest pairs | met wherever resolved (1.91-2.00); 3 temperature pairs at 0.1 m/s not resolved by the rule |
| S2 | at most 0.5 below A without the closure | **fails for density**: 2.0 against 4.4-4.6 (500 to 250 m) and 2.5-2.6 (250 to 125 m); vapour and temperature pass; 1 density pair not resolved |
| S3 | total error <= 1.1 x A without the closure, and <= 1.1 x today | **fails against A without the closure**: density at 1000 m and finer, up to 69 x at 125 m; vapour at 1000 m by 1.10-1.11 x. Against today: passes everywhere, largest ratio 0.66 |
| S4 | total error <= 1.1 x gate 0.01 | equal at 40 and 0.1 m/s; **fails at 0.005 m/s**, where gate 0.01 never acts, with the density and vapour ratios of S3 |

Space order, 2000 to 1000 / 1000 to 500 / 500 to 250 / 250 to 125 m, profile P1 (vapour only):

| wind | quantity | A, gate 0 | A, gate 0.01 | A, no closure |
|---|---|---|---|---|
| 40 m/s | density | 2.10 2.00 2.00 2.00 | same as gate 0 | 3.78 4.52 4.41 2.57 |
| 0.1 | density | 2.21 2.00 2.00 2.00 | same as gate 0 | 3.70 4.91 4.50 2.54 |
| 0.005 | density | 2.22 2.00 2.00 2.00 | 3.71 4.83 4.59 2.59 | same as gate 0.01 |
| all | vapour | 2.16-2.26, then 2.0 | 2.16-2.33, then 2.0 | 2.19-2.33, then 2.0 |
| all | temperature | no space error (P1 is isothermal) | 2.93 2.30 2.01 2.00 at 0.005 | 2.9, 2.0-2.3, 2.0, 2.0 |

With a temperature wave as well (P2), temperature with gate 0: 5.0 3.0 1.91-1.95 1.98-1.99 (the 0.1 m/s value on the finest pair needs a shorter step, see below); density as in P1.

Total error at the base step, P1, mean over 64 km, at 2000 / 1000 / 500 / 250 / 125 m:

| wind, step | quantity | A, gate 0 | A, no closure | today, key off |
|---|---|---|---|---|
| 40 m/s, 5 to 0.3125 s | density, kg/m3 | 2.4e-5 6.5e-6 2.6e-6 1.3e-6 7.4e-7 | 4.8e-5 5.3e-6 1.8e-6 1.2e-6 7.3e-7 | 1.2e-4 4.8e-5 2.3e-5 1.2e-5 5.8e-6 |
| | temperature, K | 8.3e-3 4.8e-3 3.1e-3 2.0e-3 1.2e-3 | 9.7e-2 1.5e-2 5.3e-3 2.5e-3 1.3e-3 | 2.1e-1 9.5e-2 5.0e-2 2.6e-2 1.3e-2 |
| 0.1 m/s, 110 s | density | 6.6e-6 1.4e-6 3.6e-7 9.0e-8 2.2e-8 | 1.7e-5 1.3e-6 4.3e-8 1.9e-9 3.2e-10 | 2.0e-5 2.8e-6 2.3e-6 2.3e-6 2.3e-6 |
| | vapour fraction | 3.7e-5 7.8e-6 1.9e-6 4.8e-7 1.2e-7 | 3.5e-5 7.0e-6 1.8e-6 4.4e-7 1.1e-7 | 5.8e-5 2.2e-5 1.1e-5 6.4e-6 4.2e-6 |
| | temperature | 3.6e-8 1.6e-9 1.1e-9 1.2e-9 1.3e-9 | 3.0e-2 4.0e-3 8.7e-4 2.2e-4 5.4e-5 | 3.8e-2 7.5e-3 4.4e-3 2.5e-3 2.7e-3 |
| 0.005 m/s, 110 s | density | 3.3e-7 7.2e-8 1.8e-8 4.5e-9 1.1e-9 | 8.8e-7 6.7e-8 2.4e-9 9.8e-11 1.6e-11 | 1.1e-6 1.2e-7 9.0e-8 9.3e-8 9.4e-8 |
| | temperature | 7e-11, then below 2e-12 | 1.6e-3 2.2e-4 4.4e-5 1.1e-5 2.7e-6 | 2.0e-3 4.6e-4 2.5e-4 1.4e-4 9.3e-5 |

**Which error dominates.** At 40 m/s the time error of A is first order and takes over from about 500 m. At 0.1 and 0.005 m/s the space error dominates in A even at 110 s, except for the tiny P1 temperature errors. Today's solve at 110 s is dominated by its step below 1000 m, so finer layers hardly help its density. With the #454 key (at `27ee739dab9da0d711c320705b80c9af6f6faf0b`, reported only) today's density error is the same to 5 % and its vapour error is smaller in the drift winds; A at gate 0 is then above it in one of 90 entries, by 1.034.

**Explicit values used.** At 40 m/s, three density entries per profile of A without the closure, and the temperature entries of A with it (all in P1, all but 2000 m in P2), use the explicit scheme as the rule allows: the same limit for a vanishing step.

**Exploratory, outside the rule.**
- The unresolved entries at 0.1 m/s, run again with 6.9 s steps: P2 temperature order 1.99 with gate 0; P2 density 2.53 without the closure. The P1 temperature error is only time error: it falls from 1.3e-9 to 6e-12 K.
- Gravity (case G, reported and not scored; g = -10, 0.1 m/s, 1100 s, 110 s steps; difference between neighbouring resolutions). Density: gate 0 orders 2.25 2.01 1.99, no closure 3.66 0.38 1.75. Difference between 500 and 250 m: 1.5e-7 with gate 0, 6.8e-7 without. So the closure's lost order costs nothing there. Temperature: 4.9e-6 against 1.9e-3 K. One profile, one wind.

**Why density is second order with the closure: hypothesis, not tested here.** The temperature is formed from cell averages, which is second-order accurate (Sihe's explanation).

## 2. Cost of one column solve

48 layers, one pinned thread, 600 rounds in random order, 40 repeats each, load average 4.0 on 32 cores. Median [quartiles], microseconds. All A solves took 2 passes.

| state | today | A | A on closure inputs | closure, stand-alone | A + closure | against A | against today |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.80/0.05 at rest, 200 s | 15.41 [15.37, 15.55] | 14.76 [14.71, 14.88] | 14.82 [14.77, 15.30] | 1.95 [1.94, 2.01] | 16.77 [16.72, 17.26] | 1.14 | 1.09 |
| 0.65/0.05, -40 m/s, 1.25 s | 15.45 [15.42, 16.26] | 14.79 [14.74, 15.57] | 14.83 [14.79, 15.59] | 2.02 [2.01, 2.11] | 16.85 [16.81, 17.70] | 1.14 | 1.09 |
| 0.80/0.05, -0.1 m/s, 110 s | 15.46 [15.42, 15.48] | 14.71 [14.66, 14.72] | 14.71 [14.66, 14.73] | 1.98 [1.98, 1.99] | 16.69 [16.65, 16.72] | 1.14 | 1.08 |

- **Timed:** today = snapy's assembly, elimination and solve, species transfer, without the #454 key. A = assembly, elimination and solve over all passes, species and energy. Closure = cell and face temperatures, WENO5 of temperature, composition test, density change, for the 49 vertical faces of the column.
- **Not timed:** the explicit stage, input checks, tangential momentum, the filter, sideways faces.
- "A + closure" is the sum of the two timings in the same round.
- **Checks:** A agrees with the Python model to 4e-13, the stand-alone closure with snapy's face densities to 8e-16.
- **Against part 2:** PART2.md has 23 and 19 us. The old program, run again now, gives 15.2 and 13.6 us, so the gap is the machine's state, not the code. The old program also leaves one gravity term out of A's energy row; it is added here. See the README for its size.

**snapy's own closure code** is tensor code inside the explicit stage, so it is not comparable with the kernels above. Explicit stage, 48 layers, 200 rounds, load average about 5, paired difference:

| columns | without | gate 0 | added | added per column |
|---:|---:|---:|---:|---:|
| 1 | 1206 us | 1311 us | 105 us [104, 109] (+9 %) | 105 us, mostly call overhead (inferred) |
| 64 | 4488 us | 5216 us | 728 us [721, 744] (+16 %) | 11 us |
| 1024 | 50.4 ms | 59.8 ms | 9.5 ms [8.7, 10.5] (+19 %) | 9.3 us |

One column has vertical faces only; 64 and 1024 columns also include the sideways faces. These are shares of the explicit stage alone, without a column solve.

## 3. Not measured

A full snapy stage with A; CUDA; FP32; the filter; steep contacts are not part of this order test; upward wind; a wind that crosses the gate; gravity with an exact solution.

## 4. Scripts

See the [README](README.md).
