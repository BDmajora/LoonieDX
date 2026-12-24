#!/bin/bash
# PROJECT:     LonnieDX
# LICENSE:     GPL-3.0-or-later (https://spdx.org/licenses/GPL-3.0-or-later)
# PURPOSE:     Refresh src/ and patches/ from a LiberNT tree, uncommitted work included
# COPYRIGHT:   Copyright 2026 LonnieDX contributors
#
# Usage: scripts/sync-from-libernt.sh <LiberNT tree>
# Reads the LiberNT tree and never writes to it. src/ is replaced: edit there only after the fork from LiberNT.
set -euo pipefail
TREE=$(cd "${1:?usage: sync-from-libernt.sh <LiberNT tree>}" && pwd -P)
HERE=$(cd "$(dirname "$0")/.." && pwd -P)
[ -f "$TREE/ntos/CMakeLists.txt" ] || { echo "$TREE is not a LiberNT tree" >&2; exit 1; }

mapfile -t WANT < <(grep -vE '^(#|!|$)' "$HERE/scripts/manifest.txt")
mapfile -t SKIP < <(sed -n 's/^!//p' "$HERE/scripts/manifest.txt")
EXCLUDE=(); for s in "${SKIP[@]}"; do EXCLUDE+=(":(exclude)$s"); done

NEW=$(mktemp -d "$HERE/.src-new.XXXXXX")
trap 'rm -rf "$NEW"' EXIT
cd "$TREE"
# Tracked and new files; ignored files and files deleted in the working tree stay behind
git ls-files -z -c -o --exclude-standard -- "${WANT[@]}" "${EXCLUDE[@]}" |
    while IFS= read -r -d '' f; do [ -f "$f" ] && printf '%s\0' "$f"; done |
    sort -zu | rsync -a --from0 --files-from=- ./ "$NEW/"
chmod 755 "$NEW"
# Mesa is a repository of its own inside the tree: the software Direct3D 10/11/12, OpenGL and Vulkan drivers
MESA=$TREE/submodules/mesa
if [ -d "$MESA/.git" ]; then
    mkdir -p "$NEW/submodules/mesa"
    git -C "$MESA" ls-files -z | rsync -a --from0 --files-from=- "$MESA/" "$NEW/submodules/mesa/"
    git -C "$MESA" rev-parse HEAD > "$HERE/patches/mesa-base.txt"
fi
rm -rf "$HERE/src"; mv "$NEW" "$HERE/src"; trap - EXIT

# What the graphics stack changed elsewhere in the tree, as a patch against the commit it is based on
git rev-parse HEAD > "$HERE/patches/libernt-base.txt"
git diff --no-ext-diff --no-textconv HEAD -- subsystems/win/win32k sdk/include sdk/cmake image/data dll/win32/wow64win \
    | python3 -c '
import re, sys
# Hunks marked "not for commit" are diagnostics that must not travel
text = sys.stdin.buffer.read()
for part in re.split(rb"(?m)^(?=diff --git )", text):
    head, *hunks = re.split(rb"(?m)^(?=@@ )", part)
    keep = [h for h in hunks if b"not for commit" not in h]
    if keep or not hunks: sys.stdout.buffer.write(head + b"".join(keep))
' > "$HERE/patches/integration.patch"
echo "src: $(find "$HERE/src" -type f | wc -l) files, base $(cat "$HERE/patches/libernt-base.txt")"
