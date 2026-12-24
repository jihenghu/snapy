# C24/C48 queue: state of its Python environment

2026-12-24, about 15:40 UTC. CPU and disk only. The original environment, the runs and the queue were not changed.

**Outcome: the missing files do not matter to the queue's CPU run path. A GPU start is untested.** The original environment still has to be protected in place, because the copy cannot replace it.

## 1. What is missing

Every package was compared with its installed-file record. For pip and setuptools, whose own record is gone, the record in the system's wheel of the same version was used.

| Package | Listed | Missing | Headers | Shared libraries | Python | Data | Metadata | Other |
|---|---|---|---|---|---|---|---|---|
| kintera 2.7.4 | 277 | **142** | 53 | 21 | 8 | 0 | 3 | 57 |
| commux 0.2.2 | 123 | **94** | 67 | 24 | 0 | 0 | 3 | 0 |
| setuptools 65.5.1 | 233 | 6 | 0 | 0 | 0 | 1 | 3 | 2 |
| pip 22.3.1 | 494 | 3 | 0 | 0 | 0 | 0 | 2 | 1 |
| pydisort 1.8.16 | 57 | 0 | | | | | | |
| pyharp 2.8.2 | 272 | 0 | | | | | | |

- **245 files are missing in all.** The full list is at the end.
- "Other" for kintera is 56 C++ and CUDA source files and one typing marker. "Python" is seven compiled caches and one type stub.
- **Everything still present is intact:** every file with a recorded hash matches it.
- The queue's snapy install lacks only two command-line scripts (`pd-combine`, `pd-inspect`). The queue does not call them.

## 2. Does the queue need any of them?

**On the CPU, no.** I ran a scratch copy of the queue's driver under a system-call trace, for P64, P32 and storage-only at C24. Each run started from hour 0 and took two steps, through the checkpoint and the final manifest. Four lines were changed to use the CPU in place of the card.

- All three runs finished with a finite state.
- **None of the 245 missing files was asked for**, not even in a failed attempt. The trace covers 5,232 distinct paths per run.
- **The 21 missing kintera libraries have identical twins in pyharp.** All 21 recorded hashes are equal, and the run loads the pyharp files.
- **The 24 missing commux libraries** are parts of its communication layer (UCX), including the CUDA parts. The run never looked in that folder.

**What this cannot show:** the queue uses the card and CUDA graph mode, which the CPU run does not exercise. The queue last wrote at 13:45 EST on 2026-12-22, before the files went at 17:04, so it has never run in the present state.

## 3. Libraries against the ruled addendum

| Library | SHA-256 | Addendum line | Result |
|---|---|---|---|
| snapy `libsnap_release.so` | `1ad392ef38219d32b2c750de05cdfab29e4f0fbf6a0ff529ce93d793b59afced` | 130 | match |
| snapy `libsnap_cuda_release.so` | `834edb6ba969bf9afc7153dcdb112355a3b584219174b6c069336f7ac684cfa3` | 131 | match |
| snapy `libnetcdf_fault_inject.so` | `84a217edd72b7ec984923e04ed25777ae6fa3b46dbb0270bad5f3c927bd6163a` | 132 | match |
| snapy Python module | `c400c11b80251407f97f18fa17aa4eeee0218decc59dc566458ea17e0060b27c` | 133 | match |
| kintera `libkintera_release.so` | `4aa317910aa33b77571d18b9e73617e8adeb496469ddc828c1e3d5e5e095eb29` | 134 | match |
| kintera `libkintera_cuda_release.so` | `7158c349aebb1cdd8f4a488c83bb1c5989798ac054c909d404b668b4b6ff0526` | 135 | match |
| kintera Python module | `5c4f491376de002285fb49ad06e725880d2329c6d52c745fb78fcbb675b6c819` | 136 | match |
| commux, pyharp, pydisort libraries | equal to their installed-file records | none | not recorded in the addendum |

## 4. The protected copy

- **Copied:** 1,762 files and 4 links, 309 MB, to `canoe147-queue-env-20261224/copy/venv-k274`, with a keep marker above it. 6.2 TB is free.
- **Verified:** SHA-256 of all files and all link targets agree between the source and the copy. The source hashes were the same before and after.
- **Use it as a source of files only.** The queue script names the original environment's path. The snapy libraries also hold that path, so a run started from the copy still loaded commux from the original. If the original goes, the copy alone does not replace it.
- With the original in place, the copy does run: its two CPU steps equal the original's bit for bit.
- It contains the remaining files only. The 245 missing files are not in it.

## 5. For Jiheng to run by hand (not run by me)

**1. Before the restart, protect the environment.** Without this, more files can go from 2026-12-29 04:33 EST.

```
touch <WORKSPACE>/venv-k274/.fridica-keep
```

