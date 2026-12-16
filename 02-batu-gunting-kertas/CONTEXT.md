# 02 · Robot yang merespons batu, gunting, dan kertas

## Edisi GitHub

Untuk menjalankan webcam dari hasil clone, ikuti [README](README.md). Repo menyediakan model ONNX dan metadata. Bagian mengenai foto, bobot PyTorch, folder pelatihan, serta ZIP demo di bawah menjelaskan paket lengkap di komputer asal. Dataset perlu disiapkan terpisah bila hendak melatih ulang.

**Untuk mahasiswa kedua.** Proyek ini bisa dijalankan sendiri. Webcam mendeteksi satu tangan. Gestur suit diubah menjadi satu dari tiga perintah ASCII. Gunakan foto tangan asli saat menguji. Tidak perlu kartu atau benda tambahan.

| Bentuk | Nama kelas | Perintah | Respons |
|---|---|---|---|
| Kepalan | rock | 1 | Maju |
| Telunjuk dan jari tengah membentuk V | scissors | 2 | Belok kiri |
| Telapak terbuka | paper | 0 | Berhenti |

Pemetaan ada di `proyek.py`. Ini rancangan proyek, bukan ketentuan dari dosen.

## Data yang disertakan

[Rock Paper Scissors oleh rock-paper-scissors-2](https://universe.roboflow.com/rock-paper-scissors-2/rock-paper-scissors-bwev7), CC BY 4.0, disusun ulang oleh [Xuban di Hugging Face](https://huggingface.co/datasets/Xuban/rock-paper-scissors-roboflow) dengan revisi `425d28ee29ed2f13b0427b12bd70f49debb7fc45`. Xuban mengubah ID dan nama kelas, menyaring foto serta memperbarui pembagian data. Baca `dataset/README.md` untuk riwayat perubahan.

| Bagian | Gambar | Kotak objek |
|---|---:|---:|
| Latih | 1.485 | 1.973 |
| Validasi | 100 | 160 |
| Total | 1.585 | 2.133 |

Ukuran data sekitar 45,94 MB tanpa cache. Semua gambar bisa dibaca dan memiliki pasangan label. Ada satu kotak pelatihan `rf_011.txt` yang melewati batas kanan gambar. Anotasi sumber dipertahankan untuk percobaan awal. Periksa atau perbaiki kotak ini sebelum pelatihan lanjutan dan catat perubahannya. Tidak ada split uji mandiri di sumber ini. Gunakan sesi webcam baru untuk menguji kemampuan di luar data validasi.

Jika data hilang, pasang `huggingface_hub` kemudian jalankan `.\jalankan.cmd siapkan.py`. Lewati langkah ini bila data sudah ada.

## Hasil awal untuk melanjutkan

Model `model/best.pt` berasal dari `runs/suit_cpu`. Pelatihan CPU 8 epoch selesai dalam 23 menit 51 detik, termasuk persiapan dan validasi akhir. Validasi Ultralytics menghasilkan mAP50 0,887 dan mAP50–95 0,494 pada 100 gambar. Angka ini tidak menyatakan persentase gerak robot yang benar.

Saat demonstrasi targetnya hanya satu tangan. Dari 47 gambar validasi dengan tepat satu anotasi, hasil di bawah memakai skor minimum 0,65, IoU minimal 0,5, dan aturan demo. Karena 256 paling sering memberikan satu deteksi yang tepat, model demo memakai ukuran tersebut. Model portable berupa `model/best.onnx` dan `model/best.json`.

| Ukuran | Tepat / 47 | Salah usul gerak aktif | F1 semua kotak pada skor 0,65 |
|---|---:|---:|---:|
| 256 | 40 | 0 | 0,779 |
| 320 | 34 | 0 | 0,804 |
| 416 | 16 | 0 | 0,736 |
| 640 | 2 | 1 | 0,413 |

Tujuh gambar pada 256 yang tidak memenuhi syarat dapat meliputi deteksi kosong, kurang yakin, ganda, kelas keliru, atau posisi kotak meleset. Rincian ada di `hasil/val_ukuran.csv` dan `hasil/val_kelas.csv`. Kamera dan robot fisik belum diuji. Untuk paper, coba pertanyaan “Bagaimana jarak tangan ke kamera memengaruhi keberhasilan tiga perintah suit?”. Pilih beberapa jarak dan catat respons aktual, termasuk saat tidak terdeteksi.

## Cara menjalankan

Di folder proyek, klik dua kali `jalankan.cmd`. Pilihan 1 menguji model dengan frame kosong. Pilihan 2 mengaktifkan webcam untuk simulasi. Pilihan 3 menguji gambar validasi jika dataset lengkap tersedia. Untuk mengecek kamera, CPU, GPU dan port, jalankan `.\jalankan.cmd cek.py --kamera` setelah instalasi lengkap dan penyiapan dataset.

Bila hanya ingin praktik di Windows x64, gunakan paket `Demo-Robotika-Windows-x64.zip`. Ekstrak **seluruh ZIP** ke disk lokal. Buka folder proyek di dalamnya, kemudian klik `MULAI.cmd`. Paket ini membawa Python, OpenCV, pySerial, contoh gambar, dan model ONNX. Tidak perlu menginstal PyTorch atau mengunduh dataset. Satu folder `runtime` dipakai oleh kedua proyek di paket itu.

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

### Melatih ulang bila perlu

```powershell
.\jalankan.cmd latih.py --device cpu --epochs 8 --imgsz 256 --batch 8 --freeze 10 --nama cpu_baru
# Atau coba eksperimen berikut hanya jika CUDA terdeteksi
.\jalankan.cmd latih.py --device 0 --epochs 40 --imgsz 416 --batch 4 --freeze 0 --nama rtx_baru
.\jalankan.cmd ukur.py --split val --ukuran 256 320 416 640 --output hasil_baru
```

Setiap pelatihan mulai dari `yolov8n.pt` dan membuat folder eksperimen baru di `runs/`. Salinan terbaru di `model/best.pt` menggantikan model demo PyTorch sebelumnya. Simpan salinan model yang bagus sebelum mencoba konfigurasi lain. Pengaturan GPU di atas adalah usulan tambahan. Bila VRAM penuh, coba `--batch 2`. Pelatihan CPU awal memakai AdamW, seed 42, tanpa pembalikan horizontal, gambar 256 piksel dan sepuluh lapisan awal dibekukan.

`ukur.py` mengukur prediksi satu frame, satu per satu. Kotak benar bila kelas cocok dan IoU setidaknya 0,5, dengan satu pasangan per objek. Kolom `tunggal_tepat` mensyaratkan satu objek asli dan satu kotak benar setelah penyaringan duplikat. Kolom `usulan_gerak_salah` menghitung perintah gerak keliru pada frame satu objek. Ini belum mengukur kestabilan tiga frame atau roda. `median_ms` hanya waktu inferensi model di mesin uji, dengan beban CPU yang bisa berubah. P/R dan mAP di hasil training memakai metode evaluasi Ultralytics sehingga berbeda dari F1 pada ambang tetap di sini.

Untuk ekspor tambahan, pasang `onnx==1.19.1 onnxslim==0.1.82` di lingkungan proyek. Jalankan `.\jalankan.cmd ekspor.py --imgsz 256` dengan ukuran pilihan berdasarkan validasi. Salin **pasangan** `best.onnx` dan `best.json` dari `model/` ke folder model demo yang sesuai. Model ONNX memakai ukuran input tetap. Bobot di paket demo tidak berubah saat melatih ulang.

## Catatan untuk paper individu

Gunakan `latihan.csv` sebagai formulir kosong. Ulangi setiap gestur dalam beberapa kondisi dan isi hasil nyata, termasuk salah deteksi. Pisahkan pengukuran citra, keberhasilan perintah serial, dan gerak roda yang diamati. Tulis tujuan, metode dan sumber data, kondisi uji, tabel hasil, contoh kegagalan, pembahasan, simpulan, serta daftar pustaka. Siapkan dokumentasi foto/video dan repositori GitHub masing-masing. Periksa izin orang yang terekam sebelum membagikan dokumentasi.

Ketiga proyek memakai YOLOv8n dengan dataset dan bobot berbeda. Pastikan ketentuan tugas terkait perbedaan algoritma kepada pengajar.

Berikan kredit sumber yang disebut di atas dan [lisensi CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kode dan bobot Ultralytics punya [ketentuan terpisah](https://www.ultralytics.com/license). `.gitignore` mengabaikan data, lingkungan, bobot PyTorch, hasil mentah, dan dokumentasi pribadi. Simpan berkas tersebut bila pindah komputer.
