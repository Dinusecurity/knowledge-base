#!/usr/bin/env python3
# Template exploit pwntools.
# Pemakaian:
#   python3 solve.py            -> jalankan lokal
#   python3 solve.py GDB        -> lokal + attach gdb
#   python3 solve.py REMOTE     -> ke server soal
from pwn import *

exe = context.binary = ELF('./vuln', checksec=False)
# libc = ELF('./libc.so.6', checksec=False)
context.log_level = 'info'
# context.terminal = ['tmux', 'splitw', '-h']

HOST, PORT = 'chall.example.com', 1337

gdbscript = '''
b main
continue
'''

def start():
    if args.REMOTE:
        return remote(HOST, PORT)
    if args.GDB:
        return gdb.debug([exe.path], gdbscript=gdbscript)
    return process([exe.path])

io = start()

# ---- exploit di sini ----
offset = 0
payload = flat({offset: [
    # exe.sym.win,
]})
io.sendlineafter(b'> ', payload)
# -------------------------

io.interactive()
