# Kernel lessons

Each entry gives a symptom, its cause and the rule to follow. Most were found on a GTX 960 with NVIDIA driver 582.78. Test files are in [`host-tests/dxgkrnl`](../src/submodules/host-tests/dxgkrnl).

**Confirmed** means the user saw the fix work on the GTX 960. Rules listed with a test file are pinned by that host test; their effect on hardware is unproven.

## Starting the driver

| Symptom | Cause | Rule | Proof |
|---|---|---|---|
| The driver refused to start | A GPU without an ACPI node got a "not found" status | Answer `STATUS_INVALID_DEVICE_REQUEST` when a PCI function has no ACPI node | Confirmed |
| Black screen; the machine froze in the first mode set | `DXGK_TIMED_OPERATION` held 100 ns units where the driver reads clock ticks, so its two-second limit never passed | `Timeout` and `StartTick` are in clock ticks. Microsoft's documentation gives no unit | Confirmed |

The second one is the most useful lesson here. The driver was waiting in a loop with a time limit, and the operating system supplied the limit in the wrong unit. When a vendor driver hangs, check every value it was given, not only the call it is in.

## Flips and display modes

| Rule | Why | Test |
|---|---|---|
| Never hold the shared-surface lock while calling the window manager | A mode switch waits for that lock while holding the window manager's own, so the system freezes | `present-user-lock-test.py` |
| Keep one flip pending per display source | More than one per refresh breaks the driver's stated queue limit | `scanout-flip-queue-test.py` |
| Call the multi-plane flip function at interrupt level. Use passive level only when the driver asks for a retry there | Documented by Microsoft, and first done wrongly here | `scanout-mpo3-sync-test.py` |
| After a mode change, show the new primary before freeing the old one | The display otherwise reads freed memory | `mode-change-primary-test.py` |
| Keep the primary of a mode set in memory until a later flip replaces it | Same reason | `mode-scanout-pin-test.py` |

A success status from the driver's flip function does not prove that the flip was armed. Only the refresh interrupt's report does.

## Paging and scheduling

| Rule | Why | Test |
|---|---|---|
| Paging work must pass work that waits for a fence | Otherwise the GPU sits idle while memory work waits behind a blocked game | `paging-wait-order-test.py` |
| Patch a paging buffer once, after it has its final place in the queue | Patching early leaves the wrong fence number in it | `paging-patch-once-test.py` |
| Return pooled paging buffers from the completion interrupt's DPC | The worker that did it could be blocked by a thread waiting for a buffer | `paging-pool-retire-test.py` |
| Split a page-table update larger than one buffer | It was refused | `page-table-batch-split-test.py` |

## Reading failures

- A present that is dropped without an error looks like a see-through window: the frame and sound work, the contents do not. Look for a stopped compositor first.
- `DbgPrint` is filtered out by default. Use `DbgPrintEx` with `DPFLTR_ERROR_LEVEL` for diagnostics.
- Kernel logs can contain NUL bytes, which make `grep` treat them as binary. Use `grep -a`.
- When the log ends in silence, attach a debugger and read the thread stacks. The tick bug was found that way.

## Unsolved on NVIDIA hardware

The compositor's first refresh-synchronized flip never completes, while immediate flips do. The cause is unknown. Timed-out flips are now retried as immediate ones. See [Status](status.md).
