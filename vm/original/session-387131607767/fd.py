import re,glob,collections
def rd(p):
    c=collections.Counter()
    for l in open(p,encoding='latin1'):
        m=re.match(r'(\S+\.c:\d+): .*?Test failed: (.*)',l.strip())
        if m: c[(m[1],re.sub(r'0x[0-9a-f]{6,}|[0-9A-F]{8}','#',m[2])[:150])]+=1
    return c
for t in('ddraw7','ddraw4','ddraw2','ddraw1','visual'):
    try:w=rd(glob.glob(f'w11dres/*{t}.txt')[0])
    except IndexError: print(t,'no baseline'); w=None
    r=rd(f'vm.w/fat/dd{t}.txt'); 
    if w is None: continue
    wl={k[0] for k in w}; print('##',t,'win lines',len(wl),sum(w.values()),'ours',sum(r.values()))
    for k,n in sorted(r.items()):
        if k[0] not in wl: print('  %3d %s %s'%(n,k[0],k[1]))
