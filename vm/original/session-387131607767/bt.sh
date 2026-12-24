#!/bin/bash
# bt.sh <targets>: build and show only real messages
cd ~/libernt; timeout 580 ./build.sh "$@" > /tmp/claude-1000/s/387131607767/scratchpad/vm/bt.log 2>&1; r=$?
/usr/bin/grep -vE "^/home/brody/.local|^FAILED" /tmp/claude-1000/s/387131607767/scratchpad/vm/bt.log | /usr/bin/grep -E "error|warning|undefined|note:" | head -${N:-30}; echo "exit $r"
