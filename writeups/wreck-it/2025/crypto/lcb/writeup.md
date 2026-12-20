# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: LCB

- **Category:** Cryptography
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** keii

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```

```

---

### 🔗 Attachment & Files

```
- LCB.rar
```

---

### 🔍 How To Solve

In this challenge we were given a zip file containing quite a lot of files like cipher.py, generator.py and a folder named dist which contains 3 json files: flag.blocks.json, pairs.json and params.json.

So params.json contains perm (64-bit map) and rotations, and pairs.json contains many pairs {pt_hex, ct_hex}, and flag.blocks.json contains flag ciphertext blocks (8 bytes per block) that we want to decrypt.

With pairs.json, just take one pair (or verify several) and calculate k = ct ^ P(pt).

So after I knew the files and their contents, I created the solver. First I took the permute_bits function and made its inverse

```python
def permute_bits(x, perm):
    out = 0
    for i, src in enumerate(perm):
        bit = (x >> (63 - src)) & 1
        out = (out << 1) | bit
    return out

def inverse_permute_bits(x, perm):
    inv = [0]*64
    for i, src in enumerate(perm):
        inv[src] = i
    out = 0
    for src_idx in range(64):
        bit = (x >> (63 - inv[src_idx])) & 1
        out = (out << 1) | bit
    return out
```

So perm is defined as a list of 64 numbers. When we create permute_bits, the output bit at position i is taken from the input bit index perm[i].

Then we load the files first

```python
params = json.load(open('params.json'))
pairs = json.load(open('pairs.json'))
flag_blocks = json.load(open('flag.blocks.json'))['blocks_hex']
perm = params['perm']
```

After that we calculate kcontrib

```python
k_candidates = []
for p in pairs:
    pt = int(p['pt_hex'], 16)
    ct = int(p['ct_hex'], 16)
    k = ct ^ permute_bits(pt, perm)
    k_candidates.append(k)

kcontrib = k_candidates[0]
```

Then we do where we print the flag..

```python
blocks = []
for ct_hex in flag_blocks:
    ct = int(ct_hex, 16)
    pt = inverse_permute_bits(ct ^ kcontrib, perm)
    blocks.append(pt.to_bytes(8, 'big'))

flag = b''.join(blocks).rstrip(b'\x00').decode()
print(flag)
```

And the full code:

```python
def permute_bits(x, perm):
    out = 0
    for i, src in enumerate(perm):
        bit = (x >> (63 - src)) & 1
        out = (out << 1) | bit
    return out

def inverse_permute_bits(x, perm):
    inv = [0]*64
    for i, src in enumerate(perm):
        inv[src] = i
    out = 0
    for src_idx in range(64):
        bit = (x >> (63 - inv[src_idx])) & 1
        out = (out << 1) | bit
    return out

params = json.load(open('params.json'))
pairs = json.load(open('pairs.json'))
flag_blocks = json.load(open('flag.blocks.json'))['blocks_hex']
perm = params['perm']

k_candidates = []
for p in pairs:
    pt = int(p['pt_hex'], 16)
    ct = int(p['ct_hex'], 16)
    k = ct ^ permute_bits(pt, perm)
    k_candidates.append(k)

kcontrib = k_candidates[0]

blocks = []
for ct_hex in flag_blocks:
    ct = int(ct_hex, 16)
    pt = inverse_permute_bits(ct ^ kcontrib, perm)
    blocks.append(pt.to_bytes(8, 'big'))
flag = b''.join(blocks).rstrip(b'\x00').decode()
print(flag)
```

And boom Bingo I got the Flag!!

---

### 🏴 Flag Captured

```
WRECKIT60{linear_lcb_breakable_by_gauss_009effdecba1}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
