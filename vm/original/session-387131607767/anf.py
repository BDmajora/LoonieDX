import re,subprocess,os,sys
S='/tmp/claude-1000/s/387131607767/scratchpad/vm/'; R=os.path.realpath(os.path.expanduser('~/libernt'))+'/'
os.chdir(R); ch={}
cur=None
for l in subprocess.run(['git','diff','HEAD','-U0'],capture_output=True,text=True,errors='replace').stdout.split('\n'):
    if l.startswith('+++ b/'): cur=l[6:].strip()
    m=re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))? @@',l)
    if m and cur: a=int(m[1]); n=int(m[2] or 1); ch.setdefault(cur,set()).update(range(a,a+n))
new=set(subprocess.run(['git','ls-files','-o','--exclude-standard'],capture_output=True,text=True).stdout.split('\n'))
seen={}
for k in ('tidy','cpp'):
    for f in sorted(os.listdir(S+'an/'+k)):
        for l in open(S+'an/'+k+'/'+f,errors='replace'):
            m=re.match(r'(\S+?):(\d+):(\d+): (warning|error|performance|portability|style): (.*)',l)
            if not m: continue
            p=os.path.realpath(m[1]).replace(R,''); n=int(m[2])
            if p in new or n in ch.get(p,()): seen[(p,n,m[5][:150])]=k
import collections
c=collections.Counter(re.findall(r'\[([^\]]+)\]\s*$',x[2])[-1] if re.findall(r'\[([^\]]+)\]\s*$',x[2]) else '?' for x in seen)
print(len(seen)); print(c.most_common(40))
open(S+'an.out','w').write('\n'.join(f'{p}:{n}: {t} ({seen[(p,n,t)]})' for p,n,t in sorted(seen)))
