# Binary Exploitation (Pwn)

Mengeksploitasi bug memori pada program terkompilasi (buffer overflow, heap, format string, ROP) untuk mendapatkan shell.

## Alur soal

```
checksec ──► Cari bug (fungsi berbahaya) ──► Tentukan primitive (overwrite / leak / write-what-where) ──► Bypass mitigasi ──► Shell / baca flag
```

Template solver: [templates/pwn-template.py](../templates/pwn-template.py). Jika libc diberikan, patch binary dengan `pwninit` agar perilaku lokal sama dengan remote.

## Sinyal dari binary → dugaan teknik

| Yang terlihat | Dugaan |
|---------------|--------|
| `gets`, `scanf("%s")`, `read(0, buf, 0x100)` dengan buffer kecil | stack overflow |
| Ada fungsi `win`/`flag`/`system("cat flag")` | ret2win |
| `printf(buf)` | format string |
| Menu `alloc / free / edit / show` | heap |
| Ukuran dari user dibandingkan dengan `int` | integer overflow / signedness |
| `seccomp` di binary | ORW (open-read-write) |
| Binary static, tanpa libc | ROP dari gadget binary, `execve` syscall, SROP |

## Mitigasi → cara melewatinya

| Mitigasi | Bypass umum |
|----------|-------------|
| NX | ROP / ret2libc |
| Canary | leak (format string, read tanpa null), brute per byte pada fork server |
| ASLR | leak alamat libc → hitung base |
| PIE | leak alamat binary, partial overwrite 1-2 byte |
| Full RELRO | target selain GOT: return address, `__free_hook` (glibc < 2.34), FSOP, `exit` handlers |

---

## Level 1: Dasar

### Overwrite variabel lokal
- **Ciri:** `if (x == 0xdeadbeef) system("/bin/sh")` dengan buffer sebelum `x`.
- **Eksploit:** `b'A'*offset + p32(0xdeadbeef)`.

### ret2win
```python
from pwn import *
elf = context.binary = ELF('./vuln')
io = process(); io.sendline(cyclic(200)); io.wait()
offset = cyclic_find(io.corefile.read(io.corefile.rsp, 4))
payload = flat(b'A'*offset, elf.sym.win)
```
Crash di `movaps` (x64)? Tambahkan gadget `ret` sebelum alamat fungsi (stack alignment).

### ret2shellcode
- NX mati dan alamat buffer diketahui/bocor: `asm(shellcraft.sh())` lalu lompat ke buffer.

---

## Level 2: Menengah

### ret2libc (leak lalu system)
```python
rop = ROP(elf)
rop.puts(elf.got.puts); rop.main()
io.sendline(flat(b'A'*offset, rop.chain()))
leak = u64(io.recvline().strip().ljust(8, b'\0'))
libc.address = leak - libc.sym.puts
rop2 = ROP(libc)
rop2.raw(rop2.find_gadget(['ret'])[0])
rop2.system(next(libc.search(b'/bin/sh\0')))
```
- Libc tidak diberikan: cari versinya dari 2-3 leak di libc.rip / libc.blukat.me.
- `one_gadget libc.so.6` untuk shell satu alamat (cek constraint register).

### Format string
- **Cara menemukan:** input `%p.%p.%p.%p` mencetak alamat.
- **Leak:** `%N$p` untuk canary, alamat libc, PIE, stack.
- **Write:** `fmtstr_payload(offset, {elf.got.printf: libc.sym.system})`.
- Target: GOT, return address, `__fini_array` (untuk loop kembali ke `main`).

### Leak canary / PIE
- Overwrite byte null canary lalu baca output (`puts`/`printf %s` ikut mencetak canary).
- PIE: leak alamat return di stack, atau partial overwrite 12 bit terakhir yang tidak acak.

### Gadget kurang
- `ret2csu` (gadget di `__libc_csu_init`, binary lama), `ret2dlresolve` (tanpa leak), stack pivot `leave; ret` ke buffer lain.

### Seccomp → ORW
```bash
seccomp-tools dump ./vuln
```
`execve` diblok → ROP/shellcode `open("flag") → read → write`. Jika `open` diblok coba `openat`, atau `x32 ABI`/`retfq` ke mode 32-bit.

---

## Level 3: Lanjut

### Heap glibc
Pahami bin yang terlibat: tcache (≥ 2.26), fastbin, unsorted, small, large.

| Bug | Teknik |
|-----|--------|
| Use-after-free / double free | tcache poisoning, fastbin dup |
| Heap overflow | overwrite size/fd chunk berikutnya, overlapping chunk |
| Off-by-one / off-by-null | House of Einherjar, poison null byte |
| Chunk ke unsorted bin | leak `main_arena` → base libc |

- glibc ≥ 2.32 safe-linking: `fd = target ^ (chunk_addr >> 12)` → perlu leak heap.
- glibc ≥ 2.34: `__malloc_hook`/`__free_hook` dihapus → target FSOP (`_IO_list_all`, House of Apple/Emma), `exit` handlers, atau stack (leak `environ`).
- Debug: `heap`, `bins`, `vis_heap_chunks` (pwndbg). Rujukan teknik: how2heap.

### SROP & stack pivot
- Gadget `syscall` + kontrol `rax=15` → `SigreturnFrame` untuk set semua register.

### FSOP
- Overwrite struct `FILE` (`_IO_2_1_stdout_`) untuk leak (ubah `_IO_write_base`) atau eksekusi (vtable, `_wide_data`).

### Kernel pwn
- Module `.ko` dengan bug (UAF, overflow) → ret2usr / overwrite `modprobe_path` / `commit_creds(prepare_kernel_cred(0))`.
- Lingkungan: ekstrak `initramfs`, jalankan di qemu dengan `-s` untuk gdb, matikan KASLR saat debug.

---

## Jalan buntu? Cek yang sering terlewat

- Lokal berhasil tapi remote gagal → libc/loader berbeda (pakai `pwninit`), buffering output, atau newline.
- `scanf` berhenti di whitespace (`0x20`, `0x0a`, `0x09`...) dan `gets` di `0x0a`; hindari byte itu di payload.
- `read` tidak menambahkan null byte → bisa jadi sumber leak.
- Ukuran negatif yang lolos pengecekan `if (n < 64)`.
- Binary 32-bit: argumen lewat stack, bukan register.

## Tool

pwntools, gdb + pwndbg/GEF, checksec, ROPgadget/ropper, one_gadget, pwninit, seccomp-tools, libc-database.
