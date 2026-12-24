#!/bin/bash
#
# PROJECT:     LiberNT build helper
# LICENSE:     GPL-2.0-or-later (https://spdx.org/licenses/GPL-2.0-or-later)
# PURPOSE:     Configure and build this checkout through a space-free symlink
# COPYRIGHT:   Copyright 2026 LiberNT
#
# Usage: ./build.sh [-a ARCH] [-r] [--graphics-debug] [--reconfigure] [-D VAR=VALUE]... [TARGET]...
#   Default: -a amd64, debug, target liberntiso.
#   -D options are passed to configure.sh and force a reconfigure.
#   --graphics-debug enables file logging and graphics tracing in the debug cache.
#   LIBERNT_LINK overrides the symlink path (default ~/libernt).
#   ROSBE_ENV overrides the RosBE environment script.

set -euo pipefail

SRC=$(cd "$(dirname "$0")" && pwd -P)
LINK=${LIBERNT_LINK:-$HOME/libernt}
ROSBE_ENV=${ROSBE_ENV:-$HOME/.local/opt/rosbe/rosbe-env.sh}

ARCH=amd64
BUILD_TYPE=debug
RECONFIGURE=0
GRAPHICS_DEBUG=0
CONFIGURE_ARGS=()
TARGETS=()

die() { echo "build.sh: $*" >&2; exit 1; }

while [ $# -gt 0 ]; do
    case "$1" in
        -a|--arch) shift; [ $# -gt 0 ] || die "missing architecture after -a"; ARCH=$1 ;;
        -r|--release) BUILD_TYPE=release; CONFIGURE_ARGS+=(-r) ;;
        --graphics-debug) GRAPHICS_DEBUG=1 ;;
        --reconfigure) RECONFIGURE=1 ;;
        -D) shift; [ $# -gt 0 ] || die "missing value after -D"; CONFIGURE_ARGS+=("-D$1"); RECONFIGURE=1 ;;
        -D?*) CONFIGURE_ARGS+=("$1"); RECONFIGURE=1 ;;
        -h|--help) sed -n '8,13p' "$0"; exit 0 ;;
        -*) die "unknown option $1" ;;
        *) TARGETS+=("$1") ;;
    esac
    shift
done
[ ${#TARGETS[@]} -gt 0 ] || TARGETS=(liberntiso)

if [ "$GRAPHICS_DEBUG" = 1 ] && [ "$BUILD_TYPE" != debug ]; then
    die "--graphics-debug needs a debug build"
fi

case "$LINK" in *[[:space:]]*) die "LIBERNT_LINK must not contain spaces: $LINK" ;; esac
if [ -L "$LINK" ]; then
    [ "$(readlink -f "$LINK")" = "$SRC" ] || die "$LINK points to $(readlink -f "$LINK"), not $SRC"
elif [ -e "$LINK" ]; then
    die "$LINK exists and is not a symlink"
else
    ln -s "$SRC" "$LINK"
fi

[ -f "$ROSBE_ENV" ] || die "RosBE environment not found: $ROSBE_ENV"
# shellcheck disable=SC1090
. "$ROSBE_ENV"

OUT="$LINK/output-Clang-$ARCH-$BUILD_TYPE"
STAMP="$OUT/.build-sh-configured"

mkdir -p "$OUT"
exec 9> "$OUT/.build-sh.lock"
if ! flock -n 9; then
    echo "build.sh: another build is running in $OUT; waiting for it to finish"
    flock 9
fi

LOG_ARGS=()
if [ "$GRAPHICS_DEBUG" = 1 ]; then
    LOG_ARGS=(-DBOOTLOADER_KERNEL_DEBUG=ON -DBOOTLOADER_DEBUG_PORT=FILE -DDXGKRNL_DEBUG_TRACE=ON)
fi

if [ "$RECONFIGURE" = 1 ] || [ ! -f "$STAMP" ] || [ ! -f "$OUT/build.ninja" ]; then
    echo "build.sh: configuring $OUT"
    rm -f "$STAMP"
    cd "$LINK"
    # configure.sh resolves its directory with 'pwd -P', which would turn the
    # symlink back into the path with spaces that sdk/cmake cannot handle.
    sh -c "$(sed 's/pwd -P/pwd/g' "$LINK/configure.sh")" "$LINK/configure.sh" \
        -a "$ARCH" "${LOG_ARGS[@]}" "${CONFIGURE_ARGS[@]}"
    touch "$STAMP"
elif [ "$GRAPHICS_DEBUG" = 1 ]; then
    cmake -S "$LINK" -B "$OUT" "${LOG_ARGS[@]}"
fi

if grep -qF "$SRC" "$OUT/build.ninja"; then
    die "$OUT/build.ninja references $SRC; run with --reconfigure"
fi

if [ -f "$OUT/CMakeCache.txt" ]; then
    grep -E '^(BOOTLOADER_KERNEL_DEBUG|BOOTLOADER_DEBUG_PORT|DXGKRNL_DEBUG_TRACE):' "$OUT/CMakeCache.txt" || true
fi
echo "build.sh: building ${TARGETS[*]} in $OUT"
CCACHE_DISABLE=1 ninja -C "$OUT" "${TARGETS[@]}" 9>&-

for t in "${TARGETS[@]}"; do
    case "$t" in
        liberntiso) echo "build.sh: ISO: $SRC/output-Clang-$ARCH-$BUILD_TYPE/LiberNT.iso" ;;
        liberntimg) echo "build.sh: disk image: $SRC/output-Clang-$ARCH-$BUILD_TYPE/LiberNT.img" ;;
    esac
done
