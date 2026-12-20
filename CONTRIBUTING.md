# Panduan Kontribusi

## Prinsip

- **Praktis dulu, teori kemudian.** Utamakan perintah/payload yang bisa langsung dipakai, lalu jelaskan singkat kenapa berhasil.
- **Satu trik, satu tempat.** Cek dulu apakah trik sudah ada sebelum menambah.
- **Sertakan sumber.** Tautkan writeup/artikel asal jika ada.
- **Jangan simpan flag atau kredensial asli** dari event yang masih berjalan.

## Format menambah trik

Tambahkan ke level yang sesuai (Dasar / Menengah / Lanjut) di `README.md` kategori. Jika triknya punya ciri soal yang khas, tambahkan juga barisnya di tabel **Sinyal dari soal**.

````markdown
### Nama teknik
- **Ciri:** tanda di soal yang mengarah ke teknik ini.
- **Cara menemukan:** cara memastikan celahnya ada.
- **Eksploit:**
  ```bash
  perintah / payload
  ```
  Contoh soal: writeups/<kompetisi>/<tahun>/<kategori>/<slug-soal>
````

## Writeup

- Simpan di `writeups/<kompetisi>/<tahun>/<kategori>/<slug-soal>/writeup.md` (lihat [writeups/README.md](writeups/README.md)).
- Pakai [templates/writeup-template.md](templates/writeup-template.md).
- Publikasikan writeup hanya setelah event selesai.

## Konvensi commit

```
<kategori>: <ringkasan>
contoh: web: tambah bypass filter SSTI Jinja2 tanpa underscore
```
