import struct,sys
sys.path.insert(0,'.')
from dmp import *
d=open('hr/pddidx8r.dll','rb').read(); e=struct.unpack_from('<I',d,0x3c)[0]; n=struct.unpack_from('<H',d,e+6)[0]; o=struct.unpack_from('<H',d,e+20)[0]
secs=[struct.unpack_from('<IIII',d,e+24+o+40*i+8) for i in range(n)]
def rd(rva,l):
    for vs,va,rs,ro in secs:
        if va<=rva<va+max(vs,rs): return d[ro+rva-va:ro+rva-va+l]
size={0:0,1:2,2:3,3:3,4:4,5:3,6:2,7:2,8:3,9:3,10:3,11:3,12:3,13:3,14:2,15:2,16:2,17:3,18:4,19:2,78:2,79:2}
nm={0:'nop',1:'mov',2:'add',3:'sub',4:'mad',5:'mul',6:'rcp',7:'rsq',8:'dp3',9:'dp4',10:'min',11:'max',12:'slt',13:'sge',14:'exp',15:'log',16:'lit',17:'dst',20:'m4x4',21:'m4x3',22:'m3x4',23:'m3x3',24:'m3x2',31:'dcl',78:'expp',79:'logp',35:'abs',36:'nrm'}
toks=struct.unpack('<400I',rd(0x5dbd8,1600)); i=1; maxc=0
print(hex(toks[0]))
while toks[i]!=0xffff:
    op=toks[i]&0xffff
    if op==0xfffe: i+=1+((toks[i]>>16)&0x7fff); continue
    j=i+1; a=[]
    while toks[j]&0x80000000: 
        t=toks[j]; ty=((t>>28)&7)|((t>>8)&0x18); r=t&0x7ff; rel=(t>>13)&1
        if ty==2 : maxc=max(maxc,r)
        a.append(('r','v','c','a','oP','oD','oT')[ty]+str(r)+('[a0]' if rel else '')+'.'+hex((t>>16)&0xff)); j+=1
    print(i,nm.get(op,op),hex(toks[i]),a); i=j
print('len',i+1,'maxc',maxc)
