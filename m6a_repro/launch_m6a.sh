#!/usr/bin/env bash
# m6a launcher (CANOE-13, lane m6a, CPU). Rule: m6-rule-note.md d8551c61...,
# script m6_verdict.py abd634d1..., build snapy feat/m6-subcycle f07a7282.
#
#   launch_m6a.sh check                 recompute every hash; exit 0 if all match
#   launch_m6a.sh dryrun-runjson OUT    check, then write the 10 seed dirs under
#                                       OUT (deck copy + run.json, exit_code 0),
#                                       WITHOUT running the driver
#   M6_FREEZE=1 launch_m6a.sh run OUT [-j N]
#                                       check, then run all 10 (5 ref + 5 test)
#                                       single-threaded, N at a time (default 10),
#                                       and write run.json with each exit code
#
# At start every mode recomputes the sha256 of the rule note, the script, the
# driver source and binary, libsnap, and the 10 decks, checks the snapy build
# worktree is at the pin and clean and that the driver loads exactly that
# libsnap, and refuses (exit 2) on any mismatch. "run" also refuses unless
# M6_FREEZE is set (exit 3) and unless OUT is new or empty (exit 4).
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SNAPY=${M6A_SNAPY:-/data2/ai_workspace/worker2/snapy-m6}

COMMIT=f07a7282831afa5136e4dc34cb06309e9294a9c1
NOTE=$HERE/rule/m6-rule-note.md
SCRIPT=$HERE/rule/m6_verdict.py
DRIVER_SRC=$HERE/driver/crm_m6a_seed.cpp
DRIVER=$HERE/driver/crm_m6a_seed
LIBSNAP=$SNAPY/build/lib/libsnap_release.so

EXP_NOTE=d8551c6114a217be10c9c6427d0c2c5ab8304c231ccb43f0c4339ab592c52b7e
EXP_SCRIPT=abd634d1f1a903589c0448a07901cb08cdb8dacadd1652d91ba843a32e398963
EXP_DRIVER_SRC=4615f357a6e880542da1a7a0a4f789420720267f7e460530e039f6545774a140
EXP_DRIVER=a8e87b5bc72cb623a499efa3756c5d45c6399a2fe50c5339139c703b7ee52332
EXP_LIBSNAP=4aeb2ea50df7ebb4228e753934175e380328c07a20e817893768c5563fd8efd1
declare -A EXP_DECK=(
  [ens_c4/s1/m6a_c4_s1.yaml]=c5d9115fe2f1347acf353ad3ef03c89f1ef0709df93378e3ad8a8055a6f59cbd
  [ens_c4/s2/m6a_c4_s2.yaml]=591af0c613dbc2d7420903e492da23924c8449374adea3236e9ae1a2c684bd9e
  [ens_c4/s3/m6a_c4_s3.yaml]=357a929e9ede4a909f7c426957fdc9495086edaa20e30003dac102404306e62f
  [ens_c4/s4/m6a_c4_s4.yaml]=b9710f990bf35447ca6a4f346de1451bb768e4e4bf527d227a01c1efde3778a9
  [ens_c4/s5/m6a_c4_s5.yaml]=dcee7da4a6b6bcffa1c412bafca8e4df3d68a521bd4733bb783f4260dee79d0a
  [ens_c09/s1/m6a_c09_s1.yaml]=8c8afb5b17c6876e8c436a4b8eae6db5aad0c1ae36f3c125532259c72e138185
  [ens_c09/s2/m6a_c09_s2.yaml]=b19d62e877bff0bbf02f2b4719c7733485d6765b659283d7cc0703a2c3f8124f
  [ens_c09/s3/m6a_c09_s3.yaml]=a35e5c21773261ad07e51cd4513e68302df588f6a9c50b52d3c52082f7a9d207
  [ens_c09/s4/m6a_c09_s4.yaml]=ab2a3ce9df479cec60e033a0d5930705fa2968d8f74d7121cacceafdd3297cdc
  [ens_c09/s5/m6a_c09_s5.yaml]=6e7b70b3571c17b8795ed45266ab9cffa7325013bba3141e9cb6286cd5a9d590
)

die() { echo "REFUSED: $1" >&2; exit "${2:-2}"; }
sha() { sha256sum "$1" | cut -d' ' -f1; }
expect() {  # label file expected
  [ -f "$2" ] || die "$1: $2 missing"
  local got; got=$(sha "$2")
  [ "$got" = "$3" ] || die "$1 sha256 $got != expected $3 ($2)"
  echo "ok  $1 $got"
}

