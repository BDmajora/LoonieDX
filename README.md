# LonnieDX

LonnieDX is the graphics stack developed in and for [LiberNT](https://github.com/LiberNT/LiberNT), gathered in one repository for future use in LoonieNT. It holds DirectX from Direct3D 1 to Direct3D 12, OpenGL, Vulkan, the desktop compositor, the WDDM graphics kernel, and the virtual machine tools used to compare them with Windows 11.

It is also a blueprint. The documents record how the parts fit together, what Windows was observed to do, and how the work was tested, so the same method can be used to rewrite other parts of Windows.

| | |
|---|---|
| **Status** | Preserved source snapshot. It does not build alone; it needs a LiberNT-style SDK and build system |
| **Based on** | LiberNT [`ad94352ce94`](patches/libernt-base.txt) plus uncommitted work, 24 December 2026 |
| **Architectures** | amd64 and i386 (WoW64) were tested. LiberNT also targets arm64 and riscv64 |
| **Report** | [Technical report (PDF)](report/lonniedx-report.pdf) |

## What is included

| API or part | Implementation | Source |
|---|---|---|
| DirectDraw 1–7, Direct3D 1–7 | `ddraw.dll`, execute buffers included | [`src/dll/directx/wine/ddraw`](src/dll/directx/wine/ddraw) |
| Direct3D 8 | ReactX `d3d8.dll` | [`src/dll/directx/reactx/d3d8`](src/dll/directx/reactx/d3d8) |
| Direct3D 9 and 9Ex | ReactX `d3d9.dll` | [`src/dll/directx/reactx/d3d9`](src/dll/directx/reactx/d3d9) |
| Direct3D 9 on 12 | Microsoft's open source mapping layer, ported | [`src/dll/directx/d3d9on12`](src/dll/directx/d3d9on12) |
| Direct3D 10, 11 and 12 | Runtimes that drive the display driver directly | [`d3d11`](src/dll/directx/wine/d3d11), [`d3d12`](src/dll/directx/wine/d3d12) |
| DXGI, DirectComposition, Direct2D | `dxgi.dll`, `dcomp.dll`, `d2d1.dll` | [`dxgi`](src/dll/directx/wine/dxgi), [`dcomp`](src/dll/directx/wine/dcomp), [`d2d1`](src/dll/directx/d2d1) |
| OpenGL | `opengl32.dll` with driver (ICD) loading | [`src/dll/opengl/opengl32`](src/dll/opengl/opengl32) |
| Vulkan | `vulkan-1.dll` loader with layers | [`src/dll/win32/vulkan-1`](src/dll/win32/vulkan-1) |
| Desktop compositor | `dwm.exe` and its libraries | [`src/base/system/dwm`](src/base/system/dwm) |
| Graphics kernel | `dxgkrnl.sys`, `dxgmms2.sys` | [`src/drivers/directx`](src/drivers/directx) |
| VM driver, Direct3D 9 | `softgpud3d9.dll` | [`src/dll/directx/softgpud3d9`](src/dll/directx/softgpud3d9) |
| VM drivers, Direct3D 10–12, OpenGL and Vulkan | `softgpud3d.dll`, `softgpud3d12.dll`, `mesa_llvmpipe.dll`, `vulkan_lvp.dll` | [`src/submodules/mesa`](src/submodules/mesa), built files in [`payloads`](payloads) |
| Tests | Host tests, API tests and Wine's DirectX suites | [`host-tests`](src/submodules/host-tests), [`rostests`](src/modules/rostests) |

Direct3D Retained Mode (`d3drm.dll`) does not exist in LiberNT, so it is not here either. The Raspberry Pi drivers were left out. Changes to `win32k` and the SDK are kept as [a patch](patches/integration.patch).

## Repository layout

| Path | Contents |
|---|---|
| `src/` | Sources at the same relative paths as in LiberNT |
| `patches/` | Base commits, and graphics changes made elsewhere in the tree |
| `payloads/` | Built Mesa software drivers for amd64 and i386 |
| `vm/` | Virtual machine, Windows 11, debugging and analysis tools |
| `vm/original/` | Every original script, unchanged |
| `scripts/` | Refresh the snapshot, run the host tests |
| `docs/` | The blueprint |
| `report/` | The technical report |

## Quick start

The host tests need Python 3, GCC and G++, and no virtual machine:

```bash
python3 scripts/run-host-tests.py
```

Refresh the snapshot from a LiberNT checkout. This replaces `src/` and only reads the checkout:

```bash
scripts/sync-from-libernt.sh /path/to/LiberNT
```

To run tests in a virtual machine, see [the VM lab](docs/vm-lab.md).

## Documentation

| Document | Read it to |
|---|---|
| [Architecture](docs/architecture.md) | Learn what calls what, from a game to the display |
| [Windows behaviour](docs/windows-behaviour.md) | Look up the rules games depend on |
| [Kernel lessons](docs/kernel-lessons.md) | Avoid the scheduling, flip and paging bugs already found |
| [VM lab](docs/vm-lab.md) | Run the same test on this system and on Windows 11 |
| [Rewrite method](docs/rewrite-method.md) | Rewrite another Windows component the same way |
| [Integration](docs/integration.md) | Bring the stack into LoonieNT |
| [Status](docs/status.md) | See what is unfinished, unproven or unexplained |

## Credits and licences

This repository collects the work of several projects:

- **LiberNT** and its contributors: the graphics kernel, compositor, Direct3D 10–12 runtimes and driver packaging.
- **ReactX**: the Direct3D 8 and 9 runtimes.
- **Microsoft**: D3D9On12, D3D12TranslationLayer and DirectXShaderCompiler, all open source releases.
- **Wine**: parts of the user-mode libraries, and the conformance suites.
- **Mesa** and **LLVM**: the software renderers.

The repository's [licence](LICENSE) is GPL-3.0. Every file keeps the licence in its own header, or that of the project it came from: MIT, LGPL-2.1-or-later, GPL-2.0-or-later, GPL-3.0 and the LLVM licence all occur.

Windows, DirectX and Direct3D are trademarks of Microsoft. This project is not affiliated with Microsoft, NVIDIA or Khronos.
