# Kendali robot dengan isyarat angka

Tunjukkan telapak tangan kepada webcam. **Renggangkan kelima jari sampai muncul Siap**, lalu bentuk satu angka dengan mantap. Kembali ke angka 5 sebelum gerakan berikutnya. Seluruh pemrosesan berlangsung di laptop.

| Isyarat | Bentuk tangan | Respons | Karakter ke ESP32 |
|---|---|---|---|
| 5 | Lima jari direnggangkan, telapak ke kamera | Berhenti dan siapkan gerakan berikutnya | 0 untuk berhenti |
| 1 | Hanya telunjuk tegak | Maju | 1 |
| 2 | Telunjuk dan jari tengah membentuk V | Belok kiri | 2 |
| 3 | Jempol, telunjuk, dan jari tengah | Belok kanan | 3 |
| 4 | Empat jari tegak, jempol dilipat ke telapak | Mundur | 4 |

Angka 0 dan 6–9 serta pose meragukan tidak meminta gerakan. Angka 5 di layar **tidak dikirim sebagai karakter 5**. Firmware dosen memakai karakter 5 untuk rangkaian gerak lain.

## Latihan tanpa robot

Jika lingkungan demo untuk 01–03 sudah terpasang, buka `jalankan.cmd` di folder ini. Pilih **5** untuk latihan webcam terpandu. Untuk instalasi pertama, jalankan dari folder ini memakai Python 3.12 x64.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\jalankan.cmd demo.py --cek-model
.\jalankan.cmd uji.py
.\jalankan.cmd demo.py --latihan
```

- Pilih **1** untuk simulasi bebas. Pilih **2** untuk mengecek model tanpa kamera. Dalam paket Windows dengan foto contoh, pilihan 2 juga menyimpan hasil di `contoh_hasil/`.
- Pilih **3** untuk kamera kedua. Gunakan `.\jalankan.cmd demo.py --latihan --kamera 1` untuk latihan dengan kamera kedua.
- Letakkan satu tangan di tengah, dengan pergelangan dan ujung jari terlihat. Coba dekatkan atau jauhkan sampai tangan mengisi sekitar separuh tinggi layar. Gunakan cahaya dari depan. Untuk angka 5, pisahkan ibu jari dari telunjuk dengan jelas.
- Tekan **Z** untuk zoom dan mengunci kontrol, **S** untuk menyimpan gambar lokal atau **Q** untuk keluar. Untuk foto sendiri, coba `.\jalankan.cmd demo.py --gambar "contohku.jpg" --simpan`.

## Demo fisik

Baca [panduan ESP32 dan port USB](Panduan-Upload-Robot.txt). Pilihan **4** hanya untuk sambungan robot. Program memeriksa balasan STOP dan memulai kontrol dalam keadaan terkunci. Uji dengan roda terangkat dan pemutus daya dalam jangkauan. **Spasi** mengaktifkan atau mengunci kembali. Data webcam dan gerak fisik harus diukur langsung.

## Hasil pada gambar diam

Model menggunakan dua jaringan MediaPipe dalam format ONNX dan pengklasifikasi k-NN yang dilatih dengan [Sign Language Digits Dataset](https://github.com/ardamavi/Sign-Language-Digits-Dataset). Ini metode dan dataset terpisah dari proyek suit.

Pada 160 foto uji angka 1–5, model mengenali 150 foto dengan tepat dan menolak 10 lainnya. Dari 159 foto angka lain, satu angka 7 terbaca sebagai 4 dan menghasilkan usulan mundur. Hasil ini belum mengukur gerak roda. Baca [metode dan batasan](CONTEXT.md), [hasil per angka](hasil/uji_ringkasan.csv) dan [hasil per gambar](hasil/uji_gambar.csv). Gunakan [lembar praktik](latihan.csv) untuk mencatat percobaan sendiri.
