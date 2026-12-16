# Kendali robot dengan arah kepala

Arahkan kepala ke kiri, kanan, atas atau bawah di depan webcam. Mulai dengan menghadap lurus hingga tulisan **Siap** muncul. Kembali menghadap lurus sebelum tiap gerakan baru.

| Pose | Target | Kode |
|---|---|---|
| Lurus | Berhenti | 0 |
| Atas | Maju | 1 |
| Kiri | Belok kiri | 2 |
| Kanan | Belok kanan | 3 |
| Bawah | Mundur | 4 |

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

## Dataset dan hasil

[Face Direction v4](https://universe.roboflow.com/arun-a-bsi3t/face-direction-0qbb1) memuat lima kelas arah kepala. Dari 507 berkas gambar dalam ZIP YOLOv8, 506 gambar unik digunakan setelah satu duplikat dikeluarkan. Data dibagi menjadi 355 gambar latih, 75 gambar validasi, dan 76 gambar uji. [Catatan eksperimen](CONTEXT.md) memuat pengaturan, hasil dan batasan.

Pada ambang 0,65, model mendeteksi kelas dan kotak yang tepat pada 31 dari 75 foto uji dengan satu anotasi. Pada 7 foto, program mengusulkan gerakan yang salah. Coba dahulu di simulasi dengan wajah dan bahu terlihat. Tetap di simulasi bila model sering salah arah atau gagal mendeteksi posisi lurus.

Lihat [hasil per kelas](hasil/test_kelas.csv), [pengukuran semua kelas](hasil/test_ukuran.csv) dan [perbandingan perintah model ONNX dan PyTorch](hasil/uji_onnx.csv). Hasil ini untuk gambar diam. Webcam dan robot fisik belum diuji.
