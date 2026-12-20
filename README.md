# Basic CTF Knowledgebase

Knowledgebase internal tim untuk kompetisi CTF (Capture The Flag). Tiap kategori disusun mengikuti alur pengerjaan soal: sinyal di soal → cara menemukan celah → teknik dari level Dasar, Menengah, sampai Lanjut.

> Semua teknik di sini hanya untuk CTF, lab pribadi, dan target yang sudah memberi izin tertulis.

## Cara pakai

1. Baca [start-here](start-here/README.md) untuk alur umum soal, setup tool, dan tabel encoding.
2. Saat lomba: buka halaman kategori, cocokkan soal dengan tabel **Sinyal dari soal**, lalu kerjakan dari level Dasar ke Lanjut. Buntu? Lihat bagian **Jalan buntu**.
3. Setelah lomba: tulis writeup memakai [templates/writeup-template.md](templates/writeup-template.md), simpan di `writeups/<kompetisi>/<tahun>/<kategori>/<slug-soal>/`.
4. Ketemu trik baru? Tambahkan ke halaman kategori yang relevan (lihat [CONTRIBUTING.md](CONTRIBUTING.md)).

## Peta kategori

### Kategori inti

| Kategori | Ringkasan | Halaman |
|----------|-----------|---------|
| Web Exploitation | SQLi, XSS, IDOR, SSTI, LFI, auth bypass | [web](web/README.md) |
| Cryptography | Cipher klasik, hash, RSA, AES, kelemahan implementasi | [crypto](crypto/README.md) |
| Forensics | Memory dump, disk image, log, metadata, file tersembunyi | [forensics](forensics/README.md) |
| Reverse Engineering | ELF/EXE, bytecode, obfuscation, anti-debug | [reverse-engineering](reverse-engineering/README.md) |
| Binary Exploitation (Pwn) | Buffer overflow, format string, ROP, heap | [pwn](pwn/README.md) |
| OSINT | Jejak akun, DNS, metadata, geolokasi gambar | [osint](osint/README.md) |
| Networking | Analisis PCAP dan protokol | [networking](networking/README.md) |
| Misc & Steganography | Scripting, jail escape, puzzle, stego | [misc-stego](misc-stego/README.md) |

### Kategori tematik / modern

| Kategori | Ringkasan | Halaman |
|----------|-----------|---------|
| Mobile (Android) | APK, Java/Kotlin, native lib, storage & komunikasi | [mobile-android](mobile-android/README.md) |
| Blockchain / Web3 | Audit & eksploitasi smart contract | [blockchain-web3](blockchain-web3/README.md) |
| AI Security | Prompt injection, ekstraksi model, manipulasi pipeline | [ai-security](ai-security/README.md) |
| ICS / Hardware | Firmware, protokol industri, sinyal | [ics-hardware](ics-hardware/README.md) |

## Struktur repo

```
basic-ctf/
├── start-here/          # setup, metodologi, encoding
├── web/, crypto/, ... (satu folder per kategori)
├── templates/            # template writeup & solver
├── writeups/             # writeup tim per event
└── CONTRIBUTING.md
```

## Pembagian peran (saran)

Saat lomba, tiap kategori punya **owner** yang menjadi rujukan utama, tapi semua boleh mengerjakan soal apa pun.

| Kategori | Owner | Backup |
|----------|-------|--------|
| Web | _isi_ | _isi_ |
| Crypto | _isi_ | _isi_ |
| Forensics + Networking | _isi_ | _isi_ |
| Rev + Pwn | _isi_ | _isi_ |
| OSINT + Misc | _isi_ | _isi_ |
| Mobile / Web3 / AI / ICS | _isi_ | _isi_ |
