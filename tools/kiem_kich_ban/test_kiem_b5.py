"""Test kiem_b5 (K8 mã mặt cấm + RenderOK), kiem_b1 và kiem_kich_ban (định dạng) bằng tập tự dựng ở thư mục tạm.
Chạy: python -I -X utf8 -m unittest discover -s tools/kiem_kich_ban -p "test_*.py"
"""
import json, pathlib, subprocess, sys, tempfile, unittest

AQ = pathlib.Path(__file__).resolve().parent
ROOT = AQ.parents[1]
sys.path.insert(0, str(ROOT / 'tools/kho_kit'))
import mat_cam as MC


def chay(script, *args):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AQ / script), *args], capture_output=True, text=True, encoding='utf-8')
    return r.returncode, r.stdout + r.stderr


def ghi(p, nd):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(nd if isinstance(nd, str) else json.dumps(nd, ensure_ascii=False), encoding='utf-8')


def anh(p):
    from PIL import Image
    p.parent.mkdir(parents=True, exist_ok=True); Image.new('RGB', (96, 96), 'gray').save(p)


def dung_tap(P, mat='10', nhom=None, spec_mat=None):
    """Tập tối thiểu qua mọi cổng 5F ngoài K8: 1 câu, 1 vai."""
    vai = {'vai': 'Dân', 'vt': 'x', 'hd': 'walk', 'mat': mat, 'nhin': 'x', 'mieng': 'x', 'ghi': 'x'}
    if nhom:
        vai['nhom_tuoi'] = nhom
    ghi(P / 'b0/nang_luc_dien.md', f'# {P.name}\nĐã quét place\n')
    ghi(P / 'b1/phan_canh.json', [{'cau': 1, 'H': 'h', 'S': 's', 'P': 'p', 'C': 'c', 'A': 'a', 'vai': [vai]}])
    ghi(P / 'b5/thu_vai.md', f'| câu | vai | động tác | mặt | ĐẠT/LỖI |\n|--|--|--|--|--|\n| 1 | Dân | walk | {mat} | ĐẠT |\n')
    ghi(P / 'b5/thu_vai_specs.lua', '--')
    ghi(P / 'b5/thu_vai_specs.json', [{'cau': 1, 'vai': 'Dân', 'mat': [spec_mat or mat], 'mat_goc': f'{spec_mat or mat}·1', 'dai': 47}])
    anh(P / 'b5/anh/luoi_dong_tac.jpg'); anh(P / 'b5/anh/luoi_thu_vai.jpg'); ghi(P / 'b5/cham_anh_5f.md', 'ok')
    if nhom:
        e = json.loads((P / 'b5/thu_vai_specs.json').read_text(encoding='utf-8'))
        e[0]['nhom_tuoi'] = nhom
        ghi(P / 'b5/thu_vai_specs.json', e)


