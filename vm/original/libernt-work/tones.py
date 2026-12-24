import wave,sys,struct,math,array
w=wave.open(sys.argv[1]) if False else open(sys.argv[1],'rb').read()
d=array.array('h'); b=w[44:]; b=b[:len(b)//4*4]; d.frombytes(b); L=d[0::2]; r=48000; N=4800
out=[]
for i in range(0,len(L)-N,N):
    s=L[i:i+N]; p=max(s) if s else 0
    if p<300: out.append((0,0)); continue
    z=sum(1 for a,c in zip(s,s[1:]) if a<0<=c); out.append((z*10,p))
prev=None
for i,(f,p) in enumerate(out+[(-1,0)]):
    k=round(f/50)*50
    if k!=prev:
        if prev: print('%.1f-%.1fs ~%d Hz peak %d'%(st/10,i/10,prev,pk))
        prev,st,pk=k,i,p
    pk=max(pk,p)
print('length',len(L)/r,'s')
