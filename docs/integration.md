# Bringing LonnieDX into LoonieNT

`src/` keeps LiberNT's paths, so in a tree derived from LiberNT the files can be placed over the same folders. No build outside LiberNT has been tried yet.

## What the host system must provide

- The LiberNT build system, including `spec2def`, `add_importlibs`, `set_module_type` and `add_cd_file`.
- A C++20 toolchain. LiberNT uses its RosBE Clang build.
- A window manager (`win32k`) that exports the `NtGdiDdDDI*` and `NtDComposition*` calls and cooperates with DWM.
- An NT10-style kernel and HAL, with PCI, ACPI and interrupt support for WDDM drivers.
- C++ runtime libraries and `d3dcompiler_47`, whose sources came along with the other DirectX libraries.

## Steps

1. Start from LiberNT at the commit in [`libernt-base.txt`](../patches/libernt-base.txt), or compare your tree with it.
2. Copy `src/` over the tree.
3. Review and apply [`integration.patch`](../patches/integration.patch), which changes `win32k`, SDK headers, CMake helpers and registry data. It includes unrelated work from the same period, such as sound and MCI settings, so read it before applying.
4. Delete `dll/directx/wine/d3d8` and `d3d9` if you do not want the unused older versions.
5. Build `rxcommon` and `rxd3d9core` first, then `d3d9`, `d3d8`, `ddraw`, `d3d9on12`, and finally the kernel drivers.
6. Run the host tests, then boot a VM and run the API tests.

Check that the patch applies before using it:

```bash
git apply --check /path/to/LonnieDX/patches/integration.patch
```

## Software drivers

[`payloads/`](../payloads) holds the built BasicRender 26.2.2-1 packages for amd64 and i386. Their SHA-256 values match those pinned in [`mesa-llvmpipe-payload.cmake`](../src/submodules/mesa-llvmpipe-payload.cmake), which also names the arm64 and riscv64 packages. Those two are not stored here.

Mesa's source is at [`src/submodules/mesa`](../src/submodules/mesa), from the commit in [`mesa-base.txt`](../patches/mesa-base.txt). Building it also needs LLVM, which is not included. See [`mesa-llvmpipe.md`](../src/submodules/mesa-llvmpipe.md).

Mesa's own `.gitignore` hides one folder it nevertheless tracks. Add it explicitly when committing:

```bash
git add -f src/submodules/mesa
```
