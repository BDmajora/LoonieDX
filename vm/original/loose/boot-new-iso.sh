#!/bin/bash
# Boot the freshly built LiberNT amd64 debug ISO headless under OVMF+KVM.
# Uses a space-free working dir so the QEMU monitor screendump path is safe.
set -u
ISO="$HOME/libernt-d3d9/output-Clang-amd64-debug/LiberNT.iso"
D="$HOME/lnt-boot-test"
mkdir -p "$D"
SERIAL="$D/serial.log"; SHOT="$D/desktop.ppm"; VARS="$D/vars.fd"; MON="$D/mon.sock"
cp -f /usr/share/OVMF/OVMF_VARS_4M.fd "$VARS"
rm -f "$SERIAL" "$SHOT" "$MON"
qemu-system-x86_64 \
  -enable-kvm -cpu host -smp 4 -m 4096 \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive if=pflash,format=raw,file="$VARS" \
  -drive id=cd0,if=none,file="$ISO",media=cdrom,readonly=on \
  -device ahci,id=ahci \
  -device ide-cd,drive=cd0,bus=ahci.0 \
  -vga std -display none \
  -netdev user,id=n0 -device e1000e,netdev=n0 \
  -serial "file:$SERIAL" \
  -monitor "unix:$MON,server,nowait" \
  -no-reboot &
QPID=$!
Reached=0
for i in $(seq 1 300); do
  sleep 1
  if grep -q "Direct3D composition enabled" "$SERIAL" 2>/dev/null; then Reached=1; sleep 40; break; fi
  if grep -qi "bugcheck\|A problem has been detected" "$SERIAL" 2>/dev/null; then break; fi
done
if [ -S "$MON" ]; then
  printf 'screendump %s\n' "$SHOT" | socat - UNIX-CONNECT:"$MON" 2>/dev/null
  sleep 2
  printf 'quit\n' | socat - UNIX-CONNECT:"$MON" 2>/dev/null
fi
sleep 3
kill "$QPID" 2>/dev/null; wait "$QPID" 2>/dev/null
echo "=== boot observation done (reached composition: $Reached) ==="
echo "serial lines: $(wc -l < "$SERIAL" 2>/dev/null)"
echo "composition-enabled: $(grep -c 'Direct3D composition enabled' "$SERIAL" 2>/dev/null)"
echo "bugcheck: $(grep -ci 'bugcheck' "$SERIAL" 2>/dev/null)"
echo "lastboot opened: $(grep 'Boot log' "$SERIAL" 2>/dev/null | grep -v 'not opened' | grep -c 'opened')"
grep 'Boot log' "$SERIAL" 2>/dev/null | grep -v 'not opened' | grep 'opened' | tail -2
ls -la "$SHOT" 2>/dev/null
echo "--- serial tail ---"
tail -6 "$SERIAL" 2>/dev/null
