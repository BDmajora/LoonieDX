#!/bin/bash
# fsgo.sh <iso> <tag> <go file> <seconds of shots> files...
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd $S; iso=$1; t=$2; g=$3; n=$4; shift 4; rm -rf vm.$t shots.$t; mkdir shots.$t
(ISO=$iso VGA="-vga none -device secondary-vga,xres=1920,yres=1080,vgamem_mb=128" ./bk.sh $t $g $((n+30)) "$@" > $t.out 2>&1)&
for i in $(seq 400); do [ -f vm.$t/fat/started.txt ] && break; sleep .5; done
for i in $(seq $n); do [ -f vm.$t/fat/done.txt ] && break; python3 q.py $S/vm.$t/r2 shot:$S/shots.$t/$(printf %03d $i).png >/dev/null 2>&1; sleep .7; done
wait; cat $t.out
