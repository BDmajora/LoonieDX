import sys,re,subprocess
D='/home/brody/libernt/output-Clang-amd64-debug/_wow64_i386/symbols/'
import os
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for l in open(f,errors='replace').read().split('\n')[a-1:b]:
    m=re.match(r'\s*(at|eip|s) (\w+) (\S+)\+(\w+)',l)
    if m and os.path.exists(D+m[3]) :
        o=subprocess.run(['/usr/lib/llvm-22/bin/llvm-symbolizer','--obj='+D+m[3],'--relative-address','--no-inlines','-s','0x%x'%(int(m[4],16)-(m[1]=='s'))],capture_output=True,text=True).stdout.split('\n')
        if o[0]!='??': print(m[1],m[3],o[0],o[1])
    elif not l.startswith(' s'): print(l)
