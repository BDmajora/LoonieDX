export S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd $S; bash bboth.sh $1 ${2:-d3dcompiler_47_apitest} 2>&1 | tail -3
(bash sml.sh $1) & IMG=100 ISO=$PWD/$1 ./bk.sh sv go.sv 60 sv/sv.exe 2>/dev/null; wait; LC_ALL=C /usr/bin/grep -a "^===\|  line\|compile" vm.sv/fat/sv.txt | head -50
