from dissect.evidence.ad1.ad1 import AD1
from pathlib import Path
import sys,re
fs=AD1([Path('disk.ad1')]); root=fs.root
for _ in range(3): root=next(root.iterdir())
def get(parts):
 e=root
 for part in parts: e=next(x for x in e.iterdir() if x.name.lower()==part.lower())
 return e
rx=re.compile(sys.argv[2],re.I); maxn=int(sys.argv[3]) if len(sys.argv)>3 else 999999;n=0
def walk(e,p):
 global n
 try: kids=e.iterdir()
 except:return
 try:
  for c in kids:
   n+=1
   q=f'{p}/{c.name}'
   if rx.search(q): print(c.type,c.size,q,flush=True)
   if n>=maxn: raise SystemExit
   if c.is_dir() and c.name not in ('$I30','$TXF_DATA'): walk(c,q)
 except (OSError,ValueError,TypeError,AttributeError):pass
walk(get(sys.argv[1].split('/')),sys.argv[1]);print('SCANNED',n,file=sys.stderr)
