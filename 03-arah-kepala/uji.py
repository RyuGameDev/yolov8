"""Tes logika tanpa webcam, robot, atau koneksi internet."""
from unittest import TestCase, main
from unittest.mock import MagicMock, patch
from contextlib import ExitStack
from pathlib import Path

from demo import baca_hasil, Pemicu, pulsa
from detektor import saring_ganda
from proyek import pilih_peta, AKSI
from ukur import iou, ukur

KOTAK = [0.1, 0.2, 0.8, 0.9]


class Uji(TestCase):
    def test_sesi_robot_simulasi(self):
        """Rangkaian tombol, wajah dan port tiruan, tanpa membuka perangkat."""
        import demo
        kamera = MagicMock()
        kamera.isOpened.return_value = True
        kamera.read.return_value = (True, object())
        detektor = MagicMock(peta=AKSI, sisi=256)
        # Pose sebelum Spasi dan sebelum pose lurus harus diabaikan.
        arah = ["Face-Left"] * 7 + ["Face-Straight"] * 3 + ["Face-Right"] * 4
        arah += ["Face-up"] * 3 + ["Face-Straight"] * 3 + ["Face-down"] * 3 + [None]
        detektor.prediksi.side_effect = [[(n, .92, KOTAK)] if n else [] for n in arah]
        tombol = [-1] * len(arah)
        tombol[3], tombol[-1] = 32, ord("q")
        with ExitStack() as stack:
            stack.enter_context(patch("sys.argv", ["demo.py", "--port", "COM_MOCK",
                                                   "--model", str(Path(__file__).resolve())]))
            stack.enter_context(patch("demo.Detektor", return_value=detektor))
            stack.enter_context(patch("demo.panel", return_value=object()))
            stack.enter_context(patch("demo.time.sleep"))
            stack.enter_context(patch("cv2.VideoCapture", return_value=kamera))
            stack.enter_context(patch("cv2.imshow"))
            stack.enter_context(patch("cv2.getWindowProperty", return_value=1))
            stack.enter_context(patch("cv2.waitKey", side_effect=tombol))
            stack.enter_context(patch("cv2.destroyAllWindows"))
            port = stack.enter_context(patch("serial.Serial")).return_value.__enter__.return_value
            stack.enter_context(patch("builtins.print"))
            demo.main()
        self.assertEqual([c.args[0] for c in port.write.call_args_list],
                         [b"0", b"0", b"3", b"0", b"4", b"0", b"0"])
        kamera.release.assert_called_once()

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
        wajah = ("a", 0.91, KOTAK)
        self.assertEqual(baca_hasil([wajah], peta, 0.65)[0], "1")
        self.assertEqual(baca_hasil([], peta, 0.65)[0], "0")
        self.assertEqual(baca_hasil([wajah, wajah], peta, 0.65)[0], "0")
        self.assertEqual(baca_hasil([wajah], peta, 0.95)[0], "0")
        self.assertEqual(baca_hasil([wajah], {}, 0.65)[0], "0")

    def test_arah(self):
        peta = pilih_peta(reversed(list(AKSI)))
        self.assertEqual(peta, {"Face-up": "1", "Face-down": "4", "Face-Left": "2",
                               "Face-Right": "3", "Face-Straight": "0"})
        for arah, kode in peta.items():
            self.assertEqual(baca_hasil([(arah, .90, KOTAK)], peta, .65)[0], kode)

    def test_model_tidak_sesuai(self):
        with self.assertRaises(ValueError):
            pilih_peta(["cat", "dog"])

    def test_stabil(self):
        pemicu = Pemicu()
        def mainkan(pola):
            return "".join(pemicu.langkah("0" if c == "N" else c, c == "N") for c in pola)
        self.assertEqual(mainkan("22200011"), "00000000")
        self.assertEqual(mainkan("NNN2222"), "0000020")
        self.assertEqual(mainkan("000333NN0333"), "000000000000")
        self.assertEqual(mainkan("NNN44333"), "00000003")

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
