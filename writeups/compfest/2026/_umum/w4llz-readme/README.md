# COMPFEST CTF 2026 — Writeups & Solutions

> 🥇 **1st place** — Team **W4llz**

Solutions, exploits, and detailed writeups for challenges solved during **COMPFEST CTF 2026** (COMPFEST18), where **Team W4llz** finished in **1st place**.

- **Event:** COMPFEST CTF 2026 (COMPFEST18)
- **Placement:** 🥇 1st place
- **Team:** W4llz
- **Dates:** 29 August 2026 00:00 UTC – 31 August 2026 00:00 UTC
- **Platform:** CTFd
- **Flag format:** `COMPFEST18{...}`
- **Author:** [@hax1ng](https://github.com/hax1ng)
- **Challenges solved:** 15

---

## Solved Challenges

Each challenge has its own directory with a full writeup (`README.md`) plus the final
solve scripts / exploit source. Points shown are the dynamic-scoring value captured at
solve time; **Solves** is the public scoreboard count for that challenge at the moment our
solve was recorded — several of the harder challenges were still unsolved on the mirror at
that point.

### 🔗 Blockchain

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| The Timekeeper's Paradox | 500 | 0 | [writeup](blockchain/the-timekeepers-paradox/) |
| BlockJail | 500 | 0 | [writeup](blockchain/blockjail/) |
| Phantom Ledger | 100 | 212 | [writeup](blockchain/phantom-ledger/) |

### 🔐 Cryptography

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| NacreVault | 500 | 0 | [writeup](crypto/nacrevault/) |
| The 67th Line | 100 | 141 | [writeup](crypto/the-67th-line/) |

### 🔎 Forensics

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| The Apex Affair | 500 | 0 | [writeup](forensics/the-apex-affair/) |
| Intern | 331 | 14 | [writeup](forensics/intern/) |
| BurhanGuild Loader Incident | 100 | 175 | [writeup](forensics/burhanguild-loader-incident/) |
| Save the Water | 100 | 61 | [writeup](forensics/save-the-water/) |

### 💥 Pwn / Binary Exploitation

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| menfess *(Linux kernel, AArch64)* | 500 | 0 | [writeup](pwn/menfess/) |
| The Matrix *(MIPS)* | 500 | 0 | [writeup](pwn/the-matrix/) |
| redis-cli 0-day | 176 | 19 | [writeup](pwn/redis-cli-0-day/) |
| 未来日記 (Mirai Nikki) | 100 | 66 | [writeup](pwn/mirai-nikki/) |

### 🧩 Reverse Engineering

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| IT'S ME, BURHAN! | 500 | 1 | [writeup](rev/its-me-burhan/) |

### 🌐 Web

| Challenge | Points | Solves | Writeup |
|-----------|:------:|:------:|---------|
| TapTap | 500 | 0 | [writeup](web/taptap/) |

---

## Notable Solves

A good chunk of this set was on the hard end of the scoreboard — eight 500‑point
challenges and one that only ever landed a single public solve:

- **IT'S ME, BURHAN!** (rev, 500) — 1 solve on the scoreboard. A Java `BurhanQuest`
  terminal where the admin password genuinely "lives in the guild itself."
- **menfess** (pwn, 500) — an AArch64 **Linux kernel** exploit: a function-pointer
  overwrite plus a missing bounds check, chained through a forged `subprocess_info`
  queued on a kernel workqueue to `chmod` the flag.
- **The Matrix** (pwn, 500) — a **MIPS** challenge solved blind, with staged writes and
  hand-written MIPS shellcode working around cache-coherency quirks.
- **The Timekeeper's Paradox** (blockchain, 500) — a proxy **storage-collision** feeding
  **oracle price manipulation** across a multi-contract DeFi protocol.
- **NacreVault** (crypto, 500) — recovering a ternary secret via **lattice reduction / CVP**.
- **The Apex Affair** (forensics, 500) — a full intrusion reconstruction from an AD1 disk
  image and a memory dump, including a custom AD1 parser and a .NET single-file bundle
  extractor.
- **TapTap** (web, 500) and **BlockJail** (blockchain, 500) round out the 500-point sweep.

---

## About the Event

COMPFEST CTF is the capture-the-flag competition of **COMPFEST**, one of the largest
student-run IT events in Indonesia, organized by the Faculty of Computer Science at
Universitas Indonesia. The 2026 edition (COMPFEST18) ran as a 48-hour jeopardy-style CTF
spanning Blockchain, Cryptography, Forensics, Pwn, Reverse Engineering, Web, and Misc.

## Repository Layout

```
.
├── blockchain/
├── crypto/
├── forensics/
├── pwn/
├── rev/
└── web/
```

Each `<category>/<challenge>/` directory contains:

- `README.md` — the writeup (analysis → vulnerability → exploitation → flag → takeaways)
- the final solve scripts / exploit source and, where useful, the relevant challenge source

### A note on artifacts

Large or hazardous challenge artifacts are **intentionally not committed**: multi-gigabyte
disk images and memory dumps, packet captures, and — for the forensics challenges — the
**live malware samples** the organizers shipped. The writeups describe these artifacts in
full and reproduce the reasoning; only the small, safe analysis tooling and solve scripts
are included here. See [`.gitignore`](.gitignore) for the exclusion rules.

## Disclaimer

Everything here targets intentionally-vulnerable challenges built for an authorized CTF and
is published for educational purposes. Do not point these techniques at systems you don't
own or have permission to test. Any remote endpoints referenced in scripts are redacted to
`REMOTE_HOST` placeholders.
