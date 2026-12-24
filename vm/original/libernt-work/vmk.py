import socket,subprocess,sys,time,os
d,secs=sys.argv[1],int(sys.argv[2]); iso=sys.argv[3]
os.makedirs(d,exist_ok=True)
subprocess.run(['cp','/usr/share/OVMF/OVMF_VARS_4M.fd',d+'/vars.fd'],check=True)
log=open(d+'/qemu.log','w')
p=subprocess.Popen(['qemu-system-x86_64','-machine','q35,accel=kvm','-cpu','host','-smp','4','-m','3072',
 '-drive','if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd','-drive','if=pflash,format=raw,file='+d+'/vars.fd',
 '-device','qemu-xhci,id=x','-drive','if=none,id=u,format=raw,readonly=on,file='+iso,'-device','usb-storage,bus=x.0,drive=u,bootindex=0','-drive',('file='+sys.argv[5] if sys.argv[5].endswith('.img') else 'file=fat:rw:16:'+sys.argv[5])+',format=raw,if=none,id=f','-device','usb-storage,bus=x.0,drive=f',*os.environ.get('VGA','-vga none -device bochs-display').split(),'-display','none','-nic','none',*os.environ.get('XTRA','').split(),'-serial','file:'+d+'/serial.log','-qmp','unix:'+d+'/qmp,server,nowait','-no-reboot'],stdout=log,stderr=log)
open(d+'/pid','w').write(str(p.pid))
t=time.time(); n=0
while time.time()-t<secs:
    time.sleep(1)
    if p.poll() is not None: print('qemu exited',p.returncode,open(d+'/qemu.log').read()); sys.exit(1)
print('alive after',secs,'pid',p.pid)
