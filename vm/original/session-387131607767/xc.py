import glob,collections
def rd(p):
    d=collections.defaultdict(dict)
    for l in open(p,encoding='latin1'):
        l=l.strip()
        if l.startswith('NOLOAD'): print(p[-12:],l)
        elif '!' in l and ' @' in l: a,b=l.split('!',1); n,o=b.rsplit(' @',1); d[a][n]=int(o)
    return d
w=rd(glob.glob('w11xres/*.txt')[0]); r=rd('vm.x/fat/x.txt')
for k in w:
    m=sorted(set(w[k])-set(r.get(k,{}))); od=[n for n in w[k] if n in r.get(k,{}) and w[k][n]!=r[k][n]]
    print(k,len(w[k]),'ours',len(r.get(k,{})),'missing',len(m),'ordinal differs',len(od), m[:6])
