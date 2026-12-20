#!/usr/bin/env sage -python
import time, re
from pwn import *
from Crypto.Util.number import long_to_bytes
from sage.all import *

delta = RR("0.21")
dmsb  = RR("0.08")
dlsb  = RR("0.08")
bound_check = False
degcd_clean = True

def make_lat(pr, shifts, bounds, order="invlex"):
    if pr.ngens() > 1:
        pr2 = pr.change_ring(ZZ, order=order)
        shifts = [pr2(s) for s in shifts]

    mons = set()
    for s in shifts:
        mons.update(s.monomials())
    mons = sorted(mons)

    l_mat = matrix(ZZ, len(shifts), len(mons))
    for i, s in enumerate(shifts):
        for j, m in enumerate(mons):
            l_mat[i, j] = s.monomial_coefficient(m) * m(*bounds)

    mons = [pr(m) for m in mons]
    return l_mat, mons

def recover_polys(b_mat, f, max_r, mons, bounds, dg=True):
    polys = []
    for r in range(b_mat.nrows()):
        ns = 0
        w  = 0
        p  = 0
        for c, m in enumerate(mons):
            v = b_mat[r, c]
            if v == 0:
                continue
            ns += v*v
            w  += 1
            mb = m(*bounds)
            if mb == 0 or (v % mb) != 0:
                p = 0
                break
            p += v * m // mb

        if p == 0:
            continue

        if bound_check and max_r is not None and ns * max(1, w) >= max_r*max_r:
            continue

        if f is not None and (p % f) == 0:
            p //= f

        if dg and degcd_clean==True:
            for i in range(len(polys)):
                g = gcd(p, polys[i])
                if g != 1 and g.is_constant():
                    p //= g
                    polys[i] //= g

        if p.is_constant():
            continue
        polys.append(p)

    return polys

def find_roots_univar(x, p):
    if p.is_constant():
        return
    for r in p.roots(multiplicities=False):
        if r != 0:
            yield {x: int(r)}

def find_roots_gcd(pr, polys):
    if pr.ngens() != 2:
        return
    x, y = pr.gens()
    for i in range(len(polys)):
        for j in range(i):
            g = gcd(polys[i], polys[j])
            if g.degree() == 1 and g.nvariables() == 2 and g.constant_coefficient() == 0:
                a = int(g.monomial_coefficient(x))
                b = int(g.monomial_coefficient(y))
                yield {x: b,  y: a}
                yield {x: -b, y: a}

def find_roots_var(pr, polys):
    s = Sequence([], pr.change_ring(QQ))
    k = max(1, int(len(polys) * 0.5))
    for i in range(min(k, len(polys))):
        s.append(polys[i])
    ideal_obj = s.ideal()
    if ideal_obj.dimension() == 0:
        for rts in ideal_obj.variety(ring=ZZ):
            yield {k: int(v) for k, v in rts.items()}

def get_roots(pr, polys):
    if pr.ngens() == 1:
        for p in polys:
            yield from find_roots_univar(pr.gen(), p)
    else:
        yield from find_roots_gcd(pr, polys)
        yield from find_roots_var(pr, polys)

class extension_strat:
    def __init__(self, t):
        self.t = t
    def sm(self, f, m):
        xs = f.parent().gens()
        s_set = set()
        for mon in (f ** (m - 1)).monomials():
            for xi, ti in zip(xs, self.t):
                for j in range(ti + 1):
                    s_set.add(mon * xi ** j)
        m_set = set()
        for mon in s_set:
            m_set.update((mon * f).monomials())
        return s_set, m_set

def implicit_mul(f, m, val_w, val_x, strat):
    pr = f.parent()
    xs = pr.gens()

    s_set, m_set = strat.sm(f, m)

    l_degs = [0] * len(xs)
    for mon in s_set:
        for j, xj in enumerate(xs):
            l_degs[j] = max(l_degs[j], mon.degree(xj))

    a0 = int(f.constant_coefficient())
    while gcd(a0, val_w) != 1:
        val_w += 1

    r_mod = val_w
    for j in range(len(val_x)):
        xj_val = int(val_x[j])
        while gcd(a0, xj_val) != 1:
            xj_val += 1
        r_mod *= xj_val ** l_degs[j]
        val_x[j] = xj_val

    f2 = (pow(a0, -1, r_mod) * f % r_mod).change_ring(ZZ)

    shifts = []
    mons = set()
    for mon in s_set:
        g = mon * f2
        for xj, xj_val, lj in zip(xs, val_x, l_degs):
            g *= xj_val ** (lj - mon.degree(xj))
        shifts.append(g)
        mons.add(mon)

    for mon in m_set:
        if mon not in s_set:
            shifts.append(mon * r_mod)
            mons.add(mon)

    l_mat, mons = make_lat(pr, shifts, val_x)
    l_mat = l_mat.LLL()
    polys = recover_polys(l_mat, f, r_mod, mons, val_x, dg=True)

    for r in get_roots(pr, [f] + polys):
        yield tuple(r[xi] for xi in xs)

