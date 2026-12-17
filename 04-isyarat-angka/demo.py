"""Kontrol angka tangan untuk BNU. Port hanya dibuka dengan --port."""
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
import sys
import time
import argparse

if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from lingkungan import ROOT
from angka import KNN, K, NAMA, baca
from tangan import Pelacak
from kendali import Pengaman, pulsa
import cv2
import numpy as np


JUDUL = "Robot BNU | Isyarat angka"
HIJAU, PUTIH, REDUP, KUNING = (167, 234, 95), (250, 250, 246), (204, 188, 176), (78, 196, 255)


def panel(img, tangan, hasil, status, pesan, zoom=False):
    h, w = img.shape[:2]
    faktor = min(960 / w, 500 / h)
    rw, rh = round(w * faktor), round(h * faktor)
    lebar = max(rw, 900)
    x0 = (lebar-rw)//2
    kanvas = np.full((rh+185, lebar, 3), (34, 26, 20), np.uint8)
    kanvas[52:52+rh, x0:x0+rw] = cv2.resize(img, (rw, rh))

    def teks(s, x, y, ukuran=.56, warna=PUTIH, tebal=1):
        cv2.putText(kanvas, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, ukuran, warna, tebal, cv2.LINE_AA)

    teks("Isyarat angka", 20, 34, .76, PUTIH, 2)
    teks("21 titik   /   k-NN", lebar-387, 32, .49, REDUP)
    teks(status, lebar-149, 34, .61, KUNING if status=="AKTIF" else HIJAU, 2)
    if tangan.titik is not None:
        layer = kanvas[52:52+rh, x0:x0+rw]
        pts = np.rint(tangan.titik * faktor).astype(np.int32)
        for awal in [1,5,9,13,17]:
            cv2.polylines(layer, [pts[[0,awal,awal+1,awal+2,awal+3]]], False, HIJAU, 2, cv2.LINE_AA)
        for p in pts:
            cv2.circle(layer, p, 3, PUTIH, -1, cv2.LINE_AA)
    y = 52+rh
    teks(hasil.status, 20, y+32, .70, PUTIH, 2)
    if hasil.suara:
        teks(f"{hasil.suara}/{K} tetangga", 323, y+31, .51, REDUP)
    teks("Target  " + NAMA[hasil.kode], lebar-229, y+32, .63, HIJAU, 2)
    teks(pesan, 20, y+65, .59, KUNING, 2)
    teks("1  Maju      2  Kiri      3  Kanan (jempol + telunjuk + tengah)      4  Mundur      5  Stop", 20, y+92, .52)
    if status == "CONTOH":
        teks("Gambar diam    /    Simulasi tanpa motor", 20, y+118, .49, REDUP)
    else:
        tips = "S  Foto      Z  Zoom      Q  Keluar"
        if status != "SIMULASI":
            tips += "      Spasi  Aktifkan / kunci"
        teks(tips, 20, y+118, .49, REDUP)
        if zoom:
            teks("Zoom aktif", lebar-138, y+118, .48, HIJAU)
    return kanvas


def simpan(img, folder, nama):
    tujuan = ROOT / folder / (nama + ".jpg")
    tujuan.parent.mkdir(exist_ok=True)
    ok, data = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise RuntimeError("Gagal menyimpan gambar.")
    tujuan.write_bytes(data.tobytes())
    print(tujuan)


