# 🐺 Mr.Gl1tchNu11's Hacking Archives

## WreckIT Capture The Flag Writeup

_"Reality is just another game to be hacked."_ - Silver Wolf

---

### 🎯 Challenge: LogCrypt: Time Anomaly

- **Category:** Forensic
- **SolvedBy:** Mr.Gl1tchNu11
- **Author:** hombing

---

### 📷 Challenge Image

<img src="images/Challange.png">

### 📋 Challenge Description

```
A temporal anomaly was detected in the server log system. The attacker hid confidential data by manipulating the timeline and using layered encryption

nc 157.230.150.185 1337

```

---

### 🔗 Attachment & Files

```
- nc 157.230.150.185 1337
- LogCrypt_Time_Anomaly.72
```

---

### 🔍 How To Solve

In this challenge we were given a 7z file. After I unzipped it, I got 4 log files: access.log, auth.log, error.log and error.log.

And the nc content is a question

<img src="images/Logcrypt-1.png"/>

In the first question we're asked to find how many minutes from the first to last attack from IP 203.0.113.89 and I searched in the access.log file and I found it.

<img src="images/Logcrypt-2.png"/>

It's clearly visible there that it started at 10:15 and ended at 11:00 so the difference is 11:00 − 10:15 = 45 minutes, now let's continue to question 2

<img src="images/Logcrypt-3.png"/>
 
In the second question we're asked to find the base64 original content in the User-Agent section so I searched for it and found one user agent that has base64 content
 
<img src="images/Logcrypt-4.png"/>

After that I decoded it and found the answer.

<img src="images/Logcrypt-5.png"/>

Now let's continue to question 3.

<img src="images/Logcrypt-6.png"/>
 
After we read, we're asked to find the total size of the response from 10 requests that show an arithmetic pattern and I found it. 
 
<img src="images/Logcrypt-7.png"/>

There we get that there are requests from 10.0.1.X consecutively and in the response size the difference is 101 and it's definitely arithmetic ;v then next we calculate the total:

$$\text{sum} = n \times \frac{(\text{first} + \text{last})}{2}$$
$$\text{sum} = 10 \times \frac{(1051 + 1960)}{2}$$
$$\text{sum} = 10 \times \frac{3011}{2}$$
$$\text{sum} = 5 \times 3011$$
$$\text{sum} = 15055$$

And yes the answer is 15055, this is a fairly easy math problem about arithmetic, okay let's continue to the next question

<img src="images/Logcrypt-8.png"/>

We're asked to find the hexadecimal path and what the encoded word content is. Not far from the previous question, I found the hexadecimal path.

<img src="images/Logcrypt-9.png"/>

And after I decoded it, the content is….

<img src="images/Logcrypt-10.png"/>

And continue to the next question.

<img src="images/Logcrypt-11.png"/>

We're asked to find errors with 50X status code and I searched for it in error.log

<img src="images/Logcrypt-12.png"/>

And yes there are 8 errors there and yes the answer is correct, let's continue to the next question.

<img src="images/Logcrypt-13.png"/>
 
In this question we have to find on what line number that displays the error "Database connection failed" and not far from answer number 5, there's the answer
 
<img src="images/Logcrypt-14.png"/>

It explains there that the error is in app.php on line 42 so the answer is 42, next to the next question.

<img src="images/Logcrypt-15.png"/>

In this question we're asked to find an arithmetic pattern again but in mysql.log because it mentions table and record ID. After I searched...

<img src="images/Logcrypt-16.png"/>
 
It's clearly visible that the table name and id are arithmetic with a difference of 3 in the table name and 7 in the id. So we calculate the difference between first and last, which is 77, next question.

<img src="images/Logcrypt-17.png"/>

We're asked to decode hexadecimal from binary data query so let's search and decode.

And not far, not far anymore but below it ;v yes I found it.

<img src="images/Logcrypt-18.png"/>

And yes after decoding I found the answer

<img src="images/Logcrypt-19.png"/>
 
Next to the next question
 
<img src="images/Logcrypt-20.png"/>

We're asked to find the total number of failed logins for user "root" so we'll search in auth.log.

<img src="images/Logcrypt-21.png"/>

And yes there it clearly shows 15 attempts so the answer is 15, next to the next question.

<img src="images/Logcrypt-22.png"/>

We're asked to find the SSH duration from user "admin" from ip "192.168.1.50" in MM:SS format and I found it in auth.log below question 9

<img src="images/Logcrypt-23.png"/>
 
And yes there it's clearly stated that the difference is 47:32 and yes I got the flag yey

<img src="images/Logcrypt-24.png"/>

Bingo!

---

### 🏴 Flag Captured

```
WRECKIT60{L0g_4n4ly5is_R3qu1r3s_4dv4nc3d_5k1ll5_4nd_D33p_Und3r5t4nd1ng_0f_5y5t3m5!}
```

---

_"One flag down, many more to hack. The game is just beginning..."_ 🎮

**- Silver Wolf, Stellaron Hunter & Professional Reality Hacker**

---
