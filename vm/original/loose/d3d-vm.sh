set -eu
cd ~/libernt-d3d9
out=output-Clang-amd64-debug
if [ "$1" = read ]; then
 cd "$T"
 qemu-img dd -U -f qcow2 bs=1048576 skip=65 if=ros.qcow2 of=partition
 trap 'rm -f partition' EXIT
 for f in $(ntfsls -f partition | grep -iE '^[89].*\.txt'); do
  ntfscat -f partition "/$f" | tr -d '\0\r' > "ros$f"
  echo -n "$f "; tail -1 "ros$f"
 done
 exit
fi
. ~/.local/opt/rosbe/rosbe-env.sh >/dev/null
exec 9>"$out/.build-sh.lock"
flock 9
export CCACHE_DISABLE=1
ninja -C "$out" build.ninja > "$T/build.log" 2>&1
if [ "$1" = cleanimage ]; then
 ninja -C "$out" -j8 liberntimg liberntiso >> "$T/build.log" 2>&1
 exit
fi
mode=$1; shift
git diff --quiet HEAD -- image/data/hivesft.inf modules/rostests/winetests/d3d{8,9}/visual.c || exit 2
hook(){
python3 - "$@" <<'PY'
import sys,re
from pathlib import Path
p=Path('image/data/hivesft.inf')
s=b''.join(l for l in p.read_bytes().splitlines(True) if b'ZZD3D8TEMP' not in l)
if len(sys.argv)>1:
 commands=[]
 for test in sys.argv[2:]:
  kind='winetest' if test[1:] in ('device','visual','stateblock','d3d9ex') else 'apitest'
  commands.append(f'd3d{test[0]}_{kind}.exe {test[1:]} > C:\\{test}.txt 2>&1')
 i=s.index(b'HKLM,"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce",,0x00000012')
 j=s.index(b'\n',i); eol=b'\r\n' if s[j-1:j]==b'\r' else b'\n'
 line='HKLM,"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce","ZZD3D8TEMP",0x00000000,"cmd.exe /c cd /d C:\\Windows\\bin & '+' & '.join(commands)+' & shutdown /s /t 0"'
 s=s[:j+1]+line.encode()+eol+s[j+1:]
p.write_bytes(s)
for n in (8,9):
 p=Path(f'modules/rostests/winetests/d3d{n}/visual.c')
 s=b''.join(l for l in p.read_bytes().splitlines(True) if b'ZZD3D8TEMP' not in l)
 if len(sys.argv)>1 and sys.argv[1]=='focus':
  names=['test_sysmem_draw','test_dynamic_map_synchronization']
  if n==9:names=['test_mvp_software_vertex_shaders','test_sample_attached_rendertarget','test_default_attribute_components','test_format_conversion','yuv_color_test','yuv_layout_test']+names+['test_texture_transform_flags']
  a=s.index(b'    test_sanity();',s.index(b'START_TEST(visual)'))
  s=s[:a]+('    '+' '.join(f'{name}();' for name in names)+' return; /* ZZD3D8TEMP */\n').encode()+s[a:]
 if p.read_bytes()!=s:p.write_bytes(s)
PY
}
trap 'hook' EXIT
hook "$mode" "$@"
sed -E '\@^build dll/directx/(softgpud3d9|reactx/d3d[89])/.*cpp.obj: @,/^  FLAGS = /s/^(  FLAGS = .*)$/\1 -O2/' "$out/build.ninja" > "$T/test.ninja"
ninja -C "$out" -f "$T/test.ninja" -j8 liberntimg >> "$T/build.log" 2>&1 || { tail -8 "$T/build.log" |cut -c1-180; exit 1; }
hook
trap - EXIT
git diff --exit-code HEAD -- image/data/hivesft.inf modules/rostests/winetests/d3d{8,9}/visual.c
cd "$T"
qemu-img create -q -f qcow2 -F raw -b ~/libernt-d3d9/output-Clang-amd64-debug/LiberNT.img ros.qcow2
cp /usr/share/OVMF/OVMF_VARS_4M.fd ros.fd
export ROS_QEMU_DISPLAY=none
exec qemu-system-x86_64 -machine q35,accel=tcg -cpu max -smp 4 -m 4096 -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,file=ros.fd -device ahci,id=ahci -drive id=d0,file=ros.qcow2,if=none,format=qcow2 -device ide-hd,drive=d0,bus=ahci.0 -vga std -display none -monitor stdio -nic none -serial file:serial.log
