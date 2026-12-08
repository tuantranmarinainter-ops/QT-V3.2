# -*- coding: utf-8 -*-
"""Tự kiểm chup_lich, kiem_tram, so_anh hong, luoi_nhan (không cần Studio). Chạy: python -I -X utf8 tools/to_tinh/test_chup_lich.py"""
import json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import chup_lich as CL, kiem_tram as KT, luoi_nhan as LN
PY = [sys.executable, "-I", "-X", "utf8"]


def anh_ngau_nhien(w=300, h=534, seed=1):
    r = np.random.RandomState(seed)
    return Image.fromarray(r.randint(0, 255, (h, w, 3), dtype=np.uint8))


class NS:
    def __init__(s, **k): s.__dict__.update(k)


class DongHoGia:
    """Đồng hồ giả: ngu() chỉ tăng đồng hồ, test chạy tức thời."""
    def __init__(s, t0): s.t = t0
    def __call__(s): return s.t
    def ngu(s, d): s.t += d


class TestChupLich(unittest.TestCase):
    def setUp(s):
        s.tmp = Path(tempfile.mkdtemp())

    def lich(self, epochs, ids=None):
        L = {"shots": [{"id": (ids or [f"s{i+1:02d}" for i in range(len(epochs))])[i], "epoch": e} for i, e in enumerate(epochs)]}
        p = self.tmp / "lich.json"; p.write_text(json.dumps(L), encoding="utf-8"); return p

    def chay(self, lich, grab, t0=1000.0, tim=None, xoay=None, cat=None):
        dh = DongHoGia(t0)
        a = NS(ra=str(self.tmp / "ra"), lich=str(lich), key="K", xoay=xoay, cat=cat)
        return CL.chay(a, grab=grab, tim=tim or (lambda k: [(1, "Cua so K")]), ngu=dh.ngu, dong_ho=dh)

    def test_ok(self):
        n = [0]
        def grab(h): n[0] += 1; return True, anh_ngau_nhien(seed=n[0])
        rc = self.chay(self.lich([1001, 1003, 1005]), grab)
        self.assertEqual(rc, 0)
        kq = json.loads((self.tmp / "ra/lich_ket_qua.json").read_text(encoding="utf-8"))
        self.assertEqual([r["id"] for r in kq["shots"]], ["s01", "s02", "s03"])
        self.assertTrue(all(r["ok"] and abs(r["lech_s"]) < 1e-6 and len(r["md5"]) == 32 for r in kq["shots"]))
        self.assertTrue((self.tmp / "ra/s02.jpg").exists())

    def test_xoay_cat(self):
        rc = self.chay(self.lich([1001]), lambda h: (True, anh_ngau_nhien(400, 200)), xoay=90, cat=[0, 0, 100, 50])
        self.assertEqual(rc, 0)
        self.assertEqual(Image.open(self.tmp / "ra/s01.jpg").size, (50, 100))

    def test_qua_han(self):
        self.assertEqual(self.chay(self.lich([990, 1005]), lambda h: (True, anh_ngau_nhien())), 2)
        self.assertFalse((self.tmp / "ra/lich_ket_qua.json").exists())

    def test_lich_sai(self):
        self.assertEqual(self.chay(self.lich([1005, 1003]), lambda h: (True, anh_ngau_nhien())), 2)  # epoch giảm
        self.assertEqual(self.chay(self.lich([1002, 1004], ids=["a", "a"]), lambda h: (True, anh_ngau_nhien())), 2)  # id trùng
        self.assertEqual(self.chay(self.lich([1002], ids=["../x"]), lambda h: (True, anh_ngau_nhien())), 2)  # id thoát

    def test_cua_so(self):
        self.assertEqual(self.chay(self.lich([1001]), lambda h: (True, anh_ngau_nhien()), tim=lambda k: []), 3)
        self.assertEqual(self.chay(self.lich([1001]), lambda h: (True, anh_ngau_nhien()), tim=lambda k: [(1, "a"), (2, "b")]), 3)

    def test_loi_grab_va_den(self):
        seq = [(True, anh_ngau_nhien()), (False, None), (True, Image.new("RGB", (300, 534), (0, 0, 0)))]
        it = iter(seq)
        rc = self.chay(self.lich([1001, 1002, 1003]), lambda h: next(it))
        self.assertEqual(rc, 4)
        kq = json.loads((self.tmp / "ra/lich_ket_qua.json").read_text(encoding="utf-8"))
        self.assertEqual([r["ok"] for r in kq["shots"]], [True, False, False])
        self.assertEqual(kq["loi"], 2)

    def test_cli_qua_han_that(self):
        p = self.lich([time.time() - 100])
        r = subprocess.run(PY + [str(AQUI / "chup_lich.py"), str(self.tmp / "o"), "--lich", str(p), "--key", "K"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2, r.stderr)


class TestKiemTram(unittest.TestCase):
    def chay(self, grab, ws=None, thu_nho=lambda h: 0, cong=0):
        tmp = Path(tempfile.mkdtemp())
        a = NS(phim=None, key="K", cong=cong, ra=str(tmp))
        rc = KT.chay(a, grab=grab, tim=lambda k: ws if ws is not None else [(1, "w")], thu_nho=thu_nho)
        return rc, json.loads((tmp / "tram_chup.json").read_text(encoding="utf-8"))

    def test_tot_khong_http(self):
        n = [0]
        def g(h): n[0] += 1; return True, anh_ngau_nhien(seed=n[0])
        rc, j = self.chay(g); self.assertEqual((rc, j["cach_chup"]), (0, "chup_lich"))

    def test_http_nghe(self):
        import socket
        s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1)
        rc, j = self.chay(lambda h: (True, anh_ngau_nhien()), cong=s.getsockname()[1]); s.close()
        self.assertEqual((rc, j["cach_chup"]), (0, "to_tinh"))

    def test_den(self):
        rc, j = self.chay(lambda h: (True, Image.new("RGB", (100, 100), (0, 0, 0))))
        self.assertEqual((rc, j["cach_chup"]), (1, "screen_capture"))

    def test_thu_nho_va_trung_va_that_bai(self):
        self.assertEqual(self.chay(lambda h: (True, anh_ngau_nhien()), thu_nho=lambda h: 1)[1]["cach_chup"], "screen_capture")
        self.assertEqual(self.chay(lambda h: (True, anh_ngau_nhien()), ws=[(1, "a"), (2, "b")])[1]["cach_chup"], "screen_capture")
        self.assertEqual(self.chay(lambda h: (False, None))[1]["cach_chup"], "screen_capture")
        self.assertEqual(self.chay(lambda h: (True, anh_ngau_nhien()), ws=[])[1]["cach_chup"], "khong_thay_cua_so")


