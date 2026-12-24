import sys,numpy as np
d=np.fromfile(sys.argv[1],dtype='<i2')[22:]; d=d[:len(d)//2*2].reshape(-1,2).astype(float)/32768; r=48000
print("seconds",len(d)/r,"peak",abs(d).max())
last=None
for i in range(0,len(d)-r//4,r//4):
    s=d[i:i+r//4]; p=abs(s).max()
    if p<0.0005: continue
    f=np.abs(np.fft.rfft(s[:,0]*np.hanning(len(s)),65536)); k=np.argsort(f)[-1]
    print("%.2fs peak %.3f main %.1f Hz"%(i/r,p,k*r/65536))
