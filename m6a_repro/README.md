# m6a reproduction files (lane m6a, CPU)

Inputs for reproducing the m6a runs judged under the frozen m6 rule (note `d8551c6114a217be10c9c6427d0c2c5ab8304c231ccb43f0c4339ab592c52b7e`, script `m6_verdict.py` `abd634d1f1a903589c0448a07901cb08cdb8dacadd1652d91ba843a32e398963`). No netCDF outputs are included.

- snapy commit: `f07a7282831afa5136e4dc34cb06309e9294a9c1` (JiachenLiu-Atmos/snapy feat/m6-subcycle, the base of this branch; its parent 6135b6fd adds the m6 keys, on top of e6325b3f).
- Result: `m6_result_m6a.json` (5663 B, sha256 `334c60c0bc76faaa03f8e3c7361c1f91cf129d4deb2310370219c8c7e374328f`): **FAIL**, D = 0.822007, S = 0.222887, M = 0.074296. Its `ref_dir`/`test_dir` fields hold the original run locations; the file is kept byte-identical.

## Contents

| path | what |
|---|---|
| `decks/ens_c4/s1..s5/m6a_c4_s<k>.yaml` | C = 4 test: dt 2.881844380403458, `chemistry/dt_max` 0.6484149855907781 (n = 5), split false, no subcycle |
| `decks/ens_c09/s1..s5/m6a_c09_s<k>.yaml` | C = 0.9 reference: dt 0.6484149855907781, no `chemistry` section (n = 1), split false |
| `driver/crm_m6a_seed.cpp` | driver source (sha256 `4615f357…`): item-1 driver with chemistry registered on the block (`set_chemistry`); no `apply_sedimentation` / `ChemistrySource::forward` calls; surface rain sink once per step after `check_redo` |
| `driver/build_m6a_driver.sh` | compiles the driver with the exact compile/link lines of snapy's `run_hydro.release` target |
| `launch_m6a.sh` | launcher (sha256 `c785f534…`), used for the first launch (all 10 runs) |
| `launch_m6a_ref.sh` | wrapper (sha256 `5fcedc59…`), used for the C = 0.9 reference rerun: verifies `launch_m6a.sh` is c785f534, runs its `check`, and runs only the 5 `ens_c09` decks with the launcher's own functions |
| `m6_result_m6a.json` | frozen verdict output |
| `SHA256SUMS.runs_m6a_ref_20261206T133922Z` | sha256 of all 65 netCDF outputs of the reference rerun (sha256 of this file `fc57d0f5…`) |
| `SHA256SUMS.runs_m6a_20261206T055802Z` | sha256 of all 90 netCDF outputs of the first launch (sha256 of this file `44795178…`) |

## Build used

CPU Release build of snapy at f07a7282 following the snapy README (`cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCUDA=OFF -DNETCDF=ON -DBUILD_TESTS=ON`; targets `snap_release run_hydro.release test_m6_subcycle.release`), GCC 13.3.1 (gcc-toolset-13), CMake 3.26.5, netCDF-C 4.7.0, Python 3.11.13, kintera 2.6.14 (f07a7282 requires >= 2.6.14), pyharp 2.8.2, pydisort 1.8.16, torch 2.10.0 (used on CPU). `test_m6_subcycle` passed 8/8. Then `driver/build_m6a_driver.sh <snapy checkout>`.

Hashes from that build (binary hashes will differ on another toolchain): driver binary `a8e87b5bc72cb623a499efa3756c5d45c6399a2fe50c5339139c703b7ee52332`, `libsnap_release.so` `4aeb2ea50df7ebb4228e753934175e380328c07a20e817893768c5563fd8efd1`.

## Launch commands

The launcher expects, next to itself, `decks/`, `driver/crm_m6a_seed.cpp`, the built `driver/crm_m6a_seed`, and `rule/m6-rule-note.md` + `rule/m6_verdict.py` (the frozen files, not included here). The snapy build checkout is taken from `M6A_SNAPY`. Before starting it rechecks all hashes and refuses on any mismatch; with a rebuilt binary or libsnap the expected values in the launcher must be updated, which makes it a different launcher.

```
M6A_SNAPY=<snapy checkout> ./launch_m6a.sh check
M6_FREEZE=1 ./launch_m6a.sh run runs_m6a_<UTC timestamp> -j 10          # first launch: all 10
M6_FREEZE=1 ./launch_m6a_ref.sh runs_m6a_ref_<UTC timestamp>            # reference rerun: C = 0.9 only
```

Each run is single-threaded (`OMP_NUM_THREADS=1`) and writes `run.json` (commit, exit_code, platform `cpu`, driver, driver source and libsnap sha256, seed). Keep the session attached until all runs finish: the first launch was detached and its C = 0.9 runs were killed about 36 min in.

Verdict, as run:

```
python3 -I rule/m6_verdict.py m6a runs_m6a_ref_20261206T133922Z/ens_c09 runs_m6a_20261206T055802Z/ens_c4 \
  --driver-sha256 a8e87b5bc72cb623a499efa3756c5d45c6399a2fe50c5339139c703b7ee52332 \
  --driver-source-sha256 4615f357a6e880542da1a7a0a4f789420720267f7e460530e039f6545774a140 \
  --libsnap-sha256 4aeb2ea50df7ebb4228e753934175e380328c07a20e817893768c5563fd8efd1 --json m6_result_m6a.json
```

## Which run is which

- `runs_m6a_20261206T055802Z` (first launch, 2026-12-06 05:58 UTC, all 10 decks): **only `ens_c4` is used** (C = 4 test, 65 files, all complete). Its `ens_c09` holds 25 partial C = 0.9 files (outputs 0-2400 s) from reference runs that were killed; they are listed in its SHA256SUMS but are **ignored**.
- `runs_m6a_ref_20261206T133922Z` (reference rerun, 2026-12-06 13:39 UTC, `launch_m6a_ref.sh`): `ens_c09`, the C = 0.9 reference used by the verdict (65 files).

Check outputs with `cd <run folder> && sha256sum -c ../SHA256SUMS.<run folder>`. The outputs are netCDF-4/HDF5 files that record the writer's library versions, so a rerun with other netCDF/HDF5 versions will not match file hashes even if the data agree.