class TestB5(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.D = pathlib.Path(self.t.name)
        self.P = self.D / 'tap'; self.ra = self.D / 'ra'

    def tearDown(self):
        self.t.cleanup()

    def b5(self, *extra):
        return chay('kiem_b5.py', '--phim', str(self.P), '--ra', str(self.ra), *extra)

    def test_chan_ma_64(self):
        dung_tap(self.P, mat='64')
        rc, out = self.b5()
        self.assertEqual(rc, 1); self.assertIn('K8', out); self.assertIn('CẤM', out)
        self.assertTrue((self.ra / 'tap_b5.md').exists())

    def test_ma_tot_qua(self):
        dung_tap(self.P, mat='10')
        rc, out = self.b5()
        self.assertEqual(rc, 0, out); self.assertNotIn('K8', out)

    def test_dang_chuoi_tien_to(self):
        for m in ('TFE_64', '64·2', '64-nguoi-tre', 'mat_74'):
            with self.subTest(m=m):
                dung_tap(self.P, mat=m)
                rc, out = self.b5()
                self.assertEqual(rc, 1, (m, out))

    def test_specs_json_cung_chan(self):
        dung_tap(self.P, mat='10', spec_mat='69')
        rc, out = self.b5()
        self.assertEqual(rc, 1); self.assertIn('thu_vai_specs.json', out)

    def test_khong_bat_so_khac(self):  # 47 dùng được; 164, 0.64, 6464 không phải mã 64
        for m in ('10', '47', '164', '0.64', '6464'):
            with self.subTest(m=m):
                self.assertEqual(MC.tim(m, MC.ma_cam_cua('nguoi-tre')), [])

    def test_theo_nhom_tuoi(self):
        dung_tap(self.P, mat='40', nhom='nguoi-tre')
        self.assertEqual(self.b5()[0], 0)         # 37-73 dùng được
        dung_tap(self.P, mat='40', nhom='tre-em')
        self.assertEqual(self.b5()[0], 0)         # chỉ cấm 64/69/74
        dung_tap(self.P, mat='64', nhom='tre-em')
        self.assertEqual(self.b5()[0], 1)         # mọi tuổi cấm 64

    def test_render_ok(self):
        dung_tap(self.P, mat='07')
        ok = self.D / 'render_ok.json'
        ghi(ok, {'nguoi-tre': {'7': {'thuong': True, 'chop': True, 'noi': True, 'ok': True}}})
        self.assertEqual(self.b5('--render-ok', str(ok))[0], 0)       # '07' == 7
        ghi(ok, {'nguoi-tre': {'07': {'ok': False}}})
        rc, out = self.b5('--render-ok', str(ok))
        self.assertEqual(rc, 1); self.assertIn('KHÔNG đạt', out)
        ghi(ok, {'nguoi-tre': {'10': {'ok': True}}})
        rc, out = self.b5('--render-ok', str(ok))
        self.assertEqual(rc, 1); self.assertIn('chưa kiểm hiện', out)  # mã không có trong bảng
        ghi(ok, {'cao-tuoi': {'7': {'ok': True}}})
        rc, out = self.b5('--render-ok', str(ok))
        self.assertEqual(rc, 1); self.assertIn('chưa kiểm hiện', out)  # sai nhóm tuổi
        ghi(ok, {'nguoi-tre': {'64': {'ok': True}, '7': {'ok': True}}})
        dung_tap(self.P, mat='64')
        self.assertEqual(self.b5('--render-ok', str(ok))[0], 1)       # 64 vẫn cấm dù ok=true

    def test_render_ok_hong(self):
        dung_tap(self.P, mat='10')
        ok = self.D / 'render_ok.json'
        ok.write_text('{hong', encoding='utf-8')
        rc, out = self.b5('--render-ok', str(ok))
        self.assertEqual(rc, 1); self.assertIn('hỏng', out)
        rc, out = self.b5('--render-ok', str(self.D / 'khong_co.json'))
        self.assertEqual(rc, 1); self.assertIn('không có file', out)

    def test_khong_co_render_ok_dung_mat_cam(self):
        dung_tap(self.P, mat='10')
        self.assertEqual(self.b5()[0], 0)

    def test_chuan_ma(self):
        for x, e in (('47', '47'), ('07', '7'), (7, '7'), ('TFE_47', '47'), ('47·2', '47'), ('binh_thuong', None)):
            self.assertEqual(MC.chuan_ma(x), e, x)

    def test_bang_kho_kit_dung_yeu_cau(self):
        d = MC.doc()
        self.assertEqual(set(d['moi_tuoi']), {'25', '28', '29', '64', '69', '74'})
        self.assertEqual(MC.tim('10·25→14·28', set(d['moi_tuoi'])), [])  # số sau · là cường độ, không phải mã
        self.assertEqual(len(MC.bo_chinh_thuc()), 105)
        self.assertFalse(set(MC.bo_chinh_thuc()) & set(d['moi_tuoi']))
        self.assertEqual(d['theo_nhom'], {})


class TestB1(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.P = pathlib.Path(self.t.name) / 'tap'

    def tearDown(self):
        self.t.cleanup()

    def dung(self, mat, nhom=None):
        vai = {'vai': 'Dân', 'vt': 'x', 'hd': 'walk', 'mat': mat, 'nhin': 'x', 'mieng': 'x', 'ghi': 'x'}
        if nhom:
            vai['nhom_tuoi'] = nhom
        ghi(self.P / 'b1/phan_canh.json', [{'cau': 1, 'H': 'h', 'S': 's', 'P': 'p', 'C': 'c', 'A': 'a', 'T': 't', 'noi': 'N1', 'gio': 'ban đêm', 'vai': [vai]}])
        ghi(self.P / 'b1/the.json', {'noi': ['N1'], 'ten': {k: k for k in ('10', '40', '47', '07', '64')}, 'ten_cu': [], 'mat_cam': ['47']})
        ghi(self.P / 'b1/bang_duyet_thoai.json', {'cau': [{'cau': 1, 'do': [], 'cum': []}]})

    def b1(self, *extra):
        # kiem_b1 ghi vào logs/kiem_kich_ban/tap_*.{md,json} của dự án (tên tập "tap"): dọn sau test
        self.addCleanup(lambda: [f.unlink() for f in (ROOT / 'logs/kiem_kich_ban').glob('tap_*') if f.is_file()])
        return chay('kiem_b1.py', '--phim', str(self.P), *extra)

    def test_b1_cam_va_render_ok(self):
        self.dung('64')
        self.assertIn('mặt 64 bị CẤM', self.b1()[1])      # cấm dù không có trong the.json mat_cam
        self.dung('10')
        self.assertNotIn('bị CẤM', self.b1()[1])
        ok = pathlib.Path(self.t.name) / 'r.json'
        ghi(ok, {'nguoi-tre': {'10': {'ok': False}}})
        self.assertIn('KHÔNG đạt', self.b1('--render-ok', str(ok))[1])
        ghi(ok, {'nguoi-tre': {'10': {'ok': True}}})
        o = self.b1('--render-ok', str(ok))[1]
        self.assertNotIn('chưa kiểm hiện', o); self.assertNotIn('KHÔNG đạt', o)
        ghi(ok, {'nguoi-tre': {'11': {'ok': True}}})
        self.assertIn('chưa kiểm hiện', self.b1('--render-ok', str(ok))[1])
        ok.write_text('nope', encoding='utf-8')
        self.assertIn('hỏng', self.b1('--render-ok', str(ok))[1])


    def the(self, dv):
        p = self.P / 'b1/the.json'
        d = json.loads(p.read_text(encoding='utf-8')); d['dien_vien'] = dv; ghi(p, d)

    def test_b1_dang_tuoi(self):
        self.dung('10')
        self.assertNotIn('LOI L2.dang_tuoi', self.b1()[1])                       # tập cũ không khai: không LỖI
        for dang, tuoi, ok in DANG:
            self.the({'Dân': {'dang': dang, 'nhom_tuoi': tuoi} if tuoi else {'dang': dang}})
            self.assertEqual('LOI L2.dang_tuoi' not in self.b1()[1], ok, (dang, tuoi))
        self.the({'Khác': {'dang': 'chuan'}})
        self.assertIn('chưa khai dáng', self.b1()[1])

    def test_b1_88_chi_can(self):
        for T, co in (('TR', True), ('ĐT', False), ('C', False)):
            self.dung('88')
            p = self.P / 'b1/phan_canh.json'
            d = json.loads(p.read_text(encoding='utf-8')); d[0]['T'] = T; ghi(p, d)
            rc = self.b1()
            md = (ROOT / 'logs/kiem_kich_ban/tap_b1.md').read_text(encoding='utf-8')
            self.assertEqual('L2.mat_chi_can' in md, co, T)
            self.assertNotIn('LOI L2.mat', rc[1])


DANG = [('tre_em', 'tre-em', True), ('Trẻ em', None, True), ('tre_em', 'nguoi-tre', False), ('hoc_sinh', 'nguoi-tre', True),
        ('hoc_sinh', 'tre-em', False), ('chuan', 'nguoi-tre', True), ('chuan', 'trung-nien', True), ('chuan', 'cao-tuoi', False),
        ('nguoi_gia', 'cao-tuoi', True), ('nguoi_gia', 'trung-nien', False), ('lạ', None, False), ('chuan', 'sai', False)]


class TestDangTuoiB5(unittest.TestCase):
    def test_b5(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; b5 = lambda: chay('kiem_b5.py', '--phim', str(P), '--ra', t)
            dung_tap(P)
            self.assertEqual(b5()[0], 0)
            for dang, tuoi, ok in DANG:
                ghi(P / 'b1/the.json', {'dien_vien': {'Dân': {'dang': dang, 'nhom_tuoi': tuoi}}})
                rc, out = b5()
                self.assertEqual(rc == 0, ok, out)
                self.assertEqual('K9' not in out, ok, out)
            ghi(P / 'b1/the.json', {'dien_vien': {'Khác': {'dang': 'chuan'}}})
            self.assertIn('chưa khai dáng', b5()[1])
            # dòng ghi tuổi khác dàn vai = lỗi
            dung_tap(P, nhom='nguoi-tre')
            ghi(P / 'b1/the.json', {'dien_vien': {'Dân': {'dang': 'nguoi_gia'}}})
            self.assertIn('khác dàn vai', b5()[1])
            ghi(P / 'b1/the.json', '{hong')
            self.assertIn('hỏng', b5()[1])

    def test_suy_nhom(self):
        self.assertEqual([MC.kiem_dang(x, None)[0] for x in ('tre_em', 'hoc_sinh', 'chuan', 'nguoi_gia')],
                         ['tre-em', 'nguoi-tre', 'nguoi-tre', 'cao-tuoi'])


def dung_tap_v42(P, anim='walk', mat='10·1', xuat_hien=(1,), ghep='-- dong tac'):
    """Tập V4.2 tối thiểu (người dùng chốt 05/12/2026): phan_vai_day.json + ho_so.json + _dong_tac_ghep.luau, không có b1/phan_canh.json."""
    ghi(P / 'b0/nang_luc_dien.md', f'# {P.name}\nĐã quét place\n')
    ghi(P / 'nguon/ho_so.json', [{'ma': 'DAN', 'dang': ['chuan'], 'o': {'xuat_hien': {'cau': list(xuat_hien)}}}])
    ghi(P / 'tap/nguon/phan_vai_day.json', {'ghi': '', 'cau': [], 'khoi': [
        {'cau': '1', 'vai': 'DAN', 'nhip': [{'t': 0, 'chu': 'x', 'anim': anim, 'mat': mat}]}]})
    if ghep is not None:
        ghi(P / 'nguon/_dong_tac_ghep.luau', ghep)


class TestV42(unittest.TestCase):
    """kiem_b5 cho tập V4.2: K2/K3/K5/K6/K8 đọc đầu ra V4.2, K10 --khong-studio chỉ báo; ngưỡng không hạ."""
    def b5(self, P, t, *co):
        return chay('kiem_b5.py', '--phim', str(P), '--ra', t, *co)

    def test_qua(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P)
            rc, out = self.b5(P, t)
            self.assertEqual(rc, 0, out); self.assertIn('V4.2', out); self.assertNotIn('phan_canh', out)
            self.assertIn('CB K6', out)   # trước thu_vai: K6 chỉ nhắc

    def test_k2_thieu_vai_co_mat(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P, xuat_hien=(1, 2))
            rc, out = self.b5(P, t); self.assertEqual(rc, 1); self.assertIn('K2 thiếu 1/2', out); self.assertIn('c2 DAN', out)

    def test_k3_con_canh_bao(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P, anim='⚠ keo_vali')
            rc, out = self.b5(P, t); self.assertEqual(rc, 1); self.assertIn('K3 c1 DAN', out)

    def test_k5_thieu_ghep(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P, ghep=None)
            rc, out = self.b5(P, t); self.assertEqual(rc, 1); self.assertIn('K5', out)

    def test_k6_sau_thu_vai(self):
        import os, time
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P)
            rc, out = self.b5(P, t, '--sau-thu-vai'); self.assertEqual(rc, 1); self.assertIn('K6 thiếu', out)
            ghi(P / 'thu_vai_anh/ket_qua.json', {'1': {}}); ghi(P / 'the/thu-vai.html', '<html>')
            self.assertEqual(self.b5(P, t, '--sau-thu-vai')[0], 0)
            cu = time.time() - 100
            for f in ('thu_vai_anh/ket_qua.json', 'the/thu-vai.html'): os.utime(P / f, (cu, cu))
            rc, out = self.b5(P, t, '--sau-thu-vai'); self.assertEqual(rc, 1); self.assertIn('cũ hơn phan_vai_day', out)

    def test_k8_ma_cam(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P, mat='64·2')
            rc, out = self.b5(P, t); self.assertEqual(rc, 1); self.assertIn('K8 c1 DAN', out)

    def test_v32_khong_doi(self):   # có b1/phan_canh.json thì vẫn kiểm kiểu V3.2
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; dung_tap_v42(P); dung_tap(P)
            rc, out = self.b5(P, t); self.assertEqual(rc, 0, out); self.assertNotIn('V4.2', out)
            (P / 'b5/thu_vai_specs.lua').unlink()
            self.assertIn('K5 thiếu b5/thu_vai_specs', self.b5(P, t)[1])

    def test_k10_khong_studio_tap_cay(self):
        P = ROOT / 'tap_cay_tren_dau'
        if not (P / 'b0/loi_kit.json').exists() or (P / 'b5/kiem_loi_place.json').exists():
            self.skipTest('cần tập Cây có lõi kit mà chưa có kiem_loi_place.json')
        with tempfile.TemporaryDirectory() as t:
            rc, out = self.b5(P, t); self.assertIn('LOI K10', out)
            rc, out = self.b5(P, t, '--khong-studio'); self.assertNotIn('LOI K10', out); self.assertIn('CB K10', out)


class TestKiemKichBan(unittest.TestCase):
    def test_dinh_dang_khac_bao_gon(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; ra = pathlib.Path(t) / 'ra'
            ghi(P / 'b1/phan_canh.json', [{'cau': 1, 'H': '', 'S': '', 'P': '', 'C': '', 'A': '', 'vai': []}])
            ghi(P / 'b1/the.json', {'ten': {}, 'noi': []})
            ghi(P / 'b6/layout.json', [{'shot': 1, 'id': 's001'}])
            ghi(P / 'b6/dope_sheet.json', [{'shot': 1, 'id': 's001', 'vai': []}])
            ghi(P / 'b6/cat_shot.json', [{'id': 's001', 'cau': 1, 't0': 0, 't1': 1}])
            ghi(P / 'b2/khoi_xam.json', {'khoi': []})
            ghi(P / 'b6/ShotList.luau', '--')
            rc, out = chay('kiem_kich_ban.py', '--phim', str(P), '--ra', str(ra))
            self.assertEqual(rc, 1); self.assertIn('L0.dinh_dang', out); self.assertNotIn('Traceback', out)

    def test_thieu_file_bao_duong_dan(self):
        with tempfile.TemporaryDirectory() as t:
            P = pathlib.Path(t) / 'tap'; P.mkdir()
            rc, out = chay('kiem_kich_ban.py', '--phim', str(P), '--ra', t)
            self.assertNotEqual(rc, 0); self.assertIn('THIẾU', out); self.assertNotIn('Traceback', out)


if __name__ == '__main__':
    unittest.main()
