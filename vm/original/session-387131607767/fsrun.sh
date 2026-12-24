#!/bin/bash
# fsrun.sh <iso>: mode switching run on the multi-mode adapter with continuous screenshots
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd $S; rm -f vm.fsw/fat/*.txt
(ISO=$S/$1 VGA="-vga none -device secondary-vga,xres=1920,yres=1080,vgamem_mb=128" timeout 175 ./bk.sh fsw go.fsw 60 w80/modes8.exe w80/fsw.exe > fsw.out 2>&1)&
for i in $(seq 150); do [ -s vm.fsw/fat/m.txt ] && [ ! -f vm.fsw/fat/done.txt ] && break; sleep .5; done; rm -rf burst; python3 burst.py $S/vm.fsw/r2 $S/burst ${2:-14} 2>&1 | tail -1; wait; tail -1 fsw.out; grep -a count vm.fsw/fat/m.txt; cat vm.fsw/fat/f.txt
