#!/bin/bash
# builds the panel test for 64-bit Windows and runs it there
. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env
sed 's/ok_(__FILE__, line)/ok_(0, line)/' ~/libernt/modules/rostests/apitests/mmsys/SoundPanel.c > $S/w59/sp.c
x86_64-w64-mingw32-gcc -w -O1 -I$S/shim -D__USE_MINGW_ANSI_STDIO=0 -D_WIN32_WINNT=0xA00 -DINITGUID -o $S/w59/mmsys64.exe $S/w59/sp.c -lole32 -luuid -luser32 -ladvapi32 -lcomctl32 || exit
cd $S; rm -f w59res/*.txt; T=170 timeout 180 ./w11a.sh w59 "mmsys64.exe"; cat w59res/*.txt
