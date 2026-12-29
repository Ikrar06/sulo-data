# Mengubah latar, sapaan, hari libur, dan siaran

Semuanya diatur dari `config.json`, tanpa merilis versi baru. **Berlaku mulai Sulo 2.0.0.** Versi 1.x mengabaikannya.

| Yang ingin diubah | Tulis di | Yang disiapkan |
| --- | --- | --- |
| Latar langit di semua halaman | `themes`, isian `pictures` | Gambar terang dan gambar gelap |
| Judul Hari ini pada hari tanpa kelas | `themes`, isian `greeting` | Judul dan satu baris, Indonesia dan Inggris |
| Menjadikan suatu tanggal hari libur | `themes`, isian `holiday` | Nama liburnya |
| Pesan untuk semua pengguna | `broadcasts` | Judul, satu baris, dan isi, Indonesia dan Inggris |

Yang tidak bisa diubah dari sini: warna tombol dan tulisan, susunan halaman, dan maskot. Hiasan seperti ketupat atau bendera dilukis langsung di gambar latarnya.

## Langkah singkat

1. Siapkan gambar **terang** dan **gelap** (ukurannya di bawah).
2. Jalankan `alat/siapkan.py`. Alat ini memotong semua ukuran dan mencetak teks untuk `config.json`.
3. Tempel teks itu ke dalam `"themes": [ ... ]` di `config.json`.
4. Buat branch dan pull request. Tunggu `validate` hijau, lalu merge.

Tulis sebelum harinya. HP mengunduh gambar sejak 7 hari sebelum tanggal mulai.

## Gambar yang disiapkan

Cukup dua gambar besar, sisanya dipotong oleh alatnya.

| | Terang | Gelap |
| --- | --- | --- |
| Wajib | Ya | Ya |
| Ukuran ideal | 2560 x 3200 piksel | 2560 x 3200 piksel |
| Paling kecil | 2048 x 2500 piksel | 2048 x 2500 piksel |
| Format | PNG, JPG, atau WebP | PNG, JPG, atau WebP |
| Isi dua pertiga atas | Tenang dan terang, karena tulisannya gelap | Tenang dan gelap, karena tulisannya putih |

Boleh ditambah gambar `pagi` dan `sore` kalau langit mode terang perlu ikut jam. Tanpa itu, gambar terang dipakai seharian. Malam hari dan mode gelap selalu memakai gambar gelap.

### Ukuran hasil potongan

| Nama | Ukuran (piksel) | Dipakai di |
| --- | --- | --- |
| `hari` | 1440 x 1850 | Bagian atas halaman dan rincian di HP |
| `penuh` | 1440 x 3120 | Layar penuh di HP, misalnya masuk, kunci, dan Terkumpul |
| `tablet` | 2400 x 1600 | Tablet dan iPad |
| `lebar` | 2560 x 1000 | Dashboard di laptop |
| `popup` | 800 x 600 | Popup ekstensi |

Setiap berkas berformat WebP, paling besar 300 KB, dengan nama seperti `hari-terang.webp` dan `hari-gelap.webp`. Semua berkas satu latar ada di `tema/<nama>/`. Tempat yang gambarnya tidak ada tetap memakai langit biasa.

### Letak hiasan

Semua ukuran dipotong dari **tengah** gambar, jadi tepinya sering hilang:

- `penuh` hanya memakai bagian tengah, kira-kira 58% dari lebar gambar.
- `lebar` hanya memakai bagian tengah, kira-kira 31% dari tinggi gambar.

Hiasan yang harus terlihat utuh lebih aman digambar khusus untuk tempatnya, misalnya `--khusus hari-terang=ketupat.png` dengan ukuran 1440 x 1850. Di HP, tulisan berdiri di sebelah kiri, jadi taruh hiasannya di kanan.

## Memakai alatnya

Butuh Python 3, ffmpeg, dan cwebp (`brew install ffmpeg webp`). Tanggal ditulis tahun-bulan-hari.

Latar saja, 15 sampai 18 Agustus:

```
python3 alat/siapkan.py merdeka-2027 2027-08-15 --sampai 2027-08-18 --terang terang.png --gelap gelap.png
```

Sapaan sekaligus hari libur, tanpa gambar:

