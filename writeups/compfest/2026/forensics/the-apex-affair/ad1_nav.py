from dissect.evidence.ad1.ad1 import AD1
from pathlib import Path
import sys
fs=AD1([Path('disk.ad1')]); e=fs.root
for i in range(3): e=next(e.iterdir())
for part in sys.argv[1:]:
 e=next(x for x in e.iterdir() if x.name.lower()==part.lower())
print(e)
for x in e.iterdir(): print(x.type.name, x.size, repr(x.name), sep='\t')
