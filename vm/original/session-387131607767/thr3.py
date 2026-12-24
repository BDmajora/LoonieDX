import json,subprocess,os,sys
S='/tmp/claude-1000/s/387131607767/scratchpad/vm'; SY='/home/brody/libernt/output-Clang-amd64-debug/symbols/'
T=json.load(open(S+'/threads.json')); need={}
for t in T:
    for m,o in t[5]: need.setdefault(m,set()).add(o)
sym={}
for m,os_ in need.items():
    f=next((SY+x for x in os.listdir(SY) if x.lower()==m.lower()),None)
    if not f: continue
    l=sorted(os_); r=subprocess.run(['/usr/lib/llvm-22/bin/llvm-symbolizer','--obj='+f,'--relative-address','--no-inlines','-s'],input='\n'.join(hex(x-1) for x in l),text=True,capture_output=True).stdout.strip().split('\n\n')
    for x,y in zip(l,r):
        a=y.split('\n'); sym[m,x]=a[0]+' '+a[1].rsplit(':',1)[0]
for t in T:
    print('==',t[0],t[1],'state',t[2],'reason',t[3],'susp',t[4])
    for m,o in t[5][:int(sys.argv[1])]: print('    ',sym.get((m,o),m+'+'+hex(o)))
