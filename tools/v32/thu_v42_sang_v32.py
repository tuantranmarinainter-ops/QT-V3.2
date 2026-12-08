"""Thử cờ --chi-kich-ban của v42_sang_v32.py (V3.2 độc lập: chỉ lấy kịch bản từ tập V4.2).
  python -X utf8 -B -m pytest tools/v32/thu_v42_sang_v32.py -q"""
import hashlib, json, pathlib, subprocess, sys
import pytest

G = pathlib.Path(__file__).resolve().parents[2]
TOOL = G / 'tools/v32/v42_sang_v32.py'
LOI = ('1|1|0|TOI|Câu một có *từ đỏ* ở đây\n'
       '2|1|1|BA|"Con ơi" bà nói\n'
       '3|2|-1|TOI|Câu ba kết thúc\n')
CAM = {'ho_so': 'nguon/ho_so.json', 'cam_xuc': 'nguon/cam_xuc.txt',
       'canh': 'tap/nguon/canh.json', 'pv': 'tap/nguon/phan_vai_day.json',
       'kho': 'b0/kho_dong_tac.json'}


def ghi(f, x):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), encoding='utf-8')


@pytest.fixture
def tap(tmp_path):
    T = tmp_path / 'v42'
    ghi(T / 'nguon/loi.txt', LOI)
    h = hashlib.sha256((T / 'nguon/loi.txt').read_bytes()).hexdigest()
    ghi(T / 'b1/khoa_loi.md', f'File lời: `nguon/loi.txt`\nsha256: `{h}`\nDuyệt 2: đạt\n')
    ghi(T / 'b1/kinh_thanh.md', '# Kinh thánh\nthử\n')
    ghi(T / 'giong_ghep/giong.json', {str(n): {'loi': l.split('|', 4)[4], 'dai': 2.0} for n, l in enumerate(LOI.strip().splitlines(), 1)})
    ghi(T / 'tap/nguon/truyen.json', {'vai': [{'ma': 'TOI', 'ten': 'Tôi', 'dang': 'ga', 'nhom_tuoi': 'tre'},
                                              {'ma': 'BA', 'ten': 'Bà', 'dang': 'nu', 'nhom_tuoi': 'gia'}],
                                      'dao_cu': []})  # khuôn thật: không có khoá nhip
    ghi(T / 'b0/phieu_dau_vao.json', {'nhanh': 'A'})
    return T


def chay(T, ra, *cờ):
    return subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(TOOL), '--tu', str(T), '--ra', str(ra), *cờ],
                          capture_output=True, text=True, encoding='utf-8')


