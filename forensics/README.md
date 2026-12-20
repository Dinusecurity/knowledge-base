# Forensics

Menganalisis artefak digital (memory dump, disk image, log, metadata, file tersembunyi) untuk melacak jejak insiden.

## Alur soal

```
Identifikasi artefak ──► Triage cepat ──► Pilih jalur (file / memory / disk / log / dokumen) ──► Susun timeline ──► Ekstrak flag
```

Kerjakan dari **salinan** artefak; mount read-only. Soal format kuis (jawab beberapa pertanyaan) biasanya mengikuti urutan timeline insiden, jadi pertanyaan awal adalah petunjuk jalur untuk pertanyaan berikutnya.

## Sinyal dari soal → jalur

| Artefak | Jalur |
|---------|-------|
| File tidak bisa dibuka / ekstensi aneh | perbaiki magic bytes / struktur file |
| Gambar/dokumen biasa | metadata, file tertanam, lihat juga [misc-stego](../misc-stego/README.md) |
| `.raw`, `.mem`, `.vmem`, `.dmp`, `.lime` | memory forensics |
| `.img`, `.dd`, `.E01`, `.vmdk`, `.ad1` | disk forensics |
| `.evtx`, folder `Windows\`, `NTUSER.DAT` | artefak Windows |
| `access.log`, `auth.log`, JSON log | log analysis |
| `.pcap`, `.pcapng` | lihat [networking](../networking/README.md) |
| `.docm`, `.xlsm`, `.pdf`, `.lnk`, `.ps1`, `.vbs` | dokumen berbahaya / malware ringan |

## Triage cepat (selalu)

```bash
file x; exiftool x; binwalk x
strings -n 8 x | grep -iE 'flag|ctf|pass'
strings -n 8 -e l x | grep -i flag     # UTF-16
xxd x | head
```

---

## Level 1: Dasar

### Metadata & strings
- Flag di komentar EXIF, author dokumen, atau string polos. `exiftool -a -u -g1 file`.

### Magic bytes rusak
| Format | Magic bytes |
|--------|-------------|
| PNG | `89 50 4E 47 0D 0A 1A 0A` |
| JPEG | `FF D8 FF` ... `FF D9` |
| GIF | `47 49 46 38` |
| PDF | `25 50 44 46` |
| ZIP / DOCX / APK / JAR | `50 4B 03 04` |
| ELF | `7F 45 4C 46` |
| PE (EXE) | `4D 5A` |
| 7z | `37 7A BC AF 27 1C` |
| RAR | `52 61 72 21` |

- **Cara menemukan:** `file` gagal mengenali, `xxd | head` menunjukkan header tertukar/terbalik.
- **Eksploit:** perbaiki dengan hex editor; PNG: `pngcheck -v` untuk cek CRC chunk.

### File tertanam & carving
```bash
binwalk -e file.bin
foremost -i file.bin -o out
```
Juga: data setelah penanda akhir file (`IEND`, `FF D9`), ZIP di dalam gambar.

### Arsip berlapis
- ZIP/TAR/GZ bersarang ratusan kali → skrip rekursif.
- ZIP berpassword → `zip2john` + `john`; ZipCrypto dengan file yang diketahui → `bkcrack`.

---

## Level 2: Menengah

### Memory forensics (Volatility 3)
Urutan kerja: info OS → daftar proses → command line → file & koneksi → dump yang mencurigakan.
```bash
vol -f mem.raw windows.info
vol -f mem.raw windows.pstree
vol -f mem.raw windows.cmdline
vol -f mem.raw windows.netscan
vol -f mem.raw windows.filescan | grep -iE 'flag|desktop|temp'
vol -f mem.raw windows.dumpfiles --virtaddr <addr>
vol -f mem.raw windows.hashdump
vol -f mem.raw windows.registry.printkey --key "Software\Microsoft\Windows\CurrentVersion\Run"
vol -f mem.raw linux.bash                # Linux: butuh symbol table yang cocok
```
- Proses yang menarik: `notepad.exe`, `cmd.exe`/`powershell.exe` (history di memori), browser, proses dengan nama mirip proses sistem.
- Volatility 2 masih berguna untuk `consoles`, `clipboard`, `screenshot`, `iehistory`.

### Disk image
```bash
mmls disk.img                       # partisi
fls -r -o <offset> disk.img         # list file, "*" = terhapus
icat -o <offset> disk.img <inode> > out
sudo mount -o loop,ro,offset=$((512*<start>)) disk.img /mnt/x
```
Cek: file terhapus, `$Recycle.Bin`, `.bash_history`, history browser (SQLite), thumbnail cache, folder Temp/Downloads. GUI: Autopsy, FTK Imager.

### Artefak Windows
| Pertanyaan | Artefak |
|------------|---------|
| Program apa yang dijalankan? | Prefetch (`PECmd`), Amcache, Shimcache, UserAssist, BAM |
| File apa yang dibuka? | LNK, Jump Lists, ShellBags, RecentDocs |
| Siapa login, kapan? | Event 4624/4625, 4672 |
| Proses/perintah apa? | Event 4688, Sysmon 1, PowerShell 4104, `ConsoleHost_history.txt` |
| Persistence? | Run keys, Scheduled Tasks, Service (7045), WMI |
| Log dihapus? | Event 1102 |

Tool: EvtxECmd, chainsaw, hayabusa, Registry Explorer, RegRipper.

### Log analysis
```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head
grep -E "union|select|\.\./|<script|cmd=|base64" access.log
```
Pola: brute force login, web shell yang tiba-tiba dipanggil, SQLi bertahap (blind) di URL. Blind SQLi di log → rekonstruksi flag dari karakter yang menghasilkan respons "benar" (ukuran/status berbeda).

### Dokumen berbahaya
- Office: `olevba file.docm`, `oledump.py`; unzip `.docx` dan periksa `word/`, `customXml/`.
- PDF: `pdfid`, `pdf-parser.py`, `qpdf --qdf` untuk dekompres stream.
- Script ter-obfuscate: ganti `IEX`/`eval`/`Execute` dengan `echo`/`console.log`, deobfuscate bertahap. Jangan dijalankan di host.

---

## Level 3: Lanjut

### Dump memori proses sebagai gambar
- `mspaint.exe` / aplikasi grafis: dump memori proses, buka sebagai raw image di GIMP, geser offset & lebar sampai gambar terlihat.

### Volume terenkripsi
- BitLocker/LUKS/VeraCrypt: cari kunci/recovery key di memory dump (`bitlocker` plugin, `aeskeyfind`), file teks, atau crack (`bitlocker2john`, `luks2john`).
- KeePass: master password bocor dari memori (CVE-2023-32784) atau crack `keepass2john`.

### Malware & C2
- Ekstrak konfigurasi C2 dari sampel: reverse (lihat [reverse-engineering](../reverse-engineering/README.md)), lalu dekripsi traffic di PCAP dengan kunci yang didapat.
- Ransomware buatan soal: cari kelemahan (kunci hardcoded, seed waktu, XOR) untuk mendekripsi file.

### NTFS lanjut
- `$MFT` (MFTECmd): file kecil tersimpan resident di MFT walau sudah dihapus; timestamp `$SI` vs `$FN` untuk deteksi timestomping.
- Alternate Data Stream: `dir /r`, `fls` menampilkan `file:stream`.
- `$UsnJrnl`, `$LogFile` untuk jejak rename/hapus.

### Rekonstruksi timeline penuh
- `log2timeline`/`plaso` → `psort` → filter rentang waktu insiden. Korelasikan memory, disk, log, dan network.

---

## Jalan buntu? Cek yang sering terlewat

- String dalam UTF-16 (`strings -e l`)?
- Slack space dan unallocated space (`blkls`)?
- Data di clipboard, history terminal, atau sticky notes (`plum.sqlite`)?
- Profile/symbol Volatility tidak cocok → plugin kosong, bukan berarti data tidak ada.
- Timestamp dalam zona waktu berbeda (UTC vs lokal)?

## Tool

Volatility 3 (dan 2), Autopsy, Sleuth Kit, FTK Imager, binwalk, foremost, exiftool, Eric Zimmerman tools, chainsaw, hayabusa, plaso, oletools, bkcrack, CyberChef.