```
python3 alat/siapkan.py idulfitri-hari 2027-03-10 --sampai 2027-03-11 \
  --judul "Selamat Idulfitri" --judul-en "Happy Eid" \
  --baris "Mohon maaf lahir dan batin" --baris-en "Wishing you a joyful day" \
  --libur "Hari Raya Idulfitri"
```

Libur mendadak:

```
python3 alat/siapkan.py libur-mendadak 2027-04-05 --sampai 2027-04-05 --libur "Kuliah diliburkan"
```

Pilihan lain: `--pagi`, `--sore`, `--khusus`, dan `--ke` untuk folder hasil lain.

## Isi `themes`

```json
"themes": [
  {
    "id": "idulfitri-hari",
    "start": "2027-03-10",
    "end": "2027-03-11",
    "greeting": {
      "title": { "id": "Selamat Idulfitri", "en": "Happy Eid" },
      "line": { "id": "Mohon maaf lahir dan batin", "en": "Wishing you a joyful day" }
    },
    "holiday": "Hari Raya Idulfitri"
  }
]
```

| Isian | Aturan |
| --- | --- |
| `id` | Huruf kecil, angka, dan tanda hubung, paling panjang 40. Sama dengan nama folder gambarnya. Tidak boleh ada dua yang sama |
| `start`, `end` | Hari pertama dan terakhir, menurut tanggal di perangkat. Tanpa `end`, latar berlaku sampai latar lain mulai |
| `pictures` | Dicetak oleh alatnya. Jangan diketik sendiri, karena ukuran dan kodenya harus cocok dengan berkasnya |
| `greeting` | Judul paling panjang 32 huruf, baris 45 huruf, tanpa tautan. Wajib punya `end` |
| `holiday` | Paling panjang 45 huruf. Wajib punya `end`, paling lama 14 hari per entri |

`pictures`, `greeting`, dan `holiday` boleh berdiri sendiri. Paling banyak 12 entri, jadi hapus yang sudah lewat.

**Kalau tanggalnya bertumpuk**, yang mulai paling akhir yang dipakai. Setelah itu selesai, yang lama kembali. Entri tanpa gambar tidak mengganggu latar yang sedang berlaku, jadi latar sepekan dan libur dua hari ditulis sebagai dua entri.

**Sapaan** hanya mengganti judul dan baris pada hari tanpa kelas. Kartu di bawahnya tetap menampilkan kelas berikutnya atau tugas terdekat. Kelas, tenggat, dan masa KRS tidak pernah tertutup sapaan. Hari libur tanpa sapaan memakai nama liburnya sebagai judul.

**Hari libur** berlaku di semua halaman walaupun kalender belum mencatatnya. Kelas pada tanggal itu tidak dihitung dan pengingatnya tidak dikirim. Isian ini hanya bisa **menambah** libur. Kalau kalender salah mencatat libur, perbaiki berkas di `calendar/`.

## Isi `broadcasts`

Pesan yang tampil di dalam Sulo, bukan notifikasi.

| Isian | Aturan |
| --- | --- |
| `id` | Seperti di atas. Pakai yang baru untuk pesan baru, supaya muncul lagi bagi yang sudah menutup pesan lama |
| `level` | `info`, `gangguan`, atau `penting`. Yang `penting` tidak bisa ditutup |
| `title`, `line` | Paling panjang 45 huruf, `{ "id": "...", "en": "..." }`, tanpa tautan |
| `body` | Paling panjang 500 huruf, dua bahasa, tanpa tautan |
| `start`, `end` | Detik unix, paling lama 60 hari. Contoh: `date -j -f "%Y-%m-%d %H:%M" "2027-03-01 08:00" +%s` |
| `apps` | Boleh kosong untuk semua, atau pilih dari `android`, `ios`, `extension` |
| `minVersion`, `maxVersion` | Boleh kosong. 2.0.0 ditulis 20000 |
| `action` | Tombolnya: `none`, `open-sikola`, atau `open-update` |

## Kapan sampai ke pengguna

- Setelah merge, GitHub butuh sekitar 10 menit.
- Sapaan, libur, dan siaran sampai saat Sulo dibuka, kalau config terakhir dibaca lebih dari 1 jam lalu.
- Latar baru tampil setelah semua gambarnya terunduh, biasanya saat Sulo dibuka berikutnya.
- Entri yang salah tidak merusak apa pun: langit biasa tetap tampil dan entri lain tetap berlaku.

Untuk membatalkan, hapus entrinya dari `config.json` dengan cara yang sama.
