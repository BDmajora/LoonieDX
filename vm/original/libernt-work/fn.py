import re,sys,collections
src=open(sys.argv[1],errors='replace').read().split('\n'); log=open(sys.argv[2],errors='replace').read()
fn=[None]*(len(src)+2); cur=None
for i,l in enumerate(src,1):
    m=re.match(r'^(?:static |void |START_TEST)\S*.*?(\w+)\(',l)
    if m and not l.rstrip().endswith(';'): cur=m.group(1)
    fn[i]=cur
c=collections.OrderedDict()
for l in log.split('\n'):
    m=re.match(r'\w+\.c:(\d+): Test failed: (.*)',l)
    if m:
        k=fn[int(m.group(1))]; c.setdefault(k,[0,m.group(1),m.group(2)[:110]]); c[k][0]+=1
for k,v in c.items(): print(k,*v)
