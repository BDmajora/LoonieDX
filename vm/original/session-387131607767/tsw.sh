# tsw.sh w|<iso n>... : build and run msctf sharedstate
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd ~/libernt; CCACHE_DISABLE=1 ninja -C output-Clang-i386-debug msctf_apitest msctf_testtip 2>&1 | /usr/bin/grep -E "error|warning:|FAILED" | /usr/bin/grep -v "clang.*--target"
mkdir -p $S/ts; cp output-Clang-i386-debug/modules/rostests/apitests/msctf/msctf_{apitest.exe,testtip.dll} $S/trun.exe $S/ts/; cd $S
for i in $*; do if [ $i = w ]; then rm -rf tsres; T=60 timeout 75 ./w11a.sh ts "msctf_apitest.exe ${TT:-sharedstate}" >/dev/null 2>&1; echo "== Windows"; cut -c1-200 tsres/* | tail -${N:-30}; else W=120 bash ab.sh ts $i; tail -${N:-30} vm.ts$i/fat/out/*.txt | cut -c1-200; fi; done
