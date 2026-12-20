# NacreVault

**Category:** Cryptography · **Points:** 500 · **Solves at capture:** 0 · **Flag:** `COMPFEST18{8a91b563b23f57ec95e54fa68c6ccd4916d969b4ee2520760d9b6627a10995f3_cfe08231e7110514}`

## Challenge Description

> A ternary state was used to seal the vault. Recover it from the attached transcript.
> Flag format: `COMPFEST18{64 lowercase hex + _ + sha256(that 64 hex)[:16]}`

We're handed `transcript.json` and `sample.hex`. No server, no oracle — pure offline cryptanalysis.

## Initial Analysis

The challenge file is `chall.py`. Reading it tells us the full picture:

```
N = 192   # secret length (number of trits)
P = 17    # small modulus for side equations
Q = 4093  # large modulus for the noisy polynomial sample
E = 35    # error bound
```

The **hidden state** is a vector `s` of length 192 where every entry is in `{-1, 0, 1}` — that's what "ternary" means. The challenge calls it a trit (ternary digit), analogous to a bit in binary.

Two pieces of information are given in the transcript:

1. **A noisy polynomial product.** The ring element `a` is derived deterministically from a public seed, then the challenger computes `B = a * s + error` inside the polynomial ring `Z_Q[x] / (x^192 + 1)`. The error coefficients are each bounded by `E = 35`. We observe `B` but not `s` or the error.

2. **48 linear equations modulo 17.** A matrix `M` and target vector `u` satisfy `M * s ≡ u (mod 17)`. These give us some information about `s` but nowhere near enough on their own to fix it.

The `verify()` function in `chall.py` is the specification — our recovered state must satisfy both conditions simultaneously. The brute-force search space is `3^192 ≈ 2^304`, which is not happening.

### What kind of problem is this?

The noisy polynomial equation `B ≈ a * s (mod Q)` is a variant of the **Ring Learning With Errors (Ring-LWE)** problem — a hard lattice problem that underpins many post-quantum cryptosystems. The "trick" in a CTF context is that the challenge author usually builds in a structural weakness. Let's find it.

## The Vulnerability / Core Concept

### Step 1: The polynomial modulus factors

The ring modulus is `x^192 + 1`. This is not irreducible — it factors over the integers as:

```
x^192 + 1 = (x^64 + 1)(x^128 - x^64 + 1)
```

The factor `x^64 + 1` is the useful one. Any computation done in `Z_Q[x] / (x^192 + 1)` can be projected down into the smaller ring `Z_Q[x] / (x^64 + 1)` by reducing modulo `x^64 + 1`. Ring homomorphisms preserve addition and multiplication, so the equation stays valid after projection.

### Step 2: Compressing 192 coefficients into 64

Write the secret polynomial with its three 64-coefficient blocks:

```
s(x) = s0(x) + x^64 * s1(x) + x^128 * s2(x)
```

In `Z_Q[x] / (x^64 + 1)`, we have `x^64 = -1` and therefore `x^128 = 1`. Reducing mod `x^64 + 1`:

```
t(x) = s0(x) - s1(x) + s2(x)
```

Coefficient by coefficient, for `0 <= i < 64`:

```
t_i = s_i - s_{i+64} + s_{i+128}
```

Each of the three `s` values is ternary, so `t_i` is an integer in `[-3, 3]`. That's a small range. The projected 192-dim noisy equation becomes a 64-dim noisy equation:

```
B' = a' * t + e'    (in Z_Q[x] / (x^64 + 1))
```

where `a'` and `B'` are the same projection of `a` and `B`, and the projected error satisfies `|e'_i| <= 3 * 35 = 105`.

We just turned a 192-dimensional ternary problem into a 64-dimensional problem with small (bounded by 3) integer coefficients.

### Step 3: Lattice attack — Kannan embedding

We need to find a short integer vector `t` such that:

```
A' * t ≡ B' (mod Q)
```

where `A'` is the 64×64 negacyclic multiplication matrix of `a'` in `Z_Q[x] / (x^64 + 1)`, and the residual must be small (bounded by 105).

This is a **Closest Vector Problem (CVP)** instance — find the lattice vector `A' * t (mod Q)` closest to `B'`. We convert it to a **Shortest Vector Problem (SVP)** via the **Kannan embedding**: add a row for the target `B'` and augment the lattice so the planted short vector encodes both the solution and the error.

The embedding has dimension `64 + 64 + 1 = 129`:

```
[ Q * I_64    0          0  ]   <- q-multiples cancel unwanted a'*t components
[ A'          W * I_64   0  ]   <- selecting column j adds a'_j to error, W*e_j to secret
[ -B'         0          T  ]   <- the affine shift; our target row
```

The weighting factor `W = 25` balances the magnitudes of the error block (up to ~105) and the secret block (up to 3, scaled by W to ~75). A valid state `t` produces the row:

```
(A'*t - B' mod Q,   W*t,   T)
```

The first block is the small projected error, the second is the small scaled secret. This combination is much shorter than a random lattice vector, so a lattice reducer will find it.

