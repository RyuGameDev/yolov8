"""Siapkan ZIP Face Direction YOLOv8. Jalur di ZIP tidak diekstrak langsung."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import random
from zipfile import ZipFile

from lingkungan import ROOT
from proyek import baku, pilih_peta


def sebar(groups, labels):
    """Pertahankan split sumber jika lengkap dan tidak tumpang tindih."""
    original = {k: {r["split"] for r in v} for k, v in groups.items()}
    parts = ("train", "valid", "test")
    if all(len(v) == 1 for v in original.values()):
        assignment = {k: next(iter(v)) for k, v in original.items()}
        if all(set(c for k in groups if assignment[k] == s for r in groups[k]
                   for c in r["kelas"]) == set(range(len(labels))) for s in parts):
            return assignment, "sumber"
    rng = random.Random(42)
    counts = {k: Counter(c for r in v for c in r["kelas"]) for k, v in groups.items()}
    total = sum(counts.values(), Counter())
    if set(total) != set(range(len(labels))):
        raise ValueError("Ada kelas tanpa anotasi di ZIP.")
    best, cost = None, float("inf")
    keys = sorted(groups)
    for _ in range(600):
        rng.shuffle(keys)
        dest = {}
        loss = 0
        for j, (s, fraction) in enumerate(zip(parts, (0.7, 0.15, 0.15))):
            ide = (0, round(len(keys)*.70), round(len(keys)*.85), len(keys))
            subset = keys[ide[j]:ide[j+1]]
            found = Counter()
            for k in subset:
                dest[k] = s
                found.update(counts[k])
            if set(found) != set(total):
                loss = float("inf")
                break
            loss += sum((found[k]/total[k]-fraction)**2 for k in total)
        if loss < cost:
            best, cost = dest, loss
    if not best:
        raise ValueError("Terlalu sedikit contoh independen untuk memisahkan semua kelas.")
    return best, "kelompok_asal_seed42"


def siapkan(arsip, out):
    import yaml
    from PIL import Image
    if out.exists():
        raise ValueError(f"{out} sudah ada. Gunakan --output baru.")
    groups, seen = defaultdict(list), {}
    duplikat = 0
    with ZipFile(arsip) as z:
        files = {n for n in z.namelist() if not n.endswith("/")}
        if len(files) > 30000 or sum(f.file_size for f in z.infolist()) > 2_000_000_000:
            raise ValueError("Ukuran arsip di luar batas untuk proyek ini.")
        cfgs = [n for n in files if PurePosixPath(n).name == "data.yaml"]
        if len(cfgs) != 1:
            raise ValueError("Pilih ekspor YOLOv8 dengan satu data.yaml.")
        config = yaml.safe_load(z.read(cfgs[0]))
        names = config["names"]
        if isinstance(names, dict):
            names = [v for _, v in sorted(names.items(), key=lambda p: int(p[0]))]
        pilih_peta(names)
        names = [baku(n) for n in names]
        root = PurePosixPath(cfgs[0]).parent
        for path in sorted(files):
            f = PurePosixPath(path)
            if f.suffix.lower() not in {".jpeg", ".jpg", ".png"} or f.parent.name != "images":
                continue
            if f.parent.parent.name not in ("train", "test", "val", "valid"):
                continue
            sp = f.parent.parent.name
            label = str(f.parent.parent / "labels" / (f.stem+".txt"))
            if label not in files:
                raise ValueError(f"Tidak ada pasangan label untuk {path}")
            lines = z.read(label).decode("utf-8-sig").splitlines()
            classes, rows = [], []
            for line in lines:
                if not line.strip():
                    continue
                vals = line.split()
                if len(vals) != 5:
                    raise ValueError("Anotasi harus berupa kotak YOLOv8 deteksi.")
                cls, (x,y,w,h) = int(vals[0]), list(map(float, vals[1:]))
                if not (0 <= cls < len(names) and 0 <= x <= 1 and 0 <= y <= 1
                        and 0 < w <= 1 and 0 < h <= 1):
                    raise ValueError(f"Periksa isi {label}")
                classes.append(cls)
                rows.append(line.strip())
            data = z.read(path)
            with Image.open(io.BytesIO(data)) as im:
                if im.width*im.height > 25_000_000:
                    raise ValueError("Resolusi melebihi batas.")
                im.load()
                if im.format not in ("PNG", "JPEG"):
                    raise ValueError(f"Bukan PNG atau JPEG {path}")
                ext = ".png" if im.format == "PNG" else ".jpg"
            checksum = hashlib.sha256(data).hexdigest()
            if checksum in seen:
                # Dua kotak Face-down pada gambar identik di v4 punya ukuran berbeda.
                # Gunakan salinan pertama menurut urutan nama file bila kelas sama.
                if seen[checksum] != sorted(classes):
                    raise ValueError("Satu gambar memiliki label kelas yang bertentangan.")
                duplikat += 1
                continue
            seen[checksum] = sorted(classes)
            group = f.stem.split(".rf.")[0]
            groups[group].append(dict(split="valid" if sp=="val" else sp, gambar=path,
                                 kelas=classes, rows=rows, ext=ext, sha256=checksum))
        split, method = sebar(groups, names)
        out.mkdir(parents=True)
        for part in ("train","valid","test"):
            for sub in ("images","labels"):
                (out / part / sub).mkdir(parents=True)
        counts, boxes, examples = Counter(), defaultdict(Counter), {}
        n = 0
        with (out / "pembagian.csv").open("w",encoding="utf-8",newline="") as fp:
            writer = csv.writer(fp)
            writer.writerow(["id","split","asal","kelompok","sha256"])
            for key, records in sorted(groups.items()):
                part = split[key]
                for r in records:
                    n += 1
                    stem = f"fd_{n:04d}"
                    f = out / part / "images" / (stem + r["ext"])
                    f.write_bytes(z.read(r["gambar"]))
                    (out / part / "labels" / (stem+".txt")).write_text(
                        "".join(s+"\n" for s in r["rows"]),encoding="utf-8")
                    writer.writerow([stem, part, r["split"], key, r["sha256"]])
                    counts[part] += 1
                    boxes[part].update(names[k] for k in r["kelas"])
                    if part == "valid" and len(r["kelas"]) == 1:
                        examples.setdefault(r["kelas"][0], f.relative_to(out).as_posix())
        for name in ("README.dataset.txt","README.roboflow.txt"):
            if str(root/name) in files:
                (out/name).write_bytes(z.read(str(root/name)))
        cfg = dict(train="train/images", val="valid/images", test="test/images",
                   nc=len(names), names=names)
        (out/"data.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False),encoding="utf-8")
    info = dict(arsip=hashlib.sha256(arsip.read_bytes()).hexdigest(), sumber=len(groups),
                duplikat=duplikat, split=method, gambar=counts, anotasi=boxes)
    (out/"ringkasan.json").write_text(json.dumps(info,indent=2)+"\n", encoding="utf-8")
    if out.resolve()==(ROOT/"dataset").resolve() and not (ROOT/"contoh.txt").exists():
        (ROOT/"contoh.txt").write_text("".join("dataset/"+examples[i]+"\n"
                                      for i in sorted(examples)),encoding="utf-8")
    print(json.dumps(info,indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("--output", type=Path, default=ROOT/"dataset")
    args = p.parse_args()
    siapkan(args.zip, args.output)
