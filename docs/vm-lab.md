# The VM lab

The lab answers one question: does this system behave like Windows 11 for the same test program? It runs one binary in two virtual machines and compares the results.

The tools in [`vm/`](../vm) are cleaned-up versions of the scripts used during development. The originals are in [`vm/original`](../vm/original).

## Requirements

QEMU with KVM, OVMF firmware (4 MB variant), Python 3 with Pillow, `mkfs.vfat`, `genisoimage`, `socat`, MinGW-w64 for i686 and x86_64, and about 4 GB of free memory per VM. GDB is needed for debugging.

## Settings

All tools read [`env.sh`](../vm/env.sh). Override a value in the environment:

| Variable | Default | Meaning |
|---|---|---|
| `LDX_TREE` | `~/libernt` | Operating system tree. Its path must not contain spaces |
| `LDX_OUT64`, `LDX_OUT32` | `output-Clang-…-debug` in the tree | Build folders |
| `LDX_ISO` | `LiberNT.iso` in `LDX_OUT64` | Image to boot |
| `LDX_WORK` | `~/.local/share/lonniedx` | VM state and results |
| `LDX_WIN11` | `~/win11-ref` | Windows 11 reference image |
| `LDX_READY` | `compositor initialized` | Log line that means the desktop is up |

## Run tests on this system

Collect built tests. `a:` means an API test module, `w:` a Wine suite:

```bash
vm/make-test-list.py /tmp/dd a:ddraw a:d3d8
```

Run them on one or more images and print checks and failures side by side:

```bash
vm/ab-test.sh /tmp/dd before.iso after.iso
```

`run-tests.sh` runs any command file and brings its output back. `KEEP=1` leaves the VM running. `qmp.py` types, presses keys and takes screenshots in it.

## Run the same tests on Windows 11

Bring your own Windows 11 image and licence; none is included. Prepare it once:

```bash
LDX_PASSWORD=... LDX_PRODUCT_KEY=... vm/win11/prepare.sh Win11.iso
```

```bash
vm/win11/install.sh
```

Then start it with `vm/win11/boot-base.sh`, and in Windows add the entry that fetches and runs each payload at logon. `10.0.2.2` is the host as seen from QEMU's network:

```bat
reg add HKCU\Software\Microsoft\Windows\CurrentVersion\Run /v Harness /t REG_SZ /d "cmd /c curl -s -f -m 5 http://10.0.2.2:8471/run.cmd -o C:\Users\Public\h.cmd && C:\Users\Public\h.cmd" /f
```

Shut Windows down. From then on every run uses a throwaway overlay, and the reference image must not change again.

```bash
vm/win11/run-list.sh /tmp/dd
```

```bash
vm/results.py /tmp/dd.win11 ~/.local/share/lonniedx/vm.dd.after/fat/out
```

## Guest programs

| Program | Purpose |
|---|---|
| [`trun.c`](../vm/guest/trun.c) | Runs a list of tests with a time limit and records exit codes |
| [`fsw.c`](../vm/guest/fsw.c) | Switches fullscreen modes while the host takes screenshots |
| [`modes.c`](../vm/guest/modes.c) | Tries display modes |
| [`dbgrun.c`](../vm/guest/dbgrun.c), [`dbgc.c`](../vm/guest/dbgc.c) | Run a program and report where it crashed |
| [`hang.c`](../vm/guest/hang.c), [`hungwin.c`](../vm/guest/hungwin.c) | Hang on purpose, to test hang reports |

## Debugging

The scripts in [`vm/debug`](../vm/debug) read a stopped VM or a crash dump. `kernel-backtrace.py` needs only the QEMU monitor. `find-kernel-base.py`, `kernel-threads.py` and `user-threads.py` run inside GDB, started with QEMU's `-gdb unix:$LDX_WORK/gdb.sock,server,nowait` through `XTRA`. `minidump.py` and `dump-stack.py` read 32-bit crash dumps.

## Traps

- **Use USB storage with KVM.** SATA disks time out every ten seconds on LiberNT. Without KVM a run is about 50 times slower.
- **`-vga std` gives one mode with 3D.** For several modes and no 3D use `-vga none -device bochs-display,vgamem=64M`. Without `-vga none`, QEMU adds a second card and the results are invalid.
- **Use the disk image mode (`IMG=`) for tests that write a lot.** QEMU's shared folder can crash or cut files short.
- **Allow Windows at least 80 seconds.** A shorter limit ends before it has booted and looks like empty results.
- **Windows tests run without administrator rights,** so machine-wide registry writes fail there.
- **API tests need `anyhost.c`** from LiberNT's C runtime to start on Windows. Otherwise they exit with code 50.
- **Use `-audiodev none` for recording tests.** The `wav` option has no input, so recording never ends.
- **Never wrap `ab-test.sh` in `timeout`.** It leaves VMs running.
- **Give cppcheck the compiler's macros** with [`predef.h`](../vm/analysis/predef.h). Without them it silently checks nothing.
