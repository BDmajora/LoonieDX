# turns the Windows 11 recording into loader_expected.h
import sys,re
def read(p):
    cases={};cur=None
    for l in open(p,encoding='latin1').read().split('\n'):
        l=re.sub(r'^loader\.c:\d+: ','',l)
        if l.startswith('CASE '): cur=cases.setdefault(l[5:],[])
        elif l.startswith('LOG ') and cur is not None: cur.append(l[4:])
    return cases
a,b=read(sys.argv[1]),read(sys.argv[2])
for n in a:
    if n in b and a[n]!=b[n]:
        print('DIFF',n)
        for x,y in zip(a[n],b[n]):
            if x!=y: print('  32',x,'\n  64',y);break
print('only 32:',[n for n in a if n not in b],'only 64:',[n for n in b if n not in a],sum(map(len,a.values())),'lines')
print('empty:',[n for n in a if not a[n]])
o=['/*',' * PROJECT:     LiberNT API tests',' * LICENSE:     GPL-3.0-or-later (https://spdx.org/licenses/GPL-3.0-or-later)',
' * PURPOSE:     What the Vulkan loader of Windows 11 does in each case of the loader test',' * COPYRIGHT:   Copyright 2026 LiberNT',' */','','#pragma once','']
q=lambda s:'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
for n in a:
    o+=['static const char *const Expected_%s[] ='%n,'{']+['    %s,'%q(l) for l in a[n]]+['    NULL','};','']
o+=['static const struct','{','    const char *Name;','    const char *const *Lines;','} ExpectedCases[] =','{']+['    { "%s", Expected_%s },'%(n,n) for n in a]+['};']
if len(sys.argv)>3: open(sys.argv[3],'w').write('\n'.join(o)+'\n')
