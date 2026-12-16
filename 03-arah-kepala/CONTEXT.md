# 03 · Kendali robot dengan arah kepala

Webcam mendeteksi satu wajah dan mengusulkan perintah gerak untuk robot BNU Generasi II. Program mengenali arah kepala. Tidak ada pencocokan identitas atau pengenalan orang.

| Peragaan | Label model | Kode serial | Perintah |
|---|---|---|---|
| Menghadap lurus | Face-Straight | 0 | Berhenti dan siapkan perintah berikutnya |
| Menoleh ke kiri | Face-Left | 2 | Belok kiri |
| Menoleh ke kanan | Face-Right | 3 | Belok kanan |
| Mendongak | Face-up | 1 | Maju |
| Menunduk | Face-down | 4 | Mundur |

## Latihan dengan webcam

1. Duduk menghadap webcam dengan wajah dan bahu terlihat. Gunakan cahaya dari depan dan latar yang sederhana. Pastikan hanya satu orang masuk gambar.
2. Mulai dari simulasi. Saat layar menampilkan **Lurus dulu**, hadapkan wajah lurus selama setidaknya tiga frame dengan skor minimal 0,65. Tunggu tulisan **Siap**. Pastikan kamera tidak terlalu tinggi atau terlalu rendah.
3. Ubah arah kepala perlahan tanpa menggeser badan. Cek nama kelas, skor, dan target di layar. Tampilan kamera tidak dicerminkan. Orang menoleh ke kiri bisa terlihat menghadap sisi kanan layar.
4. Tahan pose sampai tiga frame stabil. Arah di layar merupakan usulan model. Untuk menerima perintah berikutnya, program menunggu wajah kembali lurus. Menutup kamera tidak menggantikan pose lurus.
5. Jika wajah hilang, ada beberapa deteksi atau skor terlalu rendah, targetnya STOP. Model bisa melewatkan orang dalam gambar, sehingga dua wajah tidak selalu menghasilkan dua deteksi. Tetap di simulasi bila kelas atau arah salah. Tekan **Z** untuk zoom, **S** untuk simpan foto, **Q** untuk keluar.

Saat memakai port fisik mulailah dengan roda terangkat, kontrol terkunci, dan pemutus daya dalam jangkauan. Port baru dibuka jika ada `--port`. **Spasi** mengaktifkan atau mengunci, kemudian program meminta pose lurus lagi. Pulsa perintah berlangsung sekitar 0,25 detik lalu kode 0. Sketsa asli tidak memiliki penghenti otomatis saat kabel terputus. Kunci dan tutup program sebelum mencabut USB.

## Dataset

