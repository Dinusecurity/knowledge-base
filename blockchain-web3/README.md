# Blockchain / Web3

Audit dan eksploitasi smart contract serta logika transaksi.

## Alur soal

```
Baca Setup.isSolved() ──► Baca semua contract ──► Cari asumsi yang bisa dilanggar ──► Uji di fork lokal ──► Kirim exploit ke RPC soal ──► Flag
```

Format umum: panitia memberi RPC URL, private key pemain, dan alamat `Setup`. Flag diberikan saat `isSolved()` bernilai `true`.

```bash
export RPC=http://... PK=0x... SETUP=0x...
cast call $SETUP "target()(address)" --rpc-url $RPC
anvil --fork-url $RPC                        # uji coba lokal dulu
```

## Sinyal dari contract → dugaan celah

| Yang terlihat | Dugaan |
|---------------|--------|
| Variabel `private` berisi password/secret | baca storage langsung |
| Fungsi penting tanpa `onlyOwner`, `initialize()` publik | access control |
| `require(tx.origin == owner)` | tx.origin phishing |
| `call{value:}` sebelum update saldo | reentrancy |
| `pragma solidity <0.8.0` atau blok `unchecked` | integer overflow |
| `block.timestamp`, `blockhash`, `block.prevrandao` sebagai random | bad randomness |
| `address(this).balance` dipakai di logika | force-send ETH |
| `delegatecall` | storage hijack |
| `ecrecover` tanpa nonce/chainId | signature replay |
| Harga dari reserve AMM / `balanceOf` pool | price manipulation |

---

## Level 1: Dasar

### Baca storage private
```bash
cast storage $TARGET 0 --rpc-url $RPC
cast storage $TARGET 1 --rpc-url $RPC
```
Slot berurutan sesuai deklarasi; variabel kecil di-pack dalam satu slot. Mapping: `keccak256(abi.encode(key, slot))`.

### Fungsi tanpa proteksi
```bash
cast send $TARGET "setOwner(address)" $ME --rpc-url $RPC --private-key $PK
```

### tx.origin
- Buat contract perantara; buat `owner` (EOA) memanggilnya (di CTF: biasanya kita sendiri sudah EOA yang cukup, atau bot memanggil contract kita).

---

## Level 2: Menengah

### Reentrancy
```solidity
contract Exploit {
    IVault v;
    constructor(address t) payable { v = IVault(t); }
    function pwn() external { v.deposit{value: 1 ether}(); v.withdraw(); }
    receive() external payable {
        if (address(v).balance >= 1 ether) v.withdraw();
    }
}
```
Varian: cross-function, read-only reentrancy, callback ERC721/ERC777/ERC1155 (`onERC721Received`).

### Integer overflow
- Solidity < 0.8: `balance - amount` underflow ke `2^256-1`. Juga cast `uint256 → uint8`.

### Bad randomness
- Hitung nilai "acak" yang sama di contract exploit dalam transaksi yang sama, lalu panggil target hanya jika hasilnya menang.

### Force-send ETH
- `selfdestruct(payable(target))` (sebelum Cancun) atau target sebagai coinbase; untuk merusak invariant `address(this).balance == totalDeposit`.

### delegatecall
- Library/target menulis ke slot milik pemanggil → deploy contract dengan layout storage yang menimpa slot `owner`.

### Deploy & interaksi
```bash
forge create src/Exploit.sol:Exploit --rpc-url $RPC --private-key $PK --constructor-args $TARGET --value 1ether
forge script script/Solve.s.sol --rpc-url $RPC --private-key $PK --broadcast
```

---

## Level 3: Lanjut

### Proxy & storage collision
- Upgradeable proxy dengan slot implementasi/admin bentrok, `initialize` di implementasi bisa dipanggil langsung, `selfdestruct` implementasi.

### Signature
- Replay (tanpa nonce/chainId/deadline), malleability (`s` tinggi), `ecrecover` mengembalikan `address(0)` untuk signature invalid, hash collision `abi.encodePacked` dengan dua array dinamis.

### DeFi
- Flash loan → manipulasi harga AMM → pinjam/tukar dengan harga salah → kembalikan pinjaman.
- Rounding error di vault (first depositor / inflation attack), share calculation.

### Contract tanpa source
- Decompile bytecode: dedaub, heimdall, panoramix; trace transaksi dengan `cast run <txhash>` / Tenderly.

### Lainnya
- EVM puzzle (bytecode minimal, `CREATE2` untuk alamat tertentu), front-running di mempool soal, chain non-EVM (Solana, Move) dengan pola serupa: cek signer, owner akun, dan arithmetic.

---

## Jalan buntu? Cek yang sering terlewat

- Sudah baca **semua** contract termasuk library & interface dari Setup?
- Versi compiler & optimizer memengaruhi layout atau perilaku overflow?
- Fungsi `fallback`/`receive` di target?
- Gas limit transaksi cukup untuk loop reentrancy?
- Fork lokal pada block terbaru (state berubah setelah transaksi kita)?

## Tool

Foundry (forge, cast, anvil), Remix IDE, slither, Etherscan/explorer soal, dedaub, heimdall, Tenderly.
