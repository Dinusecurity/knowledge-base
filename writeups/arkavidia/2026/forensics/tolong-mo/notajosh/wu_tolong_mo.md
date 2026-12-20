# 📝 Writeup Forensics CTF — *Momo Ditipu Dapin*

## 📌 Challenge Description

> *“momo ditipu sama dapin, tolongin momo cari informasi penting yang dicuri dapruy”*

Pada challenge ini, diberikan sebuah file **PCAPNG** berisi traffic jaringan. Targetnya adalah menemukan data penting/flag yang dicuri oleh attacker melalui jaringan.

---

# ✅ Tools Used

* Wireshark / tshark
* Python3
* pycryptodome
* pyinstxtractor
* uncompyle6 / PyLingual
* 7z / pyzipper
* grep / sqlite3

---

# PHASE 1 — Recon (Traffic Analysis)

## 1. Protocol Identification

Capture berisi beberapa protokol utama:

| Protocol            | Evidence                     |
| ------------------- | ---------------------------- |
| HTTP                | Port 8080                    |
| SMTP-like plaintext | Port 1025                    |
| TCP Streams         | File transfer + exfiltration |

Traffic utama terjadi antara:

* Victim: `10.0.2.15`
* Server attacker: `10.106.151.187`

---

## 2. Suspicious HTTP Activity

### Endpoint ditemukan:

```bash
tshark -r chall.pcapng -Y "http.request" \
-T fields -e http.request.method -e http.request.uri
```

Hasil menunjukkan:

* `GET /report`
* `GET /download`
* `POST /submit`

---

## 3. File Transfer Evidence

### Download report ZIP

Traffic:

```
GET /report
Content-Disposition: filename="laporan.zip"
```

### Download encrypted payload

```
GET /download
Content-Disposition: filename="encrypted.bin"
```

### Upload stolen Firefox profile

```
POST /submit
filename="firefox_profiles.zip"
```

---

# PHASE 2 — Password Leak via SMTP

Capture juga memuat email SMTP plaintext pada port **1025**.

```bash
tshark -r chall.pcapng -Y "tcp.port==1025" \
-q -z follow,tcp,ascii,0
```

Ditemukan pesan berisi password ZIP:

```
pass: grahhgrahhboom
```

---

# PHASE 3 — Decrypt laporan.zip → laporan.xlsm

ZIP menggunakan WinZip AES encryption (method 99).

Dengan password dari SMTP:

```
grahhgrahhboom
```

Laporan berhasil didecrypt dan menghasilkan file:

```
laporan.xlsm
```

---

# PHASE 4 — Macro Analysis (VBA Payload)

File `.xlsm` adalah ZIP container.

Macro berada pada:

```
xl/vbaProject.bin
```

Macro berisi PowerShell base64 yang mendefinisikan:

```powershell
KeyString = "ARKAV{h4tI_hAti_Di_lnternet}"
IVString  = "CTFaRkaviDia10.0"
```

Namun ini bukan flag, melainkan AES key material.

---

# PHASE 5 — Decrypt encrypted.bin → EXE

Macro mendeskripsikan decrypt payload:

* AES-256-CBC
* Key = SHA256(KeyString)
* IV = IVString

Python decrypt:

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import hashlib

enc = open("encrypted.bin","rb").read()

KeyString="ARKAV{h4tI_hAti_Di_lnternet}"
IVString="CTFaRkaviDia10.0"

key = hashlib.sha256(KeyString.encode()).digest()
iv  = IVString.encode()

pt = unpad(AES.new(key,AES.MODE_CBC,iv).decrypt(enc),16)

open("decrypted.exe","wb").write(pt)
print(pt[:2])
```

Output:

```
b'MZ'
```

Payload berhasil menjadi EXE Windows.

---

# PHASE 6 — PyInstaller EXE Extraction

EXE ternyata PyInstaller-packed.

Tool digunakan:

```bash
wget https://raw.githubusercontent.com/extremecoders-re/pyinstxtractor/master/pyinstxtractor.py
python3 pyinstxtractor.py decrypted.exe
```

Hasil:

```
decrypted.exe_extracted/coba.pyc
```

---

# PHASE 7 — Decompile coba.pyc

```bash
python3 -m uncompyle6 decrypted.exe_extracted/coba.pyc > coba.py
```

Diperoleh source code malware:

```python
hex_vals = [59,33,59,52,...]
xored = ''.join(chr(h ^ 67) for h in hex_vals)
pwd = rot(xored)
```

Password ZIP dibuat dengan:

* XOR dengan 67
* ROT13

---

# PHASE 8 — Recover ZIP Password

Hitung:

```python
hex_vals = [59,33,59,52,45,50,53,38,49,42,49,34,55,37,53,54,44,45,34,55]

xored = ''.join(chr(h ^ 67) for h in hex_vals)
print(xored)
```

Output:

```
xbxwnqveriratfvuonat
```

ROT13:

```
kokjadirevengsihbang
```

✅ Password firefox_profiles.zip:

```
kokjadirevengsihbang
```

---

# PHASE 9 — Extract Stolen Firefox Profile

Decrypt ZIP:

```bash
7z x firefox_profiles.zip -p'kokjadirevengsihbang'
```

Extracted profile:

```
firefox_profiles/66a99has.default-release/
```

---

# PHASE 10 — Opening Firefox with Stolen Profile

```bash
firefox --no-remote -profile \
"/home/.../firefox_profiles/66a99has.default-release/"
```

Atau gunakan Profile Manager:

```bash
firefox -P
```

---

# ✅ Flag Recovery

Flag ditemukan di dalam data profile Firefox setelah extraction.

Final flag:

```
ARKAV{h4tI_hAti_Di_lnternet}
```

---

# 🎯 Conclusion

Challenge ini menunjukkan full chain attack:

1. Social engineering via report.xlsm
2. Macro dropper download encrypted payload
3. Payload decrypt → PyInstaller malware
4. Malware steals Firefox profiles
5. ZIP password hidden via XOR + ROT13
6. Exfiltration via HTTP POST
7. Flag recovered from decrypted artifacts

---

Kalau kamu mau, aku bisa rapihin writeup ini jadi format PDF atau template CTFtime markdown biar langsung submit.