[Face Direction v4 oleh ARUN A di Roboflow Universe](https://universe.roboflow.com/arun-a-bsi3t/face-direction-0qbb1/dataset/4) dengan [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Format ekspor YOLOv8. Arsip berukuran 22.093.323 byte, SHA-256 `3ffc00929c34b1eba7e9dbad5c09ae3f5b63b2710bad7c5cc3f65b564a54db98`.

Katalog menyebut 508 gambar. Ekspor hanya memuat train dengan 507 gambar. Satu salinan duplikat identik memiliki ukuran kotak Face-down yang berbeda. Salinan pertama menurut nama file dipertahankan. Sebanyak 506 gambar unik tersisa. Berkas dinomori ulang, dikelompokkan menurut nama asal sebelum `.rf.`, lalu dipisah dengan seed 42. Gambar dalam satu kelompok hanya masuk ke satu bagian. Ini mengurangi kebocoran variasi dari foto yang sama. Identitas orang tidak diketahui dan masih mungkin muncul di beberapa bagian.

| Bagian | Gambar | Kiri | Kanan | Lurus | Bawah | Atas |
|---|---:|---:|---:|---:|---:|---:|
| Latih | 355 | 69 | 70 | 81 | 67 | 69 |
| Validasi | 75 | 14 | 16 | 16 | 15 | 14 |
| Uji | 76 | 17 | 14 | 17 | 13 | 17 |

Kolom arah menghitung anotasi. Satu gambar dapat memiliki beberapa kotak. Foto sumber beragam, dari potret dekat sampai orang di kejauhan. Sebagian contoh arah kepala ambigu. Ukuran ekspor asli 640 × 640. Pembalikan horizontal dan vertikal dinonaktifkan selama pelatihan agar arah tidak berubah.

## Hasil awal

YOLOv8n dilatih selama 14 epoch di CPU dengan AdamW, batch 8, ukuran masukan 256 × 256, seed 42 dan 10 lapisan awal dibekukan. Pelatihan beserta validasi akhir memerlukan sekitar 8 menit 28 detik. Pada epoch 14, validasi Ultralytics menghasilkan mAP50 0,708 serta mAP50–95 0,384. Nilai ini berasal dari riwayat pelatihan. Evaluasi ulang best.pt oleh Ultralytics menghasilkan mAP50 0,706 dan mAP50–95 0,384. Pengujian berikut memakai bobot yang dipilih dari validasi.

Deteksi tepat membutuhkan kelas yang sesuai dan IoU minimal 0,50. Ambang skor untuk simulasi dan gerak adalah 0,65. Hasil tunggal berarti satu deteksi tepat pada gambar dengan tepat satu anotasi setelah kotak duplikat yang lemah disaring.

| Bagian | Presisi | Recall | F1 | Deteksi tunggal tepat | Usulan gerak keliru pada foto satu objek |
|---|---:|---:|---:|---:|---:|
| Validasi | 81,8% | 48,0% | 0,605 | 30/75 | 5 |
| Uji | 64,5% | 51,3% | 0,571 | 31/75 | 7 |

| Kelas uji | Terdeteksi tepat / anotasi | Prediksi pada skor 0,65 |
|---|---:|---:|
| Face-Left | 7/17 | 8 |
| Face-Right | 6/14 | 15 |
| Face-Straight | 7/17 | 8 |
| Face-down | 9/13 | 16 |
| Face-up | 11/17 | 15 |

ONNX dan PyTorch mengusulkan perintah yang sama pada seluruh 151 gambar validasi dan uji. Ini evaluasi satu frame. Uji tiga frame, tombol dan port pada skrip pengujian memakai perangkat tiruan. Webcam langsung, gerak roda dan serial asli belum diukur. Foto tanpa kepala dan beberapa wajah perlu diuji secara khusus.

Hasil per kelas dan rekaman usulan per gambar ada di folder `hasil/`. Contoh di `contoh.txt` dipilih dari validasi untuk memperagakan respons. Gunakan semua data uji untuk melaporkan hasil.

## Reproduksi

Untuk demo dari GitHub cukup instal `requirements-demo.txt`, lalu jalankan `python demo.py --model model/best.onnx`. Ikuti [README proyek](README.md). Bobot ONNX dan metadata kelas tersedia di direktori `model/`.

Untuk melatih ulang dari ekspor resmi, mulai dari folder proyek dan ikuti [instalasi pelatihan](../README.md#pelatihan-ulang). Siapkan arsip YOLOv8 dan `yolov8n.pt`. Jika folder dataset sudah lengkap, lewati perintah pertama.

```powershell
python siapkan.py "C:\lokasi\face direction.v4i.yolov8.zip"
python cek.py
python uji.py
python latih.py --device cpu --epochs 14 --batch 8 --imgsz 256 --freeze 10 --nama arah_baru
python ukur.py --split val --ukuran 256 --output hasil_baru
python ukur.py --split test --ukuran 256 --output hasil_baru
python ekspor.py --model model/best.pt --imgsz 256
python demo.py --model model/best.onnx --contoh --simpan
```

`siapkan.py` menolak menimpa dataset. Gunakan `--output dataset_lain` untuk salinan terpisah. `latih.py` menulis bobot PyTorch ke `model/best.pt`. Ekspor menulis ulang `best.onnx` dan `best.json`, jadi simpan hasil lama jika dibutuhkan. Pengukuran dikumpulkan di `hasil/` untuk percobaan awal.

## Uji untuk laporan

Ulangi kelima pose dengan cahaya dari depan dan cahaya samping, serta uji ketika tidak ada wajah dan saat dua orang berada di depan kamera. Pakai `latihan.csv` sebagai tabel kosong, kemudian bedakan deteksi dari gerak roda yang diamati. Untuk foto dan video praktik, minta izin orang yang terlihat. Jangan unggah kredensial atau foto pribadi ke repo publik.
