#!/usr/bin/env python3
# PROJECT:     LoonieDX
# LICENSE:     GPL-3.0-or-later (https://spdx.org/licenses/GPL-3.0-or-later)
# PURPOSE:     Collect built 32-bit test programs and their test names into a folder for ab-test.sh and win11/run-list.sh
# COPYRIGHT:   Copyright 2026 LoonieDX contributors
#
# Usage: make-test-list.py <folder> a:<apitest module> w:<winetest module> ...     e.g. a:d3d9 w:ddraw
import os, re, shutil, subprocess, sys

vm = os.path.dirname(os.path.abspath(__file__))
tree = os.environ.get('LDX_TREE', os.path.expanduser('~/libernt'))
built = os.environ.get('LDX_OUT32', tree + '/output-Clang-i386-debug')
d = sys.argv[1]
if os.path.exists(d) and os.listdir(d) and not os.path.exists(d + '/list.txt'):
    sys.exit(d + ' exists and is not a test folder')
shutil.rmtree(d, ignore_errors=True)
os.makedirs(d)
subprocess.run(['i686-w64-mingw32-gcc', '-w', '-O1', '-static', '-o', d + '/trun.exe', vm + '/guest/trun.c'], check=True)
tests = []
for arg in sys.argv[2:]:
    kind, m = arg.split(':')
    kind = {'a': 'apitests', 'w': 'winetests'}[kind]
    folder = f'{built}/modules/rostests/{kind}/{m}/'
    exes = [x for x in os.listdir(folder) if x.endswith('test.exe')] if os.path.isdir(folder) else []
    source = f'{tree}/modules/rostests/{kind}/{m}/testlist.c'
    if not exes or not os.path.exists(source):
        print('not built or no list:', arg)
        continue
    shutil.copy(folder + exes[0], d)
    text = open(source, encoding='latin-1').read()
    tests += [f'{exes[0]} {n}' for n in dict.fromkeys(re.findall(r'^\s*\{\s*"([^"]+)"\s*,', text, re.M))]
open(d + '/list.txt', 'w', newline='').write('\n'.join(tests) + '\n')
print(d, len(tests), 'tests')
