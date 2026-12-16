# 01 · Kendali robot dengan gestur tangan

## Edisi GitHub

Untuk menjalankan webcam dari hasil clone, ikuti [README](README.md). Repo menyediakan model ONNX dan metadata. Bagian mengenai foto, bobot PyTorch, folder pelatihan, serta ZIP demo di bawah menjelaskan paket lengkap di komputer asal. Dataset perlu disiapkan terpisah bila hendak melatih ulang.

**Untuk mahasiswa pertama.** Kamera membaca satu tangan. YOLOv8n mendeteksi tujuh kelas. Python mengubah nama kelas menjadi karakter serial untuk sketsa BNU. Pemetaan berikut dibuat untuk praktik dan bisa diperiksa di `proyek.py`.

| Gestur | Label di model | Kode | Respons |
|---|---|---|---|
| Telapak terbuka | Stop | 0 | Berhenti |
| Jempol ke atas | Thumbs up | 1 | Maju |
| Jempol ke bawah | Thumbs Down | 4 | Mundur |
| Menunjuk ke kiri | Left | 2 | Belok kiri |
| Menunjuk ke kanan | Right | 3 | Belok kanan |
| Telunjuk ke atas atau bawah | Up, Down | 0 | Berhenti |

Telunjuk dan jempol punya label berbeda. Tampilkan jempol dengan jelas. Latih gerakan kiri dan kanan dahulu dalam mode simulasi. Kamera ditampilkan tanpa pembalikan horizontal. Arah di gambar dan dari sudut orang yang menghadap kamera bisa berbeda. Periksa label di layar sebelum mengaktifkan roda.

## Data yang disertakan

Sumber [Hand Gesture v2 hg2 oleh YOLO di Roboflow Universe](https://universe.roboflow.com/yolo-zxvpk/hand-gesture-r7qgb/dataset/2), berlisensi CC BY 4.0. Arsip `Hand Gesture.v2-hg2.yolov8.zip` yang diunduh pengguna berukuran 20.677.717 byte. SHA-256 `a6685776be9f94ddf1bb391f3d369e65d2ebf005a227e91b8d6a66c73867acfc`.

Halaman sumber dan README ekspor menyebut 1.748 gambar. ZIP aktual hanya berisi 1.467 pasangan gambar dan label di train, tanpa direktori validasi atau tes. Jumlah untuk paper mengikuti file yang dipakai. Proyek ini merapikan nama berkas, menulis ulang lokasi relatif di YAML, dan membagi data dengan seed 42. Gambar dan koordinat label tidak diedit. Lihat riwayat pada `dataset/pembagian.csv`.

| Bagian | Gambar | Kotak objek |
|---|---:|---:|
| Latih | 1.173 | 1.593 |
| Validasi | 147 | 192 |
| Uji | 147 | 198 |
| Total | 1.467 | 1.983 |

Ukuran siap latih sekitar 20,03 MB tanpa cache. Sumber sudah melakukan augmentasi dan menyediakan gambar 416 × 416. `siapkan.py` menyatukan nama yang sama sebelum `.rf.` menjadi 449 kelompok, lalu membagi kelompok tersebut dengan mempertimbangkan sebaran label. Ini meminimalkan kebocoran variasi dari foto sama, tetapi tidak menjamin orang atau latar yang sama selalu terpisah. Kelas Left dan Right lebih sedikit dari Thumbs up. Foto yang sangat gelap atau terang juga ada. Simpan tes webcam baru sebagai uji tambahan.

Tidak perlu mengambil data ulang. Untuk mereproduksi pembagian dari ZIP identik, jalankan `.\jalankan.cmd siapkan.py "C:\lokasi\Hand Gesture.v2-hg2.yolov8.zip" --output data_reproduksi`. Skrip menolak menimpa folder lama.

## Versi 2 yang dipakai untuk demo

Mulai dari **simulasi**. Untuk kiri, arahkan telunjuk ke kiri dari sisimu ketika menghadap kamera. Di video tanpa efek cermin, telunjuk biasanya terlihat menunjuk ke kanan layar. Coba satu tangan dekat kamera, jari tidak terpotong dan cahaya dari depan. Untuk mundur, kepalkan empat jari dan acungkan jempol ke bawah. Telunjuk ke bawah berarti STOP. Foto contoh yang berhasil adalah `hg_0153` untuk kiri dan `hg_0371` untuk mundur. Periksa label di layar sebelum memakai mode fisik.

**Batas praktik.** Pada contoh `hg_0152` dua kelas kuat bertumpuk dan program menahan gerakan. Di `hg_0916` tangan terlewat. Pada `hg_0435`, hanya satu dari dua tangan terbaca sehingga komputer tetap mengusulkan mundur. Gunakan satu tangan, pastikan tidak ada tangan lain di latar, dan tetap dalam simulasi bila hasilnya belum stabil. Webcam dan robot fisik belum diuji.

Semua hasil berikut diukur pada gambar diam dengan input 256 × 256, skor minimal 0,65 dan IoU minimal 0,5. [Tabel lengkap](hasil/perbandingan/README.md) memakai model ONNX. Usulan perintah dari versi ONNX dan PyTorch sama pada seluruh 294 gambar validasi dan uji.

| Ukuran pada 147 gambar uji | Awal | Versi 2 |
|---|---:|---:|
| Left terdeteksi tepat | 3/12 | 4/12 |
| Thumbs Down terdeteksi tepat | 4/21 | 8/21 |
| Thumbs up terdeteksi tepat | 30/72 | 28/72 |
| Down terdeteksi tepat | 14/24 | 13/24 |
| Presisi keseluruhan | 89,1% | 89,9% |
| Recall keseluruhan | 45,5% | 49,5% |
| F1 keseluruhan | 60,2% | 63,8% |
| Satu deteksi tepat pada gambar dengan satu anotasi | 42/102 | 47/102 |
| Usulan gerak keliru pada gambar satu anotasi | 2 | 2 |
| Usulan gerak pada gambar beberapa anotasi | 0 | 0 |

Dari 5 prediksi Left di data uji, 4 cocok. Sebelumnya ketiga prediksi Left cocok. Keberhasilan tambahan pada Left hanya satu objek. Terdapat empat kelompok sumber untuk Left dan empat untuk Thumbs Down di set uji. Semua anotasi Thumbs Down di set uji berasal dari gambar dengan beberapa anotasi. Pada **validasi** dengan satu anotasi Thumbs Down, hasil naik dari 5/15 menjadi 9/15. Untuk Left pada validasi tunggal, hasil naik dari 0/9 menjadi 2/9. Jumlah usulan gerak keliru di gambar validasi satu anotasi turun dari dua menjadi satu, tetapi di gambar validasi beberapa anotasi usulan gerak naik dari nol menjadi satu. Foto dari orang yang memakai laptop saat praktik tetap perlu diuji.

### Metode latihan lanjutan

Kedua percobaan berangkat dari bobot 8 epoch yang sama di `model/awal/best.pt`. Data asli tidak diubah. Hanya bagian latih yang diproses. Enam variasi dari dua kelompok arah yang tampak bertentangan dengan konvensi utama disisihkan, yaitu `hg_0028`–`hg_0030` dan `hg_0349`–`hg_0351`. Sebanyak 159 salinan cermin ditambahkan pada tiap eksperimen dengan memperbarui koordinat kotak dan menukar label Left dan Right. Set validasi dan uji tetap sama. Tidak ada foto baru dari webcam.

| Eksperimen | Gambar | Epoch tambahan | Waktu CPU | Pengaturan |
|---|---:|---:|---:|---|
| `fokus_cpu` | 639 | 7 | 9 menit 30 detik | Pilihan berdasarkan detail dan pencahayaan area tangan, 6 lapisan awal dibekukan, berhenti dini |
| `fokus_penuh` | 1.326 | 5 | 11 menit 3 detik | Mempertahankan lebih banyak variasi, 10 lapisan awal dibekukan, laju belajar lebih kecil |

Kandidat dipilih memakai validasi, termasuk deteksi dua kelas fokus dan jumlah usulan keliru. Versi aktif memakai rata-rata parameter dengan bobot 25% model awal, 25% epoch terakhir `fokus_cpu`, dan 50% model terbaik `fokus_penuh`. Hasilnya satu jaringan YOLOv8n. Program memuat `model/best.pt` di proyek lengkap atau `model/best.onnx` di paket demo. Pengaturan di `model/best.json` berlaku untuk keduanya. Simpan file tersebut bersama model.

Versi 2 menyaring kotak sekelas yang tumpang tindih dengan IoU minimal 0,40. Untuk kelas berbeda yang bertumpuk dengan IoU minimal 0,50, kotak lemah hanya disisihkan jika skornya di bawah 0,65, kotak terkuat mencapai 0,65 dan selisihnya minimal 0,25. Bila dua kelas kuat tersisa, program tetap mengusulkan STOP. Aturan tiga frame untuk pemicu gerak tetap berlaku.

## Model awal untuk pembanding

Model awal `model/awal/best.pt` berasal dari `runs/hg2_cpu`. Pelatihan CPU selama 8 epoch selesai dalam 17 menit 26 detik termasuk persiapan dan validasi akhir. Pada 147 gambar validasi, hasil Ultralytics di 256 piksel adalah mAP50 0,760 dan mAP50–95 0,387. Angka tersebut mengukur deteksi pada gambar.

Untuk memilih ukuran input demo, bobot yang sama diuji pada empat ukuran. Dari 147 gambar validasi, 102 memiliki tepat satu anotasi. Program mengharapkan satu deteksi dengan skor minimal 0,65, kelas yang benar dan IoU minimal 0,5. Input 256 × 256 dipilih karena paling banyak menghasilkan satu deteksi tepat.

| Ukuran | Tepat / 102 | Salah usul gerak aktif | F1 semua kotak pada skor 0,65 |
|---|---:|---:|---:|
| 256 | 50 | 2 | 0,675 |
| 320 | 35 | 1 | 0,621 |
| 416 | 26 | 3 | 0,599 |
| 640 | 8 | 1 | 0,338 |

Uji terpisah pada 147 gambar dengan 198 anotasi menghasilkan presisi 0,891, recall 0,455 dan F1 0,602 pada ambang 0,65. Dari 102 gambar uji beranotasi tunggal, 42 lolos syarat deteksi tunggal di atas dan 2 menghasilkan usulan gerak aktif yang keliru. Kegagalan mencakup tangan terlewat, skor rendah, deteksi ganda, kelas keliru atau posisi kotak meleset. Menurunkan ambang ke 0,45 menghasilkan 53 deteksi tunggal tepat dan 5 usulan gerak keliru. Karena itu port fisik tetap memerlukan ambang minimal 0,65 dan tiga frame stabil. Lihat `hasil/test_ukuran.csv` dan `hasil/test_kelas.csv`.

## Cara menjalankan

Di folder proyek, klik dua kali `jalankan.cmd`. Pilihan 1 menguji model dengan frame kosong. Pilihan 2 mengaktifkan webcam untuk simulasi. Pilihan 3 menguji gambar validasi jika dataset lengkap tersedia. Untuk mengecek kamera, CPU, GPU dan port, jalankan `.\jalankan.cmd cek.py --kamera` setelah instalasi lengkap dan penyiapan dataset.

Bila hanya ingin praktik di Windows x64, gunakan paket `Demo-Robotika-Windows-x64-v2.zip`. Ekstrak **seluruh ZIP** ke disk lokal. Buka folder proyek di dalamnya, kemudian klik `MULAI.cmd`. Paket ini membawa Python, OpenCV, pySerial, contoh gambar, dan model ONNX. Tidak perlu menginstal PyTorch atau mengunduh dataset. Satu folder `runtime` dipakai oleh kedua proyek di paket itu.

### Simulasi dan robot

1. Tunjukkan satu tangan yang cukup terang dengan jari dan pergelangan di dalam frame. Coba dekatkan tangan sampai mengisi sekitar sepertiga sampai setengah tinggi gambar. Cek seluruh pose sebelum menyambungkan USB. Nama label, skor, dan target gerak muncul di layar.
2. Tekan **Z** untuk memperbesar area tengah bila tangan terlalu kecil. Perubahan zoom otomatis mengunci kembali motor. Tekan **S** untuk menyimpan foto berlabel ke `bukti/`. Tekan **Q** atau **Esc** untuk keluar. Program tidak merekam video otomatis. Saat praktik, rekam dengan perangkat terpisah supaya layar, tangan, dan roda terlihat bersama.
3. Saat siap uji fisik, gunakan robot BNU dengan sketsa dari dosen di `Robot/Robot.ino`. Bila sketsa sudah ada di robot, cek bersama pengelola lab sebelum mengunggah ulang. Ganjal sasis agar roda berputar bebas. Sambungkan USB dan tutup Serial Monitor. Lihat port yang muncul setelah robot terhubung.
4. Di paket demo pilih menu 4, atau di proyek lengkap jalankan `.\jalankan.cmd demo.py --port COM5` dengan port yang benar. Angka 5 hanya contoh. Program membuka serial 115200 baud dalam keadaan terkunci. **Spasi** mengaktifkan atau mengunci kembali. Tombol bekerja saat jendela kamera aktif.
5. Satu gerakan memerlukan satu deteksi stabil selama tiga frame dengan skor minimal 0,65. Motor menerima pulsa sekitar 0,25 detik lalu `0` untuk berhenti. Lepas tangan selama setidaknya tiga frame sebelum memberi perintah baru. Tampilan target menunjukkan usulan, bukan sensor konfirmasi gerak roda. Saat deteksi kosong, meragukan, atau ambigu, target menjadi STOP.
6. Kunci lagi dan keluar sebelum mencabut kabel. Sketsa asli tidak punya penghenti otomatis ketika komunikasi putus. Siapkan pemutus daya dan jangan mengandalkan Q jika kabel sudah terlepas.

## Instalasi proyek lengkap di laptop lain

Jalankan PowerShell dari folder ini. Python 3.12 x64 disarankan. Lingkungan `.venv` di mesin asal khusus mesin tersebut. Buat ulang di laptop baru. Pilih salah satu sumber PyTorch sesuai [daftar resmi](https://pytorch.org/get-started/previous-versions/).

```powershell
py -3.12 -m venv .venv
# Pilih satu. Baris ini untuk CPU.
.\.venv\Scripts\python.exe -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
# Untuk RTX 3050 dengan driver yang mendukung CUDA 12.6, gunakan baris berikut sebagai gantinya.
# .\.venv\Scripts\python.exe -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu126
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\jalankan.cmd cek.py
.\jalankan.cmd uji.py
.\jalankan.cmd demo.py --contoh --simpan
.\jalankan.cmd demo.py
```

Untuk kamera lain tambahkan `--kamera 1`. Mode simulasi dapat memakai `--conf 0.45` untuk diagnosis. Untuk port fisik batas minimumnya 0,65. GPU tidak diperlukan untuk menjalankan model CPU.

### Mengulang pengujian dan pelatihan versi 2

Di proyek lengkap, dua perintah pertama hanya mengevaluasi model tersimpan. Tambahkan `--tanpa-filter-baru` untuk membandingkan bobot dengan penyaringan versi awal. Pengujian bobot saja memberi 4/12 Left dan 8/21 Thumbs Down di data uji, serta F1 64,3%. Penyaringan tambahan membantu pada validasi tunggal (50 menjadi 54 dari 102) dan juga mengakibatkan satu usulan gerak pada gambar dua tangan. Lihat [hasil bobot saja](hasil/perbandingan/bobot_saja/test_ringkas.csv).

```powershell
.\jalankan.cmd bandingkan.py --split val
.\jalankan.cmd bandingkan.py --split test
# Opsional, ulangi training di dua folder baru. Pakai nama lain untuk percobaan berikutnya.
.\jalankan.cmd latih_fokus.py --nama ulang_pilih
.\jalankan.cmd latih_fokus.py --nama ulang_penuh --lengkap --epochs 5
.\jalankan.cmd gabung_bobot.py --fokus runs/ulang_pilih/weights/last.pt --penuh runs/ulang_penuh/weights/best.pt --output model/ulang/best.pt
.\jalankan.cmd ekspor.py --model model/ulang/best.pt --imgsz 256 --rapikan
.\jalankan.cmd bandingkan.py --model model/awal/best.onnx model/ulang/best.onnx --split val --output hasil/ulang
```

Perintah ini memerlukan instalasi proyek lengkap dan pustaka ekspor di bawah. Arsip lengkap memuat model awal dan akhir, manifest data, pengaturan serta log hasil. Folder data turunan `data_fokus` dan bobot per epoch dapat dibuat ulang dengan dua perintah latihan. Pencatatan `epoch` di berkas hasil dimulai dari 1. Skor mAP dalam folder `runs` milik masing-masing percobaan. Untuk model gabungan gunakan hasil `bandingkan.py`. File `hasil/val_ukuran.csv`, `hasil/val_kelas.csv`, `hasil/test_ukuran.csv` dan `hasil/test_kelas.csv` berisi pengukuran model awal.

### Pelatihan dasar dari bobot COCO

```powershell
.\jalankan.cmd latih.py --device cpu --epochs 8 --imgsz 256 --batch 8 --freeze 10 --nama cpu_baru
# Atau coba eksperimen berikut hanya jika CUDA terdeteksi
.\jalankan.cmd latih.py --device 0 --epochs 40 --imgsz 416 --batch 4 --freeze 0 --nama rtx_baru
.\jalankan.cmd ukur.py --split val --ukuran 256 320 416 640 --output hasil_baru
```

Setiap pelatihan mulai dari `yolov8n.pt` dan membuat folder eksperimen baru di `runs/`. Salinan terbaru di `model/best.pt` menggantikan model demo PyTorch sebelumnya. Simpan salinan model yang bagus sebelum mencoba konfigurasi lain. Pengaturan GPU di atas adalah usulan tambahan. Bila VRAM penuh, coba `--batch 2`. Pelatihan CPU awal memakai AdamW, seed 42, tanpa pembalikan horizontal, gambar 256 piksel dan sepuluh lapisan awal dibekukan.

`ukur.py` mengukur prediksi satu frame, satu per satu. Kotak benar bila kelas cocok dan IoU setidaknya 0,5, dengan satu pasangan per objek. Kolom `tunggal_tepat` mensyaratkan satu objek asli dan satu kotak benar setelah penyaringan duplikat. Kolom `usulan_gerak_salah` menghitung perintah gerak keliru pada frame satu objek. Ini belum mengukur kestabilan tiga frame atau roda. `median_ms` hanya waktu inferensi model di mesin uji, dengan beban CPU yang bisa berubah. P/R dan mAP di hasil training memakai metode evaluasi Ultralytics sehingga berbeda dari F1 pada ambang tetap di sini.

Untuk ekspor tambahan, pasang `onnx==1.19.1 onnxslim==0.1.82` di lingkungan proyek. Jalankan `.\jalankan.cmd ekspor.py --imgsz 256 --rapikan` dengan ukuran pilihan berdasarkan validasi. Salin **pasangan** `best.onnx` dan `best.json` dari `model/` ke folder model demo yang sesuai. Model ONNX memakai ukuran input tetap. Bobot di paket demo tidak berubah saat melatih ulang.

## Catatan untuk paper individu

Gunakan `latihan.csv` sebagai formulir kosong. Ulangi setiap gestur dalam beberapa kondisi dan isi hasil nyata, termasuk salah deteksi. Pisahkan pengukuran citra, keberhasilan perintah serial, dan gerak roda yang diamati. Tulis tujuan, metode dan sumber data, kondisi uji, tabel hasil, contoh kegagalan, pembahasan, simpulan, serta daftar pustaka. Siapkan dokumentasi foto/video dan repositori GitHub masing-masing. Periksa izin orang yang terekam sebelum membagikan dokumentasi.

Ketiga proyek memakai YOLOv8n dengan dataset dan bobot berbeda. Pastikan ketentuan tugas terkait perbedaan algoritma kepada pengajar.

Berikan kredit sumber yang disebut di atas dan [lisensi CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kode dan bobot Ultralytics punya [ketentuan terpisah](https://www.ultralytics.com/license). `.gitignore` mengabaikan data, lingkungan, bobot PyTorch, hasil mentah, dan dokumentasi pribadi. Simpan berkas tersebut bila pindah komputer.
