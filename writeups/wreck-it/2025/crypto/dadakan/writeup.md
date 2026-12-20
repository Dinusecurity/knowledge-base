# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: dadakan

- **Category:** Cryptography
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** itoid

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
tahu bulat digoreng dadakan
```

---

### 🔗 Attachment & Files

```
- dadakan.zip
```

---

### 🔍 How To Solve

In this challenge we were given a file containing chall.py and its output, and the output content contains several header lines (S, several u32 results of XOR/rotation) and 624 Z[i] values (32-bit)

So I created a script to decode the output:

```python
from pathlib import Path
import sys

def u32(x): return x & 0xFFFFFFFF
def rotl32(x, r): r &= 31; return u32(((x << r) & 0xFFFFFFFF) | (x >> (32 - r)))
def rotr32(x, r): r &= 31; return u32((x >> r) | ((x << (32 - r)) & 0xFFFFFFFF))
def xorshift32(x):
    x ^= (x << 13) & 0xFFFFFFFF
    x ^= (x >> 17)
    x ^= (x << 5) & 0xFFFFFFFF
    return x & 0xFFFFFFFF

STATE_LEN = 624*4
N = 624
A_LCG = 1664525
C_LCG = 1013904223
PHI1 = 0x9E3779B1
MASK1 = 0xA5A5A5A5
PHI2 = 0x5851F42D
MASK2 = 0xC3C3C3C3

def read_outputs(path):
    nums = [int(x.strip()) for x in Path(path).read_text().splitlines() if x.strip()!='']
    S = nums[0]
    k_xor_s = nums[1]
    m_xor_sphi1 = nums[2]
    aperm_xor_rot = nums[3]
    bperm_xor_rot = nums[4]
    Z = nums[5:5+N]
    return S, k_xor_s, m_xor_sphi1, aperm_xor_rot, bperm_xor_rot, Z

def untemper(y):
    y ^= (y >> 18)
    y ^= ((y << 15) & 0xEFC60000)
    res = 0
    for _ in range(5):
        res = y ^ ((res << 7) & 0x9D2C5680)
    y = res & 0xFFFFFFFF
    res = 0
    for _ in range(5):
        res = y ^ (res >> 11)
    return u32(res)

def undo_right_xor_shift(y, shift):
    res = 0
    for _ in range(6):
        res = y ^ (res >> shift)
    return res & 0xFFFFFFFF

def undo_left_xor_shift_and_mask(y, shift, mask):
    res = 0
    for _ in range(6):
        res = y ^ ((res << shift) & mask)
    return res & 0xFFFFFFFF
def inverse_transform(z, K, M, inv_PHI2, inv_PHI1):
    x = z
    x = undo_left_xor_shift_and_mask(x, 11, MASK2)
    x = undo_right_xor_shift(x, 9)
    x = u32(x ^ M)
    x = u32((x * inv_PHI2) & 0xFFFFFFFF)
    x = undo_left_xor_shift_and_mask(x, 13, MASK1)
    x = undo_right_xor_shift(x, 7)
    x = u32(x ^ K)
    x = u32((x * inv_PHI1) & 0xFFFFFFFF)
    return x

def recover_state(outputs_path):
   S, k_xor_s, m_xor_sphi1, aperm_xor_rot, bperm_xor_rot, Z = read_outputs(outputs_path)
    K = u32(k_xor_s ^ S)
    M = u32(m_xor_sphi1 ^ u32(S * PHI1))
    A_perm = u32(aperm_xor_rot ^ rotl32(S,7)) % N
    B_perm = u32(bperm_xor_rot ^ ((S >> 3) | ((S & 7) << 29))) % N
    r = K % N
    Y2 = []
    s = S
    for _ in range(N):
        s = u32(A_LCG * s + C_LCG)
        Y2.append(s)
    Y3 = []
    t = u32(S ^ K)
    for _ in range(N):
        t = xorshift32(t)
        Y3.append(u32((t * 0x9E3779B1) ^ 0xBADC0DED))
    Y1 = []
    for i in range(N):
        add_term = u32((K * i + M) & 0xFFFFFFFF)
        rsh = ((i * (S & 31)) + (Y2[i] & 31)) & 31
        mix = rotr32(Z[i], rsh)
        y1 = u32(mix ^ Y2[i] ^ rotl32(Y3[i], (i ^ S) & 31) ^ add_term)
        Y1.append(y1)
    T = [untemper(y) for y in Y1]
    MOD = 1 << 32
    inv_PHI2 = pow(PHI2, -1, MOD)
    inv_PHI1 = pow(PHI1, -1, MOD)
    words_perm = [inverse_transform(t, K, M, inv_PHI2, inv_PHI1) for t in T]
    perm = [(A_perm * i + B_perm) % N for i in range(N)]
    words_rot = [0]*N
    for i in range(N):
        idx = perm[i]
        words_rot[idx] = words_perm[i]
    if r == 0:
        words = words_rot[:]
    else:
        words = words_rot[-r:] + words_rot[:-r]
    state_bytes = b''.join(w.to_bytes(4, 'big') for w in words)
    return state_bytes

def find_printable(state_bytes, min_len=8):
    res = []
    cur = None
    for i,b in enumerate(state_bytes):
        if 32 <= b < 127:
            if cur is None: cur = i
        else:
            if cur is not None:
                L = i-cur
                if L >= min_len:
                    res.append((cur, L, state_bytes[cur:i].decode('ascii', errors='ignore')))
                cur = None
    if cur is not None:
        i=len(state_bytes)
        L=i-cur
        if L>=min_len:
            res.append((cur,L,state_bytes[cur:i].decode('ascii',errors='ignore')))
    return res

if __name__ == '__main__':
    path = 'outputs.txt'
    state = recover_state(path)
    Path('recovered_state_bytes.bin').write_bytes(state)
    print('Wrote recovered_state_bytes.bin ({} bytes)'.format(len(state)))

```

And I checked the contents of the bin file and found the flag.

<img src="images/dadakan-1.png">

---

### 🏴 Flag Captured

```
WRECKIT60{this_is_a_super_long_ctf_flag_constructed_for_testing_state_embedding_and_solver_robustness__it_contains_letters_numbers_and_underscores_to_keep_parsing_simple_and_reliable__remember_that_the_best_attacks_start_with_clean_models_and_precise_inversions__keep_hacking_friend_h4h4_1t01d_1s_h3r3_t0_m4k3_y0ur_d4y_b3tt3r_h4h4h4h4h4h4h4h4h4h4h4_:p}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
