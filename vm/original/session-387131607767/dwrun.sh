cd ~/libernt; CCACHE_DISABLE=1 ninja -C output-Clang-i386-debug dwrite_apitest 2>&1 | /usr/bin/grep -E "error|warning:|FAILED" -A3| /usr/bin/grep -v "clang.*--target" | head -30
export S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd $S; cp ~/libernt/output-Clang-i386-debug/modules/rostests/apitests/dwrite/dwrite_apitest.exe dwc/
[ -n "$1" ] && { rm -rf dwcres; (T=60 timeout 75 ./w11a.sh dwc "dwrite_apitest.exe ConcurrentFirstUse" >/dev/null 2>&1) & }
W=200 IMG=200 bash ab.sh dwc 30 2>&1 | tail -3; wait; tail -45 dwcres/*|cut -c1-170; /usr/bin/grep -v "reads" vm.dwc30/fat/out/*.txt | cut -c1-170| head -${N:-50}
