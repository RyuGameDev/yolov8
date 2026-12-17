"""Pengujian otomatis dengan model CPU, webcam tiruan dan port tiruan."""
from contextlib import ExitStack
from types import SimpleNamespace
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import MagicMock, call, patch
import sys
if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo
from angka import KNN, Hasil, KODE, baca
from kendali import Pengaman, pulsa
from data_angka import subset
from tangan import Pelacak, Tangan, fitur
import numpy as np


class Uji(TestCase):
    def test_partisi(self):
        self.assertEqual([subset(i) for i in [5349,5350,5674,5675]],
                         ["latih","validasi","validasi","uji"])

    def test_model_kosong(self):
        t,r,_ = baca(Pelacak(), KNN(), np.zeros((360, 640, 3), np.uint8))
        self.assertIsNone(r.angka)
        self.assertEqual(r.kode, "0")

    def test_cermin(self):
        a = np.random.default_rng(12).uniform(0,200,(21,2))
        np.testing.assert_allclose(fitur(a), fitur(a*[-2,2]+[100,50]), atol=1e-5)

    def test_ganda_ditolak(self):
        p = MagicMock()
        p.baca.return_value = Tangan("Satu tangan saja")
        _,r,_ = baca(p, KNN(), np.zeros((20,20,3), np.uint8))
        self.assertEqual((r.kode,p.baca.call_count), ("0",1))

    def test_kode_stop(self):
        for angka in [None,0,5,6,7,8,9]:
            self.assertEqual(Hasil(angka,"").kode, "0")

    def test_satu_pulsa(self):
        for k in range(1,5):
            p = Pengaman()
            urut = [k]*5 + [5]*3 + [k]*7 + [5]*3 + [k]*3
            kode = [p.langkah(x,i*.15) for i,x in enumerate(urut)]
            self.assertEqual([i for i,x in enumerate(kode) if x!="0"], [10,20])
            self.assertEqual(kode[10], KODE[k])

    def test_interupsi(self):
        p = Pengaman()
        for i, x in enumerate([5,5,5,1,1,None,1,1,2,1,2,1]):
            self.assertEqual(p.langkah(x, i*.14), "0")
        # Pose yang berganti-ganti tidak boleh memicu pulsa. Hilangnya
        # tangan setelah lebih dari sedetik juga membatalkan izin.
        self.assertEqual(p.langkah(None, 1.9), "0")
        self.assertFalse(p.siap)
        for i in range(3):
            p.langkah(5, 3+i*.15)
        self.assertTrue(p.siap)
        self.assertEqual(p.langkah(1, 5.),"0")
        self.assertFalse(p.siap)

    def test_gagal_kirim(self):
        port = MagicMock()
        port.write.side_effect = [OSError("kabel"),1]
        with self.assertRaises(OSError):
            pulsa(port,"3")
        self.assertEqual(port.write.call_args_list, [call(b"3"),call(b"0")])

    def test_stop_tidak_mengirim_lima(self):
        port = MagicMock()
        pulsa(port,"5")
        port.write.assert_called_once_with(b"0")

    def test_sambungan(self):
        for balas in (True, False):
            port = MagicMock()
            port.__enter__.return_value = port
            port.read_until.return_value = b"Robot Berhenti !!!" if balas else b""
            kamera = MagicMock()
            kamera.read.return_value = (True,np.zeros((40,40,3), np.uint8))
            seq = [5]*3 + [1]*3 + [None] + [1]*3 + [5]*3 + [2]*6 + [None]
            keys = [-1] * len(seq)
            keys[6] = 32
            keys[-1] = ord("q")
            args = SimpleNamespace(kamera=0, port="COM_UJI", latihan=False)
            with ExitStack() as s:
                def stub(nama, **opt):
                    return s.enter_context(patch(nama, **opt))
                stub("builtins.print")
                stub("serial.Serial",return_value=port)
                stub("cv2.VideoCapture",return_value=kamera)
                stub("cv2.imshow")
                stub("cv2.destroyAllWindows")
                stub("cv2.waitKey",side_effect=keys)
                stub("cv2.getWindowProperty",return_value=1)
                stub("time.sleep")
                stub("time.monotonic",side_effect=[i*.15 for i in range(100)])
                stub("demo.baca",side_effect=[(Tangan("OK"), Hasil(a,"uji"), "") for a in seq])
                if balas:
                    demo.kamera(args,None,None)
                    self.assertEqual(port.write.call_args_list,
                                     [call(b"0"), call(b"0"), call(b"2"), call(b"0"), call(b"0")])
                else:
                    with self.assertRaises(SystemExit):
                        demo.kamera(args,None,None)
                    self.assertEqual(port.write.call_args_list,[call(b"0"),call(b"0")])
            kamera.release.assert_called_once()


if __name__ == "__main__":
    main()
