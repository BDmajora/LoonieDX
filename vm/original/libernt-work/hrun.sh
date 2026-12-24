#!/bin/bash
# hrun.sh <component> <test>...: builds and runs host C tests in the private directory
C=$1; shift; cd /tmp/claude-1000/s/326071798270/scratchpad/ht2; for t in "$@"; do T="$T $C/${C}_$t"; done
CCACHE_DISABLE=1 nice ninja $T 2>&1 | grep -E "error|FAILED|undefined|ninja:" | grep -v "^/usr/bin/cc" | cut -c1-300 | head -20
for t in "$@"; do echo "== $t"; timeout ${HT:-30} ./$C/${C}_$t; echo "exit $?"; done
