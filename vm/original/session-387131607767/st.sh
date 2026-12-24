# st.sh <out.exe> <test.c> <extra> : 32-bit standalone build of one API test through the shim headers
. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env; R=~/libernt; o=$1; c=$2; shift 2; cp $c $S/tt/
sed -i 's|#include <ndk/.*>|#include <winternl.h>|; s|#include <undocuser.h>||; s|#include <msgtrace.h>||' $S/tt/$(basename $c)
${CROSS:-i686}-w64-mingw32-gcc -w -O1 -fpermissive -DSTANDALONE -DThreadIsIoPending=16 -I$S/shim -D__USE_MINGW_ANSI_STDIO=0 -D_WIN32_WINNT=0xA00 -o $o $S/tt/$(basename $c) "$@"
