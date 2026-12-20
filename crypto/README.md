# Cryptography

Memecahkan sandi, hash, skema enkripsi (misalnya RSA), atau kelemahan implementasi kriptografi.

## Alur soal

```
Identifikasi bentuk data ──► Baca source encryptor ──► Temukan asumsi yang dilanggar ──► Pilih serangan ──► Solver ──► Flag
```

Prinsip: algoritma standar (AES, RSA) jarang dipecahkan langsung. Yang dicari adalah **parameter lemah, kunci/nonce yang dipakai ulang, random yang bisa ditebak, atau oracle yang membocorkan informasi**.

## Sinyal dari soal → dugaan serangan

| Yang terlihat | Dugaan pertama |
|---------------|----------------|
| Huruf saja, spasi terjaga | cipher klasik (Caesar, Vigenère, substitusi) |
| Bytes acak, panjang = plaintext | XOR / stream cipher |
| Hash 32/40/64 hex | crack hash, length extension |
| Diberi `n, e, c` | RSA: cek ukuran `n`, `e`, hubungan `p`/`q` |
| Banyak pasangan `(n, c)` atau `(e, c)` | Håstad, common modulus, gcd antar `n` |
| `AES.MODE_ECB` di source | byte-at-a-time, cut-and-paste blok |
| `AES.MODE_CBC` + pesan error padding | padding oracle |
| `AES.MODE_CTR`/`GCM` dengan nonce tetap | nonce reuse |
| `random.seed(time.time())`, `random.getrandbits` | prediksi PRNG |
| Service: "encrypt/decrypt apa saja kecuali flag" | oracle attack (blinding, chosen ciphertext) |
| Kurva eliptik dengan parameter custom | serangan kurva lemah |
| Signature ECDSA/DSA berulang | nonce reuse / nonce bias |
| Fungsi custom berbasis operasi bit | z3 / balik operasi |

---

## Level 1: Dasar

### Encoding berlapis
- **Cara menemukan:** bentuk karakter (lihat tabel di [start-here](../start-here/README.md)); CyberChef "Magic".

### Cipher klasik
| Cipher | Cara memecahkan |
|--------|-----------------|
| Caesar / ROT | brute 26 shift |
| Vigenère | Kasiski / index of coincidence, atau tebak kunci dari format flag |
| Substitusi | analisis frekuensi: quipqiup.com |
| Atbash, Rail fence, transposisi | dcode.fr (ada identifier cipher) |

### XOR
- **Single-byte:** brute 256 kunci, pilih hasil yang printable.
- **Repeating key:** known plaintext dari format flag: `key = xor(ct[:5], b"flag{")`, lalu ulangi. Tool: `xortool`.

### Crack hash
```bash
hashid '<hash>'
hashcat -m 0 hash.txt rockyou.txt     # MD5 (100 SHA1, 1400 SHA256, 1800 sha512crypt)
john --wordlist=rockyou.txt hash.txt
```
Cek dulu crackstation.net. Hash per karakter flag → brute satu per satu.

### RSA dengan parameter lemah
```python
from Crypto.Util.number import long_to_bytes, inverse
phi = (p-1)*(q-1); d = inverse(e, phi)
print(long_to_bytes(pow(c, d, n)))
```
| Kondisi | Serangan |
|---------|----------|
| `n` kecil (< ~256 bit) | faktorkan: factordb.com, `sympy.factorint`, yafu |
| `e` kecil (3), `m^e < n` | `gmpy2.iroot(c, e)` |
| `n` prima | `phi = n - 1` |
| `p == q` | `phi = p*(p-1)` |

Tool sapu jagat: `RsaCtfTool --publickey key.pem --decryptfile flag.enc`.

---

## Level 2: Menengah

