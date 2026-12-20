#!/usr/bin/env python3
"""Generate/check the Kannan embedding used to recover the ternary state."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = b"NACREVAULT/V3"


def load():
    J = json.loads((ROOT / "transcript.json").read_text())
    R = bytes.fromhex((ROOT / "sample.hex").read_text())
    n, p, q, E = J["n"], J["p"], J["q"], J["e"]
    seed, salt = R[:32], R[32:48]
    B = [int.from_bytes(R[i:i + 2], "little") for i in range(48, len(R), 2)]
    raw = hashlib.shake_256(D + b"/ring/" + seed).digest(4 * n)
    a = [int.from_bytes(raw[4*i:4*i+4], "little") % q for i in range(n)]
    return J, n, p, q, E, salt, B, a


def coeff_matrix(n, a):
    # Exact (not reduced modulo q) coefficient matrix used by chall.product.
    return [[a[(i-j) % n] if i-j >= 0 else -a[(i-j) % n]
             for j in range(n)] for i in range(n)]


def rref_mod(a, p):
    """RREF over GF(p), also applying operations to an identity matrix."""
    a = [[x % p for x in row] for row in a]
    nr, nc = len(a), len(a[0])
    aug = [row + [int(i == j) for j in range(nr)] for i, row in enumerate(a)]
    pivots=[]
    r=0
    for c in range(nc):
        k=next((k for k in range(r,nr) if aug[k][c] % p),None)
        if k is None: continue
        aug[r],aug[k]=aug[k],aug[r]
        z=pow(aug[r][c],-1,p)
        aug[r]=[(z*x)%p for x in aug[r]]
        for k in range(nr):
            if k != r and aug[k][c] % p:
                z=aug[k][c]
                aug[k]=[(x-z*y)%p for x,y in zip(aug[k],aug[r])]
        pivots.append(c); r+=1
        if r == nr: break
    return [row[:nc] for row in aug], [row[nc:] for row in aug], pivots


def kernel_and_particular(M, u, p):
    """Return pivot-first coordinates, a triangular row basis of ker(M mod p), and s0."""
    rr, ops, piv = rref_mod(M,p)
    assert len(piv) == len(M)
    free=[j for j in range(len(M[0])) if j not in set(piv)]
    perm=piv+free
    rank=len(piv); n=len(perm)
    # In RREF, the pivot columns are I.  Apply the same row operations to u.
    up=[sum(ops[i][j]*u[j] for j in range(rank))%p for i in range(rank)]
    K=[]
    for i in range(rank):
        v=[0]*n; v[i]=p; K.append(v)
    for jj,j in enumerate(free):
        v=[0]*n
        for i in range(rank): v[i]=(-rr[i][j])%p
        v[rank+jj]=1
        K.append(v)
    s0=up+[0]*(n-rank)
    return perm,K,s0


def write_fplll(path, W=25, C=1000, T=1):
    J, n, p, q, E, salt, B, a = load()
    A = coeff_matrix(n, a)
    m = len(J["M"])
    d = 2*n + m + 1
    rows = []
    # q Z^n in the error/output coordinates.
    for i in range(n):
        row = [0] * d
        row[i] = q
        rows.append(row)
    # Selecting these rows with coefficients s_j gives (A*s, W*s, C*M*s, 0).
    for j in range(n):
        row = [A[i][j] for i in range(n)] + [0] * (n + m + 1)
        row[n+j] = W
        for r in range(m):
            row[2*n+r] = C * J["M"][r][j]
        rows.append(row)
    # Mod-p syndrome correction rows.
    for r in range(m):
        row = [0] * d
        row[2*n+r] = C*p
        rows.append(row)
    # Affine target. A valid combination is (A*s-B mod q, W*s, 0, T).
    row = [-x for x in B] + [0] * n + [-C*x for x in J["u"]] + [T]
    rows.append(row)
    assert len(rows) == d and all(len(x) == d for x in rows)
    with open(path, "w") as f:
        f.write("[")
        for i, row in enumerate(rows):
            f.write(("[" if i == 0 else "\n[") + " ".join(map(str, row)) + "]")
        f.write("]\n")
    print(f"wrote {d}x{d} basis to {path}")


def write_fplll_kernel(path, W=25, T=1):
    """Smaller embedding after eliminating the mod-p equations exactly."""
    J,n,p,q,E,salt,B,a=load()
    A=coeff_matrix(n,a)
    cen=lambda x: (x%q)-q if (x%q)>q//2 else x%q
    perm,K,s0p=kernel_and_particular(J["M"],J["u"],p)
    d=2*n+1
    rows=[]
    for i in range(n):
        row=[0]*d; row[i]=q; rows.append(row)
    for kp in K:
        ko=[0]*n
        for pi,oi in enumerate(perm): ko[oi]=kp[pi]
        # qI rows let us choose centered representatives; doing so up front is
        # important for the reducer (the raw products can be about 20 bits).
        row=[cen(sum(A[i][j]*ko[j] for j in range(n))) for i in range(n)]
        row += [W*x for x in kp] + [0]
        rows.append(row)
    s0=[0]*n
    for pi,oi in enumerate(perm): s0[oi]=s0p[pi]
    row=[cen(sum(A[i][j]*s0[j] for j in range(n))-B[i]) for i in range(n)]
    row += [W*x for x in s0p] + [T]
    rows.append(row)
    assert len(rows)==d and all(len(row)==d for row in rows)
    with open(path,"w") as f:
        f.write("[")
        for i,row in enumerate(rows):
            f.write(("[" if i==0 else "\n[")+" ".join(map(str,row))+"]")
        f.write("]\n")
    print(f"wrote kernel-eliminated {d}x{d} basis to {path}")


def product(a, s, q):
    n = len(s)
    out=[]
    for i in range(n):
        t=sum((a[(i-j)%n] if i-j >= 0 else -a[(i-j)%n])*s[j] for j in range(n))
        out.append(t % q)
    return out


def verify_and_flag(s):
    J, n, p, q, E, salt, B, a = load()
    if len(s) != n or any(x not in (-1,0,1) for x in s): return None
    if any(sum(x*y for x,y in zip(row,s)) % p != u for row,u in zip(J["M"],J["u"])):
        return None
    z=product(a,s,q)
    cen=lambda x: (x%q)-q if (x%q)>q//2 else x%q
    errs=[cen(y-x) for x,y in zip(z,B)]
    if max(map(abs,errs)) > E: return None
    raw=bytes(x+1 for x in s)
    h=hashlib.sha256(D+b"/flag/"+salt+raw).hexdigest()
    return h, errs


def read_fplll(path):
    # The format is just a bracketed whitespace-separated integer matrix.
    import re
    return [[int(x) for x in re.findall(r"-?\d+", line)]
            for line in Path(path).read_text().splitlines() if line.lstrip().startswith("[")]


def scan(path, W=25, T=1):
    mat=read_fplll(path)
    J,n,p,q,E,salt,B,a=load()
    hits=0
    for ri,row in enumerate(mat):
        if len(row) != 2*n+len(J["M"])+1: continue
        if abs(row[-1]) != T: continue
        sign=1 if row[-1] == T else -1
        if any(row[2*n+r] for r in range(len(J["M"]))): continue
        if any((sign*row[n+j]) % W for j in range(n)): continue
        s=[sign*row[n+j]//W for j in range(n)]
        result=verify_and_flag(s)
        if result:
            h,errs=result
            print("HIT row",ri)
            print("s =",repr(s))
            print("error range/norm2",min(errs),max(errs),sum(x*x for x in errs))
            print(f"COMPFEST18{{{h}}}")
            hits+=1
    print("scanned",len(mat),"rows; hits",hits)


def scan_kernel(path,W=25,T=1):
    mat=read_fplll(path)
    J,n,p,q,E,salt,B,a=load()
    perm,K,s0p=kernel_and_particular(J["M"],J["u"],p)
    hits=0
    for ri,row in enumerate(mat):
        if len(row)!=2*n+1 or abs(row[-1])!=T: continue
        sign=1 if row[-1]==T else -1
        if any((sign*row[n+j])%W for j in range(n)): continue
        sp=[sign*row[n+j]//W for j in range(n)]
        s=[0]*n
        for pi,oi in enumerate(perm): s[oi]=sp[pi]
        result=verify_and_flag(s)
        if result:
            h,errs=result
            print("HIT row",ri)
            print("s =",repr(s))
            print("error range/norm2",min(errs),max(errs),sum(x*x for x in errs))
            print(f"COMPFEST18{{{h}}}")
            hits+=1
    print("scanned",len(mat),"rows; hits",hits)


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    sub=ap.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("gen"); g.add_argument("output"); g.add_argument("--W",type=int,default=25); g.add_argument("--C",type=int,default=1000); g.add_argument("--T",type=int,default=1)
    s=sub.add_parser("scan"); s.add_argument("input"); s.add_argument("--W",type=int,default=25); s.add_argument("--T",type=int,default=1)
    g2=sub.add_parser("gen-kernel"); g2.add_argument("output"); g2.add_argument("--W",type=int,default=25); g2.add_argument("--T",type=int,default=1)
    s2=sub.add_parser("scan-kernel"); s2.add_argument("input"); s2.add_argument("--W",type=int,default=25); s2.add_argument("--T",type=int,default=1)
    a=ap.parse_args()
    if a.cmd == "gen": write_fplll(a.output,a.W,a.C,a.T)
    elif a.cmd == "scan": scan(a.input,a.W,a.T)
    elif a.cmd == "gen-kernel": write_fplll_kernel(a.output,a.W,a.T)
    else: scan_kernel(a.input,a.W,a.T)
