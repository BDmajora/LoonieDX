# burst.py <r2 dir> <out dir> <seconds> : png screendumps as fast as QEMU gives them, started when fsw's marker shows
import socket,json,sys,time,os
d,o,t=sys.argv[1],sys.argv[2],float(sys.argv[3]); os.makedirs(o,exist_ok=True)
s=socket.socket(socket.AF_UNIX); s.settimeout(8); s.connect(d+'/qmp'); f=s.makefile('rw'); f.readline()
def c(x,**a):
    f.write(json.dumps({'execute':x,'arguments':a})+'\n'); f.flush()
    while True:
        r=json.loads(f.readline())
        if 'return' in r or 'error' in r: return r
import glob,hashlib
from PIL import Image
last=[None]
def shrink(o):
    for p in glob.glob(o+'/*.ppm'):
        b=open(p,'rb').read(); h=hashlib.md5(b).digest()
        if h!=last[0]: im=Image.open(p); im.resize((im.width//4,im.height//4)).save(p[:-4]+'_%dx%d.png'%im.size)
        last[0]=h; os.remove(p)
c('qmp_capabilities'); e=time.time()+t; n=0
while time.time()<e:
    c('screendump',filename='%s/%04d_%08d.ppm'%(o,n,int(time.time()*1000)%100000000)); n+=1; shrink(o)
print(n)