**2. Start the queue.**

```
bash <WORKSPACE>/canoe147/g6/scripts/queue.sh start
```

**3. First check, about 5 minutes later.**

```
cd <WORKSPACE>/canoe147/g6/runs && tail -n 2 queue.log && grep -HE 'RESUMED at step (72633|127658) |step (74834|129859)/' c24_p64/run.log c24_p32/run.log; wc -c c24_p64/run.err c24_p32/run.err
```

| Run | Resume line must read | First new step line, which shows it is stepping on the card |
|---|---|---|
| C24 P64 | `RESUMED at step 72633 (33.002 h) from restart_0072633.pt` | `step 74834/158461 model 34.002 h` |
| C24 P32 | `RESUMED at step 127658 (58.004 h) from restart_0127658.pt` | `step 129859/158461 model 59.004 h` |

- `queue.log` must show two new `start` lines, and both `run.err` files must stay at 0 bytes.
- **The resume line alone is not enough.** It is printed before the first step on the card. At the old rates, the new step lines take about 2.2 min (P64) and 1.4 min (P32) after that.
- If a run fails, the script goes on to the next run. Stop it with `queue.sh stop` and look at `run.err`.

## 6. Another loss seen today

The run `jw06_c24_p64_d1_79ec2dd7` lost its five snapshots at 10:38:17 EST on 2026-12-24, within a minute of this job starting. Its grid file, which the check record cites, is still there. The gate 6 score and the old-value check do not read those snapshots, but an earlier options analysis did.

I copied what is left of the four matching C24 P64 runs (27 files, all verified) beside the check record.

## 7. Commands

```
python3 evidence/missing.py <environment>              # section 1
scratch/trace.sh {p64,p32,storage} <python> orig       # section 2; strace of scratch/jw06g6_cpu.py
python3 evidence/trace_check.py orig <environment>     # section 2
sha256sum <library>; grep -n <hash> ADDENDUM_RULED.md  # section 3
cp -a, then sha256sum of every file on both sides      # section 4
```

## 8. Every missing file

