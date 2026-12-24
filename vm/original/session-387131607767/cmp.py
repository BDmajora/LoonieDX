import os,re,sys
S='/tmp/claude-1000/s/387131607767/scratchpad/vm/'
def rd(p):
    try: return open(p,'rb').read().decode('latin-1').replace('\r','')
    except: return None
def summ(t):
    if t is None: return ('missing',None)
    e=sum(int(m[0]) for m in re.findall(r'(\d+) tests executed \(\d+ marked as todo, (\d+) failure',t)); f=sum(int(m[1]) for m in re.findall(r'(\d+) tests executed \(\d+ marked as todo, (\d+) failure',t))
    sk=sum(int(x) for x in re.findall(r'failures?\), (\d+) skipped',t)); m=re.search(r'TRUN (\S+) exit (\S+) ms (\d+)',t)
    s='%d/%d'%(e,f)+(' s%d'%sk if sk else '')
    if m and m[1]=='TIMEOUT': s+=' TIMEOUT'
    elif m and len(m[2])==8: s+=' CRASH '+m[2]
    elif not m: s+=' UNFINISHED'
    return (s,f+(1000000 if ('TIME' in s or 'CRASH' in s or 'UNF' in s) else 0))
for g in sys.argv[1:]:
    for l in open(S+g+'/list.txt'):
        n=l.strip().replace(' ','.').replace('.exe.','.',1)+'.txt'
        a=summ(rd(S+g+'res/'+n)); d=S+'vm.'+g+'/fat/out/'
        b=summ(rd(d+n))
        if b[1] is None or a[1] is None or b[1]!=0 or a[1]!=0: print('%-52s W %-28s L %s'%(n[:-4],a[0],b[0]))
