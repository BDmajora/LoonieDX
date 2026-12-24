# rep.sh <vm dirs>: result line and each distinct failing line per suite
cd $S; for d in "$@"; do for f in vm.$d/fat/*_*.txt; do echo "$f: $(/usr/bin/grep -a 'tests executed\|exception c' $f | tail -1 | tr -d '\r')"; done; done
for d in "$@"; do /usr/bin/grep -a "Test failed" vm.$d/fat/*_*.txt; done | cut -c1-${W:-200} | awk -F: '{k=$1":"$2":"$3; if(c[k]++<1)print}' | sed 's/^vm\.//' | head -${N:-90}
