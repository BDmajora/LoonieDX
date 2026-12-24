import re,sys,os,shutil
d=sys.argv[1]; R=os.path.expanduser('~/libernt/'); S='/tmp/claude-1000/s/387131607767/scratchpad/vm/'
shutil.rmtree(S+d,ignore_errors=True); os.makedirs(S+d); shutil.copy(S+'dxA/trun.exe',S+d); out=[]
for m in sys.argv[2:]:
    e=f'{m}_apitest.exe'; shutil.copy(R+f'output-Clang-i386-debug/modules/rostests/apitests/{m}/{e}',S+d)
    t=open(R+f'modules/rostests/apitests/{m}/testlist.c',encoding='latin-1').read()
    out+=[f'{e} {n}' for n in re.findall(r'^\s*\{\s*"([^"]+)"\s*,',t,re.M)]
open(S+d+'/list.txt','w',newline='').write('\n'.join(out)+'\n'); print(d,len(out))
