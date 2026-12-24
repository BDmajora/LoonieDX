import math
src=bytes.fromhex("9f2873acd580aad5702c4ed6761dd676d50fc35096cf5396df16c35096cf5396")
exp=bytes.fromhex("9535e2a3f5d2286865327c4edbe4560ab933aff052beed27b42ea6604eb65d3f")
def pal(a,b): 
    return [a,b]+([((7-i)*a+i*b)/7 for i in range(1,7)] if a>b else [((5-i)*a+i*b)/5 for i in range(1,5)]+[0,255])
def dec(bl):
    p=pal(bl[0],bl[1]); n=int.from_bytes(bl[2:8],'little'); return [[p[(n>>3*(4*y+x))&7] for x in range(4)] for y in range(4)], [[(n>>3*(4*y+x))&7 for x in range(4)] for y in range(4)]
def img(d,w,h):
    im=[[[0,0] for _ in range(w)] for _ in range(h)]
    for bx in range((w+3)//4):
        for by in range((h+3)//4):
            o=16*(by*((w+3)//4)+bx)
            for c in range(2):
                v,_=dec(d[o+8*c:o+8*c+8])
                for y in range(4):
                    for x in range(4):
                        if by*4+y<h and bx*4+x<w: im[by*4+y][bx*4+x][c]=v[y][x]
    return im
s=img(src,6,3); e=img(exp,8,4)
def lin(sz,d,wrap=True):
    r=[]
    for k in range(d):
        u=(k+.5)*sz/d-.5; i=math.floor(u); f=u-i
        a=lambda q:(q%sz if wrap else min(max(q,0),sz-1))
        r.append([(a(i),1-f),(a(i+1),f)])
    return r
def rs(s,w,h,W,H,wrap=True):
    X,Y=lin(w,W,wrap),lin(h,H,wrap)
    return [[[sum(wy*wx*s[y][x][c] for y,wy in Y[j] for x,wx in X[i]) for c in range(2)] for i in range(W)] for j in range(H)]
def show(n,r):
    print(n,"max/mean err",*[ (round(max(abs(r[y][x][c]-e[y][x][c]) for y in range(4) for x in range(8)),1), round(sum(abs(r[y][x][c]-e[y][x][c]) for y in range(4) for x in range(8))/32,1)) for c in range(2)])
for wr in (True,False): 
    r=rs(s,6,3,8,4,wr); show("linear wrap=%s"%wr,r)
    for c in range(2):
        for b in range(2):
            v=[r[y][b*4+x][c] for y in range(4) for x in range(4)]
            print(c,b,"min %.2f max %.2f"%(min(v),max(v)),"native endpoints",exp[16*b+8*c],exp[16*b+8*c+1])
full=img(src,8,4); show("no resize",full)
