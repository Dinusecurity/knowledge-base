# The 67th Line

**Category:** Cryptography · **Points:** 100 · **Solves at capture:** 141 · **Flag:** `COMPFEST18{5e9e8bf77207eca9c6906e80a57aa0e426f18ab8825a7b0f656cfa5d888a81c9_aefbd0dc566889bb}`

---

## Challenge Description

> Old notes, short lines, and one sealed gate.
> Start from: @kuliah67.archive
>
> Flag format: `COMPFEST18{64 lowercase hexadecimal characters + _ + sha256(that 64 lowercase hexadecimal characters)[:16]}`

No files attached on CTFd — just a handle and a flag format. The whole challenge is a scavenger hunt that ends in a custom SPN (Substitution-Permutation Network) cipher.

---

## Initial Analysis

The handle `@kuliah67.archive` has a dot in it. That rules out X/Twitter (dots aren't allowed in handles there) and GitHub. Bluesky, Telegram, and Internet Archive were dead ends too. The right platform is **Instagram** — the dot is legal there.

The account is public: a small archive of "lecture notes," 4 posts, Indonesian bio that roughly translates to "archive of lecture scribbles, random photos, and notes that sometimes don't finish." Three of the four posts are the payload; the oldest one (a Bali vacation photo) is a decoy.

The three note posts each contain exactly 35 lines of English text. Every line starts with one of two words: **Old** or something beginning with **B** (Books, Beneath, Broken, Only, Between, Before, Beyond — wait, "Only" starts with O too). After a moment's hesitation: the actual binary distinction is `Old` vs. *any word starting with B*. First letters `O` and `B`. Two symbols. Five-letter groups. That's Baconian cipher.

The hashtags confirm the direction: `#Boston #BackBay #Line67 #OldNotes #Archive`.

---

## The Vulnerability / Core Concept

### Part 1 — Baconian Cipher with Extended Alphabet

The classical 24-letter Bacon cipher maps A–X to 5-bit patterns `aaaaa`–`bbaaa`. The 26-letter variant extends to Z (`bbaab`). Three posts × 35 lines = 105 lines = 21 five-bit groups, encoding a message across the posts in chronological order.

Decoding `O = b` (think "Old" is the "b" symbol) and `B = a`:

- Post 1 (2026-07-17): `RISTEK` + an extra group `bbaba`
- Post 2 (2026-07-25 14:24): `LINK` + an extra group `bbabb`
- Post 3 (2026-07-25 14:28): `ASTERGATE`

The caption of one post hints: *"Old alphabets are not always the end of the notation. Beyond Z, two marks still belong to the archive."* The 26-letter Bacon table ends at `bbaab` = Z. The next two unused codes:

| Code    | Assigned meaning |
|---------|-----------------|
| `bbaba` | `.`             |
| `bbabb` | `/`             |

Full message: **`ristek.link/astergate`**

`ristek.link` is Fasilkom UI's URL shortener. It 307-redirects to a Google Drive folder named `astergate` containing `Archive.zip`.

### Part 2 — 96-bit SPN Key Recovery via Higher-Order Differentials

`Archive.zip` contains:

- `chall.py` — the cipher implementation
- `records.json` + `records.bin` — 33,536 plaintext/ciphertext pairs organised into affine subspaces
- `sealed.json` — an HMAC-authenticated encrypted blob holding the flag material

**The cipher (`encrypt_block`):**

- Block: 12 bytes (96 bits)
- Key: 12 words of 20 bits each, split as `(12-bit matrix index) << 8 | 8-bit XOR`
- 3 rounds of: XOR round key → byte-wise S-box `_g` → bit permutation `(29i+17) mod 96`
- Final XOR with round key 3
- Output layer: per byte, apply an invertible 8×8 GF(2) matrix `M_i` (derived from the 12-bit index via SHA-256) to `_q(s[i])`, then XOR the low 8 key bits

The round keys depend **only on the 12-bit indices**, not on the 8-bit XOR bytes. That separation is the weakness.

**Why higher-order differentials work here:**

`_g` is an 8-bit function built from a 4-bit Feistel step `_f`, which is algebraic degree 2. Three applications of `_g` keep the algebraic degree bounded — specifically, composing degree-2 functions three times gives algebraic degree at most 8 over the input bits.

A **higher-order differential** (or iterated differential) exploits this: if you XOR together the outputs of a degree-`d` function over a full affine subspace of dimension `d+1`, you always get zero. Here, dimension-9 affine subspaces of plaintexts produce a zero XOR on the pre-output state `S` (after the last ARK, before the `M_i`/`_q`/XOR layer).

`records.json` gives us those affine subspaces: each `set` with `"d": 9` has a `base` and 9 `basis` vectors, and `2^9 = 512` corresponding ciphertexts in `records.bin`.

**Recovery in two phases:**

1. **Recover the 12-bit matrix index for each byte position.** The output layer applies `M_i` and then XORs `t_i` (the 8-bit key byte). The XOR-of-512 distinguisher annihilates `t_i` (XOR of any constant over a full subspace is 0), but it constrains `M_i`: only the correct inverse matrix produces a zero XOR on the reconstructed `_q`-inverse values. We try all 4096 candidate matrices per position and keep the ones that pass across multiple dim-9 sets.

2. **Recover the 8-bit XOR byte `t_i`.** Once the matrix indices are known, all round keys are determined. We encrypt one known plaintext forward to `S`, then:

   ```
   t_i = c[i] XOR M_i(_q(S[i]))
   ```

   Direct algebraic recovery — no search needed.

---

## Exploitation

### Step 1 — Invert the output layer lookup tables

```python
def qinv_table() -> np.ndarray:
    t = np.zeros(256, dtype=np.uint8)
    for x in range(256):
        t[_q(x)] = x          # _q is bijective, so this is exact
    return t

def mat_inv_lookup(rows: list[int]) -> np.ndarray:
    fwd = np.zeros(256, dtype=np.uint8)
    for x in range(256):
        y = 0
        for i in range(8):
            y |= ((rows[i] & x).bit_count() & 1) << i
        fwd[x] = y
    inv = np.zeros(256, dtype=np.uint8)
    inv[fwd] = np.arange(256, dtype=np.uint8)   # invert by index assignment
    return inv
```

We precompute inverse lookup tables for all 4096 candidate matrices once, up front.

### Step 2 — Filter matrix indices using the dim-9 zero XOR distinguisher

```python
for pos in range(N):
    surviving_idx = set(range(4096))
    for ct in cts:                         # each dim-9 set gives 512 ciphertexts
        col = ct[:, pos]                   # byte position across 512 texts
        nxt = set()
        for idx in surviving_idx:
            inv = invs[idx]
            v = inv[col]                   # apply candidate inverse matrix
            # XOR all 512 _q-inverted values — must be zero for correct matrix
            acc = np.bitwise_xor.reduce(QINV[v[:, None] ^ inv[None, :]], axis=0)
            if np.any(acc == 0):
                nxt.add(idx)
        surviving_idx = nxt
```

After 2–3 dim-9 sets, typically one candidate survives per position. Additional sets break any remaining ties.

### Step 3 — Recover the 8-bit XOR bytes from one known plaintext/ciphertext pair

```python
key_wo_t = [(idx << 8) for idx in indices]   # build partial key (t=0)
# run one PT through the full SPN (round keys are fully determined)
st = bytes(pt)
for r in range(3):
    k = _round_key(key_wo_t, r)
    st = bytes(_g(a ^ b) for a, b in zip(st, k))
    st = _permute(st)
k3 = _round_key(key_wo_t, 3)
S = bytes(a ^ b for a, b in zip(st, k3))     # pre-output state

for i, idx in enumerate(indices):
    rows = matrix(idx)
    t = ct[i] ^ _apply(rows, _q(S[i]))        # one equation, one unknown
    ts.append(t)
```

### Step 4 — Assemble the key, verify, and unseal

```python
key = [(idx << 8) | t for idx, t in zip(indices, ts)]
# Verify against a few known records:
verify(key, sets9)
# Open the sealed blob:
sealed = json.loads(Path("sealed.json").read_text())
pt = open_sealed(sealed, key)
```

`open_sealed` checks an HMAC-SHA256 tag, then decrypts with an HMAC-SHA256 keystream — so if the key is wrong by even one bit, you get an authentication error instead of garbage output. That makes the verification step trivial.

### Step 5 — Build the flag

The 32 unsealed bytes are the raw 64-hex-char payload. The flag format appends a truncated SHA-256 checksum:

```python
hexpart = pt.hex()           # 64 lowercase hex characters
chk = hashlib.sha256(hexpart.encode()).hexdigest()[:16]
flag = f"COMPFEST18{{{hexpart}_{chk}}}"
```

Full solve in `solve.py`. Run it with `chall.py`, `records.json`, `records.bin`, and `sealed.json` in the same directory.

---

## Key Commands / Payloads

```bash
# Decode the Bacon cipher (conceptual — done by hand/script)
# O = b, B = a, grouped into 5-bit blocks across post captions

# Follow the shortlink planted in the profile (resolves to a Google Drive folder
# hosting the sealed records archive)
curl -sI https://ristek.link/astergate | grep -i location
# → https://drive.google.com/drive/folders/<REDACTED>  (the challenge archive)

# Run the solve
python3 solve.py
# [*] 74 sets loaded, 8 dim-9 sets
# [*] building 4096 inverse matrices
# [+] pos 0: matrix=3374
# [+] pos 1: matrix=3054
# ...
# [+] key words: ['32e8d', 'bee50', 'c0187', '9ae40', '55edd', 'f8201', 'efc0a', '4764a', '29817', 'd0466', 'b5803', 'caded']
# [+] encrypt_block matches records
# [+] unsealed: b'5e9e8bf77207eca9c6906e80a57aa0e426f18ab8825a7b0f656cfa5d888a81c9'
# [+] FLAG COMPFEST18{5e9e8bf77207eca9c6906e80a57aa0e426f18ab8825a7b0f656cfa5d888a81c9_aefbd0dc566889bb}
```

---

## Flag

```
COMPFEST18{5e9e8bf77207eca9c6906e80a57aa0e426f18ab8825a7b0f656cfa5d888a81c9_aefbd0dc566889bb}
```

---

## Key Takeaways

- **OSINT-to-crypto pipelines are a real genre.** The recon step (finding the handle, platform-hopping, decoding the message) is as much the challenge as the crypto. Don't skip it assuming someone else will find the files.

- **Baconian cipher with extended alphabet.** The standard 24-letter and 26-letter tables are common knowledge, but challenges can legitimately extend further by defining what comes after `bbaab`. Always read the caption hints — they will tell you.

- **Higher-order differentials on bounded-degree ciphers.** If a cipher's algebraic degree over its inputs is `d`, an affine subspace of dimension `d+1` forces the XOR of all outputs to zero. Here degree ≤ 8, so dim-9 sets are the attack target. This is a well-documented technique — see the original Knudsen (1994) paper on higher-order differentials and the work on cube attacks for the practical tooling side.

- **The key split matters.** The cipher uses a 20-bit key word per byte position, but only the top 12 bits determine the round keys and output matrix. The bottom 8 bits only appear in a final XOR. This split means the expensive part (recovering the matrix index, 4096 candidates) and the cheap part (recovering the XOR byte, 1 equation) can be handled independently. If the full 20 bits had been mixed into the round key derivation, this attack would not have worked.

- **HMAC authentication as a built-in oracle.** The sealed blob uses `hmac.compare_digest` before decryption. A wrong key raises `ValueError('authentication')` immediately — no ambiguous garbage output. In a challenge context that's actually helpful: the moment you have the correct key, you know.
