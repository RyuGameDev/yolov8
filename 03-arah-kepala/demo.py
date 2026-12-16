"""Demo webcam atau gambar. Tanpa --port, program hanya melakukan simulasi."""
import argparse
from contextlib import ExitStack
from datetime import datetime
import sys
from pathlib import Path
import time

if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from lingkungan import ROOT
from detektor import Detektor, saring_ganda
from proyek import JUDUL

GERAK = {"0": "STOP", "1": "MAJU", "2": "KIRI", "3": "KANAN", "4": "MUNDUR"}


def baca_hasil(hasil, peta, ambang):
    """Satu wajah yang meyakinkan saja boleh mengusulkan gerakan."""
    if len(hasil) != 1:
        return "0", "Satu wajah saja" if hasil else "Hadap kamera"
    nama, skor, _ = hasil[0]
    kode = peta.get(nama, "0") if skor >= ambang else "0"
    return kode, f"{nama} {skor:.0%}" + (" / ragu" if skor < ambang else "")


class Pemicu:
    """Satu pulsa per pose. Siap hanya setelah tiga frame wajah lurus."""
    def __init__(self):
        self.terakhir = "0"
        self.jumlah = 0
        self.terkunci = True

    def langkah(self, kode, lurus=False):
        if kode == "0" and not lurus:
            self.terakhir = "0"
            self.jumlah = 0
            return "0"
        if kode != self.terakhir:
            self.terakhir = kode
            self.jumlah = 0
        self.jumlah += 1
        if self.jumlah >= 3:
            if kode == "0":
                self.terkunci = False
            elif not self.terkunci:
                self.terkunci = True
                return kode
        return "0"


def pulsa(port, kode):
    """Pulsa singkat diikuti STOP. Firmware bawaan tidak memiliki timeout."""
    if kode not in ("1", "2", "3", "4"):
        port.write(b"0")
        return
    try:
        port.write(kode.encode("ascii"))
        time.sleep(0.25)
    finally:
        port.write(b"0")


def panel(frame, hasil, status, label, kode, ukuran, pesan=""):
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    faktor = min(960 / w, 550 / h)
    tinggi, lebar = round(h*faktor), round(w*faktor)
    sisi = max(790, lebar)
    kiri = (sisi - lebar)//2
    layar = np.full((tinggi + 150, sisi, 3), (36, 28, 23), np.uint8)
    layar[52:52+tinggi,kiri:kiri+lebar] = cv2.resize(frame, (lebar, tinggi))
    putih, hijau, abu = (248, 246, 242), (165, 231, 113), (193, 181, 169)
    warna = (94, 156, 255) if status == "AKTIF" else hijau

    def tulis(teks, x, y, skala=0.55, col=putih, tebal=1):
        cv2.putText(layar, teks, (x, y), cv2.FONT_HERSHEY_SIMPLEX, skala, col, tebal, cv2.LINE_AA)
    tulis(JUDUL, 20, 33, 0.74, putih, 2)
    tulis(f"YOLOv8n  /  {ukuran}px", sisi-330, 32, .48, abu)
    tulis(status, sisi-142, 32, .54, warna, 2)
    for nama, skor, kotak in hasil:
        x1, y1, x2, y2 = (round(float(q)*faktor) for q in kotak)
        x1, y1, x2, y2 = x1+kiri, y1+52, x2+kiri, y2+52
        cv2.rectangle(layar, (x1,y1), (x2,y2), hijau, 2)
        teks = f"{nama} {skor:.0%}"
        panjang = cv2.getTextSize(teks, cv2.FONT_HERSHEY_SIMPLEX, .52, 1)[0][0]+14
        x, y = min(x1,sisi-panjang), max(52,y1-25)
        cv2.rectangle(layar, (x,y), (x+panjang,y+25), hijau,-1)
        tulis(teks, x+7,y+18,.52,(24, 18, 12))
    bawah = tinggi + 52
    tulis(label, 18, bawah+36, .65, putih, 2)
    tulis("Target", sisi-238, bawah+33, .5, abu)
    tulis(f"{GERAK[kode]} ({kode})", sisi-164, bawah+36, .70, warna, 2)
    if status == "CONTOH":
        teks = "Simulasi satu gambar  /  Motor tidak terhubung"
    else:
        teks = "S  Foto     Z  Zoom     Q  Keluar"
        if status != "SIMULASI":
            teks += "     Spasi  Aktifkan / kunci"
    tulis(teks, 18, bawah+76, .48, abu)
    tulis(pesan, sisi-235, bawah+76, .48, hijau)
    return layar


