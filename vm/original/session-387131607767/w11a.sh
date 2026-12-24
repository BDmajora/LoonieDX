#!/bin/bash
# w11a.sh <name> <exe [args]>... : like w11.sh, on Windows 11 with an HD Audio card; each command 60 s at most
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; n=$1; shift; D=$S/$n; { printf '@echo off\r\nmkdir C:\\p 2>nul\r\ncd /d C:\\p\r\n'
for c in "$@"; do e=${c%% *}; o=$(echo "${c// /_}" | sed 's/\.exe//'); printf 'if not exist %s curl -s -o %s http://10.0.2.2:8471/%s\r\n%s > %s.txt 2>&1\r\ncurl -s -T %s.txt http://10.0.2.2:8471/%s.txt\r\n' $e $e $e "$c" $o $o $o; done; printf 'shutdown /s /t 0\r\n'; } > $D/run.cmd
QT=$(( ${T:-170} - 8 )) timeout ${T:-170} $S/rw11.sh $D ${D}res 2>&1 | grep -i error
