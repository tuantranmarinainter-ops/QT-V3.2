"""Thử cổng: mẫu đúng phải xanh, từng lỗi đã biết phải đỏ đúng mã."""
import copy, json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cong as C
import kiem_dien as K

KHO = {'walk', 'chi_tay', 'gai_dau'}


def nh(t, an, m):
    return dict(t=t, anim=an, tay='giơ', than='ngả', dau='gật', mat=m, chu='đi')


VAI = {'nhip': [nh(0, 'walk', '01'), nh(.6, 'chi_tay', '02')], 'di': {'tu': [0, 0], 'den': [3, 0], 'toc_do': 5}, 'mieng': 'ngam'}
DOPE = [{'shot': 1, 'start': 0, 'end': 1.2, 'vai': {'A': VAI}}]
B1 = [{'cau': 1, 'vai': [dict(vai='A', hd='walk', mieng='ngậm', ghi='một ghi chú diễn đủ sáu từ',
                             nhip=[nh(0, 'walk', '01'), nh(0, 'chi_tay', '02')], di={'tu': 'cổng', 'den': 'xe', 'toc_do': 5})]}]


def do_chay():
    M = []
    for i in range(13):
        t = i / 10
        M.append({'shot': 1, 't': t, 'vai': {'A': {'hien': True, 'pos': [min(t, .6) * 5, 0, 0], 'dau': [t * 10, 0, 0],
                                                  'tay': [t * 20, 0], 'mat': '01' if t < .6 else '02'}}})
    return {'nguon': 'play_client', 'mau': M}


def chay(b, phim=None, dope=DOPE, do=None):
    with tempfile.TemporaryDirectory() as d:
        P = pathlib.Path(d)
        for x in ('b1', 'b6', 'b7'):
            (P / x).mkdir()

        def w(f, o):
            (P / f).write_text(json.dumps(o), encoding='utf-8')
        w('b1/phan_canh.json', phim or B1)
        w('b1/bang_duyet_thoai.json', {'cau': [{'cau': 1, 't0': 0, 't1': 2, 'loi': 'Nó đi qua'}]})
        w('b6/dope_sheet.json', dope)
        w('b7/do_chay.json', do or do_chay())
        L = []
        getattr(K, b)(P, lambda m, r, s: L.append(m), KHO)
        return set(L) - {'it_ma_mat'}


class T(unittest.TestCase):
    def test_xanh(self):
        for b in ('b1', 'b6', 'b7'):
            self.assertEqual(chay(b), set(), b)

    def test_b1(self):
        for sua, loi in ((lambda v: v.pop('di'), 'di_thieu_duong'), (lambda v: v.update(nhip=v['nhip'][:1]), 'it_nhip'),
                         (lambda v: v['nhip'][1].update(mat='01'), 'mat_do'), (lambda v: v['nhip'][0].update(dau='-'), 'tuong_dau'),
                         (lambda v: v['nhip'][0].update(chu='xyz'), 'nhip_khong_chu'), (lambda v: v.update(ghi='khinh'), 'ghi_so_sai'),
                         (lambda v: v.update(mieng='nói'), 'noi_khong_thoai'), (lambda v: v['nhip'][0].update(anim='la'), 'anim_ngoai_kho'),
                         (lambda v: v['di'].update(den='cổng'), 'di_tai_cho')):
            p = copy.deepcopy(B1)
            sua(p[0]['vai'][0])
            self.assertIn(loi, chay('b1', p))

    def test_b6(self):
        for sua, loi in ((lambda v: v.pop('di'), 'di_thieu_duong'), (lambda v: v['nhip'].clear(), 'khong_nhip'),
                         (lambda v: v.update(mieng='noi'), 'mieng_lech_loi'), (lambda v: v['nhip'][1].update(t=5), 'nhip_ngoai_shot')):
            p = copy.deepcopy(DOPE)
            sua(p[0]['vai']['A'])
            self.assertIn(loi, chay('b6', dope=p))
        p = copy.deepcopy(DOPE)
        p[0]['vai']['B'] = copy.deepcopy(VAI)
        self.assertIn('dien_giong_het', chay('b6', dope=p))

    def test_b7(self):
        for sua, loi in ((lambda v, t: v.update(pos=[0, 0, 0]), 'di_tai_cho'), (lambda v, t: v.update(mat='00'), 'mat_lech'),
                         (lambda v, t: v.update(dau=[0, 0, 0]), 'dau_dung'), (lambda v, t: v.update(tay=[0, 0]), 'tay_dung'),
                         (lambda v, t: v.update(pos=[t * 20, 0, 0]), 'truot_chan'), (lambda v, t: v.update(hien=False), 'thieu_mau')):
            d = do_chay()
            for m in d['mau']:
                sua(m['vai']['A'], m['t'])
            self.assertIn(loi, chay('b7', do=d))
        d = do_chay()
        d['nguon'] = 'edit'
        self.assertIn('khong_phai_play', chay('b7', do=d))

    def test_cong(self):
        with tempfile.TemporaryDirectory() as d:
            P = pathlib.Path(d)
            (P / 'b0').mkdir()
            S = {}
            self.assertEqual(C.chot(P, S, 'B1')[0], 1)
            for f in C.VAO['B0']:
                (P / f).write_text('x')
            (P / 'b0/s.py').write_text('')

            def g(dat):
                (P / 'b0/kiem_b0.json').write_text(json.dumps({'sinh_boi': 'b0/s.py', 'muc': [{'ten': 'a', 'do': 1, 'nguong': 1, 'dat': dat}]}))
            g('no')
            self.assertEqual(C.chot(P, S, 'B0')[0], 1)
            g(True)
            self.assertEqual(C.chot(P, S, 'B0')[0], 0)
            self.assertEqual(C.vao(P, S, 'B1'), [])
            (P / C.VAO['B0'][0]).write_text('y')
            self.assertTrue(C.vao(P, S, 'B1'))
            g(False)
            kq = []
            for i in range(3):
                (P / C.VAO['B0'][0]).write_text(str(i))
                kq.append(C.chot(P, S, 'B0')[0])
            self.assertEqual(kq, [1, 1, 3])


if __name__ == '__main__':
    unittest.main()