class TestHong(unittest.TestCase):
    def hong(self, d):
        r = subprocess.run(PY + [str(AQUI / "so_anh.py"), "hong", str(d)], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout

    def test_sach(self):
        d = Path(tempfile.mkdtemp())
        for i in range(3): anh_ngau_nhien(180, 320, i).save(d / f"a{i}.png")
        self.assertEqual(self.hong(d)[0], 0)

    def test_loi(self):
        d = Path(tempfile.mkdtemp())
        anh_ngau_nhien(180, 320, 1).save(d / "a1.png")
        anh_ngau_nhien(180, 320, 1).save(d / "a2.png")  # trùng md5 liên tiếp (PNG xác định)
        anh_ngau_nhien(180, 320, 2).save(d / "a3.png")
        anh_ngau_nhien(180, 320, 1).save(d / "a4.png")  # trùng không liên tiếp
        Image.new("RGB", (180, 320), (90, 90, 90)).save(d / "b_xam.png")
        anh_ngau_nhien(400, 300, 3).save(d / "c_ngang.png")
        (d / "d_hong.png").write_bytes(b"khong phai anh")
        rc, out = self.hong(d)
        self.assertEqual(rc, 1, out)
        for kw in ("a2", "LIÊN TIẾP", "a4", "b_xam", "gần một màu", "c_ngang", "tỉ lệ", "d_hong", "không mở được"):
            self.assertIn(kw, out)
        self.assertNotIn("a3 ", out)


class TestLuoi(unittest.TestCase):
    def test_luoi(self):
        d = Path(tempfile.mkdtemp())
        for i in range(5): anh_ngau_nhien(180, 320, i).save(d / f"s{i}.jpg")
        nh = d / "n.json"; nh.write_text(json.dumps({"s0": "Ông già đứng trước cổng chùa lúc hoàng hôn", "s1": "Tiếng Việt có dấu"}, ensure_ascii=False), encoding="utf-8")
        ra = d / "out" / "l.jpg"
        self.assertEqual(LN.main([str(d), "--nhan", str(nh), "--ra", str(ra), "--cot", "3", "--rong", "800"]), 0)
        im = Image.open(ra); self.assertEqual(im.width, 798 if 800 // 3 * 3 == 798 else 800)
        j = json.loads(ra.with_suffix(".json").read_text(encoding="utf-8"))
        self.assertEqual(len(j["o"]), 5); self.assertEqual(j["o"][0]["nhan"], "Ông già đứng trước cổng chùa lúc hoàng hôn")
        self.assertEqual(j["o"][4]["hang"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