def simpan(gambar, folder, nama):
    import cv2
    lokasi = ROOT / folder
    lokasi.mkdir(exist_ok=True)
    tujuan = lokasi / (nama + ".jpg")
    ok, jpg = cv2.imencode(".jpg", gambar, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if ok:
        tujuan.write_bytes(jpg.tobytes())
        print(tujuan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    awal = ROOT / "model" / "best.pt"
    if not awal.exists():
        awal = awal.with_suffix(".onnx")
    parser.add_argument("--model", type=Path, default=awal)
    parser.add_argument("--kamera", type=int, default=0)
    parser.add_argument("--port", help="Contoh COM5. Tanpa ini simulasi saja.")
    parser.add_argument("--gambar", type=Path, help="Uji satu gambar tanpa webcam dan tanpa robot")
    parser.add_argument("--contoh", action="store_true", help="Uji daftar gambar lokal tanpa webcam")
    parser.add_argument("--cek-model", action="store_true", help="Uji model pada frame kosong tanpa webcam")
    parser.add_argument("--conf", type=float, default=0.65)
    parser.add_argument("--imgsz", type=int)
    parser.add_argument("--simpan", action="store_true", help="Simpan hasil --contoh atau --gambar")
    args = parser.parse_args()
    if sum(map(bool, [args.gambar, args.contoh, args.port])) > 1:
        parser.error("Pilih satu mode dari --port, --gambar, --contoh, atau --cek-model.")
    if not 0.25 <= args.conf <= 1 or (args.imgsz is not None and (args.imgsz < 32 or args.imgsz % 32)):
        parser.error("Pilih --conf antara 0.25 dan 1 dan --imgsz kelipatan 32.")
    if args.port and args.conf < 0.65:
        parser.error("Gunakan ambang minimal 0.65 untuk port fisik.")
    if not args.model.is_file():
        parser.error(f"Belum ada {args.model}. Jalankan latih.py dulu.")
    model = Detektor(args.model, args.imgsz)
    import cv2
    peta = model.peta

    if args.cek_model:
        import numpy as np
        kosong = np.zeros((360, 640, 3), dtype=np.uint8)
        hasil = saring_ganda(model.prediksi(kosong))
        kode, label = baca_hasil(hasil, peta, args.conf)
        print(f"{JUDUL} | {model.sisi}px | {len(model.nama)} kelas | uji frame kosong")
        print(f"{label} | {GERAK[kode]} ({kode}) | tanpa webcam atau port")
        if kode != "0":
            raise SystemExit("Peringatan, model mengusulkan gerakan untuk frame kosong.")
        return

    if args.contoh or args.gambar:
        if args.contoh:
            daftar = [ROOT / baris for baris in (ROOT / "contoh.txt").read_text(
                encoding="utf-8").splitlines() if baris.strip()]
        else:
            daftar = [args.gambar]
        for berkas in daftar:
            if not berkas.is_file():
                parser.error(f"Foto tidak ada di {berkas}. Gunakan --gambar FOTO, --cek-model "
                             "atau siapkan dataset dari panduan README.md.")
            import numpy as np
            frame = cv2.imdecode(np.frombuffer(berkas.read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                parser.error(f"Berkas tidak bisa dibaca sebagai gambar. Cek {berkas}")
            hasil = saring_ganda(model.prediksi(frame))
            kode, label = baca_hasil(hasil, peta, args.conf)
            print(f"{berkas.name} | {label} | usulan {GERAK[kode]} ({kode})")
            if args.simpan:
                simpan(panel(frame, hasil, "CONTOH", label, kode, model.sisi), "contoh_hasil", berkas.stem)
        return

    with ExitStack() as stack:
        stack.callback(cv2.destroyAllWindows)
        camera = cv2.VideoCapture(args.kamera)
        stack.callback(camera.release)
        if not camera.isOpened():
            parser.error("Webcam tidak ditemukan. Coba --kamera 1 atau --contoh.")
        port = None
        aktif = False
        if args.port:
            import serial
            port = stack.enter_context(serial.Serial(args.port, 115200, timeout=0.2, write_timeout=0.5))
            stack.callback(port.write, b"0")
            time.sleep(2)
            port.write(b"0")
            print("Motor terkunci. Spasi mengaktifkan / mengunci. Q atau Esc keluar.")
        else:
            print("Simulasi saja. Q atau Esc keluar.")
        pemicu = Pemicu()
        pesan, sampai = "", 0
        zoom = False
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Kamera terputus.")
                break
            if zoom:
                h, w = frame.shape[:2]
                frame = frame[h//5:h-h//5, w//5:w-w//5]
            hasil = saring_ganda(model.prediksi(frame))
            kode, label = baca_hasil(hasil, peta, args.conf)
            lurus = (len(hasil) == 1 and hasil[0][1] >= args.conf
                     and peta.get(hasil[0][0]) == "0")
            gerak = pemicu.langkah(kode, lurus)
            status = ("AKTIF" if aktif else "TERKUNCI") if port is not None else "SIMULASI"
            petunjuk = "Lurus dulu" if pemicu.terkunci else "Siap"
            if zoom:
                petunjuk += " / zoom"
            gambar = panel(frame, hasil, status, label, kode, model.sisi,
                           pesan if time.monotonic() < sampai else petunjuk)
            cv2.imshow(JUDUL, gambar)
            tombol = cv2.waitKey(1) & 255
            if tombol in (27, ord("q")) or cv2.getWindowProperty(JUDUL, cv2.WND_PROP_VISIBLE) < 1:
                break
            if tombol == 32 and port is not None:
                port.write(b"0")
                aktif = not aktif
                pemicu = Pemicu()
                continue
            if tombol == ord("z"):
                if port is not None:
                    aktif = False
                    port.write(b"0")
                pemicu = Pemicu()
                zoom = not zoom
                continue
            if tombol == ord("s"):
                simpan(gambar, "bukti", datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
                pesan, sampai = "Foto disimpan", time.monotonic()+1.3
            if gerak != "0" and (port is None or aktif):
                print(f"{status} | {label} | {GERAK[gerak]} lalu STOP")
                if port is not None:
                    pulsa(port, gerak)
                pesan, sampai = f"{GERAK[gerak]} lalu STOP", time.monotonic()+1.2


if __name__ == "__main__":
    main()
