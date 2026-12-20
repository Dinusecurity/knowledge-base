from dissect.evidence.ad1.ad1 import AD1
from pathlib import Path
fs=AD1([Path('disk.ad1')])
def rec(e,p=''):
 q=p+'/'+e.name
 print(f'{e.type.name}\t{e.size}\t{e.btime.isoformat()}\t{e.mtime.isoformat()}\t{q}')
 if e.is_dir():
  for c in e.iterdir(): rec(c,q)
for e in fs.root.iterdir(): rec(e)
