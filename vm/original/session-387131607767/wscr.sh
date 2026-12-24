# wscr.sh <dir> <seconds> : run a payload on Windows, screenshot after <seconds> into w11.png
. /tmp/claude-1000/s/387131607767/scratchpad/vm/mic.env; cd $S; (QT=$(($2+12)) timeout $(($2+20)) ./rw11.sh $S/$1 $S/$1res >$S/wscr.log 2>&1 &) ; sleep $2; M=$(ls -td ~/.cache/libernt-w11.* | head -1); python3 - $M/mon.sock <<'P'
import socket,sys,time
s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); time.sleep(.3); s.recv(4096); s.sendall(b'screendump /tmp/claude-1000/s/387131607767/scratchpad/vm/w11.ppm\n'); time.sleep(1.5)
from PIL import Image; Image.open('/tmp/claude-1000/s/387131607767/scratchpad/vm/w11.ppm').crop((130,130,1280,752)).save('/tmp/claude-1000/s/326071798270/scratchpad/w11.png')
P
rm -f w11.ppm; sleep 14
