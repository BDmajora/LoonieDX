# Windows behaviour

These are rules a program can observe and may depend on. They came from Microsoft's documentation and from running the same test program on Windows 11. The named tests are in [`apitests`](../src/modules/rostests/apitests).

Treat each entry as a claim to retest when in doubt. Drivers differ, and the Windows 11 machine was a virtual one with Microsoft's software renderer.

## DirectDraw and Direct3D 1 to 7

| Behaviour | Test |
|---|---|
| A flip waits for one display refresh, whatever interval flag is given | `ddraw/VerticalBlank`, `PrimaryBltLatency` |
| A palette change on an exclusive 8-bit primary shows at once, without another draw | `ddraw/PaletteScreen` |
| A windowed primary shows the screen, and only pixels that are written change. Windows emulates this only for programs marked for an OS version below 10. Magenta marks an untouched pixel | `ddraw/WindowedPrimary` |
| Copies, flips and locks see what Direct3D drew, and Direct3D draws over what they wrote | `ddraw/RenderedCopies` |
| `SetDisplayMode` changes the real screen, and an exclusive window covers it | `ddraw/DisplayMode` |
| Lighting and visibility rules differ before Direct3D 7 | `ddraw/Direct3D3` |
| The smallest depth range of a Direct3D 7 viewport is 0.001 | `ddraw/Direct3D7` |

Some programs patch the interface tables or write to returned strings, so both must be in writable memory. Object handles are shared by the whole process.

64-bit Windows has no 64-bit Direct3D 8 or older. Build those tests as 32-bit programs.

## Direct3D 8

- `D3DRS_ZBIAS` runs from 0 to 16, and its effect is scaled to a 16-bit depth buffer.
- A shader handle has bit 0 set. Without it, the value is a fixed-function vertex format (FVF).
- A viewport that reaches outside the render target is refused.
- The shader validators return strings the caller frees from the heap.

Test: `d3d8/translation`.

## Direct3D 9

| Behaviour | Test |
|---|---|
| Undefined primitive types succeed and draw nothing | `d3d9/primitive_types` |
| Render states out of range are accepted, drawn with, and leave nothing behind | `d3d9/garbage_states`, `garbage_floats` |
| Every query accepts a begin, and timestamps use all 64 bits | `d3d9/queries` |
| Only depth formats named lockable can be read and written | `d3d9/lockable_depth` |
| Generated mip levels follow every change to the top level | `d3d9/autogen_mips` |
| The alpha test matches every 8-bit alpha equal to the reference | `d3d9/alpha_reference` |
| The first six clip planes cut | `d3d9/clip_planes` |
| Windowed presents obey the sync interval | `d3d9/present_interval` |
| Direct3D 9 and DXGI describe an adapter identically | `d3d9/dxgi_identity` |

**Floating point.** Unless a program passes `D3DCREATE_FPU_PRESERVE`, Direct3D 9 sets the x87 unit to single precision. In 32-bit code, `double` arithmetic then silently loses bits: `1.0 * 0xFFFFFF + 0.5` overflowed, and a depth of 1.0 became 0. Convert depth values with integers. 64-bit runs never show this, so run the suites as 32-bit programs too.

## Presentation

- Windowed Direct3D 8, 9 and 12 presents are held to their sync interval. Running them unlimited makes some games run too fast.
- Drawing on the screen's own device context (`GetDC(NULL)`) shows on Windows even while the desktop is composed. LoonieDX does not match this yet.
