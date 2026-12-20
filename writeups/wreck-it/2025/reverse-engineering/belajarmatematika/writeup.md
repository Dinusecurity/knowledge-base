# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: belajarmatematika

- **Category:** Reverse Engineering
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** -

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
Contoh gerakan:
5 = lima
0 = nol
12 duabelas
25 = duapuluhlima
100 seratus
250 = duaratuslimapuluh

nc 157.230.150.185 12346
```

---

### 🔗 Attachment & Files

```
- nc 157.230.150.185 12346
```

---

### 🔍 How To Solve

In this challenge we were given an nc whose content is a basic math learning program.

<img src="images/belajarmatematika-1.png">

I thought this would be easy. I tried manually but when I reached level 12 I still haven't gotten it even though in the rules you only need to reach level 3. Alright then I'll just start making an automatic script.

```python
import sys, re, socket, time
from pwn import remote

units = {
    'nol':0, 'satu':1, 'dua':2, 'tiga':3, 'empat':4, 'lima':5,
    'enam':6, 'tujuh':7, 'delapan':8, 'sembilan':9
}

def _unit_word(n:int)->str:
    for k,v in units.items():
        if v==n: return k
    raise ValueError("unit out of range")

def int_to_indo(n:int)->str:
    if n==0: return 'nol'
    if n<0: return 'minus'+int_to_indo(-n)
    parts=[]
    if n>=1000:
        thousands=n//1000
        parts.append('seribu' if thousands==1 else int_to_indo(thousands)+'ribu')
        n%=1000
    if n>=100:
        h=n//100
        parts.append('seratus' if h==1 else _unit_word(h)+'ratus')
        n%=100
    if n>=20:
        t=n//10
        parts.append(_unit_word(t)+'puluh')
        n%=10
    elif 12<=n<20:
        parts.append(_unit_word(n-10)+'belas'); n=0
    elif n==10:
        parts.append('sepuluh'); n=0
    elif n==11:
        parts.append('sebelas'); n=0
    if n>0:
        parts.append(_unit_word(n))
    return ''.join(parts)

def indo_to_int(s:str)->int:
    s=s.strip().lower()
    if s=='nol': return 0
    total=0
    if s.startswith('seribu'):
        total+=1000; s=s[len('seribu'):]
    for w,v in list(units.items())[::-1]:
        token=w+'ratus'
        if s.startswith(token):
            total+=v*100; s=s[len(token):]; break
    if s.startswith('seratus'):

       total+=10; s=s[len('sepuluh'):]
    if s.startswith('sebelas'):
        total+=11; s=s[len('sebelas'):]
    else:
        for w,v in list(units.items())[::-1]:
            token=w+'belas'
            if s.startswith(token):
                total+=10+v; s=s[len(token):]; break
    if s:
        for w,v in units.items():
            if s==w or s.startswith(w):
                total+=v; s=s[len(w):]; break
    if s:
        raise ValueError("Unparsed leftover: '%s'"%s)
    return total

def compute(a:int, op:str, b:int):
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '*': return a * b
    if op == '/':
        if b == 0: raise ZeroDivisionError("division by zero")
        if a % b == 0:
            return a // b
        return a // b
    raise ValueError("unknown")
expr_re = re.compile(r'([a-z]+)([\+\-\*\/])([a-z]+)')

def solve_loop(sock):
    buff = b''
    while True:
        data = sock.recv(4096)
        if not data:
            print("remote closed")
            return
        buff += data
        text = buff.decode(errors='ignore')
        print(text, end='', flush=True)
        m = expr_re.search(text)
        if m:
            left, op, right = m.group(1), m.group(2), m.group(3)
            try:
                a = indo_to_int(left)
                b = indo_to_int(right)
                res = compute(a, op, b)
            except Exception as e:
                print("[!] parse error:", e, flush=True)
                sock.sendall(b'nol\n')
                buff = b''
                continue
            ans_word = int_to_indo(res)
            print(f"[>] {left}{op}{right} -> {res} -> {ans_word}", flush=True)
            try:
                sock.sendall((ans_word + "\n").encode())
            except Exception as e:
                print("[!] send failed:", e, flush=True)
                return
            buff = b''
        else:
            if len(buff) > 20000:
                buff = buff[-20000:]

def main():
    host="157.230.150.185"
    port="12346"
    try:
        r = remote(host, port, timeout=10)
        r.recvuntil(b"Tekan ENTER untuk memulai...", timeout=10)
        r.send(b"\n")
        while True:
            txt = r.recvrepeat(timeout=1)
            if not txt: break
            print(txt.decode(errors='ignore'), end='', flush=True)
            m = expr_re.search(txt.decode(errors='ignore'))
            if m:
                L,op,R = m.group(1), m.group(2), m.group(3)
                a=indo_to_int(L); b=indo_to_int(R)
                res=compute(a,op,b)
                ans=int_to_indo(res)
                print(f"[>] {L}{op}{R} -> {ans}", flush=True)
                r.sendline(ans.encode())
        r.close()
    except Exception:
        s = socket.socket()
        s.connect((host, port))
        time.sleep(0.2)
        s.sendall(b'\n')
        try:
            solve_loop(s)
        except KeyboardInterrupt:
            print("Interrupted")
        finally:
            s.close()

if __name__ == '__main__':
    main()
```

And yes I got the flag

<img src="images/belajarmatematika-2.png">

---

### 🏴 Flag Captured

```
WRECKIT60{m4TeM4t1k4_d0AnG_Su54h_4m4T}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
