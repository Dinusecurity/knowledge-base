#!/usr/bin/env python3
import sys, struct, zlib
from pathlib import Path

src = Path(sys.argv[1])
out = Path(sys.argv[2])
p = src.read_bytes()
sig = bytes.fromhex("8b1202b96a612038727b930214d7a03213f5b9e6efae3318ee3b2dce24b36aae")
i = p.find(sig)
if i < 0:
    raise SystemExit("bundle marker not found")
o = struct.unpack_from("<Q", p, i - 8)[0]

def u7():
    global o
    n = s = 0
    while True:
        b = p[o]
        o += 1
        n |= (b & 127) << s
        if b < 128:
            return n
        s += 7

def string():
    global o
    n = u7()
    v = p[o:o+n].decode("utf-8")
    o += n
    return v

major, minor, count = struct.unpack_from("<IIi", p, o)
o += 12
bid = string()
print("bundle", major, minor, count, bid, "header", hex(o))
if major >= 2:
    deps_off, deps_sz, rt_off, rt_sz, flags = struct.unpack_from("<QQQQQ", p, o)
    o += 40
    print("deps", hex(deps_off), deps_sz, "runtimeconfig", hex(rt_off), rt_sz, "flags", flags)
out.mkdir(parents=True, exist_ok=True)
for n in range(count):
    off, sz = struct.unpack_from("<QQ", p, o)
    o += 16
    csz = 0
    if major >= 6:
        csz = struct.unpack_from("<Q", p, o)[0]
        o += 8
    typ = p[o]
    o += 1
    name = string()
    print(n, typ, hex(off), sz, csz, name)
    data = p[off:off+(csz or sz)]
    if csz:
        try:
            data = zlib.decompress(data, -15)
        except Exception as e:
            try:
                data = zlib.decompress(data)
            except Exception:
                print(" DECOMP ERROR", e)
                continue
        assert len(data) == sz, (len(data), sz)
    dest = out / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
print("manifest end", hex(o), "file", hex(len(p)))
