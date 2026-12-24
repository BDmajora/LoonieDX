import sys,os,struct,glob,collections
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]
win=collections.defaultdict(set)
for l in open(S+'/w11res/exports.txt',errors='replace'):
    d,n,o=l.rstrip('\n').split('\t'); win[d.lower()].add(n if n!='@' else '#'+o)
def exps(p):
    try:
        b=open(p,'rb').read(); pe=struct.unpack_from('<I',b,0x3c)[0]
        if struct.unpack_from('<H',b,pe+4)[0]!=0x14c: return None
        ns=struct.unpack_from('<H',b,pe+6)[0]; os_=struct.unpack_from('<H',b,pe+20)[0]
        rva=struct.unpack_from('<I',b,pe+24+96)[0]
        secs=[struct.unpack_from('<IIII',b,pe+24+os_+40*i+8) for i in range(ns)]
        def f(r):
            for vs,va,rs,ro in secs:
                if va<=r<va+max(vs,rs): return r-va+ro
        if not rva: return set()
        e=f(rva); base,nf,nn,af,an,ao=struct.unpack_from('<IIIIII',b,e+16)
        out=set(); named=set()
        for i in range(nn):
            q=f(struct.unpack_from('<I',b,f(an)+4*i)[0]); out.add(b[q:b.index(b'\0',q)].decode('latin1')); named.add(struct.unpack_from('<H',b,f(ao)+2*i)[0])
        for i in range(nf):
            if struct.unpack_from('<I',b,f(af)+4*i)[0]: out.add('#%d'%(base+i))
        return out
    except Exception as x: return None
ours={}
for p in glob.glob('**/*.dll',recursive=True)+glob.glob('**/*.ocx',recursive=True)+glob.glob('**/*.acm',recursive=True)+glob.glob('**/*.drv',recursive=True)+glob.glob('**/*.ax',recursive=True):
    if '/symbols/' in p or p.startswith('symbols'): continue
    e=exps(p)
    if e is not None: ours.setdefault(os.path.basename(p).lower(),e)
rows=[]
for d in sorted(ours):
    if d in win:
        m={x for x in win[d]-ours[d]}
        if m: rows.append((d,len(win[d]),len(m),sorted(m)))
open(S+'/expdiff.txt','w').write('\n'.join('%s win=%d missing=%d: %s'%(a,b,c,' '.join(m)) for a,b,c,m in rows))
for a,b,c,m in sorted(rows,key=lambda r:-r[2]): print(a,b,c,end='; ')
print('\nNOT BUILT 32-bit but in SysWOW64 and sources exist:')
src={os.path.basename(os.path.dirname(p)).lower() for r in ('dll','drivers','base') for p in glob.glob('../../%s/**/CMakeLists.txt'%r,recursive=True)}
names=[l.strip().lower() for l in open(S+'/w11res/syswow64.txt')]
print([n for n in names if n.rsplit('.',1)[0] in src and n not in ours and n.endswith(('dll','ocx','acm','drv','ax'))])
print('in SysWOW64 non-dll modules:',[n for n in names if n.endswith(('.acm','.drv','.ax','.ocx','.tsp','.cpl'))])
