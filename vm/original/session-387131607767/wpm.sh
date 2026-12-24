cd ~/libernt; S=/tmp/claude-1000/s/387131607767/scratchpad/vm
CCACHE_DISABLE=1 nice ninja -C output-Clang-i386-debug opengl32 opengl32_apitest 2>&1 | /usr/bin/grep -E "error|warning:" | /usr/bin/grep -v "clang.*--target" | sort -u | head -20
cp output-Clang-i386-debug/modules/rostests/apitests/opengl32/opengl32_apitest.exe $S/wpm/ && cd $S && rm -rf wpmres && T=60 timeout 75 ./w11a.sh wpm "opengl32_apitest.exe wgl_parameters"; cat wpmres/*.txt
