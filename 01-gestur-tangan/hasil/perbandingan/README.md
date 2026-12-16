# Uji ulang deteksi gestur tangan

Model awal dan versi 2 diuji pada gambar yang sama dengan input 256 × 256 dan skor minimum 0,65. Satu deteksi dianggap cocok bila kelas benar dan irisan dibagi gabungan luas kotak (IoU) minimal 0,5. Setiap objek boleh dipasangkan sekali saja. Versi 2 memakai bobot hasil latihan lanjutan dan penyaringan duplikat tambahan, sehingga perubahan hasil mencakup keduanya. Lihat metode di [panduan proyek](../../CONTEXT.md).

Gambar hasil augmentasi dari sumber yang sama saling berkaitan. Angka di tabel menghitung setiap gambar sehingga tidak setara dengan jumlah orang atau kondisi kamera yang independen.

## Data uji

147 gambar dengan 198 anotasi. Ada 102 gambar yang masing-masing memiliki satu anotasi.

| Gestur | Terdeteksi tepat, awal | Terdeteksi tepat, baru | Prediksi baru yang tepat | Tepat satu deteksi, awal | Tepat satu deteksi, baru |
|---|---:|---:|---:|---:|---:|
| Left | 3/12 (25,0%) | 4/12 (33,3%) | 4/5 | 3/12 | 4/12 |
| Thumbs Down | 4/21 (19,0%) | 8/21 (38,1%) | 8/8 | — | — |
| Right | 9/15 (60,0%) | 9/15 (60,0%) | 9/9 | 9/15 | 9/15 |
| Stop | 14/21 (66,7%) | 15/21 (71,4%) | 15/15 | 8/9 | 9/9 |
| Thumbs up | 30/72 (41,7%) | 28/72 (38,9%) | 28/34 | 21/45 | 20/45 |
| Down | 14/24 (58,3%) | 13/24 (54,2%) | 13/15 | 0/6 | 0/6 |
| Up | 16/33 (48,5%) | 21/33 (63,6%) | 21/23 | 1/15 | 5/15 |

| Ukuran hasil | Model awal | Model baru |
|---|---:|---:|
| Presisi semua kelas | 89,1% | 89,9% |
| Recall semua kelas | 45,5% | 49,5% |
| F1 semua kelas | 60,2% | 63,8% |
| Gambar satu anotasi dengan satu deteksi tepat | 42 | 47 |
| Usulan gerak keliru pada gambar satu anotasi | 2 | 2 |
| Usulan gerak pada gambar dengan beberapa anotasi | 0 | 0 |

## Data validasi

147 gambar dengan 192 anotasi. Ada 102 gambar yang masing-masing memiliki satu anotasi.

| Gestur | Terdeteksi tepat, awal | Terdeteksi tepat, baru | Prediksi baru yang tepat | Tepat satu deteksi, awal | Tepat satu deteksi, baru |
|---|---:|---:|---:|---:|---:|
| Left | 3/9 (33,3%) | 4/9 (44,4%) | 4/4 | 0/9 | 2/9 |
| Thumbs Down | 8/27 (29,6%) | 15/27 (55,6%) | 15/16 | 5/15 | 9/15 |
| Right | 9/12 (75,0%) | 9/12 (75,0%) | 9/12 | 8/12 | 8/12 |
| Stop | 22/24 (91,7%) | 20/24 (83,3%) | 20/21 | 16/18 | 13/18 |
| Thumbs up | 38/57 (66,7%) | 33/57 (57,9%) | 33/40 | 12/27 | 10/27 |
| Down | 10/27 (37,0%) | 11/27 (40,7%) | 11/12 | 2/3 | 3/3 |
| Up | 15/36 (41,7%) | 24/36 (66,7%) | 24/25 | 7/18 | 9/18 |

| Ukuran hasil | Model awal | Model baru |
|---|---:|---:|
| Presisi semua kelas | 88,2% | 89,2% |
| Recall semua kelas | 54,7% | 60,4% |
| F1 semua kelas | 67,5% | 72,0% |
| Gambar satu anotasi dengan satu deteksi tepat | 50 | 54 |
| Usulan gerak keliru pada gambar satu anotasi | 2 | 1 |
| Usulan gerak pada gambar dengan beberapa anotasi | 0 | 1 |

## Membaca hasil

- Kolom terdeteksi tepat memakai semua objek berlabel sebagai penyebut (recall). Kolom prediksi baru yang tepat memakai semua prediksi untuk kelas itu sebagai penyebut (presisi).
- Kolom tepat satu deteksi hanya memakai gambar dengan satu anotasi. Aturan program menolak gerakan ketika dua deteksi tersisa setelah menyaring duplikat. Sebagian foto memiliki lebih dari satu tangan, tetapi hanya salah satunya diberi label.
- Gerak keliru berarti usulan maju, mundur, kiri atau kanan yang tidak sesuai perintah dari anotasi tunggal. Diam karena skor rendah atau deteksi meragukan tidak masuk hitungan ini.
- Pengukuran ini memakai gambar diam. Uji webcam diperlukan untuk memeriksa tiga frame stabil, komunikasi serial dan respons robot.

Lihat rincian tiap gambar pada [test_gambar.csv](test_gambar.csv) dan [val_gambar.csv](val_gambar.csv). Hasil ini dapat diulang dengan `bandingkan.py --split test` atau `bandingkan.py --split val` melalui peluncur di folder proyek.
