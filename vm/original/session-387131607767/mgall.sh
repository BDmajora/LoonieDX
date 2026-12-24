# mgall.sh <n>|w : MapGrownFile on every file system
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd $S; cp ~/libernt/output-Clang-i386-debug/modules/rostests/apitests/kernel32/kernel32_apitest.exe mg/
if [ "$1" = w ]; then rm -rf mgres; FATIMG=$S/wfat.img T=100 QT=92 timeout 115 bash rw11f.sh $S/mg mgres >/dev/null 2>&1; f=mgres/mg.txt; else
X="-device ahci,id=xa"; n=0; for f in ntfs exfat btrfs ext4; do X="$X -drive if=none,id=x$n,format=raw,file=$S/fsd/$f.img -device ide-hd,drive=x$n,bus=xa.$n"; n=$((n+1)); done
XTRA="$X" IMG=100 W=200 bash ab.sh mg $1; f=vm.mg$1/fat/out/kernel32_apitest.MapGrownFile.txt; fi
LC_ALL=C tr -d '\r' < $f | /usr/bin/grep -a "tests executed\|256:\|c:[0-9]*: L"; LC_ALL=C tr -d '\r' < $f | /usr/bin/grep -a "Test failed" | cut -d: -f1,2,4- | sort | uniq -c | head -${N:-60}
