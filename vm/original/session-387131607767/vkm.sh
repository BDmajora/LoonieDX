S=/tmp/claude-1000/s/387131607767/scratchpad/vm; V=~/libernt/dll/win32/vulkan-1; mkdir -p $S/vkmo; cd $S
sed -n 's/@ stdcall \([A-Za-z_0-9]*\)(\(.*\))/\1 \2/p' $V/vulkan-1.spec | python3 -c "
import sys
print('EXPORTS')
for l in sys.stdin:
    p=l.split(); n=sum(8 if a in('int64','double') else 4 for a in p[1:]); print('%s = %s@%d'%(p[0],p[0],n))" > vkmo/v.def
i686-w64-mingw32-gcc -shared -static-libgcc -w -O1 -D_WIN32_WINNT=0xA00 -I$HOME/libernt/submodules/mesa/include -I$V -I$S/vkinc -o vkmo/vulkan-1.dll $V/*.c vkmo/v.def -lgdi32 -ladvapi32 2>&1 | head -30
