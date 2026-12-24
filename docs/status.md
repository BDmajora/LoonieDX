# Status

State on 24 December 2026, for the build called fix76.

## What has been shown

| Check | Result |
|---|---|
| Host tests on this repository | 37 run, 0 failed. One more needs an installation image and is skipped |
| DirectDraw and Direct3D 8 API tests in a VM | 24 programs, 5,469 checks, 0 failures, 2 skipped |
| Host tests in the full LiberNT tree after the last merge | 1,027 passed (project record) |
| Desktop and games on a GTX 960 | Worked with an earlier build after the clock tick fix |
| Games on the GTX 960 with fix68, 23 December | Most failed. The NVIDIA control program and installer did not work |

**Nothing since the build called fix69 has run on the GTX 960.** The VM has no NVIDIA card, so it cannot show faults in that driver or in how it presents frames.

## Unfinished

**DirectDraw and Direct3D 1–7**
- Locking 24-bit and 32-bit depth buffers
- Colour key together with the program's own alpha test
- Stippled drawing, partial cube maps, picking
- `DECALMASK` and `MODULATEMASK` texture blending
- 8-bit software render targets
- Drawing on the screen's device context is lost under composition

**Direct3D 8**
- Line patterns, edge antialiasing, `D3DRS_ZVISIBLE`, patch segments
- Tessellator tokens in vertex declarations
- `D3D8GetSWInfo`

**Direct3D 9**
- Derivative instructions in the software shader interpreter return zero
- Sharing resources between devices through 9On12

**Not implemented at all:** Direct3D Retained Mode.

## Open problems

| Problem | Known | Missing |
|---|---|---|
| NVIDIA: first synchronized flip never completes | Immediate flips do complete | The cause |
| Ultimate Custom Night: picture cropped | The OpenGL frame looks stuck at the first window size. A window hook fix is likely | A run on the GTX 960 |
| Bloons TD 5, Castle Crashers: no sound | 32-bit sound works in the VM, and the DirectSound behaviour compared matches Windows | Whether the game starts a sound stream |
| Deltarune: slow chapter loading | File reading is as fast as on Windows 11 | What it does while loading |
| Minecraft: freezes for about 20 seconds when switching windows | It recovers | What it waits for |
| NVIDIA installer never exits | It is not a USB problem | What keeps it running |
| Bloons TD 6, DOSBox, Sam & Max, Fallout 2 cutscenes | Nothing useful | A log from the new build, or the game |
| Call of Duty 2, Warcraft III, Dead Space, Peggle, Shantae | Fail or misbehave | The cause |

Star Trek: Armada failed to start because of missing functions in an old C++ runtime. That was fixed, but the game itself has not been run.

## Next steps

1. Boot fix76 on the GTX 960, reproduce each failure, wait a minute, and save the log.
2. Run the games that may also fail in the VM, and stop them at the failure.
3. Build this repository inside a LoonieNT tree.
