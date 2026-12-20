#!/usr/bin/env python3
"""Recover EXFIL chunks from ICMP echo requests without executing payloads."""
import struct
from pathlib import Path

pcap = Path("extracted/public.pcap")
out = Path("artifacts/exfil.dmp")
chunks = {}

with pcap.open("rb") as f:
    gh = f.read(24)
    if len(gh) != 24:
        raise SystemExit("truncated pcap header")
    magic = gh[:4]
    if magic == b"\xd4\xc3\xb2\xa1":
        endian = "<"
    elif magic == b"\xa1\xb2\xc3\xd4":
        endian = ">"
    else:
        raise SystemExit(f"unsupported pcap magic {magic.hex()}")

    while True:
        ph = f.read(16)
        if not ph:
            break
        if len(ph) != 16:
            raise SystemExit("truncated packet header")
        _sec, _subsec, incl, _orig = struct.unpack(endian + "IIII", ph)
        pkt = f.read(incl)
        if len(pkt) != incl or len(pkt) < 14 + 20:
            continue
        if pkt[12:14] != b"\x08\x00":
            continue
        ipoff = 14
        ihl = (pkt[ipoff] & 0x0f) * 4
        if len(pkt) < ipoff + ihl + 8 or pkt[ipoff + 9] != 1:
            continue
        total_len = struct.unpack("!H", pkt[ipoff + 2:ipoff + 4])[0]
        icmpoff = ipoff + ihl
        icmp = pkt[icmpoff:ipoff + total_len]
        typ, _code, _csum, ident, seq = struct.unpack("!BBHHH", icmp[:8])
        payload = icmp[8:]
        if typ == 8 and ident == 1337 and payload.startswith(b"EXFIL"):
            if seq in chunks and chunks[seq] != payload[5:]:
                raise SystemExit(f"conflicting duplicate sequence {seq}")
            chunks[seq] = payload[5:]

missing = sorted(set(range(max(chunks) + 1)) - set(chunks))
if missing:
    raise SystemExit(f"missing {len(missing)} chunks, first: {missing[:10]}")
data = b"".join(chunks[i] for i in range(max(chunks) + 1))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(data)
print(f"wrote {len(data)} bytes from {len(chunks)} chunks to {out}")
