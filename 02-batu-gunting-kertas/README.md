# Kendali dengan batu, gunting, dan kertas

Tunjukkan satu pose ke webcam dan turunkan tangan setelah setiap perintah.

| Pose | Kelas | Respons |
|---|---|---|
| Kepalan | rock | Maju |
| Dua jari membentuk V | scissors | Belok kiri |
| Telapak terbuka | paper | Berhenti |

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

[Rock Paper Scissors dari Xuban](https://huggingface.co/datasets/Xuban/rock-paper-scissors-roboflow) memuat 1.485 gambar latih dan 100 gambar validasi. Pada 47 gambar validasi beranotasi tunggal, 40 menghasilkan satu deteksi tepat pada ambang 0,65. Data ini tidak memiliki set uji mandiri. [Tabel pengukuran](hasil/val_ukuran.csv) dan [catatan eksperimen](CONTEXT.md) menjelaskan rinciannya.

Untuk menyiapkan ulang data, pasang dependensi pelatihan dari [panduan utama](../README.md#pelatihan-ulang), lalu jalankan `python -m pip install huggingface_hub` dan `python siapkan.py`. Skrip mengambil revisi yang dipakai dalam eksperimen.
