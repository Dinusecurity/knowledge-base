# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: Password

- **Category:** Reverse Engineering
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** -

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
check, re-check, and check again!
```

---

### 🔗 Attachment & Files

```
- password.exe
```

---

### 🔍 How To Solve

So there we were given an exe file and I immediately opened my Ghidra file and I found the main function and I found an interesting line of code

<img src="images/Password-1.png">

And when I checked the function it displayed hex code snippets and in the main function it's explained that it's XORed using key 0xAA

<img src="images/Password-2.png">

After that I tried to decode it and found the flag.

<img src="images/Password-3.png">

---

### 🏴 Flag Captured

```
WRECKIT60{l4gi_1a91_lagi_l4g1_la9i_lagi_1a6i_l4g1_la91}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
