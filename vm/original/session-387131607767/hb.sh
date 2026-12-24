#!/bin/bash
cd ~/libernt/output-Clang-amd64-debug/host-tests && timeout 110 ninja $1 2>&1 | grep -E "error|undefined|warning: unused" | cut -c1-300 | head -30; ctest -j8 -R "$2" --output-on-failure 2>&1 | grep -v "^home" | tail -${3:-25}
