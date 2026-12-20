# Write Up Reverse Engineering LKS Pemalang 2025

## password

Diberikan file executable linux yang not stripped.

```bash
┌──(naren㉿NarenTzy)-[~/…/LKS-Pemalang/Rev/password/dist]
└─$ file chall
chall: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 4.4.0, BuildID[sha1]=a21f07446e6e25daa2fef7bfc16f50f4658f245c, not stripped
```

Di sini kita coba jalankan file tersebut.

```bash
┌──(naren㉿NarenTzy)-[~/…/LKS-Pemalang/Rev/password/dist]
└─$ ./chall
Enter the password: asede konzzz
Incorrect password length!
```

FIle tersebut akan meminta kita passworrd untuk dimasukkan, karena kita tidak tau passwordnya kita coba decompile file tersebut menggunakan IDA Pro.

![image.png](Image/image.png)

Di sini ada beberapa fungsi yang terlihat jelas (karena filenya not stripped), salah satunya adalah fungsi `check_password` dan `reveal_flag` . Di sini kita coba analisa fungsi `check_password` terlebih dahulu.

![image.png](Image/image%201.png)

Pada fungsi `check_password` terdapat strings yang kelihatan seperti password, mungkin strings tersebut adalah password yang diminta dari file ini. Langsung saja kita coba jalankan lagi file tersebut dan memasukkan strings `cH4l3nG3` sebagai passwordnya.

```bash
┌──(naren㉿NarenTzy)-[~/…/LKS-Pemalang/Rev/password/dist]
└─$ ./chall
Enter the password: cH4l3nG3
LKSPML{gg_now_you_are_the_real_rev_master}
```

FLAG : **`LKSPML{gg_now_you_are_the_real_rev_master}`**

---

## pyc