verify() {
  expect "rule note     " "$NOTE" "$EXP_NOTE"
  expect "m6_verdict.py " "$SCRIPT" "$EXP_SCRIPT"
  expect "driver source " "$DRIVER_SRC" "$EXP_DRIVER_SRC"
  expect "driver binary " "$DRIVER" "$EXP_DRIVER"
  expect "libsnap       " "$LIBSNAP" "$EXP_LIBSNAP"
  local k
  for k in $(printf '%s\n' "${!EXP_DECK[@]}" | sort); do
    expect "deck $k" "$HERE/decks/$k" "${EXP_DECK[$k]}"
  done
  local head; head=$(git -C "$SNAPY" rev-parse HEAD)
  [ "$head" = "$COMMIT" ] || die "snapy worktree HEAD $head != $COMMIT"
  [ -z "$(git -C "$SNAPY" status --porcelain --untracked-files=no)" ] \
    || die "snapy worktree has modified tracked files"
  echo "ok  snapy worktree $head, tracked files clean"
  local loaded; loaded=$(ldd "$DRIVER" | awk '/libsnap_release\.so/ {print $3}')
  [ "$(readlink -f "$loaded")" = "$(readlink -f "$LIBSNAP")" ] \
    || die "driver loads libsnap from '$loaded', not $LIBSNAP"
  echo "ok  driver loads $LIBSNAP"
}

write_runjson() {  # dir seed exit_code
  python3 -I -c '
import json, sys
d, seed, ec = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rec = {"commit": sys.argv[4], "exit_code": ec, "platform": "cpu",
       "driver_sha256": sys.argv[5], "driver_source_sha256": sys.argv[6],
       "libsnap_sha256": sys.argv[7], "seed": seed}
with open(d + "/run.json", "w") as f:
    json.dump(rec, f, indent=1)
    f.write("\n")
' "$1" "$2" "$3" "$COMMIT" "$EXP_DRIVER" "$EXP_DRIVER_SRC" "$EXP_LIBSNAP"
}

stage() {  # out key -> prints the seed dir
  local out=$1 k=$2 d
  d=$out/$(dirname "$k")
  mkdir -p "$d"
  cp "$HERE/decks/$k" "$d/"
  [ "$(sha "$d/$(basename "$k")")" = "${EXP_DECK[$k]}" ] || die "copied deck $k changed"
  echo "$d"
}

run_one() {  # out key
  local d seed ec=0 t0 t1
  d=$(stage "$1" "$2")
  seed=${d##*/s}
  t0=$(date +%s)
  (cd "$d" && OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$DRIVER" -i "$(basename "$2")" \
     > driver.log 2>&1) || ec=$?
  t1=$(date +%s)
  write_runjson "$d" "$seed" "$ec"
  echo "$2 exit_code $ec wall $((t1 - t0)) s"
}

mode=${1:-}
case "$mode" in
  check)
    verify; echo "ALL HASHES MATCH" ;;
  dryrun-runjson)
    [ -n "${2:-}" ] || die "usage: $0 dryrun-runjson OUT" 64
    verify
    for k in $(printf '%s\n' "${!EXP_DECK[@]}" | sort); do
      d=$(stage "$2" "$k"); write_runjson "$d" "${d##*/s}" 0
    done
    echo "DRY RUN: wrote 10 run.json + deck copies under $2; driver NOT run" ;;
  run)
    out=${2:-}; [ -n "$out" ] || die "usage: M6_FREEZE=1 $0 run OUT [-j N]" 64
    jobs_max=10; [ "${3:-}" = "-j" ] && jobs_max=${4:?}
    [ -n "${M6_FREEZE:-}" ] || die "M6_FREEZE is not set; the m6a hashes must be posted in the thread before launch" 3
    verify
    if [ -e "$out" ] && [ -n "$(ls -A "$out")" ]; then die "$out exists and is not empty" 4; fi
    mkdir -p "$out"
    echo "LAUNCH m6a: 10 runs, $jobs_max at a time, into $out ($(date -u +%FT%TZ))"
    for k in $(printf '%s\n' "${!EXP_DECK[@]}" | sort); do
      while [ "$(jobs -rp | wc -l)" -ge "$jobs_max" ]; do wait -n || true; done
      run_one "$out" "$k" &
    done
    wait
    echo "DONE m6a ($(date -u +%FT%TZ))" ;;
  *)
    die "usage: $0 check | dryrun-runjson OUT | run OUT [-j N]" 64 ;;
esac