def kamera(args, pelacak, model):
    with ExitStack() as tutup:
        tutup.callback(cv2.destroyAllWindows)
        cam = cv2.VideoCapture(args.kamera)
        tutup.callback(cam.release)
        if not cam.isOpened():
            raise SystemExit("Webcam tidak ditemukan. Coba --kamera 1 atau --contoh.")
        port, aktif = None, False
        if args.port:
            import serial
            port = tutup.enter_context(serial.Serial(args.port, 115200, timeout=.3, write_timeout=.5))
            tutup.callback(port.write, b"0")
            time.sleep(2)
            port.reset_input_buffer()
            port.write(b"0")
            if b"Robot Berhenti !!!" not in port.read_until(b"Robot Berhenti !!!", 256):
                raise SystemExit("Respons STOP tidak terverifikasi. Periksa COM dan Robot.ino.")
            print("STOP terkonfirmasi. Motor terkunci. Spasi untuk aktivasi.")
        else:
            print("Simulasi. Tidak ada port dibuka.")
        pemicu = Pengaman()
        info, akhir, zoom = "", 0., False
        latihan = ["1", "2", "3", "4"] if args.latihan else []
        contoh = {"1":"telunjuk", "2":"telunjuk + tengah", "3":"jempol + telunjuk + tengah",
                  "4":"empat jari, lipat jempol"}
        benar = 0
        while True:
            ok, img = cam.read()
            if not ok:
                print("Kamera terputus.")
                break
            if zoom:
                h,w = img.shape[:2]
                img = img[h//5:h-h//5, w//5:w-w//5]
            tangan, hasil, _ = baca(pelacak, model, img)
            waktu = time.monotonic()
            jalan = "0"
            if port is None or aktif:
                jalan = pemicu.langkah(hasil.angka, waktu)
            status = ("AKTIF" if aktif else "TERKUNCI") if port is not None else "SIMULASI"
            petunjuk = "Siap. Tahan angka 1, 2, 3 atau 4." if pemicu.siap else "Renggangkan 5 jari sampai Siap."
            if args.latihan:
                if not latihan:
                    petunjuk = "Empat arah terbaca di simulasi. Tekan Q untuk keluar."
                elif pemicu.siap:
                    petunjuk = f"Siap. Coba {latihan[0]} ({contoh[latihan[0]]})."
                else:
                    petunjuk = f"Latihan {benar+1}/4. Renggangkan 5 jari sampai Siap."
            if status == "TERKUNCI":
                petunjuk = "Motor terkunci. Spasi untuk mulai."
            layar = panel(img, tangan, hasil, status, info if waktu < akhir else petunjuk, zoom)
            cv2.imshow(JUDUL, layar)
            key = cv2.waitKey(1) & 255
            if key in (27, ord("q")) or cv2.getWindowProperty(JUDUL, cv2.WND_PROP_VISIBLE) < 1:
                break
            if key == ord("z") or (key == 32 and port is not None):
                if port is not None:
                    port.write(b"0")
                aktif = not aktif if key == 32 else False
                if key == ord("z"):
                    zoom = not zoom
                pemicu.reset()
                akhir = 0.
                continue
            if key == ord("s"):
                simpan(layar, "bukti", datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
                info, akhir = "Foto disimpan", waktu+1.
                continue
            if jalan != "0" and (aktif or port is None):
                if port is not None:
                    pulsa(port, jalan)
                info = f"{status}   {NAMA[jalan]} lalu STOP. Buka telapak lagi."
                if args.latihan and latihan:
                    if jalan == latihan[0]:
                        benar += 1
                        latihan.pop(0)
                        info = f"Sesuai {benar}/4. {NAMA[jalan]} lalu STOP."
                    else:
                        info = f"Terbaca {NAMA[jalan]}. Ulangi dari 5, lalu {latihan[0]}."
                akhir = time.monotonic()+1.20
                print(info, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    pilihan = p.add_mutually_exclusive_group()
    pilihan.add_argument("--cek-model", action="store_true")
    pilihan.add_argument("--latihan", action="store_true", help="Simulasi webcam terpandu tanpa port")
    pilihan.add_argument("--contoh", action="store_true")
    pilihan.add_argument("--gambar", type=Path)
    pilihan.add_argument("--port")
    p.add_argument("--kamera", type=int, default=0)
    p.add_argument("--model", type=Path, default=ROOT / "model" / "angka.npz")
    p.add_argument("--simpan", action="store_true")
    args = p.parse_args()
    pelacak, model = Pelacak(), KNN(args.model)
    if args.cek_model:
        _, r, _ = baca(pelacak, model, np.zeros((480,640,3), np.uint8))
        if r.angka is not None:
            raise SystemExit("Peringatan. Ada prediksi di frame kosong.")
        print(f"{len(model.y)} contoh k-NN | 10 kelas | frame kosong STOP | tanpa port")
    elif args.contoh or args.gambar:
        files = sorted((ROOT/"contoh").glob("*.jpg")) if args.contoh else [args.gambar]
        if not files:
            p.error("Folder contoh kosong. Coba --gambar foto.jpg.")
        for f in files:
            img = cv2.imdecode(np.frombuffer(f.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                p.error("Gambar tidak terbaca.")
            t, r, _ = baca(pelacak, model, img)
            print(f"{f.name} | {r.status} | usulan {NAMA[r.kode]} ({r.kode})")
            if args.simpan:
                simpan(panel(img, t, r, "CONTOH", "Contoh satu frame. Motor tidak terhubung."), "contoh_hasil", f.stem)
    else:
        kamera(args, pelacak, model)


if __name__ == "__main__":
    main()
