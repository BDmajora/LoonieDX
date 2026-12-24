#!/bin/bash
# Runs a payload directory (with run.cmd) on a throwaway overlay of the Windows 11 reference image
# Usage: run-win11.sh <payload dir> <results dir>
set -e
HERE=$HOME/win11-ref
PAYLOAD="$(cd "$1" && pwd)"; RESULTS="$2"; mkdir -p "$RESULTS"; RESULTS="$(cd "$RESULTS" && pwd)"
WORK=$(mktemp -d -p "$HOME/.cache" libernt-w11.XXXXXX)
trap 'kill $SERVER 2>/dev/null; rm -rf "$WORK"' EXIT
qemu-img create -q -f qcow2 -F qcow2 -b "$HERE/win11-base.qcow2" "$WORK/overlay.qcow2"
cp "$HERE/ovmf_vars.fd" "$WORK/vars.fd"
python3 -I "$HERE/harness/server.py" "$PAYLOAD" "$RESULTS" 8471 &
SERVER=$!
timeout ${QT:-150} qemu-system-x86_64 -machine q35,accel=kvm -cpu host -smp 4 -m 4096 \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive if=pflash,format=raw,file="$WORK/vars.fd" \
  -device ahci,id=ahci ${FATIMG:+-drive id=fat,file=$FATIMG,if=none,format=raw -device ide-hd,drive=fat,bus=ahci.1} -drive id=disk,file="$WORK/overlay.qcow2",if=none,format=qcow2 -device ide-hd,drive=disk,bus=ahci.0 \
  -netdev user,id=n0 -device e1000e,netdev=n0 \
  -display none -vnc 127.0.0.1:49 -monitor unix:"$WORK/mon.sock",server,nowait -serial none ${AUDIO:--audiodev wav,id=a,path=/tmp/claude-1000/s/387131607767/scratchpad/vm/w11a.wav,out.frequency=48000} -device intel-hda -device hda-duplex,audiodev=a || echo "qemu exit $?"
ls -la "$RESULTS"
