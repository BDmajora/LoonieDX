import sys,struct,glob,os
def secs(b):
    pe=struct.unpack_from('<I',b,60)[0]; n,=struct.unpack_from('<H',b,pe+6); o,=struct.unpack_from('<H',b,pe+20); s=pe+24+o
    return [(b[s+40*i:s+40*i+8].rstrip(b'\0').decode('latin1'),)+struct.unpack_from('<IIII',b,s+40*i+8)+struct.unpack_from('<I',b,s+40*i+36) for i in range(n)]
def at(d,low,n=8):
    for p in sorted(glob.glob(d+'/**/*',recursive=True)):
        if not p.lower().endswith(('.dll','.exe','.drv','.ocx','.cpl')): continue
        b=open(p,'rb').read()
        if b[:2]!=b'MZ': continue
        try: S=secs(b)
        except Exception: continue
        for name,vs,va,rs,ra,ch in S:
            if not ch&0x20000000: continue
            r=(va&~0xffff)|low
            while r<va+min(vs,rs):
                if r>=va: yield p,r,b[max(0,ra+r-va-6):ra+r-va],b[ra+r-va:ra+r-va+n]
                r+=0x10000
