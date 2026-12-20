# OSINT (Open Source Intelligence)

Mengumpulkan dan mengorelasikan informasi publik (jejak akun, DNS, metadata, gambar).

## Alur soal

```
Ekstrak kata kunci ──► Titik awal (gambar / username / domain / dokumen) ──► Pivot ──► Verifikasi silang ──► Jawaban sesuai format
```

**Pivoting:** satu temuan membuka temuan berikutnya, misalnya username → akun lain → foto → lokasi. Catat rantainya agar bisa mundur saat buntu. Target soal adalah karakter/organisasi buatan panitia; jangan keluar dari scope soal.

## Sinyal dari soal → titik awal

| Yang diberikan | Titik awal |
|----------------|------------|
| Foto | EXIF → reverse image search → geolokasi visual |
| Username / nama | pencarian lintas platform |
| Email | Gravatar, GitHub commit, breach-check publik, pencarian mesin pencari |
| Domain / IP | WHOIS, DNS, certificate transparency, arsip |
| Dokumen | metadata author/software/tanggal |
| Tanggal + tempat | arsip berita, foto pada tanggal tersebut |
| Alamat wallet | block explorer |

Perhatikan format jawaban (koordinat berapa desimal, nama jalan resmi, format tanggal).

---

## Level 1: Dasar

### Metadata
```bash
exiftool -a -u -g1 foto.jpg       # GPS, kamera, tanggal, software
```
Koordinat GPS → Google Maps.

### Reverse image search
- Google Lens, Yandex (paling kuat untuk tempat & wajah bangunan), Bing, TinEye. Crop bagian unik (papan nama, bangunan) dan cari ulang.

### Username lintas platform
```bash
sherlock <username>
maigret <username>
```
Cek bio, link, postingan lama, dan akun yang di-follow.

---

## Level 2: Menengah

### Geolokasi dari petunjuk visual
| Petunjuk | Yang disimpulkan |
|----------|------------------|
| Bahasa & aksara papan nama | negara/daerah |
| Arah lalu lintas, warna marka jalan | negara |
| Plat nomor (format, kode wilayah) | provinsi/kota (Indonesia: B, D, L, AB, dst.) |
| Nama toko/merek waralaba lokal | kota/daerah |
| Arsitektur, vegetasi, tiang listrik | wilayah |
Verifikasi dengan Street View / Google Earth sampai sudut pandang cocok.

### Arsip & versi lama
- Wayback Machine `web.archive.org/web/*/target.com/*`, archive.today, cache mesin pencari. Postingan yang dihapus sering masih tersimpan.

### GitHub
- Tambahkan `.patch` di URL commit untuk melihat email author.
- Riwayat commit: secret yang "dihapus" masih ada di commit lama. Cek fork, gist, issue, dan event publik (`api.github.com/users/<u>/events/public`).

### Domain & infrastruktur
```bash
whois target.com
dig any target.com; dig txt target.com
```
- crt.sh (`%.target.com`) untuk subdomain; SecurityTrails / ViewDNS untuk riwayat DNS; Shodan / Censys untuk host.

### Google dorks
`site:`, `filetype:pdf`, `intitle:`, `inurl:`, `"frasa persis"`, `before:`/`after:`.

---

## Level 3: Lanjut

### Rantai pivot panjang
- Gabungkan beberapa sumber: foto di media sosial → lokasi → ulasan Google Maps oleh akun yang sama → nama asli → akun lain.

### Waktu dari bayangan & matahari
- SunCalc: cocokkan arah dan panjang bayangan dengan lokasi untuk memperkirakan jam/tanggal.

### Query peta terstruktur
- Overpass Turbo: cari lokasi dengan kombinasi fitur (mis. masjid dalam 100 m dari rel kereta dan SPBU).

### Transportasi & sinyal
- FlightRadar24 / ADS-B Exchange (pesawat), MarineTraffic (kapal), OpenRailwayMap, wigle.net (SSID/BSSID Wi-Fi → lokasi).

### Blockchain tracing
- Etherscan/blockchain explorer: ikuti alur transaksi, label exchange, data input transaksi yang berisi pesan.

---

## Jalan buntu? Cek yang sering terlewat

- Soal memberi petunjuk di judul/flavor text yang belum dipakai?
- Username sedikit berbeda di platform lain (underscore, angka)?
- Foto memiliki versi resolusi tinggi di sumber asli?
- Informasi ada di komentar/reply, bukan postingan utamanya?
- Hasil sudah diverifikasi dengan sumber kedua?

## Tool

Sherlock, Maigret, exiftool, Google Lens, Yandex, Wayback Machine, crt.sh, Shodan, Overpass Turbo, SunCalc, wigle.net, osintframework.com.
