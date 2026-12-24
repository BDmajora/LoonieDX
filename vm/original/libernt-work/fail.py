import re,numpy as np
T=np.array([20,40,60,80,100,160,250,400,600,1000,3000,10000.])
for l in open('w54res/map.txt'):
    m=re.match(r'f(\d+) (\d)e4 (\d+)ae7f (.*)',l)
    if not m or m[2]!='2' or int(m[3])>7: continue
    f=float(m[1]);L=int(m[3]);d=np.array([float(x) for x in m[4].split()])
    c=f*1.068*(1+1.53*f/48000);w=np.tan(np.pi*c/48000);s=1j*np.tan(np.pi*T/48000);g=10**(-2.5888*(L+1)/20)
    h=abs((g*s*s+w/1.118*s+w*w)/(s*s+w/1.118*s+w*w)); print(f,L,np.abs(h-d).max().round(4))
