#!/usr/bin/env python3
"""Recover ASTERGATE key via 9th-order differentials, then unseal."""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path

import numpy as np

from chall import (
    D,
    N,
    _h,
    _q,
    _rank,
    encrypt_block,
    matrix,
    open_sealed,
)

HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts" / "unzipped"
# prefer extracted copies in challenge dir, fall back to artifacts
def _p(name: str) -> Path:
    a = HERE / name
    return a if a.exists() else ART / name


def qinv_table() -> np.ndarray:
    t = np.zeros(256, dtype=np.uint8)
    for x in range(256):
        t[_q(x)] = x
    for x in range(256):
        assert int(t[_q(x)]) == x
    return t


def mat_inv_lookup(rows: list[int]) -> np.ndarray:
    fwd = np.zeros(256, dtype=np.uint8)
    for x in range(256):
        y = 0
        for i in range(8):
            y |= ((rows[i] & x).bit_count() & 1) << i
        fwd[x] = y
    inv = np.zeros(256, dtype=np.uint8)
    inv[fwd] = np.arange(256, dtype=np.uint8)
    return inv


def load_sets():
    meta = json.loads(_p("records.json").read_text())
    data = _p("records.bin").read_bytes()
    sets9 = []
    for s in meta["sets"]:
        if s["d"] != 9:
            continue
        off = s["offset"] * 12
        n = s["count"]
        arr = np.frombuffer(data[off : off + n * 12], dtype=np.uint8).reshape(n, 12)
        base = bytes.fromhex(s["base"])
        basis = [bytes.fromhex(x) for x in s["basis"]]
        sets9.append({"meta": s, "ct": arr, "base": base, "basis": basis})
    return meta, data, sets9


def recover_matrix_indices(sets9, n_filter: int = 3) -> list[int]:
    """9th-order differentials identify the 12-bit matrix index, not the XOR byte."""
    QINV = qinv_table()
    print(f"[*] {len(sets9)} dim-9 sets, filtering matrices with first {n_filter}")
    cts = [s["ct"] for s in sets9[:n_filter]]
    print("[*] building 4096 inverse matrices")
    invs = [mat_inv_lookup(matrix(idx)) for idx in range(4096)]
    indices = []
    for pos in range(N):
        surviving_idx = set(range(4096))
        for si, ct in enumerate(cts):
            col = ct[:, pos]
            nxt = set()
            for idx in surviving_idx:
                inv = invs[idx]
                v = inv[col]
                acc = np.bitwise_xor.reduce(QINV[v[:, None] ^ inv[None, :]], axis=0)
                if np.any(acc == 0):
                    nxt.add(idx)
            surviving_idx = nxt
            print(f"    pos {pos} after set {si}: {len(surviving_idx)} matrix candidates")
        if len(surviving_idx) != 1:
            for extra in sets9[n_filter:]:
                col = extra["ct"][:, pos]
                nxt = set()
                for idx in surviving_idx:
                    inv = invs[idx]
                    v = inv[col]
                    acc = np.bitwise_xor.reduce(QINV[v[:, None] ^ inv[None, :]], axis=0)
                    if np.any(acc == 0):
                        nxt.add(idx)
                surviving_idx = nxt
                print(f"    pos {pos} extra: {len(surviving_idx)}")
                if len(surviving_idx) <= 1:
                    break
        if len(surviving_idx) != 1:
            raise SystemExit(f"pos {pos} matrix not unique: {surviving_idx}")
        idx = next(iter(surviving_idx))
        indices.append(idx)
        print(f"[+] pos {pos}: matrix={idx}")
    return indices, invs


def recover_t_bytes(indices: list[int], invs: list[np.ndarray], sets9) -> list[int]:
    """Round keys depend only on matrix indices; one PT/CT pair yields t_i."""
    from chall import _g, _permute, _round_key, _apply

    key_wo_t = [(idx << 8) for idx in indices]
    srec = sets9[0]
    pt = pt_of(srec, 0)
    ct = bytes(srec["ct"][0].tolist())
    st = bytes(pt)
    for r in range(3):
        k = _round_key(key_wo_t, r)
        st = bytes(_g(a ^ b) for a, b in zip(st, k))
        st = _permute(st)
    k3 = _round_key(key_wo_t, 3)
    S = bytes(a ^ b for a, b in zip(st, k3))
    ts = []
    for i, idx in enumerate(indices):
        rows = matrix(idx)
        t = ct[i] ^ _apply(rows, _q(S[i]))
        ts.append(t)
        print(f"[+] pos {i}: t={t:02x}")
    return ts


def pt_of(setrec, m: int) -> bytes:
    p = bytearray(setrec["base"])
    for i, vec in enumerate(setrec["basis"]):
        if (m >> i) & 1:
            for j, b in enumerate(vec):
                p[j] ^= b
    return bytes(p)


def verify(key: list[int], sets9) -> None:
    s = sets9[0]
    for m in (0, 1, 7, 511):
        pt = pt_of(s, m)
        ct = bytes(s["ct"][m].tolist())
        enc = encrypt_block(pt, key)
        if enc != ct:
            raise SystemExit(f"verify fail m={m} enc={enc.hex()} ct={ct.hex()}")
    print("[+] encrypt_block matches records")


def main() -> None:
    meta, data, sets9 = load_sets()
    indices, invs = recover_matrix_indices(sets9)
    ts = recover_t_bytes(indices, invs, sets9)
    key = [(idx << 8) | t for idx, t in zip(indices, ts)]
    print("[+] key words:", [f"{x:05x}" for x in key])
    verify(key, sets9)
    sealed = json.loads(_p("sealed.json").read_text())
    pt = open_sealed(sealed, key)
    print("[+] unsealed:", pt)
    hexpart = None
    # flag body: 64 hex + checksum
    import re

    text = pt.decode("utf-8", "replace")
    print("[+] unsealed text:", text)
    m = re.search(r"([0-9a-f]{64})", text)
    if m:
        hexpart = m.group(1)
    else:
        hexpart = pt.hex() if len(pt) == 32 else None
        if hexpart is None:
            # maybe raw 32 bytes
            if len(pt) >= 32:
                hexpart = pt[:32].hex()
    if hexpart is None:
        raise SystemExit("could not find 64 hex chars")
    chk = hashlib.sha256(hexpart.encode()).hexdigest()[:16]
    flag = f"COMPFEST18{{{hexpart}_{chk}}}"
    print("[+] FLAG", flag)
    (_p("flag.txt") if False else HERE / "flag.txt").write_text(flag + "\n")
    print("[+] wrote flag.txt")


if __name__ == "__main__":
    main()
