# ab.sh <dir> <isoA> <isoB>: run a list on two ISOs, one line per test
cd /tmp/claude-1000/s/387131607767/scratchpad/vm; d=$1; shift
for i in $*; do IMG=${IMG:-200} ISO=$PWD/fix$i.iso ./bk.sh $d$i ${GO:-go.cc} ${W:-600} $d/*.exe $d/list.txt 2>/dev/null & done; wait
python3 - $d $* <<'P'
import sys,glob,os,re
d=sys.argv[1]; r={}
for i in sys.argv[2:]:
    for f in glob.glob(f'vm.{d}{i}/fat/out/*.txt'):
        t=open(f,encoding='latin-1').read(); m=re.findall(r'(\d+) tests executed \((\d+) marked as todo, (?:.*?)(\d+) failures?\), (\d+) skipped',t); e=re.findall(r'TRUN (\w+) exit (\w+)',t)
        r.setdefault(os.path.basename(f)[:-4],{})[i]=(f"{sum(int(x[0]) for x in m)}/{sum(int(x[2]) for x in m)} s{sum(int(x[3]) for x in m)}" if m else 'none')+(' CRASH '+e[0][1] if e and len(e[0][1])==8 else '')+(' TIMEOUT' if e and e[0][0]=='TIMEOUT' else '')
for t in sorted(r): print(f'{t:45}',' | '.join(f"{r[t].get(i,'-'):28}" for i in sys.argv[2:]))
P
