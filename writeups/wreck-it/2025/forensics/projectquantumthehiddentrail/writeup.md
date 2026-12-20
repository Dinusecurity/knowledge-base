# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: Project Quantum: The Hidden Trail

- **Category:** Forensic
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** hombing

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
Aethelred's attack on our quantum research facility was highly sophisticated. The stolen data is not simply lost; it has been sent through unusual channels and protected by multiple layers of obfuscation. Your mission is to investigate the digital evidence. You need to look deeper than expected to find what is hidden, pay attention to unusual network chatter, and uncover the secrets stored in the system's memory. Success means connecting fragments from various sources to reveal the full story of the breach and recover the quantum data.
```

---

### 🔗 Attachment & Files

```
- Aethelred_Exfiltration.7z
```

---

### 🔍 How To Solve

We were given many files where I can't possibly mention them one by one so I'll mention the most useful one which is Readme.md. So in the readme we were given quite useful steps.

<img src="images/ProjectQuantum-1.png">
 
So next I searched for the image stegano script in the disk image (Server) to find the key parameter (Fernet key) and XOR key.

Hmm when I binwalked I found that there's a png here.

<img src="images/ProjectQuantum-2.png">

So alright then I binwalk -e. But I found an interesting folder and its content is a py script?
Wow unexpected. So I took the base64 and saved the xor key.

<img src="images/ProjectQuantum-3.png">

After that I tried again to extract the image file in the same file using the command line:

_`foremost -t png -i Server-Prod-Quantum.dd -o /tmp/carve_out`_

And yes I found the image. So now I'll extract the lsb from the image file so I created a simple script:

```python
from PIL import Image
import base64

img_path = "00196608.png"
out_path = "extracted_payload.bin"
img = Image.open(img_path)
pixels = list(img.getdata())
bits = []

for px in pixels:
    for channel in px[:3]:
        bits.append(str(channel & 1))

binstr = ''.join(bits)
delimiter = '1111111111111110'
i = binstr.find(delimiter)
if i == -1:
    i = binstr.rfind('1'*15)

if i != -1:
    data_bits = binstr[:i]
    b = bytearray()
    for j in range(0, len(data_bits), 8):
        byte = data_bits[j:j+8]
        if len(byte) < 8:
            break
        b.append(int(byte, 2))
    open(out_path, 'wb').write(b)
else:
    print('Ga ada data')
```

And we got the bin file. After I cat it I got the output:

`V1JFQ0tJVDYwe200eWIzM19ub3RfdDBkNHlfTTR5YmVlX25vdF90b21tb3JvdyEhIX0=`

After I decoded it, turns out this is the flag. Boom yeaaaaa

<img src="images/ProjectQuantum-4.png">

---

### 🏴 Flag Captured

```
WRECKIT60{m4yb33_not_t0d4y_M4ybee_not_tommorow!!!}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
