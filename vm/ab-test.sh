#!/bin/bash
# PROJECT:     LonnieDX
# LICENSE:     GPL-3.0-or-later (https://spdx.org/licenses/GPL-3.0-or-later)
# PURPOSE:     Run one test folder on several ISOs at once and print checks and failures side by side
# COPYRIGHT:   Copyright 2026 LonnieDX contributors
#
# Usage: ab-test.sh <folder from make-test-list.py> <iso>...
#   W=<seconds per VM, 600>  LIMIT=<seconds per test, 60>  IMG=<MB, 200>. Each VM takes 3 GB of memory.
# Never wrap this in an outer `timeout`: that leaves the VMs behind.
set -u
. "$(dirname "$0")/env.sh"
[ $# -ge 2 ] || { sed -n 's/^# Usage: //p' "$0"; exit 2; }
d=$(cd "$1" && pwd); shift; g=$(basename "$d"); names=()
sed "s/%LIMIT%/${LIMIT:-60}/" "$VM/guest/tests.cmd" > "$LDX_WORK/$g.cmd"
for iso in "$@"; do
    n=$g.$(basename "$iso" .iso); names+=("$n")
    IMG=${IMG:-200} LDX_ISO=$iso "$VM/run-tests.sh" "$n" "$LDX_WORK/$g.cmd" "${W:-600}" "$d"/*.exe "$d/list.txt" &
done
wait
python3 "$VM/results.py" $(printf "$LDX_WORK/vm.%s/fat/out " "${names[@]}")
