#!/usr/bin/env bash
# m6a C=0.9 reference rerun (approved by Jiachen, Ev0CPZ17JYP3): runs ONLY the
# 5 ens_c09 decks, using the frozen launcher launch_m6a.sh (sha256 c785f534...)
# unedited:
#   1. checks launch_m6a.sh's sha256 is c785f534...;
#   2. runs `launch_m6a.sh check` (all 17 hashes, clean worktree, ldd);
#   3. loads launch_m6a.sh's own definitions (its text before the `mode=`
#      line) so stage / run_one / write_runjson are byte-identical to it;
#   4. runs the 5 C=0.9 seeds in parallel into a NEW, empty OUT.
#   M6_FREEZE=1 launch_m6a_ref.sh OUT
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
L=$HERE/launch_m6a.sh
EXP_LAUNCHER=c785f534876df0eec8961dcd4732c8e16aa55423b895c98d1545fa0a8841e625
OUT=${1:?usage: M6_FREEZE=1 $0 OUT}
[ -n "${M6_FREEZE:-}" ] || { echo "REFUSED: M6_FREEZE is not set" >&2; exit 3; }
[ "$(sha256sum "$L" | cut -d' ' -f1)" = "$EXP_LAUNCHER" ] \
  || { echo "REFUSED: launch_m6a.sh is not c785f534" >&2; exit 2; }
"$L" check
if [ -e "$OUT" ] && [ -n "$(ls -A "$OUT")" ]; then echo "REFUSED: $OUT not empty" >&2; exit 4; fi
# the launcher's definitions, verbatim (its BASH_SOURCE-based HERE is the same folder)
eval "$(sed '/^mode=/,$d' "$L")"
mkdir -p "$OUT"
echo "LAUNCH m6a C=0.9 reference rerun: 5 runs in parallel into $OUT ($(date -u +%FT%TZ))"
for k in $(printf '%s\n' "${!EXP_DECK[@]}" | grep '^ens_c09/' | sort); do
  run_one "$OUT" "$k" &
done
wait
echo "DONE m6a C=0.9 reference rerun ($(date -u +%FT%TZ))"
