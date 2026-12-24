. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env; cd ~/libernt
CCACHE_DISABLE=1 ninja -C output-Clang-i386-debug user32_apitest 2>&1 | /usr/bin/grep " error:" | cut -c1-250 | head -5
B=output-Clang-i386-debug/modules/rostests/apitests; cp $B/kernel32/kernel32_apitest.exe $B/user32/user32_apitest.exe $S/w84/ && cd $S && T=60 timeout 80 ./w11a.sh w84 "kernel32_apitest.exe SuspendedFileOwner" "user32_apitest.exe SendMessageTimeout"; tail -n 8 w84res/*
