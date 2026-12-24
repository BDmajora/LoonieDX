import socket,json,sys,time
d=sys.argv[1]; s=socket.socket(socket.AF_UNIX); s.settimeout(8); s.connect(d+'/qmp'); f=s.makefile('rw')
f.readline()
def c(x,**a):
    f.write(json.dumps({'execute':x,'arguments':a})+'\n'); f.flush()
    while True:
        r=json.loads(f.readline())
        if 'return' in r or 'error' in r: return r
c('qmp_capabilities')
K={'%':('shift','5'),'(':('shift','9'),')':('shift','0'),' ':'spc','\\':'backslash','.':'dot','-':'minus','/':'slash',':':('shift','semicolon'),'>':('shift','dot'),'&':('shift','7'),'_':('shift','minus'),'"':('shift','apostrophe'),'=':'equal'}
def key(*k): c('send-key',keys=[{'type':'qcode','data':x} for x in k],**{'hold-time':60}); time.sleep(.13)
for a in sys.argv[2:]:
    if a.startswith('shot:'): print(c('screendump',filename=a[5:],format='png')); 
    elif a.startswith('key:'): key(*a[4:].split('+'))
    elif a.startswith('sleep:'): time.sleep(float(a[6:]))
    elif a.startswith('text:'):
        for ch in a[5:]:
            if ch.isupper(): key('shift',ch.lower())
            elif ch in K: k=K[ch]; key(*(k if isinstance(k,tuple) else (k,)))
            else: key(ch)
    else: print(c(a))
