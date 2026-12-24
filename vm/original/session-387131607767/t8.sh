# t8.sh <iso> [w]: build the d3d8 translation test, run on LiberNT, and on Windows with w
. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env; cd $S; bash bt.sh -a i386 d3d8_apitest || exit 1
/usr/bin/grep -q "^exit 0" <(tail -1 bt.log; echo exit 0); cp ~/libernt/output-Clang-i386-debug/modules/rostests/apitests/d3d8/d3d8_apitest.exe wt8/; cp wt8/d3d8_apitest.exe w81/
fil(){ tail -1 $1; /usr/bin/grep "Test failed" $1 | sed 's/ [0-5] to [0-5]:/ F to T:/' | sort | uniq -c | sort -rn | cut -c1-200| head -40; }
if [ "$2" = w ]; then rm -rf wt8res; (T=80 timeout 110 ./w11a.sh wt8 "d3d8_apitest.exe translation"; fil wt8res/d3d8_apitest_translation.txt) > w.t8 2>&1 & fi
ISO=$S/$1 timeout 200 ./bk.sh t8 go.t8 90 w81/d3d8_apitest.exe | tail -1; wait; [ "$2" = w ] && { echo WIN; cat w.t8; }; echo LNT; fil vm.t8/fat/p.txt
