#!/usr/bin/env bash
# Build the m6a driver crm_m6a_seed from crm_m6a_seed.cpp with the exact
# compile and link lines of snapy's run_hydro.release target (CMake-generated
# flags.make / link.txt) in the f07a7282 CPU Release build.
# usage: build_m6a_driver.sh SNAPY_WORKTREE   (output next to this script)
set -euo pipefail
SNAPY=$(cd "$1" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
B=$SNAPY/build
D=$B/examples/CMakeFiles/run_hydro.release.dir
source /opt/rh/gcc-toolset-13/enable
get() { sed -n "s/^$1 = //p" "$D/flags.make"; }
DEFS=$(get CXX_DEFINES); INCS=$(get CXX_INCLUDES); FLAGS=$(get CXX_FLAGS)
INCS="$INCS -I$SNAPY/examples"
OBJ=$HERE/obj; mkdir -p "$OBJ"
c++ $DEFS $INCS $FLAGS -c "$HERE/crm_m6a_seed.cpp" -o "$OBJ/crm_m6a_seed.o"
c++ $DEFS $INCS $FLAGS -c "$SNAPY/examples/command_line.cpp" -o "$OBJ/command_line.o"
# link line of run_hydro.release with our objects and output substituted
LINK=$(cat "$D/link.txt")
LINK=${LINK//CMakeFiles\/run_hydro.release.dir\/run_hydro.cpp.o/$OBJ/crm_m6a_seed.o}
LINK=${LINK//CMakeFiles\/run_hydro.release.dir\/command_line.cpp.o/$OBJ/command_line.o}
LINK=${LINK//-o ..\/bin\/run_hydro.release/-o $HERE/crm_m6a_seed}
(cd "$B/examples" && eval "$LINK")
sha256sum "$HERE/crm_m6a_seed.cpp" "$HERE/crm_m6a_seed" "$B/lib/libsnap_release.so"
