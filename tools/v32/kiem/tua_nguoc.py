"""Cổng tất định L6 (B7.902): so trạng thái tua XUÔI ↔ tua NGƯỢC (cùng lần Play) và Play lần 1 ↔ lần 2, 20 mốc rải cả phim.
  python -I -X utf8 tools/v32/kiem/tua_nguoc.py --phim <tập> [--lan1 f] [--lan2 f] [--ra <thư mục>]
Đọc <tập>/b7/do/tua_lan1.json, tua_lan2.json (tools/v32/kiem/tua_nguoc.luau xuất). Ghi <tập>/b7/tat_dinh.json (hoặc --ra):
  {"giong", "moc", "so_moc", "so_so", "max_lech", "lech" (20 dòng đầu), "lan2"}. Mã thoát 1 khi lệch, thiếu lần hai hoặc < 20 mốc.
Ngưỡng: L6 "so 20 mốc ... lệch thì chưa quay"; số đã làm tròn 0,001 ở Luau nên lệch > 0,0015 là lệch thật.
"""
import argparse, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung

SAI = 0.0015
SO_MOC = 20


def so(a, b, nhan, L, dem):
    for t in sorted(set(a) | set(b), key=float):
        A, B = a.get(t) or {}, b.get(t) or {}
        for k in sorted(set(A) | set(B)):
            x, y = A.get(k), B.get(k)
            if isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
                for u, v in zip(x, y):
                    dem[0] += 1
                    if isinstance(u, (int, float)) and isinstance(v, (int, float)):
                        d = abs(u - v)
                        dem[1] = max(dem[1], d)
                        if d > SAI:
                            L.append(f'{nhan} t={t} {k}: lệch {d:.4f}'); break
                    elif u != v:
                        dem[1] = max(dem[1], 1); L.append(f'{nhan} t={t} {k}: {u} ≠ {v}'); break
            else:
                dem[0] += 1
                if x != y:
                    dem[1] = max(dem[1], 1)
                    L.append(f'{nhan} t={t} {k}: ' + ('thiếu ở một bên' if x is None or y is None else f'{str(x)[:30]} ≠ {str(y)[:30]}'))


def danh_gia(l1, l2):
    L, dem = [], [0, 0.0]
    so(l1.get('xuoi', {}), l1.get('nguoc', {}), 'lần1 xuôi↔ngược', L, dem)
    if l2:
        so(l2.get('xuoi', {}), l2.get('nguoc', {}), 'lần2 xuôi↔ngược', L, dem)
        so(l1.get('xuoi', {}), l2.get('xuoi', {}), 'lần1↔lần2', L, dem)
    moc = l1.get('moc') or [float(x) for x in l1.get('xuoi', {})]
    ok = not L and len(moc) >= SO_MOC and bool(l2)
    return {'giong': ok, 'moc': moc, 'so_moc': len(moc), 'so_so': dem[0], 'max_lech': round(dem[1], 4), 'lech': L[:20], 'so_lech': len(L), 'lan2': bool(l2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True); ap.add_argument('--lan1'); ap.add_argument('--lan2'); ap.add_argument('--ra')
    A = ap.parse_args()
    P = chung.tap(A.phim)
    def doc(f):
        d = chung.J(f)
        return json.loads(d) if isinstance(d, str) else d
    l1 = doc(A.lan1 or P / 'b7/do/tua_lan1.json')
    l2 = doc(A.lan2 or P / 'b7/do/tua_lan2.json')
    if not isinstance(l1, dict):
        print('thiếu b7/do/tua_lan1.json (xuất bằng tools/v32/kiem/tua_nguoc.luau trong Play)'); return 1
    kq = danh_gia(l1, l2 if isinstance(l2, dict) else None)
    o = pathlib.Path(A.ra) if A.ra else P / 'b7'
    o.mkdir(parents=True, exist_ok=True)
    (o / 'tat_dinh.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"tất định: {'GIỐNG' if kq['giong'] else 'LỆCH'} · {kq['so_moc']} mốc · {kq['so_so']} số · lệch lớn nhất {kq['max_lech']} · lần hai: {kq['lan2']}")
    for x in kq['lech']:
        print(' -', x)
    return 0 if kq['giong'] else 1


if __name__ == '__main__':
    sys.exit(main())
