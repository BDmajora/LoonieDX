# t9.sh <iso> <test> [w]: build d3d9_apitest, run one test on LiberNT under the debugger, and on Windows with w
. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env; cd $S; bash bt.sh -a i386 d3d9_apitest | tail -12; mkdir -p wt9 w91
E9=~/libernt/output-Clang-i386-debug/modules/rostests/apitests/d3d9/d3d9_apitest.exe; cp $E9 wt9/; cp $E9 w91/
fil(){ tail -1 $1; /usr/bin/grep "Test failed" $1 | sort | uniq -c | sort -rn | cut -c1-200| head -${N:-40}; }
if [ "$3" = w ]; then rm -rf wt9res; (T=100 timeout 130 ./w11a.sh wt9 "d3d9_apitest.exe $2"; fil wt9res/d3d9_apitest_$2.txt) > w.t9 2>&1 & fi
printf 'md x:\\w\ncopy %%R%%\\*.exe x:\\w\ncd /d x:\\w\ndbgc d3d9_apitest.exe '$2' > %%R%%\\p.txt 2>&1\n' > go.t9
ISO=$S/$1 timeout 250 ./bk.sh t9 go.t9 140 w91/d3d9_apitest.exe w72/dbgc.exe | tail -1; wait; [ "$3" = w ] && { echo WIN; cat w.t9; }; echo LNT; fil vm.t9/fat/p.txt; /usr/bin/grep "ODS.*check failed" vm.t9/fat/p.txt | sort | uniq -c | sort -rn | head -20; /usr/bin/grep "tests executed" vm.t9/fat/p.txt; /usr/bin/grep -A14 EXC vm.t9/fat/p.txt | head -20
