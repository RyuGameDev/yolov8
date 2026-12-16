"""Bandingkan bobot pada gambar yang sama dengan aturan demo tanpa kamera."""
import argparse
from collections import Counter
from pathlib import Path

from lingkungan import ROOT
from demo import baca_hasil
from detektor import Detektor, saring_ganda
from ukur import iou, simpan, target, ukur
from latih_fokus import KELAS


def prediksi(net, paths):
    import cv2
    import numpy as np
    for path in paths:
        im = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), 1)
        if im is None:
            raise ValueError(f"File tidak terbaca di {path}")
        h, w = im.shape[:2]
        hasil = net.prediksi(im)
        yield [(nama, float(skor), [float(x0)/w, float(y0)/h, float(x1)/w, float(y1)/h])
               for nama, skor, (x0, y0, x1, y1) in hasil]


def nilai(model, split, folder, conf=0.65, tanpa_filter_baru=False):
    net = Detektor(model, 256)
    if tanpa_filter_baru:
        net.rapikan = False
    if net.nama != KELAS:
        raise ValueError("Kelas berbeda dari hg2.")
    truth = folder / "labels"
    paths = sorted((folder / "images").glob("*.jpg"))
    if not paths or {p.stem for p in paths} != {p.stem for p in truth.glob("*.txt")}:
        raise ValueError("Periksa pasangan pada " + str(folder))
    n = Counter()
    tepat = Counter()
    catatan, pairs = [], []
    gerak_ganda = 0
    names = dict(enumerate(KELAS))
    tag = f"{model.parent.name}/{model.name}"
    if model.parent == ROOT / "model" and net.rapikan:
        tag = f"fokus/{model.name}"
    for path, hasil in zip(paths, prediksi(net, paths), strict=True):
        asli = target(truth / (path.stem + ".txt"))
        det = saring_ganda(hasil)
        kode, label = baca_hasil(det, net.peta, conf)
        tunggal = len(asli) == 1
        kelas = KELAS[asli[0][0]] if tunggal else ""
        benar = False
        if tunggal:
            n[kelas] += 1
            benar = (len(det) == 1 and det[0][1] >= conf and
                     det[0][0] == kelas and iou(asli[0][1], det[0][2]) >= .5)
            tepat[kelas] += int(benar)
        elif len(asli) > 1 and kode != "0":
            gerak_ganda += 1
        catatan.append(dict(model=tag, split=split, id=path.stem,
                             anotasi="|".join(KELAS[k] for k, _ in asli),
                             jumlah_kotak=len(det), hasil=label, kode=kode,
                             tunggal_tepat=int(benar) if tunggal else ""))
        pairs.append((asli, sorted([(s, KELAS.index(k), box) for k, s, box in hasil],
                                    reverse=True)))
    summary, kelas = ukur(pairs, names, net.peta, conf)
    if sum(tepat.values()) != summary["tunggal_tepat"]:
        raise AssertionError("Perbedaan dengan aturan deteksi tunggal.")
    data = dict(model=tag, split=split, imgsz=net.sisi, conf=conf)
    rows = []
    for row in kelas:
        nama = row["kelas"]
        rows.append(dict(**data, **row, precision=round(row["cocok"]/max(row["prediksi"], 1), 4),
                         tunggal=n[nama], tunggal_tepat=tepat[nama]))
    return dict(**data, gambar=len(pairs), **summary,
                usulan_gerak_multiobjek=gerak_ganda), rows, catatan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split", choices=("val", "test"), default="val")
    p.add_argument("--tanpa-filter-baru", action="store_true",
                   help="Ukur perubahan bobot saja, dengan aturan penyaringan awal pada kedua model.")
    p.add_argument("--model", nargs="+", type=Path,
                   default=[ROOT / "model/awal/best.onnx", ROOT / "model/best.onnx"])
    p.add_argument("--output", type=Path, default=ROOT / "hasil/perbandingan")
    a = p.parse_args()
    if a.tanpa_filter_baru:
        a.output = a.output / "bobot_saja"
    split = "valid" if a.split == "val" else "test"
    a.output.mkdir(parents=True, exist_ok=True)
    ringkas, kelas, detail = [], [], []
    for m in a.model:
        info, rows, catatan = nilai(m.resolve(), a.split, ROOT / "dataset" / split,
                                    tanpa_filter_baru=a.tanpa_filter_baru)
        ringkas.append(info)
        kelas.extend(rows)
        detail.extend(catatan)
        print(info, flush=True)
        for r in rows:
            if r["kelas"] in ("Left", "Thumbs Down"):
                print(f'{r["kelas"]} | cocok {r["cocok"]}/{r["objek"]} | '
                      f'presisi {r["precision"]} | tunggal {r["tunggal_tepat"]}/{r["tunggal"]}',
                      flush=True)
    for name, rows in (("ringkas", ringkas), ("kelas", kelas), ("gambar", detail)):
        simpan(a.output / f"{a.split}_{name}.csv", rows)


if __name__ == "__main__":
    main()
