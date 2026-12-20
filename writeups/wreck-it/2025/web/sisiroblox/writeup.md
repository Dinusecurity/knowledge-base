# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: Sisiroblox

- **Category:** Web Exploitation
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** r4jxd0l

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
gampangg kokk ginii tinggal klik ini klik itu

http://157.230.150.185:9001/

alternatif: http://143.198.215.203:9001/
```

---

### 🔗 Attachment & Files

```
http://143.198.215.203:9001/
```

---

### 🔍 How To Solve

In this challenge we were given a website URL and from the description it says it's easy, let's see.

After entering the URL, we were given a landing page display of the Academic Information System Roblox noobmaster69.

<img src="images/Sisiroblox-2.png">

There is a Sign Up and Login feature, after that I registered my dummy account first so I can enter the dashboard.

<img src="images/Sisiroblox-3.png">

And after that I logged in, next we were given a simple student dashboard

<img src="images/Sisiroblox-4.png">

Hmm here it's just simple, I clicked epic score and it changed the content at the bottom of the dashboard

<img src="images/Sisiroblox-5.png">

And for the Schedule section, there's nothing, it doesn't change the bottom content either because I think there's nothing else so I immediately opened inspect and first I opened the Cookies and Local Storage section

<img src="images/Sisiroblox-6.png">

And I found 3 interesting keys and values which are a JWT. After finding the JWT, I went to https://www.jwt.io/

<img src="images/Sisiroblox-7.png">

And yes, that's right, we need to find the secret so I went to view source of the website and I found a collection of included JS on the website and I chose the one that would really put the secret there, which is jwt.js ;v

<img src="images/Sisiroblox-8.png">

And yes, my guess was correct, he put the secret there and the secret is r0bl0x_n00b_h4x0r_g3t_r3kt_m8_42069 and after that I went back to jwt.io, I entered the secret and it was correct, so I immediately went to the encode section and changed the role to admin

<img src="images/Sisiroblox-9.png">

<img src="images/Sisiroblox-10.png">

And I changed everything in localstorage to the new JWT Token and yep the dashboard changed

<img src="images/Sisiroblox-11.png">

And I got All Player Score section and I got 2 flags, one of which must be fake

<img src="images/Sisiroblox-12.png">

And I tried one by one and it turns out the correct one is

**WRECKIT60{r0bl0x_n00b_g0t_pwn3d_1n_cl13nt_s1d3}**

Yey Bingoo!

---

### 🏴 Flag Captured

```
WRECKIT60{r0bl0x_n00b_g0t_pwn3d_1n_cl13nt_s1d3}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
