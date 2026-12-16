# Kendali dengan gestur tangan

Tunjukkan satu tangan ke webcam. Gunakan pose yang berbeda untuk mengatur arah gerak robot.

| Pose | Respons |
|---|---|
| Jempol ke atas / ke bawah | Maju / mundur |
| Telunjuk ke kiri / ke kanan | Belok kiri / kanan |
| Telapak terbuka atau telunjuk ke atas / bawah | Berhenti |

## Upload ke robot

Buka [panduan upload robot](Panduan-Upload-Robot.txt) untuk memilih board ESP32, mengunggah [Robot.ino](Robot/Robot.ino), dan menguji koneksi USB. Sketsa ketiga proyek sama. Saat berganti proyek di robot yang sama, tutup program sebelumnya lalu ikuti bagian D dari folder ini.

## Coba dari folder ini

Gunakan Python 3.12 dan jalankan dari folder proyek. Pengujian pertama memuat model di CPU dan memeriksa respons pada gambar kosong. Tidak ada foto yang dikirim ke server.

```powershell
python -m pip install -r requirements-demo.txt
python demo.py --model model/best.onnx --cek-model
python uji.py
python demo.py --model model/best.onnx
```

Webcam dibuka dalam mode simulasi. Ganti kamera dengan `--kamera 1` atau coba foto sendiri dengan `--gambar "C:\foto\uji.jpg" --simpan`. Tombol **Z** mengubah zoom, **S** menyimpan gambar lokal dan **Q** menutup kamera. Untuk uji robot BNU, baca [panduan sambungan dan penghentian motor](../README.md#uji-robot-bnu).

## Data dan hasil

Model YOLOv8n versi 2 memakai [Hand Gesture v2 hg2 dari Roboflow](https://universe.roboflow.com/yolo-zxvpk/hand-gesture-r7qgb/dataset/2) dengan 1.467 gambar dari arsip yang diuji. Penyiapan data dan penggabungan bobot dijelaskan di [CONTEXT.md](CONTEXT.md).

Pada 147 gambar uji dengan ambang 0,65, terdapat 47 deteksi tunggal yang tepat dari 102 gambar beranotasi tunggal. Left dan Thumbs Down masih sering terlewat. [Tabel per kelas dan perbandingan model](hasil/perbandingan/README.md) memuat kegagalan serta hasil validasi. Gunakan hanya satu tangan dan cek arah dari sudut kamera.

Untuk menyiapkan ulang data, pasang dependensi pelatihan dari [panduan utama](../README.md#pelatihan-ulang), lalu jalankan `python siapkan.py "lokasi/Hand Gesture.v2-hg2.yolov8.zip"` dengan ZIP asli. Untuk membuat ulang bobot awal, jalankan pelatihan dasar lebih dahulu dan salin hasil `model/best.pt` ke `model/awal/best.pt` sebelum latihan lanjutan.