def bam(T):
    return {str(p.relative_to(T)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(T.rglob('*')) if p.is_file()}


def test_chi_kich_ban_chay_khi_thieu_ho_so(tap, tmp_path):
    r = chay(tap, tmp_path / 'v32', '--chi-kich-ban')
    assert r.returncode == 0, r.stdout + r.stderr


def test_chi_kich_ban_khong_chep_hinh(tap, tmp_path):
    ra = tmp_path / 'v32'
    assert chay(tap, ra, '--chi-kich-ban').returncode == 0
    for n in ('ho_so.json', 'canh.json', 'cam_xuc.txt', 'phan_vai_day.json'):
        assert not (ra / 'b0/dau_vao' / n).exists()
    assert not (ra / 'b0/kho_dong_tac.json').exists()
    KICH_BAN = {'nguon/loi.txt', 'b1/khoa_loi.md', 'b1/kinh_thanh.md', 'giong_ghep/giong.json',
                'giong_ghep/ca_bai.mp3', 'tap/nguon/truyen.json', 'b0/phieu_dau_vao.json'}
    kh = json.loads((ra / 'b1/khoa_dau_vao.json').read_text(encoding='utf-8'))
    assert kh['tep']
    for x in kh['tep']:
        assert x['nguon'].split('/', 1)[1] in KICH_BAN or x['tep'] == 'b0/phieu_dau_vao.json', x
    assert not any('kho_dong_tac' in x['tep'] for x in kh['tep'] + kh['sinh'])


def test_chi_kich_ban_khong_lay_hinh_du_co_san(tap, tmp_path):
    """Dù tập V4.2 có đủ hình, cờ bật vẫn không chép."""
    ghi(tap / 'nguon/ho_so.json', {})
    ghi(tap / 'nguon/cam_xuc.txt', '@TOI\n1|vui|x\n')
    ghi(tap / 'tap/nguon/canh.json', {'N1': {'ten': 'n', 'khoi': [], 'mark': {}}})
    ghi(tap / 'tap/nguon/phan_vai_day.json', {'khoi': [], 'cau': {}})
    ghi(tap / 'b0/kho_dong_tac.json', {})
    ra = tmp_path / 'v32'
    assert chay(tap, ra, '--chi-kich-ban').returncode == 0
    for n in ('ho_so.json', 'canh.json', 'cam_xuc.txt'):
        assert not (ra / 'b0/dau_vao' / n).exists()
    assert not (ra / 'b0/kho_dong_tac.json').exists()


def test_chi_kich_ban_loi_y_nguyen(tap, tmp_path):
    ra = tmp_path / 'v32'
    assert chay(tap, ra, '--chi-kich-ban').returncode == 0
    bd = json.loads((ra / 'b1/bang_duyet_thoai.json').read_text(encoding='utf-8'))
    goc = [l.split('|', 4)[4].replace('*', '') for l in LOI.strip().splitlines()]
    assert [c['loi'] for c in bd['cau']] == goc


def test_khong_ghi_vao_tap_v42(tap, tmp_path):
    truoc = bam(tap)
    assert chay(tap, tmp_path / 'v32', '--chi-kich-ban').returncode == 0
    assert bam(tap) == truoc


def test_1d_1e_de_viet_tay(tap, tmp_path):
    ra = tmp_path / 'v32'
    assert chay(tap, ra, '--chi-kich-ban').returncode == 0
    pc = json.loads((ra / 'b1/phan_canh.json').read_text(encoding='utf-8'))
    assert pc
    for p in pc:
        assert p['vai'], p
        for v in p['vai']:
            for o in ('vt', 'nhin', 'ghi'):
                assert not v[o]
                assert o in v['viet_tay']
    the = json.loads((ra / 'b1/the.json').read_text(encoding='utf-8'))
    assert set(the['dien_vien']) == {'Tôi', 'Bà'}
    for d in the['dien_vien'].values():
        assert d['dang'] == '' and d['nhom_tuoi'] == ''
    assert the['viet_tay']


def test_khong_co_co_thi_hanh_vi_cu(tap, tmp_path):
    """Không bật cờ mà thiếu canh.json thì vẫn lỗi như trước."""
    r = chay(tap, tmp_path / 'v32')
    assert r.returncode != 0


def test_tap_that_rua_xe_chi_kich_ban(tmp_path):
    """Khuôn thật: bản chép các file kịch bản của tap_rua_xe_kb_moi (chỉ đọc nguồn)."""
    import shutil
    N = G / 'tap_rua_xe_kb_moi'
    cac = ['nguon/loi.txt', 'b1/khoa_loi.md', 'b1/kinh_thanh.md', 'giong_ghep/giong.json', 'giong_ghep/ca_bai.mp3',
           'tap/nguon/truyen.json', 'b0/phieu_dau_vao.json', 'tap.json']
    if not all((N / c).exists() for c in cac):
        pytest.skip('thiếu file kịch bản của tap_rua_xe_kb_moi')
    T = tmp_path / 'v42'
    for c in cac:
        (T / c).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(N / c, T / c)
    ra = tmp_path / 'v32'
    r = chay(T, ra, '--chi-kich-ban')
    assert r.returncode == 0, r.stdout + r.stderr
    the = json.loads((ra / 'b1/the.json').read_text(encoding='utf-8'))
    assert 'Gà' in the['dien_vien'] and 'Ông Tưới' in the['dien_vien'] and 'GA' not in the['dien_vien']
    pc = json.loads((ra / 'b1/phan_canh.json').read_text(encoding='utf-8'))
    assert all('ô nơi (the.json noi + phan_canh noi)' in p['viet_tay'] and any(x.startswith('ô giờ') for x in p['viet_tay']) for p in pc)


def test_tu_choi_tap_dich_khong_phai_v32(tap, tmp_path):
    ra = tmp_path / 'v32'
    ghi(ra / 'tap.json', {'so_do': 2})
    r = chay(tap, ra, '--chi-kich-ban')
    assert r.returncode != 0 and 'quy_trinh' in (r.stdout + r.stderr)
