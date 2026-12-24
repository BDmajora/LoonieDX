# ReactX Direct3D 8 runtime

`d3d8.dll` is a runtime of its own, as on Windows. It exposes `IDirect3D8` and
`IDirect3DDevice8` and drives the display driver's user-mode DDI (`d3dumddi.h`)
directly. It never calls `d3d9.dll` or its COM interfaces. What it shares with the
Direct3D 9 runtime is the plumbing below the API: the kernel thunks, the adapter
and user-mode driver layer, the mode tables and the command batching.

## Layers

| Layer | Where | Shared with d3d9 |
|---|---|---|
| Kernel thunks, kernel-mode callbacks, adapter identity, display config, trace | `reactx/common` (`rxcommon`) | yes, already |
| Adapter layer: open the UMD (`OpenAdapter`), `GetCaps`, format ops, query types, mode tables, desktop mode | new static library `reactx/d3dddi` (`rxd3dddi`), moved out of `d3d9/adapter.cpp`, `umd.cpp`, `modes.cpp` and the format tables in `formats.cpp` | yes |
| Device DDI layer: driver device, command batch, resource create/lock/destroy, present to window and compositor, fences | `rxd3dddi` in a later step, moved out of `D9Device` (`batch.cpp`, `present.cpp`, `hardware.cpp`) | yes |
| API objects, validation, D3D8 semantics | `reactx/d3d8` | no |

Moving code into `rxd3dddi` is a move with neutral names (`RxLegacyAdapter`
for `D9Adapter`, and so on). Direct3D 9 behavior must not change: the d3d9 host
tests, the d3d9 apitests and `d3d9check` are rerun after every move.

## Contract sources

| Question | Source |
|---|---|
| D3D8 interfaces, structures, enums | `sdk/include/psdk/d3d8.h`, `d3d8caps.h`, `d3d8types.h` (Wine). `INFO_NEEDED`: the official DirectX 8.1 SDK headers are not on this machine; the Windows SDK has none. Checked: tree headers, RosBE and system mingw headers, all copies on this machine. |
| DDI | WDK `d3dumddi.h`. `D3DDDICAPS_GETD3D8CAPS` gives the driver a `D3DCAPS8` (WDK `D3DDDICAPS_TYPE`). |
| Behavior | Microsoft DirectX 8 documentation, then black-box runs of the same test binary on Windows 11, which still ships `d3d8.dll`. |
| Known application-visible quirks | DXVK `src/d3d8` (zlib) and Wine `d3d8` tests, studied, never copied. Each quirk is confirmed on Windows 11 before it is implemented. |

### Open `INFO_NEEDED`

- `D3DDDIARG_OPENADAPTER.Interface` for the D3D8 runtime. The WDK page documents
  it as the runtime's interface version, with examples 9 to 12 only. Get it from
  a Windows 11 run: a probe UMD that records its `OpenAdapter` arguments, loaded
  in place of the real driver in a throwaway VM.
- Whether the Windows 11 D3D8 runtime asks `GETD3D8CAPS` or derives `D3DCAPS8`
  from `GETD3D9CAPS`. The same probe answers it.

## D3D8 semantics the runtime owns

These differ from Direct3D 9 and are why D3D8 is its own set of objects:

- **Caps:** `D3DCAPS8`. Shader versions cap at VS 1.1 and PS 1.4. D3D8-only
  bits such as `D3DCAPS2_CANRENDERWINDOWED` and `D3DPRASTERCAPS_ZBIAS`;
  D3D9-only bits removed.
- **Present parameters:** `FullScreen_RefreshRateInHz` and
  `FullScreen_PresentationInterval`; `D3DSWAPEFFECT_COPY_VSYNC`; no
  `MultiSampleQuality`; a back buffer count of 0 means 1 and is written back.
- **Resources:** `CreateImageSurface` (system memory, lockable, no pool argument),
  `CopyRects` instead of `UpdateSurface`/`StretchRect`, `GetFrontBuffer`,
  `CreateRenderTarget` and `CreateDepthStencilSurface` without discard and
  quality, no `D3DUSAGE_DYNAMIC` on surfaces. `D3DFMT_UNKNOWN` fails with
  `D3DERR_INVALIDCALL`.
- **State:** texture stage states carry what D3D9 moved to sampler states
  (address, border colour, filters, mip bias, max mip level, max anisotropy).
  `D3DRS_ZBIAS` is an integer 0 to 16; `D3DRS_SOFTWAREVERTEXPROCESSING`,
  `D3DRS_PATCHSEGMENTS`, `D3DRS_LINEPATTERN` and `D3DRS_EDGEANTIALIAS` exist.
- **Shaders:** a vertex shader is created from a declaration token stream plus
  a function, and is a `DWORD` handle, not an object. Fixed-function vertex
  processing uses an FVF handle in the same slot. Pixel shaders are handles too.
  `SetVertexShaderConstant` and `SetPixelShaderConstant` take register and count.
- **Streams and indices:** `SetIndices` takes a base vertex index;
  `DrawIndexedPrimitive` does not.
- **Viewports:** a viewport outside the current render target fails.
- **State blocks:** `DWORD` handles (`CreateStateBlock`, `BeginStateBlock`,
  `ApplyStateBlock`, `CaptureStateBlock`, `DeleteStateBlock`); none can be
  created or captured while one is being recorded.
- **Device info:** `GetInfo` with the `D3DDEVINFOID_*` queries.
- **Cursor, gamma, palettes, `ResourceManagerDiscardBytes`, `TestCooperativeLevel`**
  as in D3D8.

## Milestones

Each milestone comes with its tests, checked against Windows 11, and a boot on
the GTX 960 before the next starts. `d3d8.dll` from Wine stays the system DLL
until milestone 3 passes, so working D3D8 games do not regress in between.

1. **Enumeration.** `Direct3DCreate8`, `IDirect3D8`: adapter count, identifier,
   modes, display mode, `CheckDeviceType`, `CheckDeviceFormat`,
   `CheckDeviceMultiSampleType`, `CheckDepthStencilMatch`, `GetDeviceCaps`,
   `GetAdapterMonitor`. Built on `rxd3dddi`. Warcraft III fails in this group or
   in `CreateDevice`.
2. **Device and resources.** `CreateDevice`, swap chains, `Reset`, `Present`,
   surfaces, textures (2D, cube, volume), vertex and index buffers, `Lock`,
   `CopyRects`, `UpdateTexture`, `GetFrontBuffer`.
3. **Rendering.** Render states, texture stage states, transforms, lights,
   materials, clip planes, viewports, `Clear`, all draw calls, FVF fixed-function
   path, state blocks. The Wine `d3d8` DLL leaves the image here.
4. **Shaders.** VS 1.0/1.1 and PS 1.0–1.4 with D3D8 declarations and handles;
   validation through the shader validator the d3d9 runtime already has.
5. **The rest.** `GetInfo`, cursor, gamma, palettes, software and mixed vertex
   processing, `ProcessVertices`, `DrawRectPatch`/`DrawTriPatch`.

## Tests

- `modules/rostests/apitests/d3d8`: API tests compiled once, run on Windows 11
  for the baseline and on LiberNT, compared per check.
- `submodules/host-tests/d3d8native`: host tests that compile the real runtime
  functions against a fake DDI, for invariants a VM cannot force.
- Targets taken from real failures: Warcraft III initialization, the Clickteam
  D3D8 renderer (FNAF 1 and 2).
