import sys,os,struct
argv=sys.argv; sys.argv=['x',argv[1],argv[2],'0','0','0']
exec(open('/tmp/claude-1000/s/387131607767/scratchpad/vm/ksym.py').read().split("rip=int(")[0])
B=0xffff800000000000-0x10000
for n,o in (('DetachPending',0x814f70),('ConfigPending',0x814f6c),('gppdevDetached',0x74b7e8),('gpmdev',0x74b7c8)):
    b=rd(B+o,8); print(n,b and hex(struct.unpack('<Q',b)[0]))
