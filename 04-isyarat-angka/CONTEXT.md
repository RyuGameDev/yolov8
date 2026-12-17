# 04 · Eksperimen kendali angka

**Pertanyaan penelitian.** Seberapa sering pose angka 1–5 menghasilkan perintah yang diharapkan, dan seberapa sering pose di luar lima angka tersebut mengusulkan gerak? Jalankan simulasi dari [README](README.md) sebelum menguji robot.

## Metode

1. Detektor telapak MediaPipe menerima gambar RGB 192 × 192. Model kedua memproses potongan tangan yang diluruskan pada 224 × 224 untuk menghasilkan 21 titik. Keduanya memakai bobot pralatih dari OpenCV Zoo dan dijalankan dengan OpenCV DNN pada CPU.
2. Pengklasifikasi lokal memakai koordinat 2D dari 15 titik terpilih untuk menghitung 105 jarak antarpasangan. Jarak dibagi ukuran telapak sehingga fitur kurang peka terhadap ukuran dan pencerminan. Titik yang salah tetap dapat menghasilkan kesalahan.
3. Data acuan k-nearest neighbors (k-NN) berasal dari foto latih asli dengan skor detektor telapak minimal 0,50 dan skor model titik minimal 0,75. Dari 1.443 foto latih, 1.168 lolos dan tersimpan sebagai fitur serta kelas dalam `model/angka.npz`. Dua jaringan ONNX tetap memakai bobot sumber.
4. Pada prediksi, foto diberi tepi hitam 25% per sisi. Jika skor tidak cukup atau tangan tidak ditemukan, program mencoba ukuran asli. Beberapa telapak yang terdeteksi sekaligus menggagalkan perintah. Aturan ini tidak menjamin semua tangan akan terdeteksi.
5. Enam dari tujuh tetangga terdekat harus sepakat dan jarak Euclidean ke tetangga ketujuh tidak boleh melebihi 1,65. Nilai 6/7 atau 7/7 di layar adalah jumlah suara. Nilai itu tidak menyatakan probabilitas keberhasilan robot.
6. Angka 5 yang stabil membuka izin untuk satu gerakan. Pose 1–4 baru memicu pulsa ketika stabil sedikitnya 3 frame dan 0,25 detik. Satu pulsa berlangsung sekitar 0,25 detik, disusul kode 0. Sistem meminta angka 5 lagi setelah gerak, aktivasi ulang, jeda kamera panjang, atau masa izin berakhir. Kolom Target di layar menampilkan usulan satu frame, sedangkan baris status menunjukkan pemicu.

## Data dan pembagian

