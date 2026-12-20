import sys
from sage.all_cmdline import *
from pwn import *

# using chall's custom ecc implementation
from ecc import derive_keystream, a, p, scalar_multiplication, ECC, G, b

def recover_remainder():
    # find weak curves 
    while True:
        b_rand = randint(1, p)
        E = EllipticCurve(GF(p), [a, b_rand])
        factors = [f[0] for f in E.order().factor() if 2 < f[0] < 200000]
        if factors:
            prime = factors[0]
            P = E.random_element()
            G_inv = (E.order() // prime) * P
            if G_inv.is_zero(): continue
            gx, gy = G_inv.xy()
            break

    # Get a reference ciphertext by encrypting known plaintext
    known_plaintext = "TESTPT"
    r.sendlineafter(b"option:", b"1")
    r.sendlineafter(b"plaintext:", known_plaintext.encode())
    r.recvuntil(b"Ciphertext: ")
    ciphertext = r.recvline().strip().decode()
    
    # Decrypt with malicious C1
    r.sendlineafter(b"option:", b"2")
    r.sendlineafter(b"(hex):", ciphertext.encode())
    r.sendlineafter(b"x-coordinate of C1:", str(gx).encode())
    r.sendlineafter(b"y-coordinate of C1:", str(gy).encode())

    # read plaintext's decrypted snippet (6 bytes)
    r.recvuntil(b"====== Result ======\n")
    data = r.recvline()
    if b"Error" in data: return None, None

    snippet = bytes.fromhex(data.strip().split(b": ")[1].split(b"...")[0].decode())

    data = r.recvline()
    parity = 0 if b"Even" in data else 1

    # precalculate
    target_keystream_prefix = bytes([p ^ c for p, c in zip(snippet, bytes.fromhex(ciphertext)[:6])])
    curr_point = G_inv
    for i in range(1, prime):
        if curr_point.is_zero():
            break

        sx, sy = curr_point.xy()
        sx_int = int(sx)
        
         
        # check hash prefix
        h = hashlib.sha256(sx_int.to_bytes(16, 'big') + b'\x00\x00\x00\x00').digest()
        if h.startswith(target_keystream_prefix):
            if (int(sy) % 2) == parity:
                return i, prime
            else:
                return (prime - i), prime
        
        curr_point += G_inv 

    return None, None


def collect_remainders():
    remainders = []
    primes = []
    curr_product = 1
    
    while curr_product < 2**130:
        rem, prime = recover_remainder() 
        
        if rem is None:
            continue

        if gcd(prime, curr_product) != 1:
            continue
            
        remainders.append(rem)
        primes.append(prime)
        curr_product *= prime
        print(f"Progress: {curr_product.nbits()}/128 bits")
        
    return remainders, primes


def exploit():
    while True:
        r.recvuntil(b"Public Key: (")
        pub_key = r.recvuntil(b")", drop=True).split(b", ")
        server_pub = (int(pub_key[0]), int(pub_key[1]))
        print(f"[*] Server Public Key: {server_pub}")

        #  get encrypted flag
        r.sendlineafter(b"option:", b"3")
        r.recvuntil(b"C1: (")

        coords = r.recvuntil(b")", drop=True).split(b", ")
        flag_c1 = (int(coords[0]), int(coords[1]))

        r.recvuntil(b"Ciphertext: ")
        flag_c2 = r.recvline().strip().decode()

        dlogs, primes = collect_remainders()
        print(f"[*] Calculating CRT for {len(primes)} remainders...")
        priv_key = CRT_list(dlogs, primes)
        
        # check if private key is correct
        curve_real = ECC(a=a, b=b, p=p)
        if scalar_multiplication(priv_key, G, curve_real) == server_pub:
            print(f"[!] Correct Private Key found: {priv_key}")
        else:
            print("[-] Check failed, result is incorrect")
            print("[-] Trying again...")
            continue
            

        curve_dummy = ECC(a=a, b=0, p=p) 
        shared_secret = scalar_multiplication(priv_key, flag_c1, curve_dummy)

        try:
            shared_x = int(shared_secret[0])
            ct_bytes = bytes.fromhex(flag_c2)
            keystream = derive_keystream(shared_x, len(ct_bytes))
            flag = bytes([c ^ k for c, k in zip(ct_bytes, keystream)])
            print(f"\n[+] Recovered Flag: {flag.decode()}")    
            break
        except Exception as e:
            print(f"Fail: {e}")
            break


if __name__ == "__main__":
    ip = sys.argv[1]
    port = int(sys.argv[2])
    r = remote(ip, port)
    exploit()