### RSA serangan klasik
| Kondisi | Serangan |
|---------|----------|
| `e` kecil, `e` buah `(n,c)` dengan `m` sama | Håstad broadcast (CRT lalu akar ke-e) |
| `n` sama, `e` berbeda, `m` sama | common modulus (extended gcd) |
| Banyak `n` | `gcd(n1, n2)` → faktor bersama |
| `e` sangat besar (`d` kecil) | Wiener |
| `p` dan `q` berdekatan | Fermat factorization |
| `p-1` smooth | Pollard p-1 |
| Oracle dekripsi menolak `c` flag | blinding: kirim `c * 2^e mod n`, bagi hasil dengan 2 |
| Oracle parity/LSB | LSB oracle (binary search) |

### Blok cipher yang salah pakai
- **ECB byte-at-a-time:** kontrol prefix agar 1 byte flag yang belum diketahui berada di ujung blok, lalu cocokkan dengan 256 tebakan.
- **ECB cut-and-paste:** susun ulang blok, misalnya `role=user` → `role=admin`.
- **CBC bit flipping:** `P[i] = D(C[i]) ^ C[i-1]`, jadi ubah byte `C[i-1]` (atau IV) untuk mengubah `P[i]` sesuai keinginan.
- **Padding oracle:** error padding bocor → dekripsi tanpa kunci per byte (padbuster atau skrip sendiri).

### Nonce / keystream dipakai ulang
- `c1 ^ c2 = p1 ^ p2`. Jika satu plaintext diketahui, plaintext lain langsung didapat; jika tidak, pakai crib dragging.

### PRNG yang bisa diprediksi
- Python `random` (MT19937): 624 output 32-bit → clone state (`randcrack`). Output kurang dari 32 bit → solve state dengan z3/linear algebra.
- Seed dari waktu: brute timestamp di sekitar waktu file dibuat.
- LCG: recover `a, c, m` dari beberapa output berurutan.

### Hash length extension
- **Ciri:** MAC berbentuk `H(secret || msg)` dengan MD5/SHA1/SHA256.
- **Eksploit:** `hashpumpy` / `hash_extender` untuk menambah `&admin=true`.

---

## Level 3: Lanjut

### Coppersmith & lattice
- Bocor sebagian bit `p` atau `d`, pesan dengan pola diketahui, `e` kecil + padding pendek → `small_roots()` di SageMath.
- Knapsack, hidden number problem → LLL/BKZ.

### ECDSA / DSA
- Nonce `k` sama di dua signature → recover `k` lalu private key.
- Nonce bias (beberapa bit atas nol) → lattice HNP.

### ECC dengan kurva lemah
| Kondisi | Serangan |
|---------|----------|
| `#E == p` (anomalous) | Smart attack |
| Order grup smooth | Pohlig-Hellman (`discrete_log` di Sage) |
| Kurva singular | map ke grup aditif/multiplikatif |
| Titik input tidak divalidasi | invalid curve attack |
| Embedding degree kecil | MOV attack |

### Diffie-Hellman / discrete log
- `p-1` smooth → Pohlig-Hellman. Parameter bisa dikontrol → small subgroup confinement.

### AES-GCM nonce reuse
- Forbidden attack: recover `H`, lalu forge tag untuk ciphertext pilihan.

### Custom cipher
- Ubah setiap operasi menjadi constraint z3; untuk SPN/Feistel buatan dengan ronde sedikit, coba differential/linear cryptanalysis atau meet-in-the-middle.

---

## Jalan buntu? Cek yang sering terlewat

- `e` dan `phi` tidak coprime → akar ke-e modular (Sage `nth_root`) atau bagi faktor bersama.
- Flag di-padding (PKCS#1, OAEP)? Hasil dekripsi perlu di-unpad.
- Endianness dan encoding `bytes_to_long` vs `int.from_bytes(..., 'little')`.
- Nilai yang "acak" di soal ternyata konstan di setiap koneksi?
- Server memberi waktu, counter, atau ID yang bisa jadi seed?

## Tool

SageMath, CyberChef, RsaCtfTool, factordb, hashcat, john, pycryptodome, gmpy2, z3, xortool, hashpumpy, dcode.fr, quipqiup.
