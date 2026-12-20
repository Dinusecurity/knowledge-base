#!/usr/bin/env python3
"""Filter WinZip AES candidates by its 2-byte PBKDF2 password verifier."""
import hashlib
import multiprocessing as mp
import sys

SALT = bytes.fromhex(sys.argv[1])
VERIFIER = bytes.fromhex(sys.argv[2])
WORDLIST = sys.argv[3]

def check(password: bytes):
    keymat = hashlib.pbkdf2_hmac("sha1", password, SALT, 1000, 66)
    return password.decode("utf-8", "replace") if keymat[-2:] == VERIFIER else None

if __name__ == "__main__":
    with open(WORDLIST, "rb") as f:
        words = [line.rstrip(b"\r\n") for line in f]
    with mp.Pool() as pool:
        for hit in pool.imap_unordered(check, words, chunksize=100):
            if hit is not None:
                print(hit, flush=True)
