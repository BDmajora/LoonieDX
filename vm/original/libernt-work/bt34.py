import gdb,os,re,subprocess,bisect
R=os.path.expanduser('~/libernt/output-Clang-amd64-debug/symbols/')
gdb.execute('set pagination off'); gdb.execute('set architecture i386:x86-64'); gdb.execute('target remote '+os.environ['SOCK'])
inf=gdb.selected_inferior()
import struct
def q(a): return struct.unpack('<Q',bytes(inf.read_memory(a,8)))[0]
rip=int(os.environ['RIP'],16); rsp=int(os.environ['RSP'],16); mods={}
cache={}
def img(n):
    if n not in cache:
        d=open(R+n,'rb').read(); e=struct.unpack('<I',d[0x3c:0x40])[0]; k=struct.unpack('<H',d[e+6:e+8])[0]; o=e+24+struct.unpack('<H',d[e+20:e+22])[0]
        cache[n]=(d,[struct.unpack('<8sIIII',d[o+40*i:o+40*i+24]) for i in range(k)],struct.unpack('<I',d[e+0x50:e+0x54])[0])
    return cache[n]
def base(a): return None
syms={}
def sym(a):
    for b,(s,n) in mods.items():
        if b<=a<b+s: return n,a-b
    p=a&~0xfff
    try: m=bytes(inf.read_memory(p,0x1000))
    except gdb.MemoryError: return None
    for n in ('win32k.sys','dxgkrnl.sys','ntoskrnl.exe','hal.dll','basicdisplay.sys'):
        if not os.path.exists(R+n): continue
        d,secs,size=img(n)
        for (nm,vs,va,rs,ro) in secs:
            # compare the page by its longest relocation-free run
            for off in range(0,rs,0x1000):
                c=d[ro+off:ro+off+0x1000]
                if len(c)==0x1000 and c[0x100:0x110]==m[0x100:0x110] and sum(x==y for x,y in zip(c,m))>3500:
                    mods[p-va-off]=(size,n); return n,a-(p-va-off)
    return None
def show(a,t):
    s=sym(a)
    if not s: return
    if s[0] and os.path.exists(R+s[0]):
        o=subprocess.run(['/usr/lib/llvm-22/bin/llvm-symbolizer','--obj='+R+s[0],'--relative-address','-s','0x%x'%(s[1]-(t!='RIP'))],capture_output=True,text=True).stdout.split('\n')
        print(t,s[0],hex(s[1]),' <- '.join('%s %s'%(o[i],o[i+1]) for i in range(0,len(o)-2,2)))
    else: print(t,s)
ok=0
for t in gdb.selected_inferior().threads():
    t.switch()
    try: inf.read_memory(rip,2); ok=1; print('cpu',t.num); break
    except gdb.MemoryError: pass
if not ok: gdb.execute('detach'); raise SystemExit('no cpu maps win32k')
show(rip,'RIP')
n=0
for i in range(int(os.environ.get('N','1500'))):
    v=q(rsp+8*i)
    if 0xffff800000000000<=v<0xffff800008000000:
        try: b=bytes(inf.read_memory(v-7,7))
        except gdb.MemoryError: continue
        if b[2]==0xe8 or b[5]==0xff or b[4]==0xff or b[1]==0xff or b[0]==0xff: show(v,'+%x'%(8*i)); n+=1
gdb.execute('detach')
