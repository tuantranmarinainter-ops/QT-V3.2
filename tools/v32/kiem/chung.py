"""Phần dùng chung của máy kiểm V3.2 (tools/v32/kiem): đọc tập, ghi kiem_<bước>.json đúng khuôn cổng.
Khuôn cổng (tools/kiem_kich_ban/cong.py, hàm muc): {"sinh_boi": <đường tới script, tính từ thư mục tập>, "muc": [{"ten","do","nguong","dat"}]}
Mục thiếu số đo: do = None, dat = False (cổng tự báo đỏ). Mọi số lấy từ dữ liệu tập, không ghi cứng.
"""
import argparse, json, os, pathlib, re, subprocess, sys, unicodedata

G = pathlib.Path(__file__).resolve().parents[3]


def tap(phim):
    p = pathlib.Path(phim)
    return (p if p.is_absolute() else G / p).resolve()


def J(f, mac=None):
    f = pathlib.Path(f)
    if not f.exists():
        return mac
    try:
        return json.loads(f.read_text(encoding='utf-8-sig'))
    except Exception:
        return mac


def ascii_ten(s):
    """'Bạn gái' -> 'BanGai', 'Tôi' -> 'Toi' (tên khoá trong file đo Studio)."""
    s = unicodedata.normalize('NFD', str(s).replace('đ', 'd').replace('Đ', 'D'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ''.join(w[:1].upper() + w[1:] for w in re.split(r'[^A-Za-z0-9]+', s) if w)


def shot_list(P):
    """[{id, t0, t1, chinh?, co?, preset?}] theo thứ tự phim: b6/shotlist.json > b6/cat_shot.json > b6/dope_sheet.json."""
    for f, a, b in (('b6/shotlist.json', 't0', 't1'), ('b6/cat_shot.json', 't0', 't1'), ('b6/dope_sheet.json', 'start', 'end')):
        d = J(P / f)
        if isinstance(d, dict):
            d = d.get('shot') or d.get('shots') or []
        if isinstance(d, list) and d and all(isinstance(s, dict) and a in s and b in s for s in d):
            return [dict(s, id=str(s.get('id', s.get('shot', i + 1))), t0=float(s[a]), t1=float(s[b])) for i, s in enumerate(d)], f
    return [], None


def cau_list(P):
    """Câu theo thời gian: b1/bang_duyet_thoai.json['cau'] > b1/phan_canh.json (mỗi câu có t0, t1)."""
    d = J(P / 'b1/bang_duyet_thoai.json')
    L = d.get('cau') if isinstance(d, dict) else None
    if not (isinstance(L, list) and L and all('t1' in c for c in L)):
        L = J(P / 'b1/phan_canh.json')
    return [c for c in L if isinstance(c, dict) and 't1' in c] if isinstance(L, list) else []


def thoi_luong(P):
    S, _ = shot_list(P)
    if S:
        return S[-1]['t1']
    C = cau_list(P)
    return max(float(c['t1']) for c in C) if C else None


def ban_thu(P):
    """Bản THỬ (~30 s) hay ĐẦY ĐỦ: tap.json 'ban' nếu có, không thì theo độ dài (< 60 s là THỬ)."""
    t = J(P / 'tap.json', {}) or {}
    if isinstance(t, dict) and str(t.get('ban', '')).upper() in ('THU', 'THỬ', 'DAY_DU', 'ĐẦY ĐỦ'):
        return str(t['ban']).upper() in ('THU', 'THỬ')
    d = thoi_luong(P)
    return d is not None and d < 60


def do_dai_giay(f):
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                           capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip())
    except Exception:
        return None


def tim_giong(P):
    """File giọng của tập: b9/giong*.*, b0/dau_vao/giong*.*, giong_ghep/*.mp3|wav. Nhiều file khác nhau thì None (không đoán)."""
    for mau in ('b9/giong*.mp3', 'b9/giong*.wav', 'b0/dau_vao/giong*.mp3', 'b0/dau_vao/giong*.wav', 'b0/dau_vao/ca_bai*.mp3', 'giong_ghep/*.mp3', 'giong_ghep/*.wav'):
        L = sorted(x for x in P.glob(mau) if not re.search(r'\.(truoc|bak)|cu_', x.name))
        if len(L) == 1:
            return L[0]
        if len(L) > 1:
            return None
    return None


class May:
    """Gom mục rồi ghi ra <tập>/<b>/kiem_<b>.json (hoặc --ra <thư mục>)."""

    def __init__(self, buoc, mo_ta):
        ap = argparse.ArgumentParser(description=mo_ta)
        ap.add_argument('--phim', required=True, help='thư mục tập (tương đối từ gốc dự án hoặc tuyệt đối)')
        ap.add_argument('--ra', help='thư mục ghi kiem_<b>.json thay cho <tập>/<b>/ (chạy thử trên tập cũ, chỉ đọc tập)')
        self.A = ap.parse_args()
        self.P = tap(self.A.phim)
        if not self.P.is_dir():
            sys.exit(f'không có thư mục tập {self.P}')
        self.b = buoc.lower()
        self.M, self.nguon = [], {}

    def J(self, rel, mac=None):
        f = self.P / rel
        if f.exists():
            self.nguon[rel] = 'có'
        return J(f, mac)

    def muc(self, ten, do, nguong, dat, thieu=None):
        m = {'ten': ten, 'do': do, 'nguong': nguong, 'dat': bool(dat) and do is not None}
        if thieu:
            m['thieu'] = thieu
        self.M.append(m)

    def thieu(self, ten, nguong, tep, ai):
        """Mục chưa có số đo: ghi rõ tệp nào, ai (Luau/tool nào) xuất."""
        self.muc(ten, None, nguong, False, f'thiếu {tep} (xuất bằng {ai})')

    def ghi(self, script):
        d = (pathlib.Path(self.A.ra) if self.A.ra else self.P / self.b)
        d.mkdir(parents=True, exist_ok=True)
        try:
            sb = os.path.relpath(script, self.P).replace('\\', '/')
        except ValueError:
            sb = pathlib.Path(script).as_posix()
        f = d / f'kiem_{self.b}.json'
        f.write_text(json.dumps({'sinh_boi': sb, 'muc': self.M, 'nguon_do': self.nguon}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        do = [m for m in self.M if not m['dat']]
        for m in self.M:
            print('OK ' if m['dat'] else 'ĐỎ ', m['ten'], '|', str(m['do'])[:120], '|', m['nguong'], ('| ' + m['thieu']) if m.get('thieu') else '')
        print(f'{f}: {len(self.M) - len(do)}/{len(self.M)} đạt')
        return 1 if do else 0
