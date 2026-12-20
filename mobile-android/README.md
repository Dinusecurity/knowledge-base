# Mobile (Android)

Analisis APK, reverse Java/Kotlin/native lib, dan celah penyimpanan/komunikasi aplikasi.

## Alur soal

```
Bongkar APK ──► Manifest & resource ──► Cari logika pengecek / secret ──► Statis atau hook dinamis ──► Native lib jika perlu ──► Flag
```

APK adalah ZIP berisi `AndroidManifest.xml`, `classes*.dex`, `res/`, `assets/`, `lib/<arch>/*.so`.

## Sinyal dari APK → pendekatan

| Yang terlihat | Pendekatan |
|---------------|------------|
| Logika di Java/Kotlin, tidak ter-obfuscate | baca di jadx |
| `System.loadLibrary("x")` + method `native` | reverse `.so` |
| `libflutter.so` + `libapp.so` | Flutter → blutter |
| `assets/index.android.bundle` | React Native → JS / Hermes decompiler |
| `assets/bin/Data/Managed/*.dll` / `libil2cpp.so` | Unity → dnSpy / Il2CppDumper |
| Nama kelas `a.b.c` | ProGuard/R8 obfuscation |
| Komponen `exported="true"` | panggil langsung via `adb am` |
| URL API / Firebase di string | celah komunikasi/backend |

---

## Level 1: Dasar

### Hardcoded secret
```bash
jadx -d out app.apk
grep -rniE "flag|secret|key|password|http" out/
```
Juga cek `res/values/strings.xml`, `assets/`, `res/raw/`, `BuildConfig`.

### Logika pengecek sederhana
- Cari Activity dengan tombol "Check"/"Login" di jadx, balikkan logikanya seperti soal rev biasa (lihat [reverse-engineering](../reverse-engineering/README.md)).

---

## Level 2: Menengah

### Hook dengan Frida
```javascript
// frida -U -f com.target.app -l hook.js
Java.perform(() => {
  const C = Java.use('com.target.app.Checker');
  C.check.implementation = function (s) {
    const r = this.check(s);
    console.log('input:', s, 'ret:', r);
    return true;
  };
});
```
- Panggil fungsi dekripsi milik app sendiri: `Java.use('...').decrypt('...')`.
- objection: `android sslpinning disable`, `android root disable`, `android hooking watch class <kelas>`.

### Patch smali
```bash
apktool d app.apk -o s
# edit s/smali/... (if-eqz ↔ if-nez, const/4 v0, 0x1)
apktool b s -o mod.apk && zipalign -v 4 mod.apk a.apk && apksigner sign --ks my.keystore a.apk
```

### Komponen exported
```bash
adb shell am start -n com.target.app/.SecretActivity
adb shell am broadcast -a com.target.ACTION -n com.target.app/.Receiver
adb shell content query --uri content://com.target.provider/flags
adb shell am start -d "target://open?path=../flag"
```

### Penyimpanan lokal
- `/data/data/<pkg>/shared_prefs/*.xml`, `databases/*.db`, `files/` (butuh root atau `run-as` bila debuggable).

### Komunikasi & backend
- Bypass pinning lalu proxy ke Burp. Cek API tanpa auth, IDOR (lihat [web](../web/README.md)).
- Firebase: `https://<project>.firebaseio.com/.json`, Firestore/Storage rules terbuka.

---

## Level 3: Lanjut

### Native library
- Buka `.so` di Ghidra; fungsi JNI bernama `Java_com_pkg_Class_method` atau didaftarkan via `RegisterNatives` (hook `RegisterNatives` untuk mencari alamatnya).
- Hook native:
  ```javascript
  Interceptor.attach(Module.findExportByName('libnative.so', 'Java_com_t_Check_verify'), {
    onEnter(args) { console.log(Java.vm.getEnv().getStringUtfChars(args[2], null).readCString()); },
    onLeave(ret) { ret.replace(1); }
  });
  ```

### Framework non-Java
- Flutter: blutter untuk memulihkan nama fungsi Dart, lalu hook offset di `libapp.so`.
- React Native Hermes: `hbctool` / `hermes-dec` untuk bytecode.
- Unity IL2CPP: Il2CppDumper → `dump.cs` + script Ghidra untuk nama fungsi.

### Proteksi
- Root/emulator/Frida detection, integrity check: hook fungsi detektornya (Java & native), atau patch. Frida gadget di-embed ke APK bila tidak bisa root.
- DEX dimuat dinamis / terenkripsi: hook `DexClassLoader`/`InMemoryDexClassLoader` lalu dump buffer DEX.
- Obfuscation string (DexGuard/custom): jalankan fungsi dekripsi string via Frida, jangan dibaca manual.

---

## Jalan buntu? Cek yang sering terlewat

- `classes2.dex`, `classes3.dex` (multidex) sudah dibuka semua?
- Ada APK kedua di `assets/` atau file terenkripsi yang didekripsi saat runtime?
- Arsitektur `.so` cocok dengan emulator (x86_64 vs arm64)?
- Flag dibentuk dari resource + native + server?

## ADB cheatsheet

```bash
adb install app.apk
adb shell pm list packages | grep target
adb shell pm path com.target.app
adb logcat | grep -i target
```

## Tool

jadx, apktool, Frida, objection, Android emulator (image Google APIs), Burp, MobSF, Ghidra, blutter, Il2CppDumper, hermes-dec.
