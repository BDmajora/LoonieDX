#!/bin/bash
# w11.sh <name> <exe>... : runs programs on Windows 11, output in <name>res/<exe>.txt
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; n=$1; shift; D=$S/$n; { printf '@echo off\r\nmkdir C:\\p 2>nul\r\ncd /d C:\\p\r\n'
for e in "$@"; do printf 'curl -s -o %s http://10.0.2.2:8471/%s\r\n%s > %s.txt 2>&1\r\ncurl -s -T %s.txt http://10.0.2.2:8471/%s.txt\r\n' $e $e $e ${e%.exe} ${e%.exe} ${e%.exe}; done; printf 'shutdown /s /t 0\r\n'; } > $D/run.cmd
timeout 170 ~/win11-ref/run-win11.sh $D ${D}res 2>&1 | grep -i error
