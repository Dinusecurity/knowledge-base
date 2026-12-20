# Sudut Pandang

## Challenge Description

---

File ini hanya berisi sekumpulan angka.

Sekilas terlihat tidak bermakna, tapi mungkin masalahnya bukan pada datanya —
melainkan pada cara melihatnya.

> *Format: FGTE{WordWord_Word_word_Word}*
> 

---

## Solve

---

Diberikan file .txt yang berisi beberapa bilangan desimal

> 
> 
> 
> 551.59 93.87
> 554.03 93.33
> 556.25 94.49
> 558.57 94.61
> 559.16 95.04
> 2495.78 95.18
> 2498.13 95.00
> 2500.80 93.55
> 2502.87 92.84
> 2503.24 93.65
> 
> dan seterusnya……
> 

Setelah diteliti, setiap 2 bilangan pada setiap baris sepertinya adalah kordinat, dengan bilangan pertama itu sebagai X dan bilangan kedua sebagai Y, jadi kemungkinan saja beberapa kordinat pada file tersebut itu membentuk sebuah gambar. Jadi langsung saja kita buat solvernya.

```python
import matplotlib.pyplot as plt

all_x = []
all_y = []

with open("sudutPandang.txt", "r") as f:
    for baris in f:
        data = baris.split()

        x = float(data[0])
        y = float(data[1])
        all_x.append(x)
        all_y.append(y)

    plt.scatter(all_x, all_y, s=1)
    plt.axis("equal")
    plt.show()
```

Jadi script ini bakal buka file `.txt` tadi, lalu memisahkan X dan Y di setiap baris, lalu karena tipe datanya masih string kita ubah ke float, setelah itu kita setiap angka index ke 0 masuk ke variabel `all_x` dan setiap bilangan index ke 1 akan masuk ke variabel `all_y` . Lalu kita akan memakai module `plt` python untuk menggambar kordinat berdasarkan kedua variabel list tadi. 

![image.png](image.png)

Oke tulisannya kebalik, tinggal kita balik ulang aja.

![image.png](image%201.png)

`FGTE{HandWritting_Text_to_Points!}`