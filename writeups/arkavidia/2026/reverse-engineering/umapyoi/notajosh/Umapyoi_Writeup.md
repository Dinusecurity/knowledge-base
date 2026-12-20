# Umapyoi — Reverse Engineering Write-up

## Challenge Description
A reverse engineering challenge that asks for an input flag.

**Flag format:** `ARKAV{...}`

When executed, the binary prints:

```txt
I'm going to win this for the folks back home. But first, food.
Insert flag:
```

---

## Tools Used
- `file`, `strings`
- `checksec`
- `nm`, `objdump`, `readelf`
- Ghidra / IDA (optional)
- Python 3 (for solver)

---

## Phase 1 — Initial Recon

### 1. Identify the binary
```bash
file umapyoi
checksec --file=umapyoi
```

This confirms it is an ELF binary and suitable for static reversing.

### 2. Basic strings
```bash
strings -n 5 umapyoi | less
```

We can quickly see:
- prompt strings (`Insert flag:`)
- references to `std::unordered_set`
- multiple `C.*` constant blocks in `.rodata`

---

## Phase 2 — Locate `main` and input checks

Because the binary is not stripped, we can locate `main`:

```bash
nm -n umapyoi | grep " main"
```

`main` is located at:

- `0x405589`

Disassemble:

```bash
objdump -d -Mintel umapyoi | awk '/<main>:/,/^$/' | less
```

### Check A — Allowed charset
`main` calls a function named `init`:

```
call 405146 <_Z4initRKNSt7__cxx1112basic_string...>
```

Disassembling `init`:

```bash
objdump -d -Mintel umapyoi | awk '/<_Z4initRKNSt7__cxx1112basic_string/,/^$/' | less
```

The function:
1. Builds a `std::unordered_set<char>` from a constant string in `.rodata`
2. Iterates over each input character
3. Fails if any character is not inside the set

Dump `.rodata`:

```bash
objdump -s -j .rodata umapyoi | less
```

At address `0x581040` the allowed characters decode to:

```txt
0134579AKRV_bdmnruv{}
```

So the flag **must only use** these characters.

---

### Check B — Exact length
In `main` we see:

```asm
cmp rax,0x22
```

So the flag length must be exactly:

- `0x22 = 34`

---

## Phase 3 — Real validation logic (graph walk)

After charset + length checks, `main` builds a `std::function` from a lambda and calls it.

The lambda operator symbol can be found via:

```bash
nm -C umapyoi | grep "lambda" | grep operator
```

Example output:

```txt
000000000040533a main::{lambda(...)#1}::operator()(...) const
```

Disassemble:

```bash
objdump -d -Mintel umapyoi | awk '/000000000040533a/{p=1} p{print} /^$/{if(p)exit}'
```

### What the lambda does (high level)

The lambda implements a recursive DFS that checks the flag by walking through a directed graph:

- Each node has a single character label (`node_chars[node]`)
- Each node has exactly 5 outgoing edges (`graph[node]`)
- The user input must match the sequence of node labels along a valid path

Pseudo-code:

```cpp
dfs(node, pos, built):
    if pos >= input.size(): return

    if node_chars[node] != input[pos]:
        return

    built += node_chars[node]

    if pos == input.size()-1 and node == TARGET:
        print("FLAG: ", built)
        success = true
        return

    for next in graph[node]:
        if !success:
            dfs(next, pos+1, built)
```

So the challenge reduces to:

> Find a length-34 node walk starting from START and ending at TARGET, where the concatenated node characters equal the flag.

Parameters found in `main`:
- **START node:** `0x278` (632)
- **TARGET node:** `0x2cb` (715)
- **Length:** 34 characters → 33 edges

---

## Phase 4 — Extract constants from `.rodata`

The graph and node character table are stored in `.rodata` as constant blocks.

### 1. Locate `.rodata`
```bash
readelf -S umapyoi | grep .rodata
```

You get values similar to:

- `.rodata VADDR = 0x581000`
- `.rodata OFFSET = 0x181000`

Conversion:

```txt
file_offset = rodata_offset + (vaddr - rodata_vaddr)
```

---

### 2. Graph adjacency list
Using `nm`, we see a large set of constants like:

```txt
00000000005811f0 r C.63.0
...
```

Each node uses a fixed-size block of 32 bytes.
The first 20 bytes are 5 little-endian `uint32` values (outgoing edges).

So:
- graph base: `0x5811f0`
- nodes: 1000
- block size: 0x20
- outdegree: 5

---

### 3. Node character table
Another constant region stores node->character pairs:

```txt
0000000000588f00 r C.1063.1000
```

Each entry is:

```txt
(uint32 node_id, uint32 charcode)
```

Repeated 1000 times.

---

## Phase 5 — Solving with DP (not brute force)

Brute forcing is impossible:

```txt
5^33 ≈ 1.16e23 paths
```

Instead, use dynamic programming reachability.

Define:

- `dp[s][node] = True` if `node` can reach `TARGET` in exactly `s` steps.

Then reconstruct a valid path from START.

Additionally, because the format is `ARKAV{...}`, we can follow that prefix first (it is uniquely forced by the graph).

---

## Solver Script

```python
import struct

BIN = "umapyoi"

# From: readelf -S umapyoi | grep .rodata
RO_VADDR = 0x581000
RO_OFF   = 0x181000

def read_ro(vaddr, size):
    with open(BIN, "rb") as f:
        f.seek(RO_OFF + (vaddr - RO_VADDR))
        return f.read(size)

# ---- Extract graph ----
GRAPH_START = 0x5811f0   # C.63.0
BLOCK_SIZE  = 0x20       # 32 bytes
NODES       = 1000

graph_raw = read_ro(GRAPH_START, NODES * BLOCK_SIZE)
graph = {}
for i in range(NODES):
    chunk = graph_raw[i*BLOCK_SIZE:(i+1)*BLOCK_SIZE]
    graph[i] = list(struct.unpack("<5I", chunk[:20]))

# ---- Extract node_chars ----
NODECHARS_START = 0x588f00  # C.1063.1000
pairs_raw = read_ro(NODECHARS_START, NODES * 8)

node_chars = {}
for i in range(NODES):
    k, v = struct.unpack("<II", pairs_raw[i*8:(i+1)*8])
    node_chars[k] = v & 0xff

# ---- Problem params from main ----
START  = 0x278
TARGET = 0x2cb
LENGTH = 34
EDGES  = LENGTH - 1

# ---- Follow fixed prefix ARKAV{ ----
prefix = "ARKAV{"
path = [START]
cur = START
for ch in prefix[1:]:
    nxt = [n for n in graph[cur] if chr(node_chars[n]) == ch]
    assert len(nxt) == 1
    cur = nxt[0]
    path.append(cur)

used_edges = len(prefix) - 1
remaining = EDGES - used_edges

# ---- DP: dp[s][node] = can reach TARGET in exactly s steps ----
dp = [[False]*NODES for _ in range(remaining+1)]
dp[0][TARGET] = True

for s in range(1, remaining+1):
    prev = dp[s-1]
    for node in range(NODES):
        dp[s][node] = any(prev[n] for n in graph[node])

# ---- Reconstruct any valid remaining walk ----
cur = path[-1]
for s in range(remaining, 0, -1):
    options = [n for n in graph[cur] if dp[s-1][n]]
    cur = options[0]
    path.append(cur)

flag = "".join(chr(node_chars[n]) for n in path)
print(flag)
```

---

## Flag

```txt
ARKAV{09ur1_d_b3_7r4v3r51n9_1n_m3}
```

---

## Conclusion
This challenge hides the flag inside a **graph traversal validator**:
- Input must be 34 chars
- Allowed charset is constrained
- The real check is a DFS walk through a 1000-node directed graph
- DP reachability makes it solvable efficiently

