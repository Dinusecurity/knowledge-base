# Save the Water

**Category:** Forensics · **Points:** 100 · **Solves at capture:** 61 · **Flag:** `COMPFEST18{b0r05_41r_vv0y_j4n64n_p3cu7_p3cu7_41_mu1u_dfmabfbfdadf}`

---

## Challenge Description

> My AI agent is running slowly; it keeps loading and never finishes.
> WARNING: the attachment contains active, dangerous malware — only run in isolation.

The attachment is `public.7z`, which extracts to a single large packet capture. The service at `REMOTE_HOST:7000` is a questionnaire — it asks 11 questions about what you find in the traffic, and hands over the flag only after all 11 are answered correctly.

**Do not run any of the executables you extract.** The warning is genuine. Archive extraction and static inspection are enough to solve the challenge completely.

---

## Initial Analysis

### Unpacking and sizing the capture

```bash
7z x public.7z
ls -lh public.pcap   # 181,688,328 bytes — about 173 MB
```

### Protocol triage with tshark

The first thing to do with any packet capture is get a bird's-eye view of who is talking to whom and what protocols are in play.

```bash
tshark -r public.pcap -q -z conv,ip
```

Almost all traffic is between two RFC1918 addresses: `192.168.100.10` and `192.168.100.20`. The machine at `.10` initiates every HTTP download, which identifies it as the victim.

A quick protocol breakdown reveals several distinct streams:

| Protocol | What it carries |
|---|---|
| HTTP | Downloads of `video.enc` and `private.676767` |
| TCP/4444 | Short authentication handshake |
| UDP/1234 (RTP) | Large multimedia stream |
| ICMP (ident 9999) | Timing covert channel — beacon messages |
| ICMP (ident 1337) | Data exfiltration — memory dump in chunks |

Each stream turns out to answer one or more of the 11 questions.

### What the HTTP requests reveal

```bash
tshark -r public.pcap \
  -Y 'http.request' \
  -T fields -e http.request.uri -e http.user_agent
```

The User-Agent header contains:

```text
Mozilla/5.0 (Windows NT; Windows NT 10.0; en-US) WindowsPowerShell/5.1.26100.8521
```

That PowerShell version string (`5.1.26100.8521`) is Q2. The victim downloaded two files: `video.enc` (an encrypted video) and `private.676767` (a password-protected archive). We need to crack both.

### The TCP/4444 authentication magic

Following the first TCP stream shows a raw binary handshake:

```text
de ad be ef 5f 41 55 54 48 5f 53 55 43 43 45 53 53
```

The printable suffix is `_AUTH_SUCCESS`; the leading four bytes (`de-ad-be-ef`) are the authentication magic asked for by Q3.

---

## The Vulnerability / Core Concept

This challenge is a layered forensics trail. There is no single vulnerability — instead, the attacker used several different exfiltration and steganography techniques, and the challenge asks you to reconstruct every layer:

1. **RTP stream over non-standard UDP port** — a video feed is sent via Real-time Transport Protocol on UDP port 1234. The RTP SSRC (a 32-bit stream identifier) is the answer to Q4.

2. **ICMP timing covert channel** — the inter-packet delay between ping requests encodes binary data. A gap of ~1 second = bit `0`; a gap of ~2 seconds = bit `1`. The payload text (`BEACON`) is a red herring — the information is in the *timing*, not the bytes. Decoding the first 272 delay intervals yields a 34-character ASCII string.

3. **ICMP data exfiltration** — a second ICMP stream (identifier `1337`) carries a Windows minidump split into thousands of numbered chunks, each prefixed with `EXFIL`. Reassembling them in sequence-number order recovers a 45 MB memory dump.

4. **AES key/IV recovery from memory** — the captured Python process was using PyCryptodome's AES to encrypt the video. Since the memory dump was taken while those values were live, the key and IV are plaintext-searchable in the dump.

5. **Archive chain** — decrypting the video reveals an authorization code. That code, combined with the timing-channel string, unlocks a nested chain of password-protected archives that ultimately yields the malware executable.

6. **PE overlay and static malware triage** — the final questions ask about the structure of the NSIS installer (PE overlay offset and size) and the developer of a privilege-escalation utility buried inside it. No execution required — `pefile` and `exiftool` are enough.

---

## Exploitation

### Step 1: Identify the RTP SSRC (Q4)

Wireshark does not always auto-detect RTP on non-standard ports. Force the dissector:

```bash
tshark -r public.pcap \
  -d udp.port==1234,rtp \
  -Y rtp \
  -T fields -e rtp.ssrc | sort -u
# -> 0x82e7d63a
printf '%d\n' $((0x82e7d63a))   # -> 2196231738
```

The script `reconstruct_rtp_h264.py` reassembles RFC 6184 H.264 NAL units from the RTP payloads. It handles single NAL, STAP-A (aggregated), and FU-A (fragmented) packet types. Run it after exporting the RTP CSV with tshark:

