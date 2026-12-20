# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: Whathappend

- **Category:** Forensic
- **SolvedBy:** Carv3dSoul
- **Author:** hombing

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
Today is my first day working at PT. Nusa Digital Commerce, an e-commerce startup focused on MSME products in the Greater Malang area. I work as an application developer. After two days on the job, something seems strange about our application. Please help me figure out what's going on!

If you find a flag, don't input it right away, it needs something extra! Example: WRECKIT60{flag_Name_of_Vulnerability_1_Name_of_Vuln erability_2}

Do not shorten the name of the vulnerability!!!

```

---

### 🔗 Attachment & Files

```
- whathappened.pcapng
```

---

### 🔍 How To Solve

We were given a pcapng file named whathappened.pcapng. Here I analyzed it using wireshark

<img src="images/Whathappend-1.png" />

Here I found an original flag. We see the flag format is in the form

WRECKIT60{flag_Name_of_Vulnerability_1_Name_of_Vulnerability_2}

We can conclude that the flag content fills the flag in that flag format.

Okay, here we're looking for the vulnerability.

Here I found a suspicious payload.

That payload is commonly known as sql injection. That's vulnerability 1, we'll look for vulnerability 2. Here I'm analyzing again

Here I'm suspicious that the sql injection payload is the first vulnerability. The second one I found is that there's an upload shell.php happening here.

<img src="images/Whathappend-2.png" />

Okay, we can conclude here that this is rce or remote code execution.

---

### 🏴 Flag Captured

```
WRECKIT60{Wh4t_4m_1_d01ng_020920250827?_SQL_Injection_Remote_Code_Execution}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
