#!/bin/bash
# an.sh <list file> <jobs> : cppcheck and clang-tidy on every listed file; results in $S/an/{cpp,tidy}/
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd ~/libernt; mkdir -p $S/an/{clang,cpp,tidy,w}
[ -f $S/an/clang/compile_commands.json ] || CCACHE_DISABLE=1 ninja -C output-Clang-amd64-debug -t compdb | sed -E 's# -isystem [^ ]*/lib/clang/[0-9]+/include##g' > $S/an/clang/compile_commands.json
[ -f $S/an/map.json ] || python3 - "$S" <<'P'
import json,sys,os,shlex
S=sys.argv[1]; m={}
root=os.path.realpath(os.path.expanduser('~/libernt'))+'/'
for e in json.load(open(S+'/an/clang/compile_commands.json')):
    f=os.path.realpath(os.path.join(e['directory'],e['file']))
    if f.startswith(root) and f.endswith(('.c','.cpp','.cxx')): m.setdefault(f[len(root):],e)
json.dump(m,open(S+'/an/map.json','w'))
P
export S
one() { f=$1; n=${f//\//_}; D=$S/an/w/$n; mkdir -p $D
python3 - "$f" "$D" <<'P' || { echo "NOT BUILT" > $S/an/tidy/$n; echo "NOT BUILT" > $S/an/cpp/$n; exit; }
import json,sys,os
m=json.load(open(os.environ['S']+'/an/map.json')); f,D=sys.argv[1:]
if f not in m: sys.exit(1)
e=dict(m[f]); json.dump([e],open(D+'/compile_commands.json','w')); open(D+'/f','w').write(os.path.join(e['directory'],e['file']))
P
timeout 300 clang-tidy -p $D --quiet --extra-arg=-Wno-everything --extra-arg=-isystem/usr/lib/llvm-22/lib/clang/22/include --checks='-*,clang-analyzer-*,-clang-analyzer-security.insecureAPI.*,-clang-analyzer-optin.performance.Padding,bugprone-*,-bugprone-easily-swappable-parameters,-bugprone-reserved-identifier,-bugprone-narrowing-conversions,-bugprone-macro-parentheses,-bugprone-branch-clone,misc-redundant-expression' "$(cat $D/f)" > $S/an/tidy/$n 2>&1 || echo "EXIT $?" >> $S/an/tidy/$n
timeout 300 cppcheck --project=$D/compile_commands.json -D_WIN32 -D_WIN64 -D_M_AMD64 -D__x86_64__ -D__clang__ -D__GNUC__=4 '-D__has_cpp_attribute(x)=0' '-D__has_builtin(x)=0' '-D__has_attribute(x)=0' '-D__has_feature(x)=0' --enable=warning,performance,portability --platform=win64 --inline-suppr --quiet > $S/an/cpp/$n 2>&1 || echo "EXIT $?" >> $S/an/cpp/$n
}
export -f one
rm -f $S/an/done; xargs -a $1 -P $2 -I{} bash -c 'one {}'
echo ALLDONE > $S/an/done
