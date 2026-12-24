#!/bin/bash
# builds the Vulkan apitest for 64-bit with mingw into wvkp64 and runs it on Windows 11
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; T0=~/libernt/modules/rostests/apitests/vulkan-1; I=~/libernt/submodules/mesa/include; O=$S/wvkp64; mkdir -p $O/o; cd $S
CC="x86_64-w64-mingw32-gcc -w -O1 -Ishimv -I$S -D__LIBERNT__ -I$I -I$T0 -D__USE_MINGW_ANSI_STDIO=0 -D_WIN32_WINNT=0xA00"
sed '/^@ extern/s/@ extern \(.*\)/\1 DATA/;s/@ stdcall \([A-Za-z_0-9]*\).*/\1/' $T0/loader_driver.spec | sed '1iEXPORTS' > $O/o/d.def
sed '/^@ extern/s/@ extern \(.*\)/\1 DATA/;s/@ stdcall \([A-Za-z_0-9]*\).*/\1/' $T0/loader_layer.spec | sed '1iEXPORTS' > $O/o/l.def
$CC -shared -o $O/o/vulkan-1_loaderdriver.dll $T0/loader_driver.c $O/o/d.def && $CC -shared -o $O/o/vulkan-1_loaderlayer.dll $T0/loader_layer.c $O/o/l.def || exit 1
printf 'LOADERDRIVER RCDATA "vulkan-1_loaderdriver.dll"\nLOADERLAYER RCDATA "vulkan-1_loaderlayer.dll"\n' > $O/o/r.rc
(cd $O/o; x86_64-w64-mingw32-windres --use-temp-file r.rc r.o) || exit 1
sed '/descriptor\|software\|driver_objects/d' $T0/testlist.c > $O/o/testlist.c
sed -n '/^HANDLE MediumIntegrityToken(void)$/,/^}/p' $T0/driver_objects.c | sed '1i#include <windows.h>\n#include <sddl.h>' > $O/o/token.c
$CC -o $O/vk64.exe $S/vkprobe.c $O/o/testlist.c $O/o/token.c $O/o/r.o -ladvapi32 -luser32 -lgdi32 || exit 1
[ "$1" = b ] && exit 0
rm -rf ${O}res; T=100 timeout 115 ./w11a.sh wvkp64 "vk64.exe loader"; tr -d '\r' < ${O}res/vk64_loader.txt > vkp.w11_64
