# Rewriting a Windows component

This is the procedure that produced LonnieDX, written so it can be used for another component.

## 1. Set the boundary

Find the interfaces the component must keep: exported functions, COM interfaces, driver entry points, structure layouts. Replace everything behind them. Do not add hooks to the old code; write the new implementation completely, then take the old files out of the build.

Prefer the boundary Windows itself uses. The first Direct3D 9 path translated to Direct3D 11. The later one speaks the driver interface directly, which removed a layer and allowed Microsoft's own 9On12 code to be used.

## 2. Use only lawful sources

| Question | Source |
|---|---|
| Functions, structures, constants | Windows SDK and WDK headers |
| Layouts the headers omit | Public symbols, then a test program run on Windows 11 |
| Behaviour | Microsoft's documentation, then black-box tests on Windows 11 |
| Hardware | The specification, and open source drivers read for technique only |

Never use leaked source, and never transcribe disassembled code. Record facts, such as "this field is in clock ticks", and write the code yourself. Note the source of every fact. If no source answers a question, write down that it is unknown.

## 3. Ask Windows first

1. Write a small test program for one behaviour.
2. Run it on Windows 11 and keep the output.
3. Run **the same binary** on your system.
4. Compare check by check, not by totals.

If Windows fails a check, the check is wrong. Windows 11 fails 193 checks of Wine's four main DirectDraw suites, so "zero failures" is the wrong goal there. See the [recorded baselines](../vm/baselines).

## 4. Fix bugs with a failing test

1. Read the code around the failure and find the cause.
2. Write a test that fails because of it.
3. Fix it.
4. See the test pass, and see that it fails again without the fix.

Tests must give the same result on every run. Never rely on delays. For a race, force the bad order with explicit signals.

## 5. Make kernel code testable without a kernel

Put state machines in files without kernel dependencies, as the `_core.c` files in `dxgkrnl` do. A host test then compiles the real function, not a copy, and runs in seconds. Most scheduling rules in [Kernel lessons](kernel-lessons.md) are pinned this way.

## 6. Know what each kind of proof is worth

| Evidence | Shows | Does not show |
|---|---|---|
| It compiles | Nothing about behaviour | |
| Host test | One rule holds | That the system works |
| VM run | The API behaves, on a software driver | Anything about a vendor's driver |
| Same test on Windows 11 | The expectation is right | |
| Real hardware | It works on that GPU and driver | Other GPUs |

## 7. Lessons from the work

- Change one thing per hardware test. Logs from a build with many changes rarely name the cause.
- Add messages that say *why* something stopped before asking for the next log.
- Compare a new build with the last one using the same tests before handing it over.
- Suspect units, calling level and object lifetime before suspecting the vendor's driver.
- Do not claim a game is fixed because its API tests pass. That only rules things out.

## Choosing the next component

Good candidates have a documented boundary, an existing test suite, and few callers that rely on internals. List the interfaces, get the Windows 11 results, then start with the smallest part that real programs use.
