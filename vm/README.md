# VM tools

How to use them is in [the VM lab](../docs/vm-lab.md).

| Path | Contents |
|---|---|
| `*.sh`, `*.py` | Boot an image, run tests, compare results, take screenshots |
| `guest/` | Programs that run inside the VM |
| `win11/` | Windows 11 reference machine |
| `debug/` | Kernel and crash dump analysis |
| `analysis/` | cppcheck and clang-tidy on changed files |
| `baselines/` | Recorded Windows 11 results of Wine's DirectDraw suites |
| `original/` | The scripts as they were used, unchanged |

**Tested:** `make-test-list.py`, `run-vm.py`, `run-tests.sh`, `ab-test.sh`, `results.py`, `qmp.py` and `fatimg.py` ran 24 test programs on LiberNT. All guest programs compile. The cleaned-up Windows 11, debugging and analysis scripts have only had a syntax check.

## The originals

They contain fixed paths from the machine they ran on, so they are a reference, not ready to run. `original/win11-ref/unattend/autounattend.xml` contains the password of a local test VM.

| Folder | Contents |
|---|---|
| `libernt-work/` | The last working set |
| `session-387131607767/` | An earlier set, with the guest command files (`go.*`) |
| `recovered/` | Sources of guest programs recovered from session records, each inside the shell command that wrote it |
| `win11-ref/` | Windows 11 installation and harness |
| `loose/` | Build and boot helpers, and a handoff note |
| `repo-scripts/` | LiberNT's `scripts` folder |

| Original | Purpose | Cleaned-up version |
|---|---|---|
| `vmk.py`, `vm2.py` | Boot with KVM or without | `run-vm.py` |
| `bk.sh` | Run a command file in a VM | `run-tests.sh` |
| `ab.sh`, `ab2.sh` | Compare two images | `ab-test.sh`, `results.py` |
| `q.py`, `hmp.py` | Control a VM | `qmp.py` |
| `mkw.py`, `mkl.py` | Make test lists | `make-test-list.py` |
| `rw11.sh`, `w11.sh`, `w11a.sh` | Run on Windows 11 | `win11/` |
| `ksym.py`, `thr*.py`, `dmp.py`, `und.py`, `symd.py` | Debugging | `debug/` |
| `an.sh`, `cpp.sh`, `anf.py` | Static analysis | `analysis/` |
| `bt.sh`, `bboth.sh`, `isob.sh` | Build LiberNT images and tests | None |
| `t8.sh`, `t9.sh`, `trace9.sh` | One-test loops for Direct3D 8 and 9 | None |
| `vk*.sh` | Vulkan loader tests on Windows 11 | None |
| `fit.py`, `tones.py`, `wavan.py`, `wm.py` | Sound experiments | None |
