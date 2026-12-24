# bboth.sh <iso name> <i386 targets...>: builds the amd64 ISO and i386 targets at once
cd ~/libernt; I=$1; shift
(./build.sh > $S/iso.log 2>&1; grep -E "error|FAILED" $S/iso.log | cut -c1-230 | head -20; tail -1 $S/iso.log | cut -c1-60; cp output-Clang-amd64-debug/LiberNT.iso $S/$I) &
(cd output-Clang-i386-debug; CCACHE_DISABLE=1 nice timeout 500 ninja "$@" 2>&1 | grep -E "error:|FAILED" | cut -c1-230|head; echo i386 done) & wait
