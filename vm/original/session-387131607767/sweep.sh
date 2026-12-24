cd /tmp/claude-1000/s/387131607767/scratchpad/vm; for d in "$@"; do W=3000 IMG=300 bash ab.sh $d 33 34 > sw.$d.txt 2>&1; rm -f vm.${d}3?/p.img; done