Diberikan file `chall.cpython-312.pyc` yang adalah file yang sudah dicompile menggunakan python, untuk mendecompile file tersebut kita bisa menggunakan tools dari web yaitu [https://www.decompiler.com/](https://www.decompiler.com/).

Setelah didecompile maka akan muncul source code asli dari file .pyc tersebut. Begini source codenya.

```python
import random
from base64 import b64encode

random.seed(1337)
secret = random.randbytes(16)

flag = input('Enter the flag: ')
encrypted = ''

for i in range(len(flag)):
    encrypted += chr(ord(flag[i]) ^ secret[i % len(secret)])
encrypted = b64encode(encrypted.encode()).decode()
print(f'Encrypted: {encrypted}')
```

Lalu diberikan juga file `flag.txt` yang isinya :

```
Encrypted: T0Z2w442wq/ClMKcw5x0w5vDq8Kiw5zDisOcb2hBw4Eawo3Ci8Kzw514w7bDl8K6w5jDjsOdXH5Rw78PworCjMKzw5d2w6rDrMKiw5zDpcOGZmhBw4EIwozCsMKJw4Rkw73DtQ== 
```

Oke jadi dapat disimpulkan kalau isi file `flag.txt` adalah hasil encrypt dari file `chall.py` . Jadi tujuan kita adalah membuat script untuk mendecrypt isi dari file `flag.txt` .

```python
import random
from base64 import b64decode

dec = "T0Z2w442wq/ClMKcw5x0w5vDq8Kiw5zDisOcb2hBw4Eawo3Ci8Kzw514w7bDl8K6w5jDjsOdXH5Rw78PworCjMKzw5d2w6rDrMKiw5zDpcOGZmhBw4EIwozCsMKJw4Rkw73DtQ=="
random.seed(1337)
secret = random.randbytes(16)

decode = b64decode(dec.encode()).decode()
flag = ''

for i in range(len(decode)):
    flag += chr(ord(decode[i]) ^ secret[i % len(secret)])

print(flag)
```

Oke jadi urutan decryptnya adalah decode base64 terlebih dahulu, lalu hasil dari decode tersebut akan di XOR menggunakan key dari variabel secret.

```
┌──(naren㉿NarenTzy)-[~/…/LKS-Pemalang/Rev/pyc/dist]
└─$ python3 decrypt.py
LKSPML{pyc_compiled_and_xor_with_static_random_seed_so_easy}
```

**`LKSPML{pyc_compiled_and_xor_with_static_random_seed_so_easy}`**

---

## snake

Diberikan file [**`chall.py`**](http://chall.py) yang berisi seperti ini :

```python
_ = lambda __ : __import__('zlib').decompress(__import__('base64').b64decode(__[::-1]));exec((_)(b'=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'))
```

Kelihatannya file tersebut sudah ter-obfuscate, urutan deobfuscatenya sudah kelihatan yaitu stringsnya dibalik dahulu, lalu didecode menggunakan base64, lalu decompress menggunakan zlib.

```python
import zlib, base64

with open("chall.py", "r") as f:
    data = f.read()
    
    clear = data.split("b'")[-1].split("'")[0]

    clear = clear[::-1]
    clear = base64.b64decode(clear)
    data = zlib.decompress(clear).decode()

    print(data)
```

Output :

```
exec((_)(b'==gUu6QdP8/fffe/adrh0EhvD967dR1vmssNmEGOFAz3313IS+JKJqD948pA5yLFwQwPwxrCpQEEA5l2xRCEvw8BriULYA4RQAGRHWb38xsYiccLv0LlUWypj2BxGO+0hWlL4BlVrFelTx6z0cpFzwIiI0zojZZwKnEFL1UN6KKr4HApqwIQtY841/H6V2W+a285P0XnO5CphfdM3kfsHMbOPIE+73vuY1qNFoBPoZk0fNYnE3pkTyVSswRT8sO+H1FSHnAwk0q5t0heNQpxXmEbwCTrzqzFKvabFGuud0zgaoGjJReXjm4svIzJiJ1E2N+6VooJ2WrHQUwvdjaOByAwy9HA08ML/2kKSWrLN2GT4rRZWvWsaCxWodwTM4TPcyYkyzBGYNBD4y8ujFE/P6L0a/rmC12BKl4f3WLxVue/5tg8By57A2qe1KPQc55IK4ZT8OolryBZS/jSg0/TAaSUvLfA7aV9RmFBebtf1G2TI1gU40RybBSN2ano6QSiUYMwRVpp8vpZE3XdvLEKaRAvGLXXvkyI+tC+qxDvOkHJTFEQwga1DnVt3tPoIOGQRoy890fXW3n86P2955Mwo/aKZBfyTlbtsbSWRxkj9Q3nXjE7JLO7zDBeHe2ujAJYr7CgxmVBCNrYOGi51GtMIdEcCf0ckNeZWlkdHnkvQy71PHrglpRe6YO12t9mx3+7hwskGPOmtKlWOU71NIyeKCCBqHkI3DK2jIZYvP6e7xGJMAay83sCSLTxqAnUdVp0YfeK8cCG4iG3+IPI0XJxv+38I6wkXFUHzTX4mHtXwq2SkvwPzxQuCixVPJUnSa6rTHWra6K+GrrSVge12qhCXGSkRiG6SlDpGmKm0O0hKaWOf+FuvACYvq6Ex7ev4+AsBdnj2oFY5aRBvSLdt+2T4+Hliibr0q/9Dc02mNoLX76WOPs0MCzLPhaISuigzwN3C+a48SYxD1n/k4rQibJ24Gzs2iIINtj/f4THTNqkfjI/UNkhKeKe/gik3iqObhT3tnwUix55pnUjlJvjfGdYboWyVb2uDd2hsS6yyWUx93ooAfx8D7yn7qd136/xy+pv44VeUe5wFCJsx36MCaqzeImYcBnimLO4Qw72r54H/uw6fupHkT/bUj2z6ZLN/YCHRFsURqJUBh0S5fsSNlbKP93aSISUhURMhMqcnaB1cCn3jZZcz8wndjH8dYDNHGV3vVlN+DGyH2m7PpTYxAOZq8s5351jHITJczTMxXPweRr8FrinIbE/LdF25PcqcfJkyHW1/56prS/LNl2VqxHOfMtAbRkt+7/KLO20tMbH7kNJ6I3CB2KVc/9riCkJR7wNK9JBskWbv/pJX45TGB9p9dhWQv1UV9ngHFenAGqhys8FfUX2qip45/BBnon0ikhh14kl8v93XyqTLTAYEx6LcUBPgiP2n9FL8NqW3ZOkWkGQlkyQYc13ud3wBYkORtDlqnceYoKSSZbESCf7WkJgSl6rO/0qfH/hrEv5eytPkbPGJEZDKABJZzrE9ed473vI6FeAzZwwp3c23woAc6Xp4oKZPKVX2UEuDFu6bhhSjmh4NoO6VE8vF11KNKf4BduusN0+tUUwGPXqi2PT9fHpcFK9GGnsRAnOVA/X3PdIP11NRGExU/TeHGWiscAnUrySi+zUyBL55ccqiLs9xFCPAPgnBp+IwQ2vea4aqi1eGJ3jZ3jI3AtL+KN+6HC+TUgFSZgvPw9Z7unyl4ALHg91vkwEAeuZTDVnE1e1rtVajjEkPICF6STCkcj2G99uL2K9pnG5dfFn24BFwqvz3xA60NExrtKnBztBYRf4DzKWTrPE6sG/Ech8zng8VRBoOBKFRaPn13QHLlhxw8cz30cqJ73LDKGdomsgLGRdk7blT7qnIZ2IQ67XS7pRWH4epPptUu3ovLd5675keEazy72r2oA1b55XOGgtRCX3jR0OlYOG7gD/cbohpNOQJPyxwDjAHTvai5A+agLumqVIxf76GhT0jTkFw8gqR3i3WJxjfeV4jtpJUByx/oIWwCwtP1ac/m/O74Dwl0Ye9oi7fGvez/AaQVYjkFXK3DFSA3UkqV1ueB4hAj7To7g95akIj8Vsid9Ix1g8d8w33WqErcA+WDYKSKhIDJotaa6xJgbeeLISzvpJWBy+PgN88iMn/yrCGmTlub5FmBYZISVZEWRNy6p2vk7XuHSCRV89KuShsaaUdFhhzVlPTUFbCWrGfJ7eGdlzWAHRT/qB5GDZmEMTO78Khnk1Ci/kULauJHAy/3FCv9FDbOnKiAoRW+kha3LUKgA0sbtzB+twmVOiHxpRPzrveJc/zwJAAKt2hSjDBZede1ns4e8VFonMOCID2eid8ay7pJhtV+c76+fFVrkUDg2eF4yJXAl1a55xzxrHmUqgv+got/VmBCf3aVL8KMnatKfDQF7Alss1vbxkw4XqaeuPjftN/AtHveWSPo5ePQTcGpLEsyuUsHR6Jg58P/Aq6cOukyVeCONuyfKJJsZoNgcIq9hwBeNwO5ZMKtsmPcX6iBOIR8qyzbONMRm3SXBW2eT72lFjBDWSgjjfNBsU2XL3HOjPoesaw8L3WL6J5bDVqSffrhmwRedgYoMKSIT7PyXx04V708csP8RvZxHe7d9afXtP09GGZqykA6m8La/DFidKWDzMjlpLhF3GgsbjUnwFpdkSKmxjb/ZgqqjXEzg3sSqlMJe2gDsjvmOESWpq9J8kE6IDYYSJbQlUKDz3xv/ugG31339yufocmpjQifGlT1yHdQheuBV+qiVchH8OLqhzEFaJ4H4PKL45hIBCFSnYA54rZgBCd0csFKujw5HT2AOUWodwrF7XdW8K3Zy1Oc0FaYuQEBqHmm3jCEX2tXeFSBCzA54U6XAvsLV3j7Q0yV0V4cqNGj8qJrNrX/lNNayhCBVXeBx17wEvdc/FWI1AztWIGngFWQOU/CgZCP9zvoVkbE6rYpZcnHjAJPn7emi99gwh4/EnM6OkMBHahI+v5qNVUHBrAwXTKSYogKa/G4ztAsclYUBoHxfEoH2fjPF6/q5fgXkaqmSdRqYhHBYPdlZpBPpn+EikXLHu/pZdfu+LuAfom6tHj4++U5UfbCz3/iP/nQr/M8rJvdurDBawQntV0SHnuJ5g913uWCyYfYh3t6Sq9NVBB0CPd1DM/mQuWIXpxO3dQNxYriwOgBTTtTD3diP2I+3CZlm2Yn8PH/2cLTuRbtMR/AETAkHY7SKuYuqBP3jwgcNUY+4CnjoNGtGc3SDP3vX7MAKszv70GksduFr4GVk0A/MoXviCXnZubWoFyDEjuXh3RlDY89RRBX8OU+fNhGJwtXRIUUbDDIoiRSRm9nbpbf9p4n9plcQPDq/1KLPB/1hMXmwl6HXOfsiHE8c2lJSKZfNqdFA5BBcZo+PM8sWt34OeCA4HEjASB0d8lGT91EPkj7GbkFWfMjuG46MilcfeP6jNVTy8V0RutEn5Dx1rahOkhH0T4IMB4IaThO3NnKD1IWEIHIa1eyKxq3b1fovHieqgnTvQO5+eD3dBt/IHrb69uPQeDxZqNflEzLtFf0IdEzbjIS0sMTwfCcL9Y/PtbDvZzVSPfwiLV9xDWStDWAMKDlPUzWA+i89jZu8y+Z0IYaFpqERi+AL8U/C4z92UBtFbq30hZ3l1zE+iiKkhwZwZzrlAyJErMNyAnjeTZh6pagj3Ytfhyz87nlHo4ZDlKKI6awmeizAFH1v7+X0jugJy+4YbXd8xKl27HZnQYULn9hBPwpwv+oFVe83iUB0/Qf+YwJno8zzpSrRZKJPkXFCmZ8soL/ZxGPSJXc0cr3H/LumJTeSNYTQ57BeJrMq31dK+LHiGN3RxkcUd2fKtWqA5ZNUNiMWYt1KDGGxY7u1gZap01VfcxDcl7MP9aFooLw81X7CNfqVc+/kDDNKvDkLr04Sf+/AbCPc1xlOa0D3kZZMfPg3WLPyBrzozdrJg5vGjYLJ7XKCAyAlVC1Y04BXbXjVqtCeh+lGvSHHAB2mclMazxmTC/9IomoHX0XTWZ0kX3dhXEPiSS4RyzspYYwiUaSsfW6DElgMht8SNZLk6zVgQJ66WTUIOgnHKEPW+3eqddkxPSYAgkmHYE/xaaVB4LYw9pVhUDI82CXlXS/py2z4GSZGWBAn1c2EQ8yp9ct75oTYtSgdx8Gspid898RRXsTDBtR44alJ49TmygjWs46mpYh40eZv04dSF24pWKQwUD0cL2kGi+zUvsJ5JSP9laeTGsDvEBkUbnT5WvmZvIQLFNKIumripMAtEk0b655kc9on3OfUPG2DIUFHrfpXSa0DwN5HtbKFJsv+7uFKN8AyT+MLANwxZtb82qEEdCuL34byyRqr65TFW+9uE+HsZIABvQ3rK5nK/rUQgv0atFw11U4na5Q2If1ih5Q219chd6SZz2DKn4H0NhndyA6p6CSiV1p7BlVEyKgEcTQ9es3A9RM/MbOWOdmz+rUX/ZjxXC3PsINx83sVPZZWaszb1jw89zkYId2s9c/r6N9ulcl76ULRXZFELSjSx5BVONSq/6LQdVLjtoAhkJkbi1/XC++sH9C+UX5KjNShk5bEKLgtG9Znj5wkJCBGkhhj7+yLIaY/5fP5nsEbPZMFwn1up1DN3qXj0ECpl29jVIyKgOfU58H1VsyDlYdSgwXJySw3vzo6zp+rrq3hnV64JgnDSDAOIMZlBA/zXDXPhVQeHRfPPkH0kBhvDu6jBt4aX3we2Omr9RVLK0emTo505uxeGivCXfokMYTpwDmukqSmzmxoSaF9xNpekXZ160qV/0TMlDFwIXrZvuvpa2tW6hZUN4SezrYGwPPgKZipyHUHk36TrmX1qoQJYNIVE11ivbtIJoSMatTnAiG0unjEdcgnjJwNiS2LE4rAUfdyrVqIRPWJ6psPsV3pzEzF8R2RSVP7nLWsmcbYK4SiSgvsXVPS//4dzUgJ52aRyg7CvjzRD1bQZ6VHYdR8clKim8beDezRKEoUaun7KfFq/fM0oU/KxPK9ooMFaLoLxJ47wwkwqEXbxRkbE5Mu15+VklpRAAMwHO7PSZzol+HnRi0aFj4t9yOty7MjR04ufW5tGR1Cow9naovINBlAJ3hAJeXtr2R4VTqDKCuANR/BQO8/n+/0+9//nnjvqeqKzee2VQ5Ine2n+6LmuMP0ZswMx1wImGK0Zn9DRSgUxyW7lNwJe'))
```

Outputnya masih terobfuscate, jadi kita ulangin proses deobfuscatenya sampai sudah tidak bisa dideobfuscate lagi.

```python
import zlib, base64

with open("chall.py", "r") as f:
    data = f.read()

    lapis = 0

    while "exec(" in data:
        
        clear = data.split("b'")[-1].split("'")[0]

        clear = clear[::-1]
        clear = base64.b64decode(clear)
        data = zlib.decompress(clear).decode()

        lapis += 1
        print(f"Lapisan : {lapis} | Panjang : {len(data)}")

print(data)
```

Output :

```bash
┌──(naren㉿NarenTzy)-[~/…/LKS-Pemalang/Rev/snake/src]
└─$ python3 solver.py
Lapisan : 1 | Panjang : 5234
Lapisan : 2 | Panjang : 5130
Lapisan : 3 | Panjang : 5026
Lapisan : 4 | Panjang : 4930
Lapisan : 5 | Panjang : 4842
Lapisan : 6 | Panjang : 4746
Lapisan : 7 | Panjang : 4650
Lapisan : 8 | Panjang : 4550
Lapisan : 9 | Panjang : 4454
Lapisan : 10 | Panjang : 4362
Lapisan : 11 | Panjang : 4270
Lapisan : 12 | Panjang : 4174
Lapisan : 13 | Panjang : 4082
Lapisan : 14 | Panjang : 3990
Lapisan : 15 | Panjang : 3902
Lapisan : 16 | Panjang : 3806
Lapisan : 17 | Panjang : 3714
Lapisan : 18 | Panjang : 3626
Lapisan : 19 | Panjang : 3542
Lapisan : 20 | Panjang : 3462
Lapisan : 21 | Panjang : 3378
Lapisan : 22 | Panjang : 3290
Lapisan : 23 | Panjang : 3202
Lapisan : 24 | Panjang : 3122
Lapisan : 25 | Panjang : 3042
Lapisan : 26 | Panjang : 2962
Lapisan : 27 | Panjang : 2882
Lapisan : 28 | Panjang : 2806
Lapisan : 29 | Panjang : 2722
Lapisan : 30 | Panjang : 2638
Lapisan : 31 | Panjang : 2558
Lapisan : 32 | Panjang : 2474
Lapisan : 33 | Panjang : 2394
Lapisan : 34 | Panjang : 2318
Lapisan : 35 | Panjang : 2238
Lapisan : 36 | Panjang : 2166
Lapisan : 37 | Panjang : 2090
Lapisan : 38 | Panjang : 2010
Lapisan : 39 | Panjang : 1930
Lapisan : 40 | Panjang : 1854
Lapisan : 41 | Panjang : 1774
Lapisan : 42 | Panjang : 1702
Lapisan : 43 | Panjang : 1622
Lapisan : 44 | Panjang : 1546
Lapisan : 45 | Panjang : 1470
Lapisan : 46 | Panjang : 1394
Lapisan : 47 | Panjang : 1318
Lapisan : 48 | Panjang : 1246
Lapisan : 49 | Panjang : 1174
Lapisan : 50 | Panjang : 1094
Lapisan : 51 | Panjang : 1014
Lapisan : 52 | Panjang : 938
Lapisan : 53 | Panjang : 862
Lapisan : 54 | Panjang : 786
Lapisan : 55 | Panjang : 710
Lapisan : 56 | Panjang : 638
Lapisan : 57 | Panjang : 566
Lapisan : 58 | Panjang : 498
Lapisan : 59 | Panjang : 426
Lapisan : 60 | Panjang : 358
Lapisan : 61 | Panjang : 286
Lapisan : 62 | Panjang : 214
Lapisan : 63 | Panjang : 150
Lapisan : 64 | Panjang : 99
flag = input("what is the flag?")

if flag ==  "LKSPML{congrats_snake_tamer}":
    print("correct")
```

**`LKSPML{congrats_snake_tamer}`**

---