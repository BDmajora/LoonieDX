# HANDOFF — merge upstream → MUI version resources → debug ISO

Paste everything below into a fresh session. It is self-contained.

---

## Mission (do in this order)
1. **Merge** the latest `upstream/master` into the current feature branch, preserving all uncommitted work.
2. **Implement full MUI version-resource splitting** in kernelbase `GetFileVersionInfoSizeExW`/`GetFileVersionInfoExW` (the remaining feature gap), with a pinning test.
3. **Build a new debug ISO** (`liberntiso`) with debugging/file-logging enabled, using **normal LiberNT boot logging** (do NOT rename logs; keep `lastboot.log`/`prevboot.log`).

## Environment / paths
- Workspace root: `/home/brody/Documents/ReactOS tests`
- Repo checkout: `/home/brody/Documents/ReactOS tests/LiberNT`
- **Active worktree (where ALL the work lives):** `/home/brody/Documents/ReactOS tests/LiberNT/.claude/worktrees/native-d3d9-runtime-39acd6`
- Space-free symlink to the worktree (use for builds): `~/libernt-d3d9`
- Current branch: `window-dx-opengl-fixes`; HEAD `5494dd867426557bdb149f8063b63b2238d7a754` (== old upstream/master).
- `upstream` = https://github.com/LiberNT/LiberNT ; `origin` = https://github.com/BDmajora/LiberNT.git
- `upstream/master` already fetched = `26a8f0de6572c4f47afa354257439ddcd1da0adc` (**359 commits** ahead of HEAD; HEAD is an ancestor → fast-forward base).
- Toolchain: RosBE at `~/.local/opt/rosbe` (source `~/.local/opt/rosbe/rosbe-env.sh`). Build via `flatpak-spawn --host bash -lc 'source ~/.local/opt/rosbe/rosbe-env.sh; cd ~/libernt-d3d9 && CCACHE_DISABLE=1 ninja -C output-Clang-amd64-debug <target>'`. Host C compiler for host-tests: run Python test scripts with `flatpak-spawn --host python3 … --cc gcc` (no host cc inside the sandbox).
- Windows 11 reference VM: `~/win11-ref/run-win11.sh <payload-dir-with-run.cmd> <results-dir>` (throwaway overlay; never modify `win11-base.qcow2`). Guest agent fetches `run.cmd` from `http://10.0.2.2:8471`, results uploaded via HTTP PUT. Compile Windows probes with `~/.local/opt/rosbe/llvm-mingw/bin/x86_64-w64-mingw32-clang`.
- State snapshots saved next to this file: `handoff-git-status.txt` (156 uncommitted), `handoff-merge-overlap.txt` (the 50 conflicting files).

## Rules (from AGENTS.md — MUST follow)
- Shared checkout: NEVER `git stash/reset --hard/clean/checkout/restore` on changes you didn't make. Preserve unrelated worktree changes.
- Failing pinning test FIRST, then fix, then re-run to confirm. Test must fail on unfixed code, pass on fixed. Deterministic (no sleeps/timing).
- No code comments except `TODO:`/`FIXME:` or a single-line special-case note. New files use the LiberNT header (PROJECT/LICENSE GPL-2.0-or-later/COPYRIGHT LiberNT).
- Commit/push only with explicit user request. **The user HAS authorized: commit the current WIP and merge upstream (Task 1).** Do not push.
- No VM needed for host-tests; a LiberNT VM boot is allowed for integration checks. QEMU + OVMF available (`/usr/share/OVMF/OVMF_CODE_4M.fd`), KVM present.

## Already DONE this session (do not redo; all verified)
Behavior fixes, each with a failing-before/passing-after host test (all currently PASS):
- RPC `FC_OP` NULL-reply interface leak — `dll/win32/rpcrt4/ndr_marshall.c`; test `submodules/host-tests/rpcrt4/ndr-object-pointer-test.py`.
- OHCI `CloseEndpoint` stale-ED removal + idempotency guard — `drivers/usb/usbohci/usbohci.c`; test `submodules/host-tests/usb/ohci-schedule-close-test.py`.
- DisplayConfig `GET_MONITOR_SPECIALIZATION` (type 12) returns value 0 / ERROR_SUCCESS — `subsystems/win/win32k/user/user32/wine/sysparams.c`; test `submodules/host-tests/win32k/displayconfig-specialization-test.py`. (Windows 11 confirms exact match; type -2 correctly stays ERROR_INVALID_PARAMETER.)
- kernelbase recognizes `FILE_VER_GET_NEUTRAL`/`FILE_VER_GET_PREFETCHED` (no more "flags 0x2 ignored") — `dll/win32/kernelbase/wine/version.c`; test `submodules/host-tests/kernelbase/version-neutral-flags-test.py`.
Diagnostic/build fixes (build-verified): `ldevobj.c` DrvGetModes driver name; `d3dkmt.c` GetDeviceState/SetQueuedLimit input logging; `combase/marshal.c` factory-CLSID logging; `dxgkrnl/present.c` flip notification-mode logging; `hostwdk.cmake` space-in-path quoting; `d3d9native/debug-export-abi-test.py` compiled-DLL export check.
Prior-session fixes present & passing: ReactX D3D9 debug-export ABI (UCN crash), WineD3D WGL pixel-format fallback, APIC error-vector handler, ReactX `identity.cpp` version-flag match.
Windows 11 baselines saved in repo: `submodules/host-tests/kernelbase/win11-baseline-verflags.txt`, `submodules/host-tests/win32k/win11-baseline-dispconfig.txt`.
Last LiberNT image built boots clean to desktop (DWM active, no bugcheck).

