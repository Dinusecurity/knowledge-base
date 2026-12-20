from dissect.evidence.ad1.ad1 import AD1
from pathlib import Path
import sys
fs=AD1([Path('disk.ad1')]); e=fs.root
for i in range(3):e=next(e.iterdir())
for part in sys.argv[1:]: e=next(x for x in e.iterdir() if x.name.lower()==part.lower())
def rec(e,p=''):
 print(('D' if e.is_dir() else 'F'),e.size,p+'/'+e.name,sep='\t')
 if e.is_dir():
  for x in e.iterdir():rec(x,p+'/'+e.name)
rec(e)
