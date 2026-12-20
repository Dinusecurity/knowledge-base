# Networking

Membedah lalu lintas dan protokol jaringan (umumnya lewat tangkapan PCAP).

## Alur soal

```
Gambaran umum PCAP ──► Protokol & percakapan dominan ──► Follow stream / export objek ──► Ekstrak & decode data ──► Flag
```

## Gambaran umum (selalu pertama)

```bash
capinfos f.pcap
tshark -r f.pcap -qz io,phs            # protocol hierarchy
tshark -r f.pcap -qz conv,tcp          # percakapan TCP
strings f.pcap | grep -iE 'flag|ctf'
```
Wireshark: *Statistics → Protocol Hierarchy / Conversations*, *File → Export Objects*.

## Sinyal dari PCAP → dugaan

| Yang terlihat | Dugaan |
|---------------|--------|
| HTTP/FTP/SMB/TFTP mendominasi | file ditransfer → export objects |
| Banyak query DNS dengan subdomain acak/panjang | DNS exfiltration |
| ICMP dengan payload bervariasi | ICMP exfiltration |
| Telnet, FTP, HTTP Basic, SMTP, POP3 | kredensial plaintext |
| TLS saja | butuh key log / private key |
| 802.11 + EAPOL | crack WPA lalu dekripsi |
| USB (`usb.capdata`) | keyboard / mouse HID |
| TCP ke port tinggi dengan data acak | C2 / protokol custom |
| Modbus, S7comm, DNP3 | lihat [ics-hardware](../ics-hardware/README.md) |

---

## Level 1: Dasar

### Flag/kredensial plaintext
- Follow TCP/HTTP stream pada percakapan terbesar. *Tools → Credentials* untuk kredensial FTP/HTTP/Telnet.

### File yang ditransfer
```bash
tshark -r f.pcap --export-objects http,out/
tshark -r f.pcap --export-objects smb,out/
```
FTP-DATA: follow stream lalu "Save as raw". Cek ulang hasilnya dengan `file`.

### Filter yang sering dipakai
```
http.request.method == "POST"
http contains "flag"
tcp.port == 4444
ftp || ftp-data
frame contains "PK"
```

---

## Level 2: Menengah

### DNS exfiltration
```bash
tshark -r f.pcap -Y "dns.flags.response==0" -T fields -e dns.qry.name | awk -F. '{print $1}' | uniq
```
Gabungkan potongan sesuai urutan, lalu decode (hex/base32/base64).

### ICMP exfiltration
```bash
tshark -r f.pcap -Y "icmp.type==8" -T fields -e data | xxd -r -p > out
```

### USB keyboard
```bash
tshark -r f.pcap -Y usb.capdata -T fields -e usb.capdata
```
Byte ke-3 adalah keycode HID; byte pertama modifier (Shift). Map ke karakter dengan tabel HID Usage (0x04 = `a`, 0x1e = `1`, 0x28 = Enter).

### Dekripsi TLS
- Ada `sslkeylog.txt`: *Preferences → Protocols → TLS → (Pre)-Master-Secret log filename*.
- Ada private key RSA dan cipher suite tanpa (EC)DHE: masukkan ke *RSA keys list*.

### Wi-Fi WPA
```bash
aircrack-ng -w rockyou.txt cap.pcap
```
Lalu *Preferences → IEEE 802.11 → Decryption keys* (`wpa-pwd`).

### Hash NTLM dari SMB
- Ekstrak NTLMv2 (NetworkMiner atau tshark field `ntlmssp`) → `hashcat -m 5600`. Password bisa dipakai untuk dekripsi SMB3.

---

## Level 3: Lanjut

### Covert channel di header
- Data disisipkan di TTL, IP ID, TCP sequence, urgent pointer, port sumber, atau timing antar paket. Ekstrak field per paket dan decode:
  ```bash
  tshark -r f.pcap -T fields -e ip.ttl | python3 -c "import sys;print(bytes(int(x) for x in sys.stdin.read().split()))"
  ```

### Protokol custom / C2
- Cari pola: header tetap, field panjang, XOR dengan kunci berulang. Jika binary C2 tersedia, reverse untuk mendapat kunci lalu dekripsi stream.
- Dekode pakai scapy:
  ```python
  from scapy.all import rdpcap, TCP, Raw
  data = b''.join(p[Raw].load for p in rdpcap('f.pcap') if p.haslayer(TCP) and p.haslayer(Raw) and p[TCP].dport == 4444)
  ```

### USB mouse
- Ambil `dx, dy` (signed byte) dan status klik, akumulasi posisi, plot titik saat tombol ditekan (matplotlib) untuk melihat tulisan.

### Rekonstruksi file terfragmentasi
- File dikirim lewat UDP/paket tidak berurutan: urutkan berdasarkan sequence di payload, buang duplikat, gabungkan.

### Traffic terkompresi/terenkripsi berlapis
- HTTP `Content-Encoding: gzip`/`br`, WebSocket (masking), HTTP/2, QUIC (butuh key log). Pastikan Wireshark mendekode setiap lapisan.

---

## Jalan buntu? Cek yang sering terlewat

- Ada stream di UDP (bukan hanya TCP)?
- Port non-standar yang tidak dikenali Wireshark? Pakai *Decode As*.
- Retransmission/duplikat yang membuat data ganda?
- Data di paket response, bukan request?
- Timestamp antar paket membentuk pola (biner/Morse)?

## Tool

Wireshark, tshark, scapy, NetworkMiner, zeek, tcpflow, aircrack-ng, CyberChef.
