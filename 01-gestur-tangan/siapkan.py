"""Reproduksi pembagian ZIP Hand Gesture v2. Tidak diperlukan jika dataset sudah ada."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
from pathlib import Path
import random
from zipfile import ZipFile

from PIL import Image
import yaml

from proyek import pilih_peta

ROOT = Path(__file__).resolve().parent
SHA = "a6685776be9f94ddf1bb391f3d369e65d2ebf005a227e91b8d6a66c73867acfc"


def pilih_split(grup):
    """Kelompokkan semua variasi .rf. satu asal, lalu seimbangkan kelas."""
    rng = random.Random(42)
    keys = sorted(grup)
    by_group = {k: Counter(label for _, _, labels in g for label in labels)
                for k, g in grup.items()}
    semua = sum(by_group.values(), Counter())
    minimum, terbaik = float("inf"), None
    # Tiap kelompok berisi 3 atau 6 variasi. Cari pemisahan dengan 147 foto
    # untuk validasi dan 147 untuk tes. Pemilihan hanya memakai label sumber.
    for _ in range(800):
        rng.shuffle(keys)
        pembagian = dict.fromkeys(keys, "train")
        selisih = 0.0
        for bagian in ("valid", "test"):
            sisa, jumlah = 147, Counter()
            for k in keys:
                if pembagian[k] == "train" and len(grup[k]) <= sisa:
                    pembagian[k] = bagian
                    sisa -= len(grup[k])
                    jumlah.update(by_group[k])
                    if not sisa:
                        break
            if sisa or set(jumlah) != set(semua):
                selisih = float("inf")
                break
            selisih += sum((jumlah[c] / semua[c] - 0.10) ** 2 for c in semua)
        if selisih < minimum:
            minimum, terbaik = selisih, pembagian
    if not terbaik:
        raise ValueError("Gagal membuat pembagian yang mencakup tujuh kelas.")
    return terbaik


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "dataset")
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        parser.error("Folder tujuan sudah ada. Gunakan --output dengan nama folder baru.")
    if sha256(args.zip.read_bytes()).hexdigest() != SHA:
        parser.error("Arsip berbeda dari ZIP v2 yang dipakai di eksperimen ini.")
    with ZipFile(args.zip) as z:
        names = yaml.safe_load(z.read("data.yaml"))["names"]
        pilih_peta(names)
        groups = defaultdict(list)
        for image in sorted(p for p in z.namelist() if p.endswith(".jpg")):
            label = image.replace("/images/", "/labels/").replace(".jpg", ".txt")
            classes = [int(row.split()[0]) for row in z.read(label).decode().splitlines() if row]
            groups[Path(image).stem.split(".rf.")[0]].append((image, label, classes))
        split = pilih_split(groups)
        out.mkdir()
        for folder in ("train", "valid", "test"):
            for sub in ("images", "labels"):
                (out / folder / sub).mkdir(parents=True)
        for name in ("README.dataset.txt", "README.roboflow.txt"):
            (out / name).write_bytes(z.read(name))
        counts = Counter()
        with (out / "pembagian.csv").open("w", newline="", encoding="utf-8") as fp:
            csvout = csv.writer(fp)
            csvout.writerow(["id", "split", "kelompok_asal", "nama_asli"])
            i = 0
            for key, group in groups.items():
                folder = split[key]
                for image, label, _ in group:
                    i += 1
                    stem = f"hg_{i:04d}"
                    data = z.read(image)
                    with Image.open(io.BytesIO(data)) as im:
                        im.load()
                    (out / folder / "images" / (stem + ".jpg")).write_bytes(data)
                    (out / folder / "labels" / (stem + ".txt")).write_bytes(z.read(label))
                    csvout.writerow([stem, folder, key, Path(image).name])
                    counts[folder] += 1
        config = dict(train="train/images", val="valid/images", test="test/images",
                      nc=len(names), names=names)
        (out / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        print(f"{len(groups)} kelompok asal, {dict(counts)}")


if __name__ == "__main__":
    main()