[Sign Language Digits Dataset](https://github.com/ardamavi/Sign-Language-Digits-Dataset/tree/4b09433ef9d5c60602e8805bb54b8aa2428527f8) oleh siswa Ankara Ayrancı Anadolu High School, Zeynep Dikle dan Arda Mavi. Arsip yang diproses berisi 2.062 foto JPEG berbeda menurut SHA-256, berukuran 100 × 100 piksel, dalam folder Dataset. Foto di Examples tidak dipakai. Dataset ini berisi pola angka tertentu. Jangan menganggapnya sebagai standar seluruh bahasa isyarat atau BISINDO.

Pembagian dibuat sebelum pelatihan menggunakan urutan berkas IMG. Batas dipilih di antara rangkaian pose 9 dan 0. Urutan pengambilan hanya pendekatan untuk mengelompokkan foto. Tidak ada ID peserta yang dapat memastikan setiap orang hanya muncul di satu bagian.

| Bagian | Nomor berkas | Semua angka | Angka 1–5 |
|---|---|---:|---:|
| Latih | sebelum 5350 | 1.443 | 722 |
| Validasi | 5350 hingga 5674 | 300 | 150 |
| Uji | mulai 5675 | 319 | 160 |

Ukuran tepi, ambang dan parameter k-NN dipilih dengan data pengembangan. Foto uji disisihkan selama tahap ini. Semua foto validasi dan uji masuk penyebut, termasuk saat tangan tidak terbaca.

## Hasil satu frame

| Angka | Perintah | Validasi tepat | Uji tepat | Uji ditolak |
|---|---|---:|---:|---:|
| 1 | Maju | 24/30 | 27/32 | 5 |
| 2 | Kiri | 25/30 | 27/32 | 5 |
| 3 | Kanan | 30/30 | 32/32 | 0 |
| 4 | Mundur | 30/30 | 32/32 | 0 |
| 5 | Berhenti | 30/30 | 32/32 | 0 |
| Gabungan 1–5 | | 139/150 (92,67%) | 150/160 (93,75%) | 10 |

Untuk sepuluh kelas, 296 dari 319 foto uji tepat (92,79%), 22 ditolak dan satu salah kelas. Dari 159 pose di luar perintah, satu menghasilkan usulan gerak (0,63%). Pada foto nomor 5957 angka 7 terbaca sebagai 4 dengan enam suara. Nomor 4 mengusulkan mundur. Pengujian gambar tunggal ini tidak mengirim perintah ke motor.

Dataset relatif seragam. Dalam pemeriksaan tambahan setelah pengujian, hanya 3 dari 28 foto berlabel kertas dengan satu anotasi di data validasi suit dibaca sebagai angka 5. Sisanya ditolak. Bentuk kertas dapat berupa jari rapat atau tangan menyamping. Angka 5 memerlukan jari direnggangkan. Data suit tidak dipakai untuk melatih atau memilih parameter proyek ini.

Lihat [validasi](hasil/validasi_ringkasan.csv), [uji](hasil/uji_ringkasan.csv) dan [rincian uji](hasil/uji_gambar.csv). Hasil deteksi kotak pada proyek 02 dan hasil klasifikasi pose di sini punya kriteria serta sumber data berbeda.

## Reproduksi di Windows

Pasang dependensi demo sesuai README. Jalankan dari folder 04. Transfer dataset hanya diperlukan untuk melatih atau menghitung ulang metrik. Revisi dan hash ZIP diperiksa oleh `data_angka.py`. Contoh ini menyimpan bobot dan hasil baru secara terpisah.

```powershell
Invoke-WebRequest -Uri "https://codeload.github.com/ardamavi/Sign-Language-Digits-Dataset/zip/4b09433ef9d5c60602e8805bb54b8aa2428527f8" -OutFile angka.zip
.\jalankan.cmd latih.py angka.zip --output model/latihan.npz
.\jalankan.cmd ukur.py angka.zip --bagian validasi --model model/latihan.npz
.\jalankan.cmd ukur.py angka.zip --bagian uji --model model/latihan.npz
.\jalankan.cmd demo.py --model model/latihan.npz --latihan
```

Hasil percobaan baru berada di `hasil_baru/`. Uji bawaan menggunakan Python 3.12, NumPy 2.5.5 dan OpenCV 4.14.0 pada CPU. Reproduksi dapat berbeda menurut versi dan perangkat.

## Praktik

Uji kelima angka berulang kali pada jarak dekat dan sedang, dengan cahaya depan lalu samping. Coba keadaan tanpa tangan dan dua tangan dalam simulasi. Catat jumlah benar, penolakan dan salah arah secara terpisah di salinan latihan.csv. Saat praktik, bedakan keberhasilan deteksi, respons port, dan gerak roda. Kamera langsung dan robot fisik belum diuji di sini.

## Kredit

- Mavi, A. (2020). [A New Dataset and Proposed Convolutional Neural Network Architecture for Classification of American Sign Language Digits](https://arxiv.org/abs/2011.08927). Dataset © 2017 Arda Mavi. [Lisensi sumber](model/lisensi/LICENSE-dataset.txt).
- OpenCV Zoo, revisi 48b10fa505aeb51fbd127fc60a5c660040e823b7. [Palm detection](https://github.com/opencv/opencv_zoo/tree/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/palm_detection_mediapipe) dan [hand pose](https://github.com/opencv/opencv_zoo/tree/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/handpose_estimation_mediapipe). Berkas ONNX asli Februari 2023, digunakan tanpa perubahan. Lisensi Apache 2.0 tersimpan di [model/lisensi](model/lisensi).
- Sketsa Robot.ino dari materi praktikum BNU Generasi II. Berkas yang sama digunakan oleh proyek 01–04.
