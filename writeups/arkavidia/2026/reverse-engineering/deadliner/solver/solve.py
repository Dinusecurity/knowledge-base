# example solver

#!/usr/bin/env python3

HASH = "ff9841831ca972c540e6c035d2c4c1026ea63c4bd11fc32df02d700deb44a79d192ec129cec4da06799c4e26f92d1a2d26272d15594ee74b4e217d8659b4c306b02d1a6e264726dd3f0e84216e84574b99f4c4a65869"
USERNAME = "superadmin"
MAGIC1 = [0x0D, 0x15, 0xEA, 0x5E]
MAGIC2 = [0x41, 0x41, 0x41, 0x41]

def rotl8(n, rotations):
    rotations %= 8
    return ((n << rotations) & 0xFF) | ((n >> (8 - rotations)) & 0xFF)

def rotr8(n, rotations):
    rotations %= 8
    return ((n >> rotations) & 0xFF) | ((n << (8 - rotations)) & 0xFF)

def solve():

    hash_bytes = []
    for i in range(0, len(HASH), 2):
        hash_bytes.append(int(HASH[i:i+2], 16))

    # Forward: byte = data[i] ^ username[i]
    # Reverse: data[i] = byte ^ username[i]
    unbound_bytes = []
    for i, b in enumerate(hash_bytes):
        key = ord(USERNAME[i % len(USERNAME)])
        unbound_bytes.append(b ^ key)

    # Reverse Decrypt:
    # ROTL 6 (Inverse of ROTR 6)
    # XOR MAGIC2 (Inverse of XOR MAGIC2)
    # ROTR 3 (Inverse of ROTL 3)
    # XOR MAGIC1 (Inverse of XOR MAGIC1)
    decrypted_chars = []
    for i, b in enumerate(unbound_bytes):
        b = rotl8(b, 6)
        
        b ^= MAGIC2[i % 4]
        
        b = rotr8(b, 3)
        
        b ^= MAGIC1[i % 4]
        
        decrypted_chars.append(chr(b))
        
    flag = "".join(decrypted_chars)
    print(flag)

if __name__ == "__main__":
    solve()
