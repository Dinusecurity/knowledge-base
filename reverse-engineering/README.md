# Reverse Engineering

Membongkar dan memahami alur kerja executable (ELF/EXE) atau kode agar bisa menemukan logika/flag.

## Alur soal

```
Identifikasi binary ──► Strings & jalankan ──► Cari fungsi pengecek ──► Pahami transformasi ──► Balikkan / solve ──► Flag
```

Strategi pilih salah satu atau gabungkan: **baca statis** (decompiler), **amati dinamis** (debugger, ltrace), atau **serahkan ke solver** (z3/angr).

## Sinyal dari binary → pendekatan

| `file` / ciri | Pendekatan |
|---------------|------------|
| ELF/PE C/C++, tidak stripped | Ghidra/IDA, cari `main` |
| .NET assembly | dnSpy / ILSpy (hampir jadi source) |
| `.jar`, `.class` | jadx, Recaf, CFR |
| `.pyc`, exe PyInstaller (string `MEIPASS`) | `pyinstxtractor` → `pycdc` / `decompyle3` |
| String `UPX!` | `upx -d` |
| Go (string `runtime.`, `go.buildid`) | Ghidra + GoReSym |
| Rust (string `rustc`, `panicked at`) | cari `main::main`, panic message |
| `.wasm` | `wasm2wat`, `wasm-decompile`, Ghidra plugin |
| JavaScript ter-obfuscate | prettier, deobfuscate.io, eval di sandbox |
| APK | lihat [mobile-android](../mobile-android/README.md) |
| Binary berisi interpreter + bytecode sendiri | custom VM (level lanjut) |

---

## Level 1: Dasar

### Flag/perbandingan terlihat langsung
```bash
strings -n 6 bin | grep -iE 'flag|correct|wrong'
ltrace ./bin            # strcmp("input", "flag{...}") sering terlihat
strace ./bin
```

### Transformasi sederhana per karakter
- **Ciri:** loop di atas input dengan `xor`, `add`, `sub`, lalu bandingkan dengan array konstan.
- **Cara menemukan:** decompile fungsi pengecek, salin array konstan.
- **Eksploit:** balikkan operasinya di Python:
  ```python
  target = [0x12, 0x34, ...]
  print(bytes((t ^ 0x55) - i & 0xff for i, t in enumerate(target)))
  ```

### Bahasa managed
- .NET: dnSpy, cari tombol/handler "Check". Java: jadx. Python: decompile `.pyc`; jika versi Python baru gagal didecompile, baca disassembly `dis`.

### Packed sederhana
- UPX: `upx -d`. Header UPX diubah → perbaiki string `UPX!` dulu.

---

## Level 2: Menengah

### Ambil nilai di runtime
```bash
gdb ./bin
  b *0x401234             # breakpoint di cmp / strcmp
  r < input.txt
  x/s $rdi                # argumen string
  set $rax = 0            # paksa hasil
```
Patch: ubah `jne` ↔ `je` (Ghidra Patch Instruction, `radare2 -w`).

### Constraint kompleks → z3
```python
from z3 import *
flag = [BitVec(f'f{i}', 8) for i in range(32)]
s = Solver()
for c in flag: s.add(c >= 0x20, c <= 0x7e)
# s.add(...) salin constraint dari decompiler
if s.check() == sat:
    m = s.model(); print(bytes(m[c].as_long() for c in flag))
```

### Eksplorasi otomatis → angr
```python
import angr
p = angr.Project('./bin', auto_load_libs=False)
sm = p.factory.simulation_manager(p.factory.entry_state())
sm.explore(find=lambda s: b"Correct" in s.posix.dumps(1),
           avoid=lambda s: b"Wrong" in s.posix.dumps(1))
print(sm.found[0].posix.dumps(0))
```

### Anti-debug
- `ptrace(PTRACE_TRACEME)`, `IsDebuggerPresent`, cek timing, cek `/proc/self/status` TracerPid.
- Patch call-nya, atau di gdb `catch syscall ptrace` lalu ubah return value.

### Mengenali algoritma kripto
| Konstanta / pola | Algoritma |
|------------------|-----------|
| `0x67452301`, `0xEFCDAB89` | MD5 / SHA1 |
| `0x6A09E667` | SHA256 |
| `0x9E3779B9` | TEA / XTEA |
| S-box `63 7C 77 7B` | AES |
| Loop 256 + swap, `% 256` | RC4 |
| Tabel `0xEDB88320` | CRC32 |
Plugin: FindCrypt (Ghidra/IDA). Jika algoritma standar, cari kunci lalu dekripsi pakai library.

### Go / Rust
- Pulihkan nama fungsi (GoReSym); string Go tidak null-terminated (pointer + length).
- Fokus pada `main.*` dan fungsi yang memanggil perbandingan.

---

## Level 3: Lanjut

### Custom VM
- **Ciri:** loop besar `switch(opcode)` membaca array bytecode.
- **Langkah:** petakan setiap opcode → tulis disassembler kecil → baca program bytecode → balikkan logikanya atau ubah jadi constraint z3.

### Obfuscation
- Control flow flattening (OLLVM): dispatcher dengan state variable. Deobfuscate dengan D-810 (IDA), simbolik eksekusi, atau trace dinamis.
- Opaque predicate, junk code: abaikan, fokus ke data flow input.
- String terenkripsi: jalankan fungsi dekripsinya di debugger/emulator.

### Side-channel brute force
- Program mengecek karakter satu per satu dan berhenti saat salah → hitung instruksi per tebakan:
  ```bash
  perf stat -e instructions:u ./bin <<< "fla"
  ```
  atau valgrind `--tool=callgrind`, Intel Pin `inscount`.

### Self-modifying / unpacking custom
- Breakpoint setelah stub unpack (mis. pada `mprotect`/`VirtualProtect` atau jump ke region baru), dump memori, lalu analisis ulang.

### Emulasi
- Fungsi pengecek di arsitektur lain atau sulit dijalankan → emulasikan fungsinya saja dengan Unicorn/Qiling.

---

## Jalan buntu? Cek yang sering terlewat

- Input dibaca dengan ukuran tertentu (newline ikut dihitung)?
- Ada pengecekan di constructor/`init_array` atau TLS callback sebelum `main`?
- Signed vs unsigned dan overflow 8/32-bit saat membalik operasi?
- Endianness array konstan (dword vs byte)?
- Flag dibentuk dari beberapa bagian di fungsi berbeda?

## Tool

Ghidra, IDA Free, Binary Ninja, radare2/Cutter, gdb + pwndbg/GEF, x64dbg, dnSpy, jadx, pycdc, pyinstxtractor, angr, z3, Unicorn, upx, Detect It Easy.
