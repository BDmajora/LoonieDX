import re,sys
for p in sys.argv[1:]:
    n=bad=0
    for l in open(p):
        m=re.match(r'(\S+)\s+(.*?)\s*\|\s*(.*?)\s*$',l)
        if not m: continue
        n+=1; a,b=m[2],m[3]; q=re.match(r'(\d+)/(\d+)',b)
        if a!=b or not q or q[2]!='0' or re.search('CRASH|TIMEOUT|UNF',b): print('%s%-48s %-34s | %s'%('* ' if a!=b else '  ',m[1],a,b)); bad+=1
    print(p.split('/')[-1],n,'tests,',bad,'shown')
