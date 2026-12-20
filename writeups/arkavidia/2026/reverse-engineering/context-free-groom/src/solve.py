#!/usr/bin/env python3
# IT's LLM solver
import struct

def rol32(val, n):
    """32-bit rotate left"""
    val &= 0xFFFFFFFF
    return ((val << n) | (val >> (32 - n))) & 0xFFFFFFFF

def hash1(h, prod):
    """PUSH path hash update"""
    rotated = rol32(h, 3)
    temp = (rotated ^ ((0x9E3779B1 * prod) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return (temp + (temp >> 5)) & 0xFFFFFFFF

def hash2(h, prod):
    """POP path hash update"""
    rotated = rol32(h, 30)
    temp = (rotated ^ ((0x85EBCA77 * prod) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return (temp ^ ((temp << 7) & 0xFFFFFFFF)) & 0xFFFFFFFF

def classify(ch):
    """Classify a character into category 1-3 (or 2 for underscore)"""
    c = ord(ch)
    if ord('a') <= c <= ord('z'):
        return (c - 97) % 3 + 1
    elif ord('A') <= c <= ord('Z'):
        return (c - 65) % 3 + 1
    elif ord('0') <= c <= ord('9'):
        return (c - 48) % 3 + 1
    elif c == ord('_'):
        return 2
    else:
        return None  # invalid

def production(cls, h):
    """Compute production value from classification and hash"""
    val = (cls ^ (h & 3)) & 0xFF
    return val % 3 + 1

# Read the CFG bytecode
with open('/home/kurond/CTF/rev/soal/Context-Free Groom/dist/CFG', 'rb') as f:
    bytecode = f.read()

# Extract XX bytes from each 16-byte block
# Block structure: 01 0C XX 02 03 04 05 YY ZZ 07 09 06 WW VV 08 0A
xx_bytes = []
for i in range(24):
    xx_bytes.append(bytecode[i * 16 + 2])

print(f"XX bytes: {[hex(x) for x in xx_bytes]}")

# Initial hash state
h = 0xA2DDC87C
target_hash = 0xA44D0530

# Simulate the VM
stack = []
flag_chars = []

print(f"\nInitial hash: 0x{h:08X}")
print(f"Target hash:  0x{target_hash:08X}\n")

for i in range(24):
    xx = xx_bytes[i]
    
    # CHECK_XOR: char = XX ^ (hash & 0xFF)
    ch = xx ^ (h & 0xFF)
    char = chr(ch) if 32 <= ch < 127 else f'\\x{ch:02x}'
    flag_chars.append(chr(ch) if 32 <= ch < 127 else chr(ch))
    
    # Classify
    cls = classify(chr(ch))
    if cls is None:
        print(f"Block {i}: char={char} (0x{ch:02x}) - INVALID CHARACTER!")
        break
    
    # Production
    prod = production(cls, h)
    
    # Set flag (determine path)
    is_even = (h & 1) == 0
    
    if is_even:
        # PUSH path + HASH1
        stack.append(prod)
        new_h = hash1(h, prod)
        path = "PUSH"
    else:
        # POP path + HASH2
        if not stack:
            print(f"Block {i}: STACK UNDERFLOW!")
            break
        top = stack.pop()
        if top != prod:
            print(f"Block {i}: POP MISMATCH! expected {top}, got {prod}")
            break
        new_h = hash2(h, prod)
        path = "POP"
    
    print(f"Block {i:2d}: char='{char}' (0x{ch:02x}) | cls={cls} prod={prod} | "
          f"hash=0x{h:08X} -> 0x{new_h:08X} | {path} | stack={stack}")
    h = new_h

print(f"\nFinal hash: 0x{h:08X}")
print(f"Target:     0x{target_hash:08X}")
print(f"Match:      {h == target_hash}")
print(f"Stack empty: {len(stack) == 0}")

inner = ''.join(flag_chars)
print(f"\nInner flag content: {inner}")
print(f"\nFLAG: ARKAV{{{inner}}}")
