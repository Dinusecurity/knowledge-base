#!/usr/bin/env python3
"""Reassemble RFC 6184 H.264 NAL units from tshark RTP field output."""
from pathlib import Path
from collections import Counter

src = Path("artifacts/rtp.csv")
dst = Path("artifacts/rtp.h264")
out = bytearray()
counts = Counter()
fu = None
fu_last_seq = None
dropped = 0

def emit(nal):
    out.extend(b"\x00\x00\x00\x01")
    out.extend(nal)

for line in src.read_text().splitlines():
    p = line.split(",")
    if len(p) < 5 or not p[4]:
        continue
    _frame, seq_s, _ts, _marker, payload_hex = p[:5]
    seq = int(seq_s)
    b = bytes.fromhex(payload_hex)
    typ = b[0] & 0x1f
    counts[typ] += 1
    if 1 <= typ <= 23:
        emit(b)
        fu = None
    elif typ == 24:  # STAP-A
        pos = 1
        while pos + 2 <= len(b):
            size = int.from_bytes(b[pos:pos+2], "big")
            pos += 2
            if not size or pos + size > len(b):
                break
            emit(b[pos:pos+size])
            pos += size
        fu = None
    elif typ == 28 and len(b) >= 2:  # FU-A
        start = bool(b[1] & 0x80)
        end = bool(b[1] & 0x40)
        if start:
            fu = bytearray([(b[0] & 0xe0) | (b[1] & 0x1f)])
            fu.extend(b[2:])
        elif fu is not None and ((seq - fu_last_seq) & 0xffff) == 1:
            fu.extend(b[2:])
        else:
            fu = None
            dropped += 1
        fu_last_seq = seq
        if end and fu is not None:
            emit(fu)
            fu = None

dst.write_bytes(out)
print(f"wrote {len(out)} bytes; packet NAL types={dict(counts)}; dropped FU fragments={dropped}")
