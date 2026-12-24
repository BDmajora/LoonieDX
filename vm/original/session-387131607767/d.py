import re,sys,glob
L='/tmp/claude-1000/s/387131607767/scratchpad/logs/'
NOISE=re.compile(r'DXGKRNL: Dxgk(Query|Open|Close|Enum|Create|Destroy|p?Display|pEnsure|SetDisplay|pStart|pExecuteFullPresent: seq|Escape|Lock|Unlock|Get|Render|Submit|pVid|VidMm)|DXGKRNL: TRACE|fixme:.*printing|: stub$|spoolss|localspl')
def lines(p):
    out=[];t=0
    for l in open(p,'rb').read().replace(b'\0',b'').decode('latin1').splitlines():
        m=re.match(r'\[ *([\d.]+)\] ?(.*)',l)
        if m: t=float(m[1]); out.append((t,m[2]))
        else: out.append((t,l))
    return out
def norm(s): return re.sub(r'0x[0-9A-Fa-f]+|[0-9A-Fa-f]{8,16}|\d+','#',s)
def path(k):
    g=[p for p in glob.glob(L+'*') if k in p.split('/')[-1]]; return g[0]
def show(k,a=0,b=1e9,maxrep=2,w=210,limit=80,noise=False):
    seen={};n=0;R=[]
    for t,s in lines(path(k)):
        if not a<=t<=b or not s.strip() or (not noise and NOISE.search(s)): continue
        q=norm(s); seen[q]=seen.get(q,0)+1
        if seen[q]<=maxrep: R.append('%9.3f %s'%(t,re.sub(r'\(\\[^)]*\\([^\\)]*)\)',r'(\1)',s)[:w]))
    print('\n'.join(R[-limit:]))
if __name__=='__main__':
    a=sys.argv; show(a[1],*(float(x) for x in a[2:4]),*(int(x) for x in a[4:]))
