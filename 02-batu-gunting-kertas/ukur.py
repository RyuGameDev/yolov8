"""Bandingkan ukuran inferensi di split yang sama. Tidak melatih ulang."""
import argparse
import csv
from pathlib import Path
from statistics import median
from collections import Counter

from lingkungan import ROOT
from detektor import saring_ganda
from proyek import pilih_peta


def iou(a, b):
    lebar = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    tinggi = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    irisan = lebar * tinggi
    luas_a = (a[2] - a[0]) * (a[3] - a[1])
    luas_b = (b[2] - b[0]) * (b[3] - b[1])
    return irisan / max(luas_a + luas_b - irisan, 1e-9)


def target(file):
    kotak = []
    for line in file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        cls, x, y, w, h = map(float, line.split())
        kotak.append((int(cls), [x-w/2, y-h/2, x+w/2, y+h/2]))
    return kotak


def ukur(pasangan, nama, peta, ambang):
    benar, prediksi, aktual = Counter(), Counter(), Counter()
    tunggal = tepat = salah_gerak = 0
    for asli, hasil in pasangan:
        aktual.update(cls for cls, _ in asli)
        sisa = list(asli)
        cocok_tunggal = False
        for skor, k, box in hasil:
            if skor < ambang:
                continue
            prediksi[k] += 1
            nilai, idx = max(((iou(box, b), i) for i, (c, b) in enumerate(sisa)
                              if c == k), default=(0, -1))
            if nilai >= 0.5:
                benar[k] += 1
                sisa.pop(idx)
                cocok_tunggal = True
        if len(asli) == 1:
            tunggal += 1
            deteksi = saring_ganda([(k, skor, b) for skor, k, b in hasil])
            if len(deteksi) == 1 and deteksi[0][1] >= ambang:
                k, _, b = deteksi[0]
                cocok_tunggal = k == asli[0][0] and iou(b, asli[0][1]) >= 0.5
                tepat += int(cocok_tunggal)
                kode = peta[nama[k]]
                if kode != "0" and kode != peta[nama[asli[0][0]]]:
                    salah_gerak += 1
    tp = sum(benar.values())
    n, m = sum(aktual.values()), sum(prediksi.values())
    row = dict(objek=n, prediksi=m, cocok=tp, precision=round(tp / max(m, 1), 4),
               recall=round(tp / max(n, 1), 4), f1=round(2*tp / max(n+m, 1), 4),
               tunggal=tunggal, tunggal_tepat=tepat, usulan_gerak_salah=salah_gerak)
    kelas = [dict(kelas=nama[k], objek=aktual[k], cocok=benar[k], prediksi=prediksi[k],
                  recall=round(benar[k] / max(1, aktual[k]), 4)) for k in nama]
    return row, kelas


def simpan(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=rows[0].keys())
        penulis.writeheader()
        penulis.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=ROOT / "model" / "best.pt")
    parser.add_argument("--ukuran", type=int, nargs="+", default=[256, 320, 416, 640])
    parser.add_argument("--split", choices=["val", "test"], default="val")
    parser.add_argument("--device", default="cpu", choices=["cpu", "0"])
    parser.add_argument("--output", type=Path, default=ROOT / "hasil")
    args = parser.parse_args()
    import torch
    import yaml
    from ultralytics import YOLO

    base = ROOT / "dataset"
    cfg = yaml.safe_load((base / "data.yaml").read_text(encoding="utf-8"))
    if args.split not in cfg:
        parser.error("Split ini tidak tersedia. Gunakan val atau siapkan uji terpisah.")
    lokasi = base / cfg[args.split]
    gambar = sorted(lokasi.glob("*.jpg"))
    folder = lokasi.parent / "labels" if lokasi.name == "images" else base / "labels" / lokasi.name
    if not gambar or not args.model.is_file():
        parser.error("Data atau model tidak ditemukan. Baca CONTEXT.md.")
    model = YOLO(str(args.model))
    nama = model.names
    labels = cfg["names"]
    if isinstance(labels, list):
        labels = dict(enumerate(labels))
    if labels != nama:
        parser.error("Kelas pada model dan data.yaml berbeda.")
    peta = pilih_peta(nama.values())
    # Ukur per satu gambar agar latensi mendekati pemakaian webcam.
    if args.device == "cpu":
        model.add_callback("on_predict_start", lambda _: torch.set_num_threads(2))
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    rows, perkelas = [], []
    for sisi in args.ukuran:
        opsi = dict(imgsz=sisi, conf=0.25, device=args.device, verbose=False,
                    batch=1, rect=False, save=False, stream=True)
        pasangan, latensi = [], []
        for r in model.predict(str(lokasi), **opsi):
            kotak = r.boxes
            hasil = sorted(zip(kotak.conf.tolist(), map(int, kotak.cls.tolist()),
                               kotak.xyxyn.tolist()), reverse=True)
            pasangan.append((target(folder / (Path(r.path).stem + ".txt")), hasil))
            latensi.append(r.speed["inference"])
        if len(pasangan) != len(gambar):
            raise ValueError("Jumlah prediksi tidak sesuai dengan jumlah gambar.")
        for ambang in (0.25, 0.45, 0.55, 0.65):
            row, kelas = ukur(pasangan, nama, peta, ambang)
            key = dict(imgsz=sisi, conf=ambang, split=args.split)
            rows.append(dict(**key, gambar=len(pasangan), **row,
                             median_ms=round(median(latensi[1:] or latensi), 2)))
            perkelas.extend(dict(**key, **r) for r in kelas)
        simpan(out / f"{args.split}_ukuran.csv", rows)
        simpan(out / f"{args.split}_kelas.csv", perkelas)
        print(f"{sisi}px | {len(gambar)} gambar | median inferensi {rows[-1]['median_ms']} ms", flush=True)


if __name__ == "__main__":
    main()
