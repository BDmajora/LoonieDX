import socket,json,sys
s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]+'/qmp'); f=s.makefile('rw'); f.readline()
def c(x,**a):
    f.write(json.dumps({'execute':x,'arguments':a})+'\n'); f.flush()
    while True:
        r=json.loads(f.readline())
        if 'return' in r or 'error' in r: return r
c('qmp_capabilities')
for a in sys.argv[2:]: print(c('human-monitor-command',**{'command-line':a}).get('return'))