## TASK 1 — Merge upstream (AUTHORIZED to commit WIP + merge)
- 156 uncommitted files; **50 overlap** upstream changes (list in `handoff-merge-overlap.txt`). Overlap includes BOTH this session's fixes and prior sessions' graphics work (wined3d, d3d8/d3d9, dxgkrnl, opengl32, mm, host-tests, etc.).
- Steps:
  1. `cd` to the worktree. Re-fetch if needed: `git fetch upstream`.
  2. Commit ALL current work as a WIP commit on `window-dx-opengl-fixes` (user authorized). Stage by explicit paths or `git add -A` (everything here is intended work). Use a `[WIP]` subject; do NOT add AI attribution lines.
  3. `git merge upstream/master` (no upstream tracking is configured; merge the ref directly). Expect conflicts in the ~50 overlap files.
  4. Resolve each conflict preserving BOTH the upstream change and our fix intent. For our fixed files (ndr_marshall.c, usbohci.c, sysparams.c, version.c, marshal.c, d3dkmt.c, present.c, ldevobj.c, hostwdk.cmake, apic.c, host-tests CMakeLists), re-apply our fix on top of upstream's version. Read each conflict; don't blindly take one side.
  5. After merge, rebuild affected modules and re-run ALL the pinning tests above; they must still pass. Fix any merge fallout.
  6. Do NOT push. Leave the merge commit local.
- NOTE: `ntos/AGENTS.md` forbids using retired mm/cc implementations; only use `mm/`(NVS)/`cc/`. Upstream touches `ntos/mm` — respect that.

## TASK 2 — Full MUI version-resource splitting (kernelbase)
Windows 11 baseline semantics (from `win11-baseline-verflags.txt`, measured on kernel32/user32/ntdll/tcpip.sys/version.dll):
- flags=0 (default): binary VS_FIXEDFILEINFO from the **language-neutral base file**.
- `FILE_VER_GET_LOCALISED`(0x1): **entire** resource (strings + binary) from the **MUI file** (e.g. kernel32.dll.mui). Binary version DIFFERS from base (MUI 9278 vs base 9444 in the sample).
- `FILE_VER_GET_NEUTRAL`(0x2): **strings from MUI**, **binary from the neutral base file**.
- `LOCALISED|NEUTRAL`(0x3): binary from neutral, strings from MUI (NEUTRAL wins for binary).
- `FILE_VER_GET_PREFETCHED`(0x4): preload hint, no semantic change.
Current state: kernelbase loads the base-file resource via `LoadLibraryExW(LOAD_LIBRARY_AS_IMAGE_RESOURCE)` + `FindResourceExW/FindResourceW`, so the **binary-from-neutral case is already correct**; what's missing is (a) LOCALISED reading the MUI file, and (b) NEUTRAL/LOCALISED strings coming from the MUI file.
Implementation plan:
- Locate the MUI file for the target DLL (language subdir, e.g. `<sys>\<lang>\kernel32.dll.mui`, per user/system UI language; fall back to en-US). Use `LoadLibraryExW(..., LOAD_LIBRARY_AS_IMAGE_RESOURCE)` on the MUI path.
- For LOCALISED (without NEUTRAL): load the whole version resource from the MUI file if present, else base.
- For NEUTRAL (with or without LOCALISED): build the resource with **strings from MUI** but **binary VS_FIXEDFILEINFO from the base/neutral file** (merge the two resources' `\\StringFileInfo` vs the base `\\VarFileInfo`+fixed info).
- Keep `GetFileVersionInfoSizeExW` and `GetFileVersionInfoExW` flag handling consistent (size must match the data layout).
- Pinning test: extend `submodules/host-tests/kernelbase/` with a deterministic test (extract the resource-selection/merge logic with stubbed loaders, assert which file each part comes from per flag). Must fail on the pre-feature code, pass after. Also re-run the Windows 11 probe (`verflags.exe` pattern) on the LiberNT VM if feasible to compare flag→version relationships.
- Register any new test in the kernelbase host-tests CMakeLists (already exists).

## TASK 3 — Debug ISO
- Build the ISO with debugging + file logging. Normal LiberNT logging (keep `lastboot.log` current / `prevboot.log` previous at the boot-partition root — do NOT rename to latest.log; user said "whatever is normal for LiberNT").
- Use the repo helper: `~/libernt-d3d9/build.sh --graphics-debug liberntiso` (this sets `-DBOOTLOADER_KERNEL_DEBUG=ON -DBOOTLOADER_DEBUG_PORT=FILE:lastboot.log -DDXGKRNL_DEBUG_TRACE=ON` and targets `liberntiso`). Or `CCACHE_DISABLE=1 ninja -C output-Clang-amd64-debug liberntiso` after configuring those cache vars.
- Output: `output-Clang-amd64-debug/LiberNT.iso`.
- Verify: boot the ISO in QEMU (OVMF, `-smp 4`, headless, `-serial file:…`), confirm it reaches the desktop and writes `lastboot.log` to the boot-partition root; no bugcheck. (A prior `.img` boot already passed; re-verify the ISO.)
- If a fresh configure is needed, reuse the existing `output-Clang-amd64-debug` dir (don't create new output dirs). `build.sh --reconfigure` only if required.

## Verification checklist before reporting done
- Merge commit present; `git status` clean of conflicts; all 156 prior changes preserved (spot-check the fixed files).
- All pinning tests pass post-merge: rpcrt4.ndr_object_pointer, usb.ohci_schedule_close, win32k.displayconfig_specialization, kernelbase.version_neutral_flags, wined3d.context_pixel_format, d3d9native.debug_export_abi (+ the new MUI test).
- MUI test fails pre-feature / passes post-feature.
- `LiberNT.iso` built with debug; boots clean; `lastboot.log` written at root.
- Report: what merged (conflict resolutions), MUI behavior vs Windows 11 baseline, ISO path + boot result, anything still open. Do NOT push.
