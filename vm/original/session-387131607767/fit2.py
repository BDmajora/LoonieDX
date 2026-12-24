import math,random
exec(open('/tmp/claude-1000/s/387131607767/scratchpad/vm/fit.py').read().split('def rbj')[0])
def run(H,p0,n=60000):
    err=lambda p: sum((20*math.log10(abs(H(x,p))/y))**2 for x,y in zip(f,m))
    best=None;be=1e9
    for seed in range(4):
        random.seed(seed);b=[v*math.exp(random.gauss(0,.3)) for v in p0];e=err(b);s=.3
        for i in range(n):
            q=[v*math.exp(random.gauss(0,s)) for v in b];k=err(q)
            if k<e:b,e=q,k;s=min(s*1.3,.3)
            else:s=max(s*.997,1e-5)
        if e<be:best,be=b,e
    print([round(v,5) for v in best],math.sqrt(be/len(f)),[round(abs(H(x,best)),4) for x in f]);return best
def lp(x,f0,Q): s=1j*x/f0; return 1/(s*s+s/Q+1)
def lp1(x,f0): return 1/(1+1j*x/f0)
run(lambda x,p:p[3]*(1+p[2]*lp(x,p[0],p[1])),[90,1,1,.55])
# general second order: independent zeros and poles
run(lambda x,p:p[0]*((1j*x)**2+1j*x*p[1]+p[2]**2)/((1j*x)**2+1j*x*p[3]+p[4]**2),[.55,150,150,80,90])
# parallel lowpass of fourth order
run(lambda x,p:p[3]*(1+p[2]*lp(x,p[0],p[1])*lp(x,p[0],p[4])),[100,1,1,.55,.6])
run(lambda x,p:p[3]*(1+p[2]*lp(x,p[0],p[1])*lp1(x,p[4])),[100,1,1,.55,300])
