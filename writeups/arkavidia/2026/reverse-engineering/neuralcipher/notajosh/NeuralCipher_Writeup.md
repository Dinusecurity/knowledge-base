# NeuralCipher RevEng — Write-up

## Deskripsi Challenge
Challenge ini mengklaim menggunakan *"neural network cipher"* dari sebuah kernel AI eksperimental. Namun setelah dianalisis, mekanismenya ternyata **reversible** karena hanya menggunakan operasi linear: **perkalian matriks modulo 256**.

Tujuan challenge: **mengembalikan input asli (flag/plaintext)** dari hasil enkripsi yang diberikan.

Format flag: `ARKAV{...}`

---

## File yang Diberikan
- `chall.pyc` — program Python compiled dan ter-obfuscate
- `weights` — matriks bobot `W` (file NumPy `.npy` tanpa ekstensi)
- `output` — hasil enkripsi berupa vector angka

---

## Analisis Algoritma
Inti algoritma enkripsi dapat direpresentasikan sebagai:

1. Flag diubah menjadi vektor ASCII:

\[
x = [ord(flag_0), ord(flag_1), ..., ord(flag_{n-1})]
\]

2. Program melakukan operasi:

\[
y \equiv W \cdot x \pmod{256}
\]

Keterangan:
- `W` adalah matriks `n×n` dari file `weights`
- `x` adalah plaintext vector (flag)
- `y` adalah ciphertext vector (file `output`)
- modulo `256` digunakan karena karakter ASCII berada pada rentang 0–255

---

## Kenapa Bisa Dibalik?
Karena matriks `W` dibuat **invertible modulo 256**, maka terdapat invers matriks:

\[
W^{-1} \pmod{256}
\]

Dengan demikian, plaintext dapat direcover menggunakan:

\[
x \equiv W^{-1} \cdot y \pmod{256}
\]

Jadi, meskipun challenge menyebutnya “neural cipher”, pada praktiknya ini hanyalah **sistem persamaan linear modulo 256**.

---

## Langkah Penyelesaian
1. Load matriks `W` dari file `weights`
2. Load vector `y` dari file `output`
3. Hitung invers matriks `W` dalam modulo 256 (`W^{-1} mod 256`)
4. Hitung `x = W^{-1} * y (mod 256)`
5. Konversi hasil `x` (angka) menjadi karakter ASCII untuk mendapatkan flag

---

## Solver Script (Python)
Berikut solver yang digunakan:

```python
import numpy as np
import sympy as sp

# load weights dan output
W = np.load("weights", allow_pickle=False)      # file .npy tanpa extension
out = np.loadtxt("output", dtype=np.int64)      # output berupa list angka

# hitung inverse matriks modulo 256
M = sp.Matrix(W.tolist())
Minv = M.inv_mod(256)

# recover plaintext vector
flag_vec = (Minv * sp.Matrix(out.tolist())) % 256

# convert ke string
flag = ''.join(chr(int(x)) for x in list(flag_vec))
print(flag)
```

---

## Flag
Flag yang diperoleh:

```
ARKAV{m4tr1x_m0dul0_m4yhem_1nv3rt1bl3_n3ur4l_c1ph3r}
```

---

## Catatan Tambahan (Opsional)
Walaupun `chall.pyc` diobfuscate (biasanya menggunakan kombinasi `base64` + `zlib` berkali-kali), bagian itu tidak wajib untuk solve karena file `weights` dan `output` sudah cukup untuk membalik cipher secara matematis.
