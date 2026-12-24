# Architecture

A Windows graphics call passes through three layers. The **runtime** (`d3d9.dll`, `d3d12.dll` and so on) checks the call and keeps the API's rules. The **user-mode driver** (UMD), written by the GPU vendor, turns it into GPU commands. The **graphics kernel** (`dxgkrnl.sys`) schedules those commands, manages video memory and puts frames on the display through the vendor's **miniport** (KMD).

LonnieDX implements the runtimes and the graphics kernel. On real hardware it loads the vendor's own Windows drivers.

```mermaid
flowchart TD
  G17["Direct3D 1-7 game"] --> DD["ddraw.dll"]
  G8["Direct3D 8 game"] --> D8["d3d8.dll"]
  G9["Direct3D 9 game"] --> D9["d3d9.dll"]
  DD --> C["rxd3d9core"]
  D8 --> C
  D9 --> C
  C -->|"Direct3D 9 driver exists"| U9["vendor Direct3D 9 UMD"]
  C -->|"otherwise, and always for ddraw and d3d8"| M["d3d9on12.dll"]
  M --> D12["d3d12.dll"]
  G12["Direct3D 12 game"] --> D12
  G11["Direct3D 10-11 game"] --> D11["d3d11.dll"]
  D12 --> U12["Direct3D 12 UMD"]
  D11 --> U11["Direct3D 11 UMD"]
  U9 --> K["dxgkrnl.sys and dxgmms2.sys"]
  U11 --> K
  U12 --> K
  K --> P["vendor miniport"]
```

## Choosing a driver for Direct3D 1 to 9

`D9DriverOrder` in [`umd.cpp`](../src/dll/directx/reactx/d3d9/umd.cpp) decides:

| Case | First choice | Second choice |
|---|---|---|
| Direct3D 1–8 | Direct3D 9 on 12 | The adapter's Direct3D 9 driver |
| Direct3D 9 on a real GPU | The adapter's Direct3D 9 driver | Direct3D 9 on 12 |
| Direct3D 9 on a software or display-only adapter | Direct3D 9 on 12 | The adapter's Direct3D 9 driver |
| The program asked for one with the 9On12 API | What it asked for | The other |
| Forced with `Direct3D9Force9on12` (`d3d9.dll` ordinal 19) | The forced one | None |

The reason is that new GPUs no longer ship a Direct3D 9 driver, while every one of them has Direct3D 12. A GTX 960 still has both.

## Runtimes

### ReactX: Direct3D 8 and 9

| Part | Role |
|---|---|
| [`common`](../src/dll/directx/reactx/common) (`rxcommon`) | Kernel calls, callbacks given to the driver, adapter identity, tracing |
| [`d3d9`](../src/dll/directx/reactx/d3d9) (`rxd3d9core`) | Adapter and driver loading, resources, state, shaders, fixed function, presentation |
| [`d3d8`](../src/dll/directx/reactx/d3d8) | Direct3D 8 objects and rules over that core |

`rxd3d9core` is a static library linked separately into `d3d9.dll`, `d3d8.dll` and `ddraw.dll`. **A change to the core needs all three rebuilt.** Direct3D 8 does not call `d3d9.dll`. Its [design note](../src/dll/directx/reactx/d3d8/DESIGN.md) lists what differs between the two APIs; parts of that note describe the plan, not the final file layout.

### DirectDraw and Direct3D 1 to 7

| File in [`ddraw`](../src/dll/directx/wine/ddraw) | Role |
|---|---|
| `ddraw_main.cpp`, `ddraw_device.cpp` | Entry points and the DirectDraw objects |
| `ddraw_surface.cpp` | Surfaces, blits, flips, palettes |
| `ddraw_mode.cpp` | Display modes and exclusive mode |
| `ddraw_d3d7.cpp`, `d3d7_core.cpp` | `IDirect3D7` and its device over `rxd3d9core` |
| `ddraw_legacy.cpp` | Direct3D 1–6: execute buffers, viewports, materials and lights over the Direct3D 7 device |

2D output still goes through a small Direct3D 11 and DXGI presenter.

### Direct3D 9 on 12

[`d3d9on12`](../src/dll/directx/d3d9on12) is Microsoft's implementation of the Direct3D 9 *driver* interface. The Direct3D 9 runtime loads it like any vendor driver, and it issues Direct3D 12 calls. It produces the older DXBC shader format, so drivers that accept only DXIL need [`dxilconv.dll`](../src/dll/directx/dxilconv), built from [DirectXShaderCompiler](../src/sdk/lib/3rdparty/dxc).

### Direct3D 10 to 12 and DXGI

`native.cpp` in [`d3d11`](../src/dll/directx/wine/d3d11) and the `native12*.cpp` files in [`d3d12`](../src/dll/directx/wine/d3d12) drive the vendor's UMD directly. The folders are still called `wine` because the libraries began there. [`dxgi`](../src/dll/directx/wine/dxgi) owns adapters, outputs, swap chains and desktop duplication.

### OpenGL and Vulkan

[`opengl32`](../src/dll/opengl/opengl32) finds and loads the vendor's OpenGL driver (`icdload.c`), handles contexts and pixel formats (`wgl.c`), and presents finished frames (`wgl_swap.c`). [`vulkan-1`](../src/dll/win32/vulkan-1) is a loader written for this system: driver and layer discovery, JSON manifests, instances, devices, surfaces, debug messages and functions older drivers lack.

## Desktop compositor

[`dwm`](../src/base/system/dwm) combines all windows into one picture. `gpud3d.cpp` is the Direct3D 11 compositor, `dxsurface.c` receives game frames as shared surfaces, and `visualtree.cpp` handles DirectComposition. When the GPU cannot be used it falls back to software, then to plain GDI ([`gpuretry.h`](../src/base/system/dwm/gpuretry.h)).

## Graphics kernel

| Area | Files in [`dxgkrnl`](../src/drivers/directx/dxgkrnl) |
|---|---|
| Driver start, power, interrupts | `adapter.c`, `pnp.c`, `acpievent.c` |
| Calls from user mode | `d3dkmt.c`, `capture.c`, `handles.c` |
| Display modes and flips | `display.c`, `display_core.c`, `vidpn.c`, `present.c` |
| Scheduling | `vidsch.c`, `dma.c`, `context.c`, `sync.c` |
| Video memory | `vidmm.c`, `paging.c`, `gpuva.c`, `residency_core.c` |

[`dxgmms2`](../src/drivers/directx/dxgmms2) holds the scheduler queues and memory placement. Files ending in `_core.c` contain state machines without kernel dependencies, so host tests can compile and drive them directly.

## Drivers for virtual machines

A virtual machine has no GPU, so software drivers take the vendor's place:

| Driver | API | Origin |
|---|---|---|
| `softgpud3d9.dll` | Direct3D 9 | Written for this project |
| `softgpud3d.dll` | Direct3D 10 and 11 | Mesa LLVMpipe |
| `softgpud3d12.dll` | Direct3D 12 | Mesa LLVMpipe |
| `mesa_llvmpipe.dll` | OpenGL | Mesa LLVMpipe |
| `vulkan_lvp.dll` | Vulkan | Mesa Lavapipe |

The four Mesa drivers share `mesa_swcore.dll`. In the kernel, [`softgpu`](../src/drivers/directx/softgpu) provides BasicDisplay and BasicRender, and [`qemuvga`](../src/drivers/directx/qemuvga) offers several display modes without 3D.

## Code that is present but unused

`src/dll/directx/wine/d3d8` and `src/dll/directx/wine/d3d9` are an older implementation on top of Direct3D 11. The build files do not include them. Use ReactX.
