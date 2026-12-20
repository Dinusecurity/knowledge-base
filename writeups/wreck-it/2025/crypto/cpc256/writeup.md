# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: CPC256

- **Category:** Cryptography
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** otsug

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
Here is new digital signature schemes to present a technical support for a Central Bank Digital Currency (CBDC) implementation, focusing on the digital ringgit for Malaysian central bank, namely, Bank Negara Malaysia (BNM). Can you get the private key?

nc 157.230.150.185 9901
```

---

### 🔗 Attachment & Files

```
- nc 157.230.150.185 9901
- dist.py
```

---

### 🔍 How To Solve

In this challenge we were given an nc and the nc content is like this

<img src="images/CPC256-1.png">

So I created a simple script to solve it

```python
nc_text = r"""
Public key: (24426732147508758670496250440610089661514902848946300385118315977276803217626 : 113337925022592556826326576759615922641774202562376285149587184148491987452184 : 52468609395750863249199468087092607643310423248522221001341564058201459929732)
Message 1: hello world
Signature 1: (s1=249221308216057658691650798299467692712815743502829325705591991735491081072764907551501969504432392978802605648091986542940375823879301467992340517528040421452396739555111402467157876463797542249298817558011937768750866167974681085, R1=(28638114677427332175203043645024159616904206027366155631663960869764269840148 : 34267464523215244098545476952415966767967181912543748455447920418366678434058 : 74851370364407787931252720024186698756888424552605231244668632570371148048217), sigma1=83814198383102558219731078260892729932246618004265700685467928187377105751529)
Message 2: cryptography is fun
Signature 2: (s2=237912092545965450773259249801225310960047740686632108540592485949984547918663926631910590247804220337663408125912751930119462292130125304695830846289114079684752218025420790177711447117119114995054707878022311619828167219627284972, R2=(27156133598365441645082941182636647342595200760292517663722363696542762638359 : 17048646948517284958712596530622187191345950155401552696131159699679853962695 : 19962482371057170986092949943406310978655623499736406620894785984869707953870), sigma2=80010860488299999175959591355409115829153374134148110605875958426284632092221)
"""

def find_int(field, text):
    m = re.search(rf"{field}\s*=\s*([0-9]+)", text)
    if not m:
        raise ValueError(f"{field} not found in text")
    return int(m.group(1))
s1 = find_int("s1", nc_text)
s2 = find_int("s2", nc_text)
sigma1 = find_int("sigma1", nc_text)
sigma2 = find_int("sigma2", nc_text)

D = s1 - s2
S = sigma1 - sigma2

B = 256
twoB = 2**B

low = (D - twoB) // S
high = (D + twoB) // S

print("Searching:")
print("low  =", low)
print("high =", high)
print("interval size =", high - low)

candidates = []
for lam in range(low, high+1):
    a1 = s1 - sigma1*lam
    a2 = s2 - sigma2*lam
    if 1 <= a1 <= twoB and 1 <= a2 <= twoB:
        candidates.append((lam,a1,a2))

if not candidates:
    print("Tidak ditemukan kandidat. Periksa input.")
    sys.exit(1)

print(f"\nDitemukan {len(candidates)} kandidat. Menampilkan nilai penuh:")

for i,(lam,a1,a2) in enumerate(candidates,1):
    s = str(lam)
    print(f"\n-- Kandidat #{i} --")
    print("lambda =", s)
    print("startswith (20) =", s[:20])
    print("endswith  (20) =", s[-20:])
    print("alpha1 bitlen =", a1.bit_length(), "alpha2 bitlen =", a2.bit_length())

```

And after I ran it I found the candidate, I tried the first candidate and bingo

<img src="images/CPC256-2.png" />
</br>
<img src="images/CPC256-3.png" />

---

### 🏴 Flag Captured

```
WRECKIT60{3f4bc9f8c761a0d5e66ad17a854545554180f421ced7881dccaa7938030d0882}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
