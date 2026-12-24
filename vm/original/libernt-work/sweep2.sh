cd /tmp/claude-1000/s/326071798270/scratchpad; export S=$PWD
for d in "$@"; do W=2400 IMG=300 bash ab.sh $d 33 36 > sw.$d.txt 2>&1; rm -f vm.${d}3?/p.img; done