| Package | Kind | File |
|---|---|---|
| commux-0.2.2 | package metadata | `commux-0.2.2.dist-info/REQUESTED` |
| commux-0.2.2 | package metadata | `commux-0.2.2.dist-info/WHEEL` |
| commux-0.2.2 | package metadata | `commux-0.2.2.dist-info/licenses/LICENSE` |
| commux-0.2.2 | header | `commux/include/commux/io.hpp` |
| commux-0.2.2 | header | `commux/include/ucm/api/ucm.h` |
| commux-0.2.2 | header | `commux/include/ucs/algorithm/crc.h` |
| commux-0.2.2 | header | `commux/include/ucs/algorithm/qsort_r.h` |
| commux-0.2.2 | header | `commux/include/ucs/algorithm/string_distance.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/aarch64/bitops.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/aarch64/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/atomic.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/bitops.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/generic/atomic.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/ppc64/bitops.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/ppc64/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/rv64/bitops.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/rv64/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/x86_64/atomic.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/x86_64/bitops.h` |
| commux-0.2.2 | header | `commux/include/ucs/arch/x86_64/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/async/async_fwd.h` |
| commux-0.2.2 | header | `commux/include/ucs/config/global_opts.h` |
| commux-0.2.2 | header | `commux/include/ucs/config/ini.h` |
| commux-0.2.2 | header | `commux/include/ucs/config/parser.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/array.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/callbackq.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/callbackq_compat.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/hlist.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/khash.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/linear_func.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/list.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/mpool.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/mpool_set.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/pgtable.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/piecewise_func.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/queue_types.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/strided_alloc.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/string_buffer.h` |
| commux-0.2.2 | header | `commux/include/ucs/datastruct/string_set.h` |
| commux-0.2.2 | header | `commux/include/ucs/debug/debug.h` |
| commux-0.2.2 | header | `commux/include/ucs/debug/log_def.h` |
| commux-0.2.2 | header | `commux/include/ucs/debug/memtrack.h` |
| commux-0.2.2 | header | `commux/include/ucs/memory/memtype_cache.h` |
| commux-0.2.2 | header | `commux/include/ucs/memory/numa.h` |
| commux-0.2.2 | header | `commux/include/ucs/memory/rcache.h` |
| commux-0.2.2 | header | `commux/include/ucs/profile/profile_defs.h` |
| commux-0.2.2 | header | `commux/include/ucs/profile/profile_off.h` |
| commux-0.2.2 | header | `commux/include/ucs/profile/profile_on.h` |
| commux-0.2.2 | header | `commux/include/ucs/stats/libstats.h` |
| commux-0.2.2 | header | `commux/include/ucs/stats/stats_fwd.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/event_set.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/math.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/preprocessor.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/sock.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/string.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/stubs.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/topo/base/topo.h` |
| commux-0.2.2 | header | `commux/include/ucs/sys/uid.h` |
| commux-0.2.2 | header | `commux/include/ucs/time/time_def.h` |
| commux-0.2.2 | header | `commux/include/ucs/type/class.h` |
| commux-0.2.2 | header | `commux/include/ucs/type/init_once.h` |
| commux-0.2.2 | header | `commux/include/ucs/type/param.h` |
| commux-0.2.2 | header | `commux/include/ucs/type/spinlock.h` |
| commux-0.2.2 | header | `commux/include/ucs/vfs/base/vfs_cb.h` |
| commux-0.2.2 | header | `commux/include/ucs/vfs/base/vfs_obj.h` |
| commux-0.2.2 | header | `commux/include/uct/api/tl.h` |
| commux-0.2.2 | header | `commux/include/uct/api/uct.h` |
| commux-0.2.2 | header | `commux/include/uct/api/uct_def.h` |
| commux-0.2.2 | header | `commux/include/uct/api/version.h` |
| commux-0.2.2 | shared library | `commux/lib/libgdrapi.so` |
| commux-0.2.2 | shared library | `commux/lib/libgdrapi.so.2.4` |
| commux-0.2.2 | shared library | `commux/lib/libucm.so` |
| commux-0.2.2 | shared library | `commux/lib/libucm.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/libucp.so` |
| commux-0.2.2 | shared library | `commux/lib/libucp.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/libucs.so` |
| commux-0.2.2 | shared library | `commux/lib/libucs.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/libucs_signal.so` |
| commux-0.2.2 | shared library | `commux/lib/libucs_signal.so.0` |
| commux-0.2.2 | shared library | `commux/lib/libucs_signal.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/libuct.so` |
| commux-0.2.2 | shared library | `commux/lib/libuct.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libucm_cuda.so` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libucm_cuda.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cma.so` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cma.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cuda.so` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cuda.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cuda_gdrcopy.so` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libuct_cuda_gdrcopy.so.0.0.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libucx_perftest_cuda.so` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libucx_perftest_cuda.so.0` |
| commux-0.2.2 | shared library | `commux/lib/ucx/libucx_perftest_cuda.so.0.0.0` |
| kintera-2.7.4 | package metadata | `kintera-2.7.4.dist-info/REQUESTED` |
| kintera-2.7.4 | package metadata | `kintera-2.7.4.dist-info/WHEEL` |
| kintera-2.7.4 | package metadata | `kintera-2.7.4.dist-info/licenses/LICENSE` |
| kintera-2.7.4 | shared library | `kintera.libs/libaec-91f0ca0f.so.0.0.8` |
| kintera-2.7.4 | shared library | `kintera.libs/libcom_err-730ca923.so.2.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libcrypto-5409cd36.so.1.1.1k` |
| kintera-2.7.4 | shared library | `kintera.libs/libcurl-9b930150.so.4.5.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libdf-2848fafa.so.0.0.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libgssapi_krb5-abc338f9.so.2.2` |
| kintera-2.7.4 | shared library | `kintera.libs/libhdf5-b5e70f84.so.103.1.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libhdf5_hl-0b60eabd.so.100.1.2` |
| kintera-2.7.4 | shared library | `kintera.libs/libjpeg-e87d2658.so.62.2.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libk5crypto-b242bd1e.so.3.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libkeyutils-2777d33d.so.1.6` |
| kintera-2.7.4 | shared library | `kintera.libs/libkrb5-d4b313c5.so.3.3` |
| kintera-2.7.4 | shared library | `kintera.libs/libkrb5support-7177f7df.so.0.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libmfhdf-38b34047.so.0.0.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libnetcdf-3915b03a.so.15.0.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libnghttp2-c45e57b9.so.14.17.0` |
| kintera-2.7.4 | shared library | `kintera.libs/libpcre2-8-516f4c9d.so.0.7.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libselinux-81bdf592.so.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libssl-81259c47.so.1.1.1k` |
| kintera-2.7.4 | shared library | `kintera.libs/libsz-0deeef7d.so.2.0.1` |
| kintera-2.7.4 | shared library | `kintera.libs/libtirpc-cff449a4.so.3.0.0` |
| kintera-2.7.4 | Python module | `kintera/__pycache__/chemtable.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/__pycache__/kininput.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/api/__pycache__/__init__.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/atm2d/__pycache__/config.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/atm2d/__pycache__/pins.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/atm2d/conservation/__pycache__/__init__.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/atm2d/conservation/__pycache__/atomic.cpython-311.pyc` |
| kintera-2.7.4 | Python module | `kintera/kintera.pyi` |
| kintera-2.7.4 | other | `kintera/kintera/diffusion/diffusion.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/diffusion/diffusion.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/equilibrium/equilibrium.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/equilibrium/equilibrium.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/equilibrium/equilibrium_dispatch.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/equilibrium/equilibrium_dispatch.cu` |
| kintera-2.7.4 | header | `kintera/kintera/equilibrium/equilibrium_dispatch.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/equilibrium/equilibrium_options.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/equilibrium/phase_equilibrate_tp.h` |
| kintera-2.7.4 | header | `kintera/kintera/func_list.h` |
| kintera-2.7.4 | other | `kintera/kintera/func_table.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/func_table.cu` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/arrhenius.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/arrhenius_params.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/coagulation.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/evaporation.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/evaporation_extent.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/evaporation_extent.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/evolve_implicit_dispatch.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/evolve_implicit_dispatch.cu` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/evolve_implicit_dispatch.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/evolve_implicit_impl.h` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/kb_falloff.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/kinetics.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/kinetics_options.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/lindemann_falloff.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/rate_constant.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/rate_constant.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/reaction_species.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/species_rate.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/sri_falloff.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/kinetics/third_body_rate.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/three_body.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/kinetics/troe_falloff.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/loops.cuh` |
| kintera-2.7.4 | header | `kintera/kintera/math/constrained_newton.h` |
| kintera-2.7.4 | header | `kintera/kintera/math/core.h` |
| kintera-2.7.4 | other | `kintera/kintera/math/interpolation.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/math/interpolation.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/math/leastsq_kkt.h` |
| kintera-2.7.4 | header | `kintera/kintera/math/lubksb.h` |
| kintera-2.7.4 | header | `kintera/kintera/math/ludcmp.h` |
| kintera-2.7.4 | header | `kintera/kintera/math/psolve.h` |
| kintera-2.7.4 | other | `kintera/kintera/math/sparse_solver.cu` |
| kintera-2.7.4 | header | `kintera/kintera/math/sparse_solver.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/math/swap.h` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/actinic_flux.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/jacobian_photolysis.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/jacobian_photolysis.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/kinetics_base_reader.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/kinetics_base_reader.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/load_xsection.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/load_xsection_kin7.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/load_xsection_yaml.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/photochem.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/photochem.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/photochem/photolysis.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/photochem/photolysis.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/reaction.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/species.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/equilibrate_tp.h` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/equilibrate_uv.h` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/eval_uhs.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/extrapolate_ad.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/h2_rotation.h` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/log_svp.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/log_svp.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/nasa9.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/nucleation.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/relative_humidity.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/svp_eval.h` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/thermo_dispatch.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/thermo_dispatch.cu` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/thermo_dispatch.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/thermo/thermo_formatter.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/thermo_options.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/thermo_x.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/thermo/thermo_y.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/units/units.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/units/units.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/alloc.h` |
| kintera-2.7.4 | other | `kintera/kintera/utils/check_resize.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/check_resize.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/find_resource.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/find_resource.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/fp_value.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/fp_value.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/get_value.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/molar_mass.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/molar_mass.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/parse_comp_string.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/parse_comp_string.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/parse_yaml.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/parse_yaml.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/serialize.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/stoichiometry.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/stoichiometry.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/suggest.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/suggest.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/trim_copy.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/trim_copy.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/user_funcs.cu` |
| kintera-2.7.4 | other | `kintera/kintera/utils/utils_dispatch.cpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/utils_dispatch.cu` |
| kintera-2.7.4 | header | `kintera/kintera/utils/utils_dispatch.hpp` |
| kintera-2.7.4 | other | `kintera/kintera/utils/vectorize.cpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/vectorize.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/utils/vectors.hpp` |
| kintera-2.7.4 | header | `kintera/kintera/vapors/vapor_functions.h` |
| kintera-2.7.4 | other | `kintera/py.typed` |
| pip-22.3.1 | other | `pip/py.typed` |
| pip-22.3.1 | package metadata | `pip-22.3.1.dist-info/WHEEL` |
| pip-22.3.1 | package metadata | `pip-22.3.1.dist-info/RECORD` |
| setuptools-65.5.1 | other | `setuptools/script (dev).tmpl` |
| setuptools-65.5.1 | other | `setuptools/script.tmpl` |
| setuptools-65.5.1 | data | `setuptools/command/launcher manifest.xml` |
| setuptools-65.5.1 | package metadata | `setuptools-65.5.1.dist-info/LICENSE` |
| setuptools-65.5.1 | package metadata | `setuptools-65.5.1.dist-info/WHEEL` |
| setuptools-65.5.1 | package metadata | `setuptools-65.5.1.dist-info/RECORD` |
