# Writeups

Arsip writeup, soal, dan solver dari kompetisi CTF Indonesia (2020-2026), ditambah writeup tim sendiri.

## Struktur

```
writeups/
└── <kompetisi>/                 # contoh: gemastik, cyber-jawara, slashroot
    ├── README.md                # indeks: tahun | babak | kategori | soal | sumber
    └── <tahun>/
        └── <kategori>/          # web, crypto, forensics, reverse-engineering, pwn, ...
            └── <slug-soal>/
                ├── writeup.md
                ├── solve.py     # solver/script jika ada
                ├── <attachment soal>
                └── SOURCE.md    # URL sumber, author, babak, tanggal diambil
```

- Nama kategori mengikuti folder kategori di root repo.
- Jika soal penyisihan dan final bernama sama, slug diberi prefix `quals-` / `final-`.
- Beberapa writeup untuk satu soal disimpan di subfolder per tim/author.
- File > 50MB tidak disimpan; link-nya ada di `SOURCE.md`.

Writeup tim sendiri memakai [../templates/writeup-template.md](../templates/writeup-template.md) dengan struktur yang sama. Tulis juga writeup untuk soal yang **tidak** berhasil di-solve (sertakan link writeup resmi dan catatan apa yang terlewat), karena itu bahan belajar yang paling berharga.

> Konten arsip berasal dari pihak lain. Hak cipta tetap milik penulis aslinya (lihat `SOURCE.md`). Jangan menjalankan binary/script arsip di luar VM.

## Indeks kompetisi

Kolom *Soal* = jumlah folder soal; *Writeup event* = writeup satu event utuh (PDF/MD) yang tidak dipecah per soal (`_full-event-writeups`, `_writeup-tim`, `_umum`).

| Kompetisi | Tahun | Soal | Writeup event | Kategori |
|---|---|---|---|---|
| [akademi-prestasi](akademi-prestasi/README.md) | 2026 | 0 | 1 | - |
| [ara-its](ara-its/README.md) | 2023, 2024 | 3 | 2 | forensics |
| [arkavidia](arkavidia/README.md) | 2020, 2021, 2026 | 98 | 2 | crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [beefest](beefest/README.md) | 2022, 2026 | 2 | 2 | reverse-engineering, web |
| [compfest](compfest/README.md) | 2020, 2021, 2022, 2023, 2024, 2025, 2026 | 145 | 10 | blockchain-web3, crypto, forensics, misc-stego, osint, pwn, reverse-engineering, web |
| [cyber-hackathon](cyber-hackathon/README.md) | 2022 | 0 | 1 | - |
| [cyber-jawara](cyber-jawara/README.md) | 2020, 2022, 2023, 2024, 2025 | 108 | 5 | blockchain-web3, crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [fgte](fgte/README.md) | 2026 | 3 | 0 | misc-stego, web |
| [findit](findit/README.md) | 2021, 2022, 2023, 2024, 2025, 2026 | 97 | 4 | crypto, forensics, misc-stego, osint, pwn, reverse-engineering, web |
| [gemastik](gemastik/README.md) | 2020, 2021, 2022, 2023, 2024, 2025, 2026 | 94 | 4 | crypto, forensics, misc-stego, networking, osint, pwn, reverse-engineering, web |
| [hacktoday](hacktoday/README.md) | 2023, 2024, 2025 | 48 | 1 | crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [hology](hology/README.md) | 2021, 2022, 2023, 2025 | 44 | 3 | crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [idsecconf](idsecconf/README.md) | 2024 | 1 | 0 | web |
| [ifest](ifest/README.md) | 2022, 2024 | 18 | 1 | crypto, forensics, pwn, reverse-engineering, web |
| [intechfest](intechfest/README.md) | 2022, 2023, 2024 | 59 | 3 | crypto, forensics, misc-stego, mobile-android, osint, pwn, reverse-engineering, web |
| [ionic](ionic/README.md) | 2026 | 0 | 1 | - |
| [itfest](itfest/README.md) | 2026 | 4 | 1 | forensics, misc-stego, web |
| [joints](joints/README.md) | 2021, 2023 | 34 | 1 | crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [lks](lks/README.md) | 2020, 2021, 2022, 2024, 2025, 2026 | 98 | 6 | crypto, forensics, misc-stego, networking, pwn, reverse-engineering, web |
| [ncw](ncw/README.md) | 2022, 2023, 2024 | 32 | 2 | blockchain-web3, crypto, forensics, misc-stego, mobile-android, pwn, reverse-engineering, web |
| [nepalc](nepalc/README.md) | 2026 | 0 | 1 | - |
| [petir](petir/README.md) | 2024 | 15 | 0 | crypto, forensics, misc-stego, pwn, reverse-engineering, web |
| [polri-ctf](polri-ctf/README.md) | 2026 | 0 | 1 | - |
| [redlimit](redlimit/README.md) | 2026 | 0 | 1 | - |
| [schematics-npc](schematics-npc/README.md) | 2026 | 1 | 0 | web |
| [slashroot](slashroot/README.md) | 2022, 2023, 2024 | 74 | 1 | crypto, forensics, misc-stego, mobile-android, osint, pwn, reverse-engineering, web |
| [tcp1p-christmas](tcp1p-christmas/README.md) | 2025 | 10 | 0 | blockchain-web3, crypto, misc-stego, osint, pwn, web |
| [tcp1p-ctf](tcp1p-ctf/README.md) | 2023, 2024 | 127 | 2 | blockchain-web3, crypto, forensics, misc-stego, mobile-android, osint, pwn, reverse-engineering, web |
| [tcp1p-ramadhan](tcp1p-ramadhan/README.md) | 2024, 2025 | 71 | 0 | blockchain-web3, crypto, forensics, misc-stego, osint, pwn, reverse-engineering, web |
| [technofair](technofair/README.md) | 2023 | 8 | 0 | crypto, pwn |
| [tryhard-ctf](tryhard-ctf/README.md) | 2026 | 0 | 1 | - |
| [wreck-it](wreck-it/README.md) | 2023, 2024, 2025 | 9 | 3 | crypto, forensics, reverse-engineering, web |

Tahun/kategori sebagian soal adalah perkiraan; lihat `SOURCE.md` masing-masing. Sumber yang belum diimpor: arsip `ctf-vault/id-indonesia` (2019-2026, banyak kompetisi).
