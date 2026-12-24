#!/usr/bin/env python3
# PROJECT:     LiberNT host-native tests
# LICENSE:     GPL-2.0-or-later (https://spdx.org/licenses/GPL-2.0-or-later)
# PURPOSE:     Check the D3D9 runtimes a game loads from an AMD64 installation ISO
# COPYRIGHT:   Copyright 2026 LiberNT

import argparse
import subprocess

import pefile

parser = argparse.ArgumentParser(description="Verify a WDDM AMD64 ISO using 7z and pefile")
parser.add_argument("iso")
args = parser.parse_args()
files = subprocess.check_output(["7z", "l", "-slt", args.iso], text=True).splitlines()
paths = [line[7:].lower() for line in files if line.startswith("Path = ")]
errors = []
for directory, machine in (("system32", "IMAGE_FILE_MACHINE_AMD64"), ("SysWOW64", "IMAGE_FILE_MACHINE_I386")):
    path = f"Windows/{directory}/d3d9.dll"
    if paths.count(path.lower()) != 1:
        errors.append(f"{path} must have exactly one provider")
        continue
    if f"windows/{directory.lower()}/d3d9native.dll" in paths:
        errors.append(f"Unexpected side-by-side d3d9native.dll in {directory}")
    data = subprocess.check_output(["7z", "x", "-so", args.iso, path])
    with pefile.PE(data=data) as dll:
        if dll.FILE_HEADER.Machine != pefile.MACHINE_TYPE[machine]:
            errors.append(f"{path} has the wrong machine type")
        if dll.DIRECTORY_ENTRY_EXPORT.name.lower() != b"d3d9.dll":
            errors.append(f"{path} has the wrong export library name")
        imports = {entry.dll.lower() for entry in dll.DIRECTORY_ENTRY_IMPORT}
        for name in (b"d3dwine.dll", b"wined3d.dll", b"opengl32.dll", b"vulkan-1.dll", b"winevulkan.dll", b"dxvk.dll", b"d3d9native.dll"):
            if name in imports:
                errors.append(f"{path} imports {name.decode()}")
        exports = {entry.name for entry in dll.DIRECTORY_ENTRY_EXPORT.symbols if not entry.forwarder}
        for name in (b"Direct3DCreate9", b"Direct3DCreate9Ex", b"Direct3DCreate9On12", b"Direct3DCreate9On12Ex"):
            if name not in exports:
                errors.append(f"{path} lacks a local {name.decode()}")
if errors:
    raise SystemExit("\n".join(errors))
print("System32 and SysWOW64 provide native D3D9")
