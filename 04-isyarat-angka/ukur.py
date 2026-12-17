"""Bandingkan prediksi semua foto validasi atau uji, termasuk kegagalan deteksi."""
import argparse
from pathlib import Path
from statistics import median
import csv
import time

from lingkungan import ROOT
from angka import KNN, KODE, baca
from tangan import MODEL, Pelacak
from data_angka import foto


def ukur(path, bagian, bobot, hasil):
    pelacak, model = Pelacak(), KNN(bobot)
    semua = []
    waktu = []
    for sp, no, label, img in foto(path, [bagian]):
        awal = time.perf_counter()
        t, p, skala = baca(pelacak, model, img)
        waktu.append((time.perf_counter() - awal)*1000)
        target = KODE.get(label, "0")
        semua.append(dict(id=no, bagian=sp, label=label, prediksi=p.angka, status=p.status,
                          suara=p.suara, jarak=round(p.jarak, 4) if p.jarak is not None else "",
                          skala=skala, kode_harapan=target, usulan_kode=p.kode,
                          tepat=int(label == p.angka),
                          salah_gerak=int(p.kode != "0" and p.kode != target)))
        if len(semua) % 100 == 0:
            print(len(semua), "foto diproses", flush=True)
    hasil.mkdir(exist_ok=True, parents=True)
    tabel = []
    for nama, anggota in [(str(i), (i,)) for i in range(10)] + [
            ("perintah", tuple(KODE)), ("lain", (0, 6, 7, 8, 9)), ("semua", tuple(range(10)))]:
        grup = [r for r in semua if r["label"] in anggota]
        tepat = sum(r["tepat"] for r in grup)
        ditolak = sum(r["prediksi"] is None for r in grup)
        salah = sum(r["salah_gerak"] for r in grup)
        tabel.append(dict(kelas=nama, foto=len(grup), tepat=tepat, ditolak=ditolak,
                          salah_kelas=len(grup)-tepat-ditolak, salah_gerak=salah))
        print(nama, tepat, "/", len(grup), "ditolak", ditolak, "salah gerak", salah)
    for nama, data in (("gambar", semua), ("ringkasan", tabel)):
        with (hasil / (bagian+"_"+nama+".csv")).open("w", encoding="utf-8", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("Median inferensi (ms)", round(median(waktu), 1))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arsip", type=Path)
    p.add_argument("--bagian", choices=["validasi","uji"], default="validasi")
    p.add_argument("--model", type=Path, default=MODEL / "angka.npz")
    p.add_argument("--output", type=Path, default=ROOT / "hasil_baru")
    args = p.parse_args()
    ukur(args.arsip, args.bagian, args.model, args.output)
