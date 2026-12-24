#!/bin/bash
# bk.sh <name> <go.cmd> <max seconds> files... : accelerated USB boot; go.cmd runs with %R% = the shared drive and ends by writing done.txt; VM stays up
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; B=~/libernt/output-Clang-amd64-debug; n=$1; go=$2; w=$3; shift 3; D=$S/vm.$n
if [ -f $D/r2/pid ]; then P=$(cat $D/r2/pid); tr '\0' ' ' < /proc/$P/cmdline 2>/dev/null | grep -q "$D/r2" && kill $P && sleep 1; fi
rm -rf $D; mkdir -p $D/fat; cp "$@" $D/fat/; { echo '@echo off'; echo 'set R=%~d0'; echo 'echo started > %~d0\started.txt'; cat $go; echo 'echo done > %R%\done.txt'; } | sed 's/$/\r/' > $D/fat/go.cmd
SH=$D/fat; has() { [ -f $D/fat/$1 ]; }
if [ -n "${IMG:-}" ]; then SH=$D/p.img; python3 $S/fatimg.py put $SH $IMG $D/fat/*; has() { python3 $S/fatimg.py has $SH $1 2>/dev/null; }; fi
ISO=${ISO:-$S/before.iso}
VGA="${VGA:--vga std}" setsid nohup python3 $S/vmk.py $D/r2 3000 $ISO - $SH > $D/r2.out 2>&1 &
for i in $(seq 20); do sleep 1; tr -d '\000' < $D/r2/serial.log 2>/dev/null | grep -q 'compositor initialized' && break; done; sleep 5
for try in 1 2 3 4 5 6; do
python3 $S/q.py $D/r2 key:meta_l+r sleep:2 "text:cmd" key:ret sleep:3 "text:for %i in (c d e f g) do %i:\go" key:ret > /dev/null
for i in $(seq 25); do sleep 1; has started.txt && break 2; done; python3 $S/q.py $D/r2 key:esc > /dev/null
done
for i in $(seq $w); do sleep 1; has done.txt && break; done
python3 $S/q.py $D/r2 shot:$S/$n.png > /dev/null; has done.txt && echo "$n finished in ${i}s" || echo "$n not finished after ${w}s"
[ -n "${KEEP:-}" ] || kill $(cat $D/r2/pid)
[ -z "${IMG:-}" ] || { [ -n "${KEEP:-}" ] || sleep 1; python3 $S/fatimg.py get $SH $D/fat; [ -n "${KEEP:-}" ] || rm -f $SH; }