```bash
tshark -r public.pcap -d udp.port==1234,rtp -Y rtp \
  -T fields -e frame.number -e rtp.seq -e rtp.timestamp \
  -e rtp.marker -e rtp.payload > artifacts/rtp.csv
python3 reconstruct_rtp_h264.py
# wrote N bytes; packet NAL types={...}; dropped FU fragments=0
```

The resulting `.h264` file can be wrapped into a container and played back to read the authorization code displayed on screen.

### Step 2: Decode the ICMP timing covert channel (Q5)

Export the beacon ping timestamps:

```bash
tshark -r public.pcap \
  -Y 'icmp.type==8 && icmp.ident==9999' \
  -T fields -e frame.time_epoch -e icmp.seq > beacon.tsv
```

Decode the inter-packet delays into bits:

```python
times = [float(line.split("\t")[0]) for line in open("beacon.tsv")]

bits = "".join(
    "1" if curr - prev > 1.5 else "0"
    for prev, curr in zip(times, times[1:])
)

# The challenge tells us the result is 34 characters (272 bits).
message = bytes(int(bits[i:i+8], 2) for i in range(0, 272, 8))
print(message.decode())
# d0nt_ruN_th3_m4lw4r3_y4hh_82117caa
```

Important: there are 281 packets, giving 280 intervals. Taking all 280 produces a spurious trailing character. Stop at 272 bits (the challenge tells you the answer is 34 characters).

### Step 3: Reassemble the ICMP memory dump (Q6)

The script `reconstruct_icmp.py` does the heavy lifting. It parses the raw pcap, filters for ICMP echo requests with identifier `1337`, strips the `EXFIL` prefix from each payload, and joins the chunks in sequence-number order.

```bash
python3 reconstruct_icmp.py
# wrote 45109394 bytes from 32221 chunks to artifacts/exfil.dmp

md5sum artifacts/exfil.dmp
# c61e123e24a6025bc1aac86391385070
```

The script parses the pcap at the raw byte level (no tshark subprocess, no libpcap dependency), which matters here because we want to be completely sure we are not accidentally executing anything from the dump.

The file header is `MDMP` — a Windows minidump format.

### Step 4: Recover the AES key from memory (Q7)

The Python process that encrypted the video was dumped while the AES key and IV were still allocated in heap memory. A simple `strings` search finds them:

```bash
strings -a -n 16 artifacts/exfil.dmp | grep -E 'bd7bf|tr4pp'
# bd7bf788d62bdec9c219316da4487314
# y0u_g0t_tr4pp3d!
```

The key is 32 ASCII bytes (AES-256); the IV is 16 ASCII bytes (one AES block). The service wants them joined with an underscore:

```text
bd7bf788d62bdec9c219316da4487314_y0u_g0t_tr4pp3d!
```

### Step 5: Decrypt the video and read the code (Q8)

Export the encrypted file from the pcap:

```bash
mkdir http_objects
tshark -r public.pcap -q --export-objects http,http_objects
```

Decrypt with Python (avoids any ambiguity about whether the tool treats the key as ASCII or hex):

```python
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

KEY = b"bd7bf788d62bdec9c219316da4487314"
IV  = b"y0u_g0t_tr4pp3d!"

ct = Path("http_objects/video.enc").read_bytes()
pt = AES.new(KEY, AES.MODE_CBC, IV).decrypt(ct)
Path("video.mp4").write_bytes(unpad(pt, AES.block_size))
```

Playing the resulting MP4 shows an authorization code on screen: **`16031115`**.

### Step 6: Follow the archive chain to the malware (Q9)

The password for `private.676767` is the timing-channel string (Q5) concatenated with a suffix that the service reveals after Q6 is accepted:

```bash
OUTER_PW='d0nt_ruN_th3_m4lw4r3_y4hh_82117caa512de1cc679e2acb37092e10a6111c22'
7z x -p"$OUTER_PW" http_objects/private.676767
# -> fastAI.zip

7z x -p16031115 fastAI.zip
# -> fastloader.exe

sha256sum fastloader.exe
# be69c8c00b73aadbb26ca44707ec1d489f891d2e848dd7e834b8f881bcdeb33d
```

Do not run `fastloader.exe`. Hash it and move on.

The script `crack_wzaes_verifier.py` was written to crack WinZip-AES encrypted archives when you have only the PBKDF2 salt and 2-byte verifier and want to try a wordlist without fully decrypting every candidate. It derives 66 bytes of key material via PBKDF2-SHA1 and checks whether the last 2 bytes match the stored verifier — a fast filter before attempting a full AES decrypt. In this challenge the archive passwords were recovered via other means, but the script would be useful if you only had the archive and a wordlist.

```python
# crack_wzaes_verifier.py (key excerpt)
def check(password: bytes):
    keymat = hashlib.pbkdf2_hmac("sha1", password, SALT, 1000, 66)
    return password.decode() if keymat[-2:] == VERIFIER else None
```

### Step 7: PE overlay offset and size (Q10)

`fastloader.exe` is an NSIS installer. Its PE section table ends with `.rsrc` at raw offset `0x8800`, size `0xE00`, putting the overlay start at `0x9600`. Use `pefile` to confirm:

