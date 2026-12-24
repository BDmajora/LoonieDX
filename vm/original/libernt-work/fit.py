import re,numpy as np
class R: pass
def least_squares(fn,x0,x_scale=1):
    x=np.array(x0,float); lam=1e-2; r=fn(x)
    for _ in range(400):
        J=np.array([(fn(x+1e-6*np.eye(len(x))[i])-r)/1e-6 for i in range(len(x))]).T
        A=J.T@J; dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-12),-J.T@r); n=fn(x+dx)
        if n@n<r@r: x,r,lam=x+dx,n,lam*.3
        else: lam*=4
        if lam>1e12: break
    o=R(); o.x=x; o.fun=r; return o
T=np.array([20,40,60,80,100,160,250,400,600,1000,3000,10000.])
D={}
for l in open('w54res/map.txt'):
    m=re.match(r'f(\d+) (\d)e4 (\d+)ae7f (.*)',l)
    if m and m[2]=='2': D[int(m[1]),int(m[3])]=np.array([float(x) for x in m[4].split()])
def H(p,f,fs=48000):
    wz,qz,wp,qp=p
    s=1j*np.tan(np.pi*T/fs)/np.tan(np.pi*f/fs)   # normalised to f
    g=wp*wp/(wz*wz)
    return np.abs(g*(s*s+wz/qz*s+wz*wz)/(s*s+wp/qp*s+wp*wp))
for (f,l),d in sorted(D.items()):
    if l>7: continue
    r=least_squares(lambda p:20*np.log10(H(p,f)/d),[1.4,.9,1,.9],x_scale=.1)
    p=r.x; g=(p[2]/p[0])**2
    print(f,l,'wz %.4f Qz %.4f wp %.4f Qp %.4f  g %.4f dB/step %.4f  geo %.4f wz/Qz %.4f wp/Qp %.4f err %.4f'%(*p,g,20*np.log10(g)/(l+1),np.sqrt(p[0]*p[2]),p[0]/p[1],p[2]/p[3],np.abs(r.fun).max()))