def _candidates(center, widen):
    out = [center]
    for i in range(1, widen + 1):
        out.append(center + i)
        out.append(center - i)
    seen, res = set(), []
    for v in out:
        if v > 0 and v not in seen:
            seen.add(v)
            res.append(v)
    return res

def attack_kernel(n, e, z1, z2, nbits, dbits, msb_bits, lsb_bits, mparam):
    x, y, z = ZZ["x", "y", "z"].gens()
    dd = z1 * (2 ** (dbits - msb_bits)) + x * (2 ** lsb_bits) + z2

    f = e**2 * dd**2 + e*dd*(y + z - 2) - (y + z - 1) - (n - 1) * y * z

    mid = dbits - msb_bits - lsb_bits
    if mid <= 0:
        return None
    bound_x = 2 ** mid

    delta_val = RR(dbits) / RR(nbits)
    bound_y = int(RR(n) ** (delta_val - RR(1)/2) * e)
    bound_z = bound_y
    bound_w = int(RR(n) ** (2*delta_val) * e**2)

    gamma = 1 - (log(RR(e)) / log(RR(n)))
    eta = gamma - RR(msb_bits)/RR(nbits) - RR(lsb_bits)/RR(nbits)
    if eta <= 0:
        return None

    t = max(int((sqrt(4*eta**2 + 20*eta + 13) - 8*eta - 2) / (3*(2*eta + 1)) * mparam), 0)

    for x0, y0, z0 in implicit_mul(f, mparam, bound_w, [int(bound_x), int(bound_y), int(bound_z)], extension_strat([t, 0, 0])):
        if x0 != 0 and y0 != 0 and z0 != 0:
            return int(x0), int(y0), int(z0)
    return None

def solve_round(n, e, z1, z2, c):
    nbits = int(n.nbits())

    db0  = int(nbits * delta)
    msb0 = int(nbits * dmsb)
    lsb0 = int(nbits * dlsb)

    dbits_list = _candidates(db0, 2)
    msb_list   = _candidates(msb0, 1)
    lsb_list   = _candidates(lsb0, 1)

    for mparam in [2, 3]:
        for dbits in dbits_list:
            for msb_bits in msb_list:
                if msb_bits >= dbits:
                    continue
                for lsb_bits in lsb_list:
                    if msb_bits + lsb_bits >= dbits:
                        continue

                    sol = attack_kernel(n, e, z1, z2, nbits, dbits, msb_bits, lsb_bits, mparam)
                    if sol is None:
                        continue

                    dbar, ka, kb = sol
                    d_leak = z1 * (2 ** (dbits - msb_bits)) + dbar * (2 ** (lsb_bits)) + z2

                    k = gcd(ka, kb)
                    a = ka // k
                    b = kb // k

                    num = e * d_leak - 1
                    den = 2 * a * b * k
                    if num % den != 0:
                        continue
                    g = num // den

                    p = 2 * g * a + 1
                    q = 2 * g * b + 1
                    if p * q != n:
                        continue
                    if not is_prime(p) or not is_prime(q):
                        continue

                    lam = lcm(p - 1, q - 1)
                    dpriv = inverse_mod(e, lam)
                    mval = pow(int(c), int(dpriv), int(n))
                    return int(mval)

line_re = re.compile(rb"^\s*(N|e|z1|z2|c)\s*=\s*([0-9]+)\s*$")

def main():
    context.log_level = "info"
    r = process(["python3", "chall.py"])
    # r = remote("IP_ADDRESS", PORT)

    total_start_time = time.time()

    for i in range(1, 11):
        print(f"[*] Waiting for Round {i}/10 params...")
        output = r.recvuntil(b">> ")

        kv = {}
        for line in output.splitlines():
            m = line_re.match(line.strip())
            if m:
                kv[m.group(1)] = Integer(int(m.group(2)))

        print(f"[*] Params received. Solving Round {i}...")
        
        t0 = time.time()
        m_int = solve_round(kv[b"N"], kv[b"e"], kv[b"z1"], kv[b"z2"], kv[b"c"])
        solve_time = time.time() - t0
        
        print(f"    Solved in {solve_time:.2f}s")
        
        if m_int is None:
            print("[-] Failed to find solution")
            break

        r.sendline(long_to_bytes(m_int))
        response = r.recvline().decode().strip()
        print(f"    Server: {response}")

    total_time = time.time() - total_start_time
    print(f"\n[+] All rounds finished in: {total_time:.2f} seconds")

    final_output = r.recvall().decode().strip()
    print(final_output)

if __name__ == "__main__":
    main()