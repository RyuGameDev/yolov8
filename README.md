# Kendali robot BNU dengan webcam

Untuk dua demonstrasi dengan metode dan data berbeda, coba **02 batu gunting kertas** (YOLOv8n) dan **04 isyarat angka** (MediaPipe dan k-NN). Empat proyek ini berjalan di CPU dengan satu instalasi Python. Program dimulai dalam mode simulasi.

| Proyek | Apa yang ditunjukkan di depan kamera | Data |
|---|---|---|
| [01 · Gestur tangan](01-gestur-tangan/README.md) | Arah telunjuk, telapak tangan, jempol | Hand Gesture v2, 1.467 gambar |
| [02 · Batu gunting kertas](02-batu-gunting-kertas/README.md) | Kepalan, dua jari membentuk V, telapak | Rock Paper Scissors, 1.585 gambar |
| [03 · Arah kepala](03-arah-kepala/README.md) | Menoleh, mendongak, menunduk, menghadap lurus | Face Direction v4, 506 gambar unik |
| [04 · Isyarat angka](04-isyarat-angka/README.md) | Telapak terbuka, lalu tunjukkan salah satu angka 1–4 | Sign Language Digits Dataset, 2.062 gambar |

Proyek 01–03 menggunakan YOLOv8n. Proyek 04 mengklasifikasikan pola jari berdasarkan jarak antartitik tangan. Hasil evaluasi di folder `hasil/` mengukur prediksi pada gambar diam. Kestabilan webcam dan gerakan robot fisik perlu diuji di tempat praktik.

## Mulai di Windows

Siapkan Python 3.12 x64. Pilih salah satu folder. Contoh berikut menjalankan latihan angka terpandu. Jika sudah punya repo dan lingkungan demo, cukup jalankan `git pull --ff-only` dari folder repo dan masuk ke proyek 04. Instalasi pertama memerlukan internet. Setelah dependensi terpasang, model dalam repo bisa berjalan secara lokal.

```powershell
git clone https://github.com/RyuGameDev/yolov8.git
cd yolov8
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\04-isyarat-angka\requirements-demo.txt
cd 04-isyarat-angka
.\jalankan.cmd demo.py --cek-model
.\jalankan.cmd uji.py
.\jalankan.cmd demo.py --latihan
```

Sesudah pemasangan, klik dua kali `jalankan.cmd`. Di **04** pilih **5** untuk latihan kamera terpandu, **1** untuk simulasi bebas, atau **2** untuk uji tanpa kamera. Mulai dengan merenggangkan kelima jari sampai layar menampilkan **Siap**.

Di **01–03**, pilih **1** untuk memeriksa model tanpa webcam atau **2** untuk simulasi webcam. Pilihan **3** dan `--contoh` membutuhkan gambar validasi dari dataset lokal. Kamera kedua memakai `--kamera 1`. Di Linux atau macOS jalankan skrip dengan Python langsung setelah memasang `requirements-demo.txt`.

| Tombol | Fungsi |
|---|---|
| Z | Perbesar bagian tengah atau kembali ke ukuran normal. Perubahan ini mengunci kontrol motor. |
| S | Simpan cuplikan ke folder lokal `bukti/`. |
| Q atau Esc | Keluar. |
| Spasi | Aktifkan atau kunci kembali kontrol jika port robot sedang terhubung. |

Untuk satu foto lokal, jalankan `python demo.py --gambar "uji.jpg" --simpan` dari folder proyek dengan lingkungan Python yang sudah disiapkan.

## Uji robot BNU

Untuk menyiapkan ESP32 dan menguji koneksi USB, buka panduan sesuai proyek. Keempat folder memakai sketsa yang sama. Cukup unggah sekali selama robot dan programnya tetap sama.

[01 · Gestur tangan](01-gestur-tangan/Panduan-Upload-Robot.txt) · [02 · Batu gunting kertas](02-batu-gunting-kertas/Panduan-Upload-Robot.txt) · [03 · Arah kepala](03-arah-kepala/Panduan-Upload-Robot.txt) · [04 · Isyarat angka](04-isyarat-angka/Panduan-Upload-Robot.txt)

1. Uji semua pose dalam simulasi. Pilih satu pengguna di depan kamera. Satu dari beberapa orang masih bisa terlewat oleh model.
2. Pastikan firmware sesuai dengan `Robot/Robot.ino`. Periksa port USB, tutup Serial Monitor dan ganjal sasis agar roda bebas berputar. Siapkan pemutus daya.
3. Masukkan port sebenarnya pada `python demo.py --port COM5`. Komunikasi serial berjalan pada 115200 baud. Status awal **TERKUNCI**.
4. Klik jendela kamera, lalu tekan **Spasi**. Proyek 01–03 memerlukan tiga frame konsisten pada skor minimum 0,65. Di 04 buka lima jari hingga **Siap**, lalu tahan satu angka. Setiap pose memerlukan setidaknya tiga frame dan 0,25 detik. Angka 5 berarti berhenti dan menyiapkan gerakan selanjutnya. Motor menerima pulsa sekitar 0,25 detik lalu perintah berhenti. Pada proyek 01 dan 02 turunkan tangan sebelum mengulang. Pada proyek 03 hadap lurus hingga muncul **Siap** sebelum setiap perintah.
5. Kunci kontrol dan keluar sebelum mencabut USB. Firmware bawaan tidak otomatis menghentikan roda bila sambungan terputus. Catat respons fisik yang benar-benar diamati dalam salinan `latihan.csv`.

| Karakter serial | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Perintah | Berhenti | Maju | Belok kiri | Belok kanan | Mundur |

## Pelatihan ulang

Bagian ini opsional. Foto dataset, kredensial, arsip ZIP, lingkungan Python, bobot PyTorch dan folder pelatihan tidak dipublikasikan. Tautan dataset serta petunjuk penyiapan ada di README tiap proyek. Simpan berkas ONNX dan JSON sebelum mengekspor model lain.

Untuk **04** ikuti [langkah pelatihan k-NN](04-isyarat-angka/CONTEXT.md). Perintah di bawah khusus **01–03**.

Dari folder proyek, pakai lingkungan yang berisi PyTorch. Jika memakai contoh Windows, ganti `python` di bawah dengan `..\.venv\Scripts\python.exe`. Unduh bobot COCO awal YOLOv8n dari [Ultralytics](https://docs.ultralytics.com/models/yolov8/) menjadi `yolov8n.pt` di folder proyek. Alternatifnya, perintah kedua berikut memintanya lewat Ultralytics.

```powershell
python -m pip install -r requirements.txt
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
# Ikuti langkah siapkan.py sesuai proyek, lalu jalankan
python cek.py
python latih.py --device cpu --nama latihan_baru
python ukur.py --split val --ukuran 256 --output hasil_baru
python -m pip install onnx==1.19.1 onnxslim==0.1.82
python ekspor.py --imgsz 256
```

Lihat `CONTEXT.md` masing-masing untuk setelan eksperimen. Proyek 01 versi 2 memiliki tahap latihan lanjutan dan memerlukan opsi ekspor `--rapikan`. Angka pengukuran dalam repositori berasal dari data dan pengaturan yang tercatat. Kamera dan kondisi cahaya lain dapat memberi hasil berbeda.

## Sumber

- [Hand Gesture v2 oleh YOLO](https://universe.roboflow.com/yolo-zxvpk/hand-gesture-r7qgb/dataset/2) dengan pembagian ulang dan tambahan variasi cermin khusus data latih.
- [Rock Paper Scissors](https://universe.roboflow.com/rock-paper-scissors-2/rock-paper-scissors-bwev7) melalui [versi Xuban](https://huggingface.co/datasets/Xuban/rock-paper-scissors-roboflow).
- [Face Direction v4 oleh ARUN A](https://universe.roboflow.com/arun-a-bsi3t/face-direction-0qbb1) dengan penghapusan satu duplikat, penamaan ulang, dan pemisahan data.
- [Sign Language Digits Dataset](https://github.com/ardamavi/Sign-Language-Digits-Dataset) serta [model MediaPipe dari OpenCV Zoo](https://github.com/opencv/opencv_zoo/tree/main/models/handpose_estimation_mediapipe) untuk proyek 04. Salinan lisensi Apache 2.0 ada di [model/lisensi](04-isyarat-angka/model/lisensi).

Sumber dataset 01–03 mencantumkan [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Proyek 01–03 memakai [Ultralytics YOLOv8n](https://github.com/ultralytics/ultralytics) dan menyertakan informasi [lisensi Ultralytics](https://www.ultralytics.com/license). Sketsa robot berasal dari materi praktik BNU Generasi II.
