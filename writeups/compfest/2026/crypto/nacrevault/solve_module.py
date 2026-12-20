#!/usr/bin/env python3
"""Module-SIS/NTRU-style homogeneous embedding with all rotated solutions."""
import argparse
from solve_lattice import load, coeff_matrix, read_fplll, verify_and_flag

J,n,p,q,E,salt,B,a=load()
A=coeff_matrix(n,a)
BM=coeff_matrix(n,B)
W=25; T=280
cen=lambda x:(x%q)-q if (x%q)>q//2 else x%q

def gen(path):
    d=3*n;rows=[]
    for i in range(n):
        row=[0]*d;row[i]=q;rows.append(row)
    for j in range(n):
        rows.append([cen(A[i][j]) for i in range(n)]+[W*int(i==j) for i in range(n)]+[0]*n)
    for j in range(n):
        rows.append([cen(-BM[i][j]) for i in range(n)]+[0]*n+[T*int(i==j) for i in range(n)])
    with open(path,'w') as f:
        f.write('[')
        for i,row in enumerate(rows):
            f.write(('[' if i==0 else '\n[')+' '.join(map(str,row))+']')
        f.write(']\n')
    print('wrote',d,'x',d,path)

def inverse_rotation(sp,k,sgn):
    # product(x^k, s) is a left shift with negacyclic sign at the wrap.
    out=[0]*n
    for j,x in enumerate(sp):
        # output position j came from original index (j-k) mod n, with a minus
        # exactly when the monomial multiplication wrapped past x^n.
        oi=(j-k)%n
        wrap=(oi+k)>=n
        out[oi]=sgn*x*(-1 if wrap else 1)
    return out

def scan(path):
    mat=read_fplll(path);hits=0
    for ri,row in enumerate(mat):
        if len(row)!=3*n:continue
        if any(x%W for x in row[n:2*n]) or any(x%T for x in row[2*n:]):continue
        sp=[x//W for x in row[n:2*n]]
        tp=[x//T for x in row[2*n:]]
        nz=[i for i,x in enumerate(tp) if x]
        if len(nz)!=1 or abs(tp[nz[0]])!=1:continue
        s=inverse_rotation(sp,nz[0],tp[nz[0]])
        res=verify_and_flag(s)
        if res:
            print('HIT row',ri,'rotation',nz[0],res)
            print('s =',repr(s));hits+=1
    print('scanned',len(mat),'hits',hits)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cmd',choices=['gen','scan']);ap.add_argument('path');z=ap.parse_args()
    gen(z.path) if z.cmd=='gen' else scan(z.path)
