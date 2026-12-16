"""Tes logika tanpa webcam, robot, atau koneksi internet."""
from unittest import TestCase, main
from unittest.mock import patch

from demo import baca_hasil, Pemicu, pulsa
from detektor import saring_ganda, rapikan
from latih_fokus import cermin, KELAS
from proyek import pilih_peta
from ukur import iou, ukur

KOTAK = [0.1, 0.2, 0.8, 0.9]


class Uji(TestCase):
    def test_kotak_versi_baru(self):
        kiri = ("Left", .96, KOTAK)
        ibu_jari = ("Thumbs up", .53, KOTAK)
        lain = ("Thumbs up", .43, [.8, .8, .92, .99])
        ganda = ("Left", .87, [.1, .2, .71, .78])
        self.assertEqual(rapikan([ibu_jari, ganda, kiri]), [kiri])
        self.assertEqual(rapikan([lain, kiri]), [kiri, lain])
        for skor in (.64, .65, .79, .97):
            kelas_lain = ("Thumbs up", skor, KOTAK)
            det = rapikan([("Left", .8, KOTAK), kelas_lain])
            self.assertEqual(len(det), 2)
            self.assertEqual(baca_hasil(det, pilih_peta(KELAS), .65)[0], "0")

    def test_cermin_arah(self):
        src = [(i, 0.2, 0.34, 0.12, 0.23) for i in range(len(KELAS))]
        balik = cermin(src)
        self.assertEqual([KELAS[r[0]] for r in balik],
                         ["Down", "Right", "Left", "Stop", "Thumbs Down", "Thumbs up", "Up"])
        for asli, pantul, pulih in zip(src, balik, cermin(balik)):
            self.assertAlmostEqual(pantul[1], 0.8)
            self.assertEqual(asli[2:], pantul[2:])
            self.assertEqual(asli[0], pulih[0])
            self.assertAlmostEqual(asli[1], pulih[1])

    def test_gestur_fokus(self):
        peta = pilih_peta(KELAS)
        for nama, kode in (("Left", "2"), ("Thumbs Down", "4")):
            kuat = (nama, 0.75, KOTAK)
            self.assertEqual(baca_hasil([kuat], peta, .65)[0], kode)
            self.assertEqual(baca_hasil([(nama, .64, KOTAK)], peta, .65)[0], "0")
            self.assertEqual(baca_hasil([kuat, ("Right", .9, KOTAK)], peta, .65)[0], "0")

    def test_kotak_tumpang_tindih(self):
        a = ("A", .86, KOTAK)
        b = ("A", .28, KOTAK)
        c = ("B", .29, KOTAK)
        d = ("A", .33, [0, 0, .1, .1])
        self.assertEqual(saring_ganda([b, a]), [a])
        self.assertEqual(saring_ganda([a, c]), [a, c])
        self.assertEqual(saring_ganda([d, a]), [a, d])
    def test_ambang(self):
        peta = {"a": "1"}
        tangan = ("a", 0.91, KOTAK)
        self.assertEqual(baca_hasil([tangan], peta, 0.65)[0], "1")
        self.assertEqual(baca_hasil([], peta, 0.65)[0], "0")
        self.assertEqual(baca_hasil([tangan, tangan], peta, 0.65)[0], "0")
        self.assertEqual(baca_hasil([tangan], peta, 0.95)[0], "0")
        self.assertEqual(baca_hasil([tangan], {}, 0.65)[0], "0")

    def test_model_tidak_sesuai(self):
        with self.assertRaises(ValueError):
            pilih_peta(["cat", "dog"])

    def test_stabil(self):
        pemicu = Pemicu()
        self.assertEqual("".join(pemicu.langkah(c) for c in "11222111000333"), "00002000000003")

    def test_serial(self):
        from io import BytesIO
        stream = BytesIO()
        with patch("demo.time.sleep") as jeda:
            pulsa(stream, "2")
            pulsa(stream, "Z")
            jeda.side_effect = KeyboardInterrupt
            with self.assertRaises(KeyboardInterrupt):
                pulsa(stream, "1")
        self.assertEqual(stream.getvalue(), b"20010")

    def test_hitung(self):
        self.assertEqual(iou(KOTAK, KOTAK), 1)
        self.assertEqual(iou(KOTAK, [0, 0, .1, .1]), 0)
        gambar = [([(1, KOTAK)], [(.99, 1, KOTAK), (.8, 1, KOTAK)]),
                  ([(0, KOTAK)], [(.80, 1, KOTAK)])]
        summary, _ = ukur(gambar, {0: "kertas", 1: "batu"}, {"kertas": "0", "batu": "1"}, 0.65)
        self.assertEqual(summary["cocok"], 1)
        self.assertEqual(summary["usulan_gerak_salah"], 1)
        self.assertEqual(summary["tunggal_tepat"], 0)


if __name__ == "__main__":
    main()
