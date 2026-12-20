# Start Here

Alur umum mengerjakan soal CTF, setup tool, dan referensi cepat yang dipakai di semua kategori.

## Alur umum sebuah soal

```
Baca soal ──► Identifikasi artefak ──► Tentukan kategori asli ──► Cari celah (dasar → lanjut) ──► Eksploit ──► Verifikasi flag
```

1. **Baca soal.** Judul, nama file, flavor text, dan jumlah poin adalah hint. Poin kecil berarti biasanya cukup teknik dasar; jangan langsung berpikir rumit.
2. **Identifikasi artefak.**
   ```bash
   file *; exiftool *; binwalk *; strings -n 6 * | grep -iE 'flag|ctf|\{'
   xxd file | head
   ```
3. **Tentukan kategori asli.** Soal "misc" bisa ternyata crypto, file "gambar" bisa ternyata ZIP. Ikuti isi file, bukan label soal.
4. **Cari celah dari yang termurah.** Setiap halaman kategori disusun Dasar → Menengah → Lanjut. Mulai dari level dasar; naik level jika tidak ada yang cocok.
5. **Eksploit & otomasi.** Tulis solver yang bisa dijalankan ulang (lokal dulu, baru remote).
6. **Verifikasi flag.** Cocokkan format flag di rules. Flag yang "hampir benar" sering berarti ada satu lapis decode lagi.

Kalau 45-60 menit tidak ada progres: tulis apa yang sudah dicoba, minta second opinion, atau pindah soal.

## Cari flag cepat

```bash
grep -raoE '[A-Za-z0-9_]{2,20}\{[^}]{3,100}\}' .
strings -n 6 -e l file | grep -i flag      # UTF-16 (Windows)
```

## Setup tool

```bash
sudo apt update && sudo apt install -y \
  build-essential gdb gdb-multiarch python3-pip python3-venv git curl wget \
  netcat-openbsd socat nmap binwalk foremost exiftool steghide \
  wireshark tshark sleuthkit testdisk p7zip-full unzip xxd file \
  ltrace strace patchelf ruby-full default-jdk qemu-user qemu-system
python3 -m venv ~/ctf-venv && source ~/ctf-venv/bin/activate
pip install pwntools pycryptodome gmpy2 sympy requests z3-solver \
  angr ropgadget capstone unicorn volatility3 scapy pillow numpy \
  web3 frida-tools
gem install zsteg one_gadget
```

| Kategori | Tool wajib |
|----------|------------|
| Web | Burp Suite, ffuf, sqlmap, browser DevTools |
| Crypto | SageMath, CyberChef, RsaCtfTool, hashcat/john |
| Forensics | Volatility 3, Autopsy, binwalk, exiftool, FTK Imager |
| Rev | Ghidra, IDA Free / Binary Ninja, dnSpy/ILSpy, jadx |
| Pwn | pwntools, gdb + pwndbg/GEF, ROPgadget, one_gadget, checksec |
| Networking | Wireshark, tshark, NetworkMiner |
| Stego | zsteg, stegsolve, steghide, stegseek, Audacity, Sonic Visualiser |
| Mobile | jadx, apktool, Frida, objection, Android emulator |
| Web3 | Foundry (forge/cast/anvil), Remix, slither |
| Hardware | Logic 2 (Saleae), PulseView, GNU Radio, Universal Radio Hacker |

## Encoding: kenali dari bentuknya

| Ciri | Kemungkinan | Decode |
|------|-------------|--------|
| `A-Za-z0-9+/` diakhiri `=` | Base64 | `base64 -d` |
| `A-Z2-7` diakhiri `=` | Base32 | `base32 -d` |
| `0-9a-f` panjang genap | Hex | `xxd -r -p` |
| `%41%42` | URL encoding | `urllib.parse.unquote` |
| `&#65;` / `&lt;` | HTML entity | CyberChef "From HTML Entity" |
| `01000001 ...` | Biner | CyberChef "From Binary" |
| `.- -... ` | Morse | CyberChef "From Morse Code" |
| `++++[>+++<-]` | Brainfuck | interpreter |
| `<~...~>` | Ascii85 | `base64.a85decode` |
| Huruf saja, pola kata terlihat | ROT13 / Caesar | brute 26 shift |
| `\u0041` | Unicode escape | `codecs.decode(s, 'unicode_escape')` |
| `eyJ...` | JWT / base64 JSON | decode base64url |

Encoding sering berlapis. Pakai CyberChef "Magic" untuk menebak urutannya.

## Snippet interaksi service

```python
from pwn import *
io = remote("host", 1337)
io.recvuntil(b"> ")
io.sendline(b"payload")
print(io.recvall(timeout=2))
```
