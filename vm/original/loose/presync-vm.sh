#!/bin/bash
set -eu
T=$1; shift; mkdir -p "$T"
cd ~/libernt-d3d9
out=output-Clang-amd64-debug
. ~/.local/opt/rosbe/rosbe-env.sh >/dev/null
exec 9>"$out/.build-sh.lock"; flock 9
export CCACHE_DISABLE=1
git diff --quiet HEAD -- image/data/hivesft.inf || { echo "hivesft.inf has local changes"; exit 2; }
cmds=""
for spec in "$@"; do cmds="$cmds${spec%%:*} > C:\\\\${spec##*:}.txt 2>&1 & "; done
restore(){ git checkout -q HEAD -- image/data/hivesft.inf; }
trap restore EXIT
python3 - "$cmds" <<'PY'
import sys
from pathlib import Path
p=Path('image/data/hivesft.inf'); s=p.read_bytes()
i=s.index(b'HKLM,"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce",,0x00000012')
j=s.index(b'\n',i); eol=b'\r\n' if s[j-1:j]==b'\r' else b'\n'
line='HKLM,"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce","ZZCLAUDETEMP",0x00000000,"cmd.exe /c cd /d C:\\Windows\\bin & '+sys.argv[1].replace('\\\\','\\')+'shutdown /s /t 0"'
p.write_bytes(s[:j+1]+line.encode()+eol+s[j+1:])
PY
nf="$out/build.ninja"
if [ -n "${VMO2:-}" ]; then sed -E '\@^build dll/directx/(softgpud3d9|reactx/d3d[89])/.*cpp.obj: @,/^  FLAGS = /s/^(  FLAGS = .*)$/\1 -O2/' "$out/build.ninja" > "$T/test.ninja"; nf="$T/test.ninja"; fi
ninja -C "$out" -f "$(realpath "$nf")" -j8 liberntimg > "$T/build.log" 2>&1 || { grep -E 'error:|FAILED' "$T/build.log" | head; exit 1; }
restore; trap - EXIT
git diff --quiet HEAD -- image/data/hivesft.inf
cd "$T"
rm -f ros.qcow2; qemu-img create -q -f qcow2 -F raw -b ~/libernt-d3d9/$out/LiberNT.img ros.qcow2
cp /usr/share/OVMF/OVMF_VARS_4M.fd ros.fd
timeout ${VMTIMEOUT:-1800} qemu-system-x86_64 -machine q35,accel=tcg -cpu max -smp 4 -m 4096 -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,file=ros.fd -device ahci,id=ahci -drive id=d0,file=ros.qcow2,if=none,format=qcow2 -device ide-hd,drive=d0,bus=ahci.0 -vga std -display none -monitor none -nic none -serial file:serial.log || echo "qemu rc $?"
qemu-img dd -f qcow2 bs=1048576 skip=65 if=ros.qcow2 of=partition
for spec in "$@"; do f=${spec##*:}.txt; ntfscat -f partition "/$f" 2>/dev/null | tr -d '\0\r' > "$f" || true; echo "$f: $(tail -1 $f)"; done
rm -f partition ros.qcow2
echo VMDONE
