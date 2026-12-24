cd ~/libernt; CCACHE_DISABLE=1 ninja -C output-Clang-i386-debug d3dcompiler_47_apitest 2>&1 | /usr/bin/grep -E "error|warning:|FAILED" | /usr/bin/grep -v "clang.*--target"
cd /tmp/claude-1000/s/387131607767/scratchpad/vm; mkdir -p sm; cp ~/libernt/output-Clang-i386-debug/modules/rostests/apitests/d3dcompiler_47/d3dcompiler_47_apitest.exe trun.exe sm/; echo 'd3dcompiler_47_apitest.exe ShaderModel2' > sm/list.txt
[ -n "$1" ] || { rm -rf smres; T=80 timeout 95 ./w11a.sh sm "d3dcompiler_47_apitest.exe ShaderModel2" >/dev/null 2>&1; cut -c1-330 smres/*.txt | tail -${N:-40}; }
