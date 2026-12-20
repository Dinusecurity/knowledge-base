import struct,os,sys
src=sys.argv[1]; dst=sys.argv[2]
with open(src,'rb') as f:
 h=f.read(64)
 ident,etype,emachine,eversion,eentry,ephoff,eshoff,flags,ehsize,phentsize,phnum,shentsize,shnum,shstr=struct.unpack('<16sHHIQQQIHHHHHH',h)
 assert ident[:4]==b'\x7fELF' and ident[4]==2 and ident[5]==1
 ph=[]
 f.seek(ephoff)
 for i in range(phnum):
  ptype,pflags,poff,pvaddr,ppaddr,pfilesz,pmemsz,palign=struct.unpack('<IIQQQQQQ',f.read(phentsize))
  if ptype==1 and pfilesz: ph.append((poff,ppaddr,pfilesz))
 end=max(addr+n for off,addr,n in ph)
 print('segments',len(ph),'output',hex(end),end,flush=True)
 with open(dst,'wb') as out:
  out.truncate(end)
  for i,(off,addr,n) in enumerate(ph):
   print(i,hex(off),'->',hex(addr),hex(n),flush=True)
   f.seek(off);out.seek(addr);left=n
   while left:
    b=f.read(min(left,16*1024*1024))
    if not b: raise EOFError
    out.write(b);left-=len(b)