### Step 4: Sieving to find it

LLL and BKZ with small block sizes get us close but the dimension-129 basis needs stronger reduction. We use **G6K** (the General Sieve Kernel), a lattice sieve that can find short vectors in dimensions where BKZ starts to struggle. Running a `workout` pump with `goal_r0 = 300000` succeeds in finding the planted vector.

### Step 5: Lifting 64 values back to 192 trits

After the lattice gives us `t_i = s_i - s_{i+64} + s_{i+128}` for each `i`, we need to recover the original 192 trits. Each equation constrains three ternary variables. The number of solutions per equation is small (at most a handful), so we're down from `3^192` to something tractable.

The 48 mod-17 equations finish the job. There's a subtlety: `M` looks dense, but row-reducing it over `GF(17)` (reduced row echelon form, RREF) reveals that every resulting row has exactly **seven** nonzero entries. The author hid a sparse constraint system behind row mixing. Each sparse row over 7 trits has at most `3^7 = 2187` possible assignments — easy to enumerate and filter.

We encode everything in **OR-Tools CP-SAT**, a constraint satisfaction solver, combining the 64 projection equations and the 48 sparse mod-17 equations. It solves almost instantly.

## Exploitation

### Phase 1: Build the lattice basis

`solve_lattice.py` handles all of this. Generate the fplll-format basis:

```bash
python3 solve_lattice.py gen basis.txt --W 25 --T 1
```

This writes a `(2*192 + 48 + 1) x (2*192 + 48 + 1)` = 433-dimensional basis covering the full problem (errors, secret, and the mod-17 equations all in one embedding). Alternatively, the kernel-eliminated variant is smaller:

```bash
python3 solve_lattice.py gen-kernel basis_kernel.txt --W 25 --T 1
```

The kernel mode uses RREF to eliminate the 48 mod-17 equations exactly beforehand, producing a smaller basis. The primary solve used the projected ring variant described in the writeup (64+64+1 = 129 dimensions) reduced separately first.

Key snippet from `solve_lattice.py` — the negacyclic coefficient matrix used in the embedding:

```python
def coeff_matrix(n, a):
    return [[a[(i-j) % n] if i-j >= 0 else -a[(i-j) % n]
             for j in range(n)] for i in range(n)]
```

This exactly mirrors the `product()` function in `chall.py`: positive wrap-around indices use `a[k % n]` normally; negative wrap-around gets a minus sign, reflecting multiplication in `Z[x] / (x^n + 1)`.

### Phase 2: Reduce with LLL, BKZ, then G6K

Run fplll on the generated basis:

```bash
fplll -a lll basis.txt > reduced_lll.txt
fplll -a bkz -b 30 reduced_lll.txt > reduced_bkz.txt
```

Then run the G6K sieve (requires the `g6k` Python package, best done on a machine with plenty of RAM):

```python
from fpylll import IntegerMatrix, LLL, BKZ
from g6k import Siever
from g6k.algorithms.workout import workout
from fpylll.tools.bkz_stats import dummy_tracer

basis = IntegerMatrix.from_file("basis_kernel.txt")
LLL.reduction(basis)
BKZ.reduction(basis, BKZ.Param(block_size=30, max_loops=8, flags=BKZ.AUTO_ABORT))

g6k = Siever(basis)
workout(
    g6k, dummy_tracer, 0, basis.nrows,
    dim4free_min=30, dim4free_dec=2,
    start_n=50, goal_r0=300000, verbose=True,
    pump_params={"down_sieve": False, "saturation_error": "weaken"},
)
```

`workout` progressively increases the sieving dimension until the shortest vector meets the `goal_r0` Gram-Schmidt norm bound. When it does, the planted short vector — encoding our projected secret — is in the reduced basis.

### Phase 3: Scan the reduced basis for the solution

```bash
python3 solve_lattice.py scan reduced_bkz.txt --W 25 --T 1
```

The `scan` function looks for rows where:
- The last entry is `±T` (the affine marker)
- The mod-17 block (entries `2n` through `2n+m`) is all zero
- The secret block (entries `n` through `2n`) is divisible by `W`

If a row passes all three checks, extract `s = [row[n+j] // W for j in range(n)]` and call `verify_and_flag()`.

For the kernel variant:

```bash
python3 solve_lattice.py scan-kernel reduced_kernel.txt --W 25 --T 1
```

### Phase 4: Alternative — Module embedding (solve_module.py)

`solve_module.py` takes a different approach inspired by Module-SIS/NTRU lattices. Instead of a Kannan affine embedding, it builds a homogeneous `3n × 3n` basis that contains all negacyclic rotations of valid solutions simultaneously. Each short vector in this lattice corresponds to a rotation of the secret; `inverse_rotation()` undoes the rotation to recover the original `s`.

```bash
python3 solve_module.py gen module_basis.txt
# reduce with fplll/G6K...
python3 solve_module.py scan reduced_module.txt
```

This variant is conceptually cleaner (no affine target row) but the `3n = 576` dimension requires more aggressive sieving.

### Phase 5: Lift to 192 trits and derive the flag

