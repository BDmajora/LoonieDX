#!/bin/bash
# cppcheck.sh <list> <jobs>: cppcheck with the compiler's own macros, results in $S/an/cpp2/
. "$(dirname "$0")/../env.sh"; export S=$LDX_WORK; mkdir -p $S/an/cpp2 $S/an/w2
one() { f=$1; n=${f//\//_}; D=$S/an/w2/$n; mkdir -p $D
python3 - "$f" "$D" <<'P' || { echo "NOT BUILT" > $S/an/cpp2/$n; exit; }
import json,sys,os,shlex
m=json.load(open(os.environ['S']+'/an/map.json')); f,D=sys.argv[1:]
if f not in m: sys.exit(1)
e=dict(m[f]); a=shlex.split(e.pop('command')); o=[]; i=0
while i<len(a):
    if a[i] in('-isystem','-I') and 'cxx-runtime' in a[i+1]: i+=2; continue
    if 'cxx-runtime' in a[i]: i+=1; continue
    o.append(a[i]); i+=1
e['command']=shlex.join(o); json.dump([e],open(D+'/compile_commands.json','w'))
P
timeout 280 cppcheck --project=$D/compile_commands.json --include=$VM/analysis/predef.h -D_WIN32 -D_WIN64 -D_ERRCODE_DEFINED -D__GNUC__=4 '-D__has_cpp_attribute(x)=0' '-D__has_builtin(x)=0' '-D__has_attribute(x)=0' '-D__has_feature(x)=0' '-D__has_extension(x)=0' --enable=warning,performance,portability --platform=win64 --inline-suppr --quiet --template='{file}:{line}: {severity}: {message} [{id}]' --template-location='' > $S/an/cpp2/$n 2>&1; r=$?; [ $r = 0 ] || echo "EXIT $r" >> $S/an/cpp2/$n; }
export -f one; export VM; rm -f $S/an/done2; xargs -a $1 -P $2 -I{} bash -c 'one {}'; echo ALLDONE > $S/an/done2
