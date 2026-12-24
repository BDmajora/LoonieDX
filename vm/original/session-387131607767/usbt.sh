#!/bin/bash
# usbt.sh: builds all USB host tests and runs them
cd /tmp/claude-1000/s/387131607767/scratchpad/vm/ht2
CCACHE_DISABLE=1 nice ninja -k0 usb/all 2>&1 | /usr/bin/grep -E "error:|undefined" -A2 | head -30
ctest -R "^usb\." -j8 --timeout 120 --output-on-failure 2>&1 | /usr/bin/grep -vE "Passed|Start " | tail -${1:-50} | cut -c1-230
