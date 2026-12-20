# ICS / Hardware

Firmware, protokol industri, atau sinyal perangkat keras.

## Alur soal

```
Identifikasi artefak (PCAP industri / firmware / capture logic / rekaman radio / service live) ──► Decode lapisan fisik/protokol ──► Ekstrak data ──► Flag
```

## Sinyal dari soal → jalur

| Yang diberikan | Jalur |
|----------------|-------|
| PCAP dengan port 502 / 102 / 20000 / 47808 | Modbus / S7comm / DNP3 / BACnet |
| Host:port 502 live | interaksi Modbus |
| `.bin`/`.img` firmware router/IoT | ekstraksi firmware |
| Firmware kecil (KB), tanpa filesystem | bare-metal mikrokontroler |
| `.sal`, `.sr`, `.csv` dengan beberapa channel digital | logic analyzer (UART/SPI/I2C/CAN) |
| `.wav`, `.cu8`, `.cf32`, `.complex` | sinyal radio (SDR) |
| Trace daya (`.npy`, banyak array) | side-channel |

---

## Level 1: Dasar

### Modbus dari PCAP
```bash
tshark -r f.pcap -Y modbus -T fields -e modbus.func_code -e modbus.reference_num -e modbus.regval_uint16
```
Register 16-bit sering berisi ASCII: gabungkan nilai sebagai 2 byte big-endian.

Function code: 1 read coils, 2 read discrete inputs, 3 read holding registers, 4 read input registers, 5 write single coil, 6 write single register, 15/16 write multiple.

### Firmware: strings & ekstraksi
```bash
binwalk -Me firmware.bin
grep -rniE "flag|password|key" _firmware.bin.extracted/
find _firmware.bin.extracted -name "shadow" -o -name "*.pem" -o -name "*.conf"
```

### UART di capture logic
- Satu channel dengan idle high. Ukur lebar bit terkecil → `baud = 1 / lebar` (9600, 115200, ...). Decoder UART 8N1 di Logic 2/PulseView.

---

## Level 2: Menengah

### Modbus live
```python
from pymodbus.client import ModbusTcpClient
c = ModbusTcpClient('host', port=502); c.connect()
for unit in range(1, 10):
    r = c.read_holding_registers(0, count=100, slave=unit)
    if not r.isError():
        print(unit, b''.join(v.to_bytes(2,'big') for v in r.registers))
c.write_coil(0, True, slave=1)
```
Scan unit ID dan rentang alamat; soal sering meminta menulis coil/register tertentu agar proses "berubah" lalu flag muncul.

### S7comm / protokol lain
- `python-snap7` untuk membaca DB/Merker PLC Siemens. Di PCAP: dissector S7comm Wireshark.

### Emulasi firmware
```bash
qemu-arm -L ./squashfs-root ./squashfs-root/usr/sbin/httpd
```
Atau FirmAE untuk emulasi penuh. Lalu cari celah web/command injection di web admin (lihat [web](../web/README.md)).

### SPI & I2C
- SPI: 4 channel (CLK, MOSI, MISO, CS). Dump flash → gabungkan byte MISO setelah perintah read (`0x03`) → analisis seperti firmware.
- I2C: 2 channel (SDA, SCL). Lihat alamat device dan data read/write (EEPROM berisi secret).

### Radio OOK/FSK sederhana
- Universal Radio Hacker: autodetect modulasi & symbol rate → bit → cari preamble/sync word → decode (Manchester/NRZ) → byte.
- Sensor 433 MHz umum: `rtl_433 -r capture.cu8`.
- Audio digital mode: POCSAG, DTMF, APRS → `multimon-ng`.

---

## Level 3: Lanjut

### Firmware bare-metal
- Tentukan arsitektur (ARM Cortex-M, AVR, ESP32 Xtensa, RISC-V) dan base address dari vector table (reset handler menunjuk ke flash, mis. `0x08000000` untuk STM32).
- Ghidra + SVD-Loader untuk nama register peripheral; cari string & handler UART.
- Emulasi fungsi tertentu dengan Unicorn bila butuh nilai runtime.

### Firmware terenkripsi
- Cari kunci di bootloader atau versi firmware lama yang belum terenkripsi; bandingkan header antar versi.

### CAN bus
- Decode frame (ID + ≤ 8 byte data). Cari ID yang berubah sesuai aksi (rem, pintu), gunakan DBC jika ada. Tool: `candump`/`cantools`, SavvyCAN.

### Side-channel (power analysis)
- CPA terhadap AES: korelasikan trace dengan Hamming weight `Sbox[pt ^ k]` untuk tiap byte kunci, ambil korelasi tertinggi.
  ```python
  import numpy as np
  # traces: (N, T), pts: (N, 16)
  for b in range(16):
      best = max(range(256), key=lambda k: np.max(np.abs(np.corrcoef(hw[sbox[pts[:,b]^k]], traces.T)[0,1:])))
  ```
- Timing: waktu respons bertambah per karakter benar → brute per karakter.

### Radio lanjut
- PSK/QAM, protokol custom dengan CRC/whitening: GNU Radio flowgraph untuk demodulasi, lalu reverse struktur paket.

---

## Jalan buntu? Cek yang sering terlewat

- Endianness register Modbus (word swap pada nilai 32-bit/float)?
- Unit ID selain 1?
- Baud rate tidak standar, atau UART invert/parity?
- Base address & arsitektur di Ghidra benar (lihat apakah referensi string ter-resolve)?
- Sample rate rekaman radio sesuai metadata?

## Tool

binwalk, unsquashfs, FirmAE, qemu, Ghidra, Saleae Logic 2, PulseView, URH, GNU Radio, rtl_433, multimon-ng, pymodbus, python-snap7, cantools, ChipWhisperer.
