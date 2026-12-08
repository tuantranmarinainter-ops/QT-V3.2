"""Đọc kết quả do_chong.luau ra lỗi NẶNG (mảng chồng B3.902/B8.901, xuyên vật B2.902/B8.901, vùng cấm).
  python -I -X utf8 tools/v32/kiem/do_chong.py --phim <tập> --buoc b3|b8|b2 [--ra <thư mục>]
Đọc <tập>/<bước>/do/do_chong.json (+ do_xuyen.json, do_vung.json nếu có). Mã thoát 1 khi còn lỗi nặng hoặc thiếu tệp đo.
Mảng chồng luôn NẶNG (LUẬT GHI THÊM 29/11 ý 1): 0 cặp mới đạt, không xếp nhẹ.
"""
import argparse, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung

LUAU = 'tools/v32/kiem/do_chong.luau'
MA = {'b2': ('LUẬT 29/11 ý 1 (cuối B2)', 'B2.902'), 'b3': ('B3.902', None), 'b5': (None, 'B5.905'), 'b8': ('B8.901', 'B8.901')}


def _doc(f):
    d = chung.J(f)
    if isinstance(d, str):  # lưu nguyên chuỗi JSON trả về từ Studio
        try: d = json.loads(d)
        except Exception: d = None
    return d


def chong(P, buoc, ten='do_chong.json'):
    """(do, loi_nang) cho mảng chồng; do=None khi thiếu tệp."""
    d = _doc(P / buoc / 'do' / ten)
    if not isinstance(d, dict) or d.get('kieu') != 'chong':
        return None, [f'thiếu {buoc}/do/{ten} (xuất bằng {LUAU}, kieu="chong")']
    cap, trung = d.get('cap') or [], d.get('trung') or []
    loi = [f"NẶNG {MA.get(buoc, ('?',))[0]}: mảng chồng {c['a']} ↔ {c['b']} ({c['s']} stud², cách {c['d']}) tại {c.get('c')}" for c in cap]
    loi += [f"NẶNG {MA.get(buoc, ('?',))[0]}: trùng tên trùng chỗ {t['a']} ↔ {t['b']}" for t in trung]
    return {'cap': len(cap), 'trung': len(trung), 'so_part': d.get('so_part'), 'luc': d.get('luc')}, loi


def xuyen(P, buoc, ten='do_xuyen.json'):
    d = _doc(P / buoc / 'do' / ten)
    if not isinstance(d, dict) or d.get('kieu') != 'xuyen':
        return None, [f'thiếu {buoc}/do/{ten} (xuất bằng {LUAU}, kieu="xuyen")']
    X = d.get('xuyen') or {}
    if isinstance(X, list):
        X = {}
    loi = [f"NẶNG {MA.get(buoc, (None, '?'))[1]}: xuyên vật {k} sâu {v.get('sau')} stud, {v.get('n')} mốc, {v.get('t0')}..{v.get('t1')} s" for k, v in X.items()]
    return {'cap': len(X), 'so_moc': d.get('so_moc'), 'sau_nguong': (d.get('cfg') or {}).get('sau')}, loi


def vung(P, buoc, ten='do_vung.json'):
    d = _doc(P / buoc / 'do' / ten)
    if not isinstance(d, dict) or d.get('kieu') != 'vung':
        return None, [f'thiếu {buoc}/do/{ten} (xuất bằng {LUAU}, kieu="vung")']
    V = d.get('vung') or {}
    tr = V.get('trong') or {}
    if isinstance(tr, list):
        tr = {}
    return {'trong': {k: len(v) for k, v in tr.items()}, 'tong': V.get('tong')}, [f'NẶNG luật dự án: {len(v)} part trong vùng cấm {k}, ví dụ {v[:3]}' for k, v in tr.items() if v]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True); ap.add_argument('--buoc', required=True, choices=['b2', 'b3', 'b5', 'b8'])
    ap.add_argument('--ra')
    A = ap.parse_args()
    P = chung.tap(A.phim)
    kq, loi = {}, []
    for ten, f in (('chong', chong), ('xuyen', xuyen), ('vung', vung)):
        do, l = f(P, A.buoc)
        if do is None and ten != 'chong' and not (P / A.buoc / 'do' / f'do_{ten}.json').exists():
            continue  # tệp phụ không bắt buộc ở lệnh này
        kq[ten] = do; loi += l
    for x in loi:
        print(x)
    print(json.dumps(kq, ensure_ascii=False))
    if A.ra:
        o = pathlib.Path(A.ra); o.mkdir(parents=True, exist_ok=True)
        (o / f'chong_{A.buoc}.json').write_text(json.dumps({'do': kq, 'loi_nang': loi}, ensure_ascii=False, indent=1), encoding='utf-8')
    return 1 if loi else 0


if __name__ == '__main__':
    sys.exit(main())