```python
import pefile
pe = pefile.PE("fastloader.exe")
offset = pe.get_overlay_data_start_offset()
size   = len(pe.__data__) - offset
print(f"{offset:08X}_{size:08X}")
# 00009600_046ECD9D
```

**The zero-padding is mandatory.** The remote checker rejects `9600_46ecd9d` and `0x9600_0x46ecd9d` even though they are numerically identical. Use exactly eight uppercase hex digits for each field. This tripped us up for a while.

### Step 8: Developer of the embedded privilege-escalation tool (Q11)

Extract `elevate.exe` from the Electron application bundle inside the NSIS installer:

```bash
mkdir nsis
7z x -onsis fastloader.exe
7z e -oelectron 'nsis/$PLUGINSDIR/app-64.7z' 'resources/elevate.exe'
exiftool electron/elevate.exe | grep -E 'Company Name|File Description|Comments'
```

Output:

```text
Comments           : Tool for elevating applications on the command line
Company Name       : Johannes Passing
File Description   : Elevate
```

Answer: `Johannes_Passing`.

Submitting all 11 answers returns the flag.

---

## Key Commands / Payloads

```bash
# Victim IP — conversation stats
tshark -r public.pcap -q -z conv,ip

# PowerShell version from User-Agent
tshark -r public.pcap -Y 'http.request' -T fields -e http.user_agent

# TCP/4444 auth magic
tshark -r public.pcap -q -z follow,tcp,hex,0

# RTP SSRC (force dissector on port 1234)
tshark -r public.pcap -d udp.port==1234,rtp -Y rtp -T fields -e rtp.ssrc | sort -u

# ICMP beacon timestamps
tshark -r public.pcap -Y 'icmp.type==8 && icmp.ident==9999' \
  -T fields -e frame.time_epoch > beacon.tsv

# Reassemble ICMP memory dump
python3 reconstruct_icmp.py

# Strings search for AES material in dump
strings -a -n 16 artifacts/exfil.dmp | grep -E 'bd7bf|tr4pp'

# Export HTTP objects
tshark -r public.pcap -q --export-objects http,http_objects

# PE overlay — pefile
python3 -c "
import pefile; pe = pefile.PE('fastloader.exe')
o = pe.get_overlay_data_start_offset()
print(f'{o:08X}_{len(pe.__data__)-o:08X}')
"
# 00009600_046ECD9D

# elevate.exe developer
7z e -oelectron 'nsis/\$PLUGINSDIR/app-64.7z' 'resources/elevate.exe'
exiftool electron/elevate.exe | grep 'Company Name'
```

---

## Flag

```
COMPFEST18{b0r05_41r_vv0y_j4n64n_p3cu7_p3cu7_41_mu1u_dfmabfbfdadf}
```

Complete answer table for reference:

| Q | Answer |
|--:|---|
| 1 | `192.168.100.10` |
| 2 | `5.1.26100.8521` |
| 3 | `de-ad-be-ef` |
| 4 | `2196231738` |
| 5 | `d0nt_ruN_th3_m4lw4r3_y4hh_82117caa` |
| 6 | `c61e123e24a6025bc1aac86391385070` |
| 7 | `bd7bf788d62bdec9c219316da4487314_y0u_g0t_tr4pp3d!` |
| 8 | `16031115` |
| 9 | `be69c8c00b73aadbb26ca44707ec1d489f891d2e848dd7e834b8f881bcdeb33d` |
| 10 | `00009600_046ECD9D` |
| 11 | `Johannes_Passing` |

---

## Key Takeaways

- **ICMP timing channels** encode information in inter-packet delays, not in packet content. If ICMP payloads look boring, check the timestamps. A 1 s / 2 s cadence is a classic binary encoding.

- **ICMP data exfiltration** is straightforward to implement (chunk the file, send one chunk per ping, use the sequence number as an index) and straightforward to detect in a pcap once you know to look for a non-standard payload prefix.

- **Memory forensics without a debugger** — if a process was dumped while it held cryptographic material in memory, `strings` on the dump often finds keys and IVs in plaintext, especially when the keys were originally ASCII strings (as they were here).

- **PE overlay math** — the overlay starts at `raw_offset(last_section) + raw_size(last_section)` and ends at the physical EOF. `pefile.get_overlay_data_start_offset()` does this automatically.

- **Zero-pad your hex answers** — CTF answer checkers are often strict about formatting. When the expected format says "hexadecimal", try zero-padded uppercase (`00009600`) before concluding your math is wrong. We wasted time here before spotting this.

- **Static-only malware triage** — you can answer questions about malware structure (PE sections, embedded archives, metadata, string tables) without executing a single byte. `7z`, `pefile`, `exiftool`, and a text editor are enough.

- Tools used: `tshark`, `7z`, `pefile`, `exiftool`, `hashlib` (PBKDF2), `Crypto.Cipher.AES`, and the three scripts in this directory (`reconstruct_icmp.py`, `reconstruct_rtp_h264.py`, `crack_wzaes_verifier.py`).
