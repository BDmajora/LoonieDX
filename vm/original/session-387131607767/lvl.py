import sys,array,math
w=open(sys.argv[1],'rb').read()[44:];w=w[:len(w)//4*4];d=array.array('h');d.frombytes(w);L,R=d[0::2],d[1::2]
def g(x,i,n=480,f=600):
    s=sum(x[i+k]*math.sin(2*math.pi*f*k/48000) for k in range(n));c=sum(x[i+k]*math.cos(2*math.pi*f*k/48000) for k in range(n));return 2*math.hypot(s,c)/n
f=[(g(L,i),g(R,i)) for i in range(0,len(L)-480,480)]
on=False;st=0;o=[]
for i,(a,b) in enumerate(f+[(0,0)]):
    if (a+b>12)!=on:
        if on and i-st>25: m=f[(st+i)//2];o.append((st/100,m))
        on=not on;st=i
for t,m in o:print('%.2f L %.0f R %.0f'%(t,*m))
