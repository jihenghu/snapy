# Counterflow key in the acoustic filter's second solve: private test

**Not proposed for merge.** This branch exists only so that one statement about
chengcli/snapy#454 can be reproduced. It sits on that PR's head
`b495250d46ffa780a8ea830daa4243a84991971e`.

## Question

With `dynamics/acoustic-filter` on, a second column solve follows the filter.
At `b495250d` the key `integration/vic-cancel-counterflow` acts in the first
solve only. If it also acts in the second solve, does it count the first
solve's transfer twice, or does it give the upwind flux of the final net transfer?

## Source change

One hunk in `ImplicitHydroImpl::forward_stage` (`src/implicit/implicit_hydro.cpp`)
and its `#include <cstdlib>`. With the environment variable `SNAP_DIAG_SECOND=1`
the key also acts in the second solve. With the variable unset or `0`, the code
behaves as at `b495250d`. This is the original diagnostic hunk, not a rewrite.
`second_solve_key.py` merges the original test scripts into one file, with the
same case and measurement, and adds the relative error and the diagnostics.

## Build (CPU)

Python 3.10 or newer with the build packages from the repository README, and a
C++17 compiler. From the root of a clean checkout of this branch:

```bash
export SNAPY_BUILD_CUDA=0 CUDA_VISIBLE_DEVICES=""
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DNETCDF=ON \
  -DBUILD_TESTS=OFF -DFULL_TESTS=OFF -DCUDA=OFF
cmake --build build --target snap_release --parallel 4
python -m pip install --no-build-isolation --no-deps --target "$PWD/inst" .
```

## Run

```bash
PYTHONPATH="$PWD/inst" python notes/second_solve_key_test/second_solve_key.py | grep -a RES
```

The script sets `SNAP_DIAG_SECOND` itself and takes a few seconds. For the
comparison, install unmodified `b495250d` the same way into another directory
and point `PYTHONPATH` at it. That build ignores the variable.

## Expected output

| build | second-solve key | max error (kg/m2/s) | relative to max abs(F_net) |
|---|---|---:|---:|
| this branch | 0 | 1.24e-03 | 4.81e-02 |
| this branch | 1 | 2.52e-15 | 9.76e-14 |
| `b495250d` | 0 or 1 | 1.24e-03 | 4.81e-02 |

`sum|F_net|` is 1.035451888824e-01 in every row: the key does not change total
mass flux. Four of the eight columns have a second-solve transfer that opposes
the first solve's net transfer. The step limit printed is 16.55 s and the step
is 10 s. The 1e-15 error is round-off, so its digits may differ on other
compilers or processors. The 1.24e-03 should not.

## Quantity and normalisation

At the contact face, in each of the 8 columns:

    error = abs(F_H2O - y_donor * F_net),   F_net = F_dry + F_He + F_H2O

`F` is the x1 flux register `hydro.F1` after one stage: explicit flux, first
solve and second solve together, in kg/m2/s. `y_donor` is the initial H2O mass
fraction on the side `F_net` leaves: 0.65 below if `F_net > 0`, else 0.05. The
first error column is the maximum over the 8 columns and is **absolute**. The
second divides it by the largest `abs(F_net)` of the 8 columns.

## Case

The joint-test column of `tests/test_vic_counterflow.py`: 48 layers of 500 m,
8 columns of 18 km, gravity 10 m/s2, H2O mass fraction 0.65 below and 0.05
above, CFL 1.2, 10 s step, first RK3 stage, FP64, HLLC, partial VIC.

## Limits

- One stage, one state and one face. It is not a stability or accuracy test.
- H2O only, and CPU, FP64 and HLLC only.
- `y_donor` is the initial value, so this checks a first stage from a uniform
  composition on each side.
- No donor clamp acts here (`clamp residual` is about 1e-16). With the clamp or
  the key's own limiter acting, the upwind value need not be reached.
- It says nothing about heat. The energy flux is not adjusted in either solve.
- It shows only that the formula does not double count. It does not show that
  the key should act in the second solve.
