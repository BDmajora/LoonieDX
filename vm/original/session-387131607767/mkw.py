import re,sys,os,shutil
d=sys.argv[1]; R=os.path.expanduser('~/libernt/'); S='/tmp/claude-1000/s/387131607767/scratchpad/vm/'
shutil.rmtree(S+d,ignore_errors=True); os.makedirs(S+d); shutil.copy(S+'dxA/trun.exe',S+d); out=[]
for m in sys.argv[2:]:
    k,m=m.split(':'); w='winetests' if k=='w' else 'apitests'
    b=R+f'output-Clang-i386-debug/modules/rostests/{w}/{m}/'
    es=[x for x in os.listdir(b) if x.endswith('test.exe')] if os.path.isdir(b) else []
    if not es: print('missing',k,m); continue
    e=es[0]; shutil.copy(b+e,S+d)
    p=R+f'modules/rostests/{w}/{m}/testlist.c'
    if not os.path.exists(p): print('no list',m); continue
    t=open(p,encoding='latin-1').read()
    out+=[f'{e} {n}' for n in dict.fromkeys(re.findall(r'^\s*\{\s*"([^"]+)"\s*,',t,re.M))]
open(S+d+'/list.txt','w',newline='').write('\n'.join(out)+'\n'); print(d,len(out))
