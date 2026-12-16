"""Latihan lanjutan berbasis train saja. Model aktif tidak diganti otomatis."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import shutil
import time

from lingkungan import ROOT

KELAS = ["Down", "Left", "Right", "Stop", "Thumbs Down", "Thumbs up", "Up"]
# Dua kelompok arah yang berlawanan dengan konvensi dominan dataset.
SISIH = {f"hg_{n:04d}" for n in (*range(28, 31), *range(349, 352))}


def cermin(label):
    return [({1: 2, 2: 1}.get(c, c), 1.0 - x, y, w, h)
            for c, x, y, w, h in label]


def mutu(im, label):
    """Pilih versi dengan detail tangan cukup dan sedikit piksel terpotong."""
    import numpy as np
    h, w = im.shape
    nilai = []
    for _, x, y, bw, bh in label:
        patch = im[max(0, int((y-bh/2)*h)):int((y+bh/2)*h)+1,
                   max(0, int((x-bw/2)*w)):int((x+bw/2)*w)+1]
        if patch.size == 0:
            return -1000
        nilai.append(min(float(patch.std()), 50) - abs(float(patch.mean())-128) * .25
                     - 50 * np.mean((patch < 6) | (patch > 249)))
    return float(sum(nilai) / len(nilai))


def siapkan(out, lengkap=False):
    import cv2
    import numpy as np
    import yaml
    base = ROOT / "dataset"
    cfg = yaml.safe_load((base / "data.yaml").read_text(encoding="utf-8"))
    if cfg["names"] != KELAS:
        raise ValueError("Gunakan Hand Gesture hg2 dengan urutan kelas aslinya.")
    cv2.setNumThreads(1)
    groups = defaultdict(list)
    with (base / "pembagian.csv").open(encoding="utf-8") as src:
        for row in csv.DictReader(src):
            i = row["id"]
            if row["split"] != "train" or i in SISIH:
                continue
            path = base / "train" / "images" / f"{i}.jpg"
            txt = (base / "train" / "labels" / f"{i}.txt").read_text()
            labs = [(int(r[0]), *map(float, r[1:])) for r in
                    (s.split() for s in txt.splitlines() if s.strip())]
            gray = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), 0)
            if gray is None or not labs:
                raise ValueError(i)
            cats = tuple(sorted(c[0] for c in labs))
            groups[row["kelompok_asal"], cats].append((mutu(gray, labs), i, path, labs))
    images, labels = out / "train/images", out / "train/labels"
    images.mkdir(parents=True)
    labels.mkdir(parents=True)
    report = []
    counts = Counter()
    for (group, cats), items in sorted(groups.items()):
        # Satu sumber bisa memuat 3 atau 6 versi dengan tingkat cahaya berbeda.
        # Ambil lebih banyak pose arah dan jempol ke bawah.
        arah = bool({1, 2}.intersection(cats))
        jempol = 4 in cats
        n = len(items) if lengkap else (2 if arah or jempol else max(1, len(items) // 3))
        for rank, (score, stem, path, labs) in enumerate(sorted(items, reverse=True)[:n]):
            for mirror in (False, True):
                if mirror and not ((arah and rank < 2) or (jempol and rank == 0)):
                    continue
                if rank and score < -30 and (not lengkap or mirror):
                    continue
                name = stem + ("_balik" if mirror else "")
                target = images / f"{name}.jpg"
                if mirror:
                    im = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), 1)
                    ok, buf = cv2.imencode(".jpg", cv2.flip(im, 1),
                                           [cv2.IMWRITE_JPEG_QUALITY, 96])
                    if not ok:
                        raise ValueError(stem)
                    target.write_bytes(buf.tobytes())
                    tag = cermin(labs)
                else:
                    shutil.copyfile(path, target)
                    tag = labs
                lines = [" ".join(map(str, r)) for r in tag]
                (labels / f"{name}.txt").write_text("\n".join(lines)+"\n", encoding="ascii")
                counts.update(KELAS[r[0]] for r in tag)
                report.append([name, stem, "train", int(mirror), round(score, 3), group])
    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as dest:
        writer = csv.writer(dest)
        writer.writerow(["hasil", "asal", "split", "cermin", "skor_visual", "grup"])
        writer.writerows(report)
    # Gunakan lokasi validasi sumber. Data test tidak dibaca saat training.
    cfg = dict(train="train/images", val=str((base / "valid/images").resolve()),
               nc=len(KELAS), names=KELAS)
    file = out / "fokus.yaml"
    file.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    data = {"gambar": len(report), "cermin": sum(r[3] for r in report),
            "kelompok_asal": len(set(r[-1] for r in report)), "anotasi": dict(counts)}
    (out / "ringkasan.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    print(data, flush=True)
    return file


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nama", default="fokus_cpu")
    p.add_argument("--device", choices=("cpu", "0"), default="cpu")
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--batch", type=int, default=8)
    p.add_argument("--lengkap", action="store_true",
                   help="Pertahankan semua tingkat cahaya, bekukan 10 lapisan dan turunkan laju belajar.")
    p.add_argument("--awal", type=Path, default=ROOT / "model/awal/best.pt")
    a = p.parse_args()
    if not a.nama or not a.nama.replace("_", "").replace("-", "").isalnum():
        p.error("Gunakan nama pendek tanpa spasi atau tanda direktori.")
    tmp = ROOT / "data_fokus" / a.nama
    run = ROOT / "runs" / a.nama
    if tmp.exists() or run.exists():
        p.error("Pilih --nama baru agar eksperimen lama tetap tersimpan.")
    if not a.awal.is_file() or min(a.epochs, a.batch) < 1:
        p.error("Cek bobot --awal dan jumlah epoch atau batch.")
    start = time.perf_counter()
    file = siapkan(tmp, a.lengkap)
    import torch
    from ultralytics import YOLO
    if a.device == "cpu":
        torch.set_num_threads(4)
    model = YOLO(str(a.awal.resolve()))
    if list(model.names.values()) != KELAS:
        p.error("Urutan kelas model berbeda.")
    model.train(data=str(file), device=a.device, epochs=a.epochs, imgsz=256, batch=a.batch,
                project=str(ROOT / "runs"), name=a.nama, exist_ok=False, workers=0,
                cache=False, freeze=10 if a.lengkap else 6, amp=a.device != "cpu",
                seed=42, optimizer="AdamW",
                lr0=0.00045 if a.lengkap else 0.00065, lrf=0.08,
                nbs=64 if a.lengkap else 32, warmup_epochs=1.0, warmup_bias_lr=0.001,
                cos_lr=True, patience=6, save_period=2, plots=True, verbose=False,
                hsv_h=0.012, hsv_s=0.35, hsv_v=0.24, degrees=6.0, translate=0.08, scale=0.32,
                fliplr=0.0, flipud=0.0, mosaic=0.0, close_mosaic=0)
    run = Path(model.trainer.save_dir)
    for name in ("manifest.csv", "ringkasan.json"):
        shutil.copyfile(tmp / name, run / name)
    print(f"Selesai dalam {time.perf_counter()-start:.1f} detik. Evaluasi {run / 'weights/best.pt'}.")


if __name__ == "__main__":
    main()
