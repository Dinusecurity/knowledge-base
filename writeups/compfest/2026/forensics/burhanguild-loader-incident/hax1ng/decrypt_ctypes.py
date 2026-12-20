import ctypes, os
p=os.path.realpath('work/region_A812.so')
lib=ctypes.CDLL(p)
base=None
for l in open('/proc/self/maps'):
    if p in l and l.split()[2]=='00000000':
        base=int(l.split('-')[0],16); print('map',l.strip()); break
assert base
F=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t)
f=F(base+0x1500)
mutex=ctypes.create_string_buffer(b'bguild-ce104cb0')
nonce=ctypes.create_string_buffer(bytes.fromhex('a01fb1f61e9116a6'))
bid=ctypes.create_string_buffer(bytes.fromhex('542715c2e46252e4d790'))
out=ctypes.create_string_buffer(0x230)
r=f(mutex,nonce,bid,out,len(out)); print('ret',r); print(repr(out.raw[:max(0,r)])); open('work/config.bin','wb').write(out.raw[:max(0,r)])