Once the lattice gives us the 64 projected values `t`, the CP-SAT step in the writeup (using `solve_module.py`'s companion logic or a standalone script) recovers the full 192-trit state. For brevity, the core constraint setup:

```python
from ortools.sat.python import cp_model
from itertools import product as iterproduct

model = cp_model.CpModel()
s = [model.NewIntVar(-1, 1, f"s{i}") for i in range(192)]

# 64 projection constraints
for i in range(64):
    model.Add(s[i] - s[i + 64] + s[i + 128] == t[i])

# 48 sparse mod-17 constraints (after RREF, each row has 7 nonzero entries)
for row, target in zip(rr, transformed_u):
    positions = [j for j, x in enumerate(row) if x]
    allowed = [
        vals for vals in iterproduct((-1, 0, 1), repeat=7)
        if sum(row[j] * v for j, v in zip(positions, vals)) % 17 == target
    ]
    model.AddAllowedAssignments([s[j] for j in positions], allowed)

solver = cp_model.CpSolver()
solver.parameters.num_search_workers = 20
solver.Solve(model)
state = [solver.Value(x) for x in s]
```

With `state` in hand, the flag derivation matches `chall.py` exactly:

```python
from hashlib import sha256
raw = bytes(x + 1 for x in state)
h = sha256(b"NACREVAULT/V3" + b"/flag/" + salt + raw).hexdigest()
suffix = sha256(h.encode()).hexdigest()[:16]
flag = f"COMPFEST18{{{h}_{suffix}}}"
```

## Key Commands / Payloads

```bash
# Generate the Kannan-embedding basis (full system, 433 dimensions)
python3 solve_lattice.py gen basis.txt --W 25 --C 1000 --T 1

# Generate the kernel-eliminated basis (smaller, preferred)
python3 solve_lattice.py gen-kernel basis_kernel.txt --W 25 --T 1

# LLL + BKZ preconditioning via fplll
fplll -a lll basis_kernel.txt > reduced_lll.txt
fplll -a bkz -b 30 reduced_lll.txt > reduced_bkz.txt

# Scan reduced basis for the planted short vector
python3 solve_lattice.py scan-kernel reduced_bkz.txt --W 25 --T 1

# Module-SIS homogeneous variant (all rotations at once)
python3 solve_module.py gen module_basis.txt
python3 solve_module.py scan reduced_module.txt
```

The G6K workout step runs in Python after loading the fplll-reduced basis with `IntegerMatrix.from_file()`.

## Flag

```
COMPFEST18{8a91b563b23f57ec95e54fa68c6ccd4916d969b4ee2520760d9b6627a10995f3_cfe08231e7110514}
```

The 64-character hex is `sha256("NACREVAULT/V3" + "/flag/" + salt + raw)` where `raw` re-encodes the ternary state as bytes in `{0, 1, 2}`. The suffix is the first 16 hex characters of `sha256` of that 64-character hex string.

## Key Takeaways

**The ring factorization is the heart of this challenge.** `x^192 + 1` splits as `(x^64 + 1)(x^128 - x^64 + 1)`, letting us project a 192-dimensional problem down to 64 dimensions. This is not a fluke — in real lattice cryptography, choosing ring degrees that factor is a known weakness, and security proofs for Ring-LWE often require the modulus polynomial to be irreducible (or at least prime-power cyclotomic).

**Kannan embedding converts CVP to SVP.** Whenever you see "find a short secret satisfying a noisy linear equation mod q", think lattice attack. The Kannan embedding appends the target as an affine row and the planted solution becomes the shortest vector in the augmented lattice. The weighting parameter `W` balances the relative sizes of the error and secret coordinates — getting this wrong means the planted vector is no longer the shortest, and the reducer finds something useless.

**G6K beats BKZ when dimensions get large.** BKZ with block size 30 is practical up to roughly 100 dimensions; beyond that, lattice sieving (as implemented in G6K) is much more effective. For this challenge, the 129-dimensional (projected) or 433-dimensional (full) basis needed G6K's `workout` to produce a clean result.

**RREF reveals hidden sparsity.** The 48×192 matrix `M` looked dense and intimidating. After RREF over `GF(17)`, every row had exactly 7 nonzero entries. The challenge author mixed the rows to hide this structure. Always row-reduce constraint systems before declaring them hard.

**CP-SAT for small mixed-integer systems.** Once the lattice gave us the 64 projection values, the remaining problem — 192 ternary variables, 64 integer equations, 48 mod-17 equations — was a perfect fit for OR-Tools CP-SAT. Pre-enumerating the allowed assignments for each 7-variable sparse row (at most 2187 checks each) lets CP-SAT propagate constraints aggressively and solve in milliseconds.

**Solve pipeline summary:**
```
factor the ring modulus
  -> project 192-dim problem to 64 dimensions
  -> Kannan embedding + LLL/BKZ + G6K sieve
  -> recover 64 projected trit-sums
  -> RREF reveals sparse mod-17 constraints
  -> CP-SAT lifts to unique 192-trit state
  -> sha256 derivation -> flag
```
