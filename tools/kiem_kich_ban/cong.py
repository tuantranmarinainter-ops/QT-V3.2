"""Cổng thứ tự V3.2 (chốt 29/11): bước sau không chạy khi bước trước chưa có kết quả máy 0 LOI.
  python -I -X utf8 tools/kiem_kich_ban/cong.py <phim> chot B1   chạy máy chấm của bước, xanh thì ghi logs/cong.json
  ... vao B2      mã thoát 1 nếu bước trước chưa xanh, hoặc file của nó đã đổi sau khi xanh
  ... xem
Mỗi bước tối đa 3 vòng đỏ (file đổi mới tính vòng mới); hết 3 vòng: mã thoát 3 = DỪNG báo người dùng. Không có "ghi nợ".
"""
import hashlib, json, pathlib, subprocess, sys, time

G = pathlib.Path(__file__).resolve().parents[2]
TT = ['B0', 'B1', 'B2', 'B5', 'B6', 'KM', 'B3', 'B7', 'B4', 'B8', 'B9']
VAO = {
    'B0': ['b0/nang_luc_dien.md', 'b0/kho_dong_tac.json'],
    'B1': ['b1/phan_canh.json', 'b1/bang_duyet_thoai.json', 'b1/the.json', 'b1/kiem_ke.json', 'chot_truoc_dung.md'],
    'B2': ['b2/khoi_xam.json'],
    'B5': ['b5/thu_vai.md'],
    'B6': ['b6/dope_sheet.json', 'b6/layout.json', 'b6/shotlist.json'],
    'KM': ['km/video_nhap.mp4'],
    'B3': ['b3/ket_qua_b3.md'],
    'B7': ['b7/do_chay.json'],
    'B4': ['b4/ket_qua_b4.md'],
    'B8': ['b8/ket_qua_b8.md'],
    'B9': ['b9/phim_final_b9.mp4'],
}
KD = 'tools/kiem_kich_ban/'
MAY = {
    'B1': [[KD + 'kiem_b1.py', '--phim'], [KD + 'kiem_dien.py', '--buoc', 'b1', '--phim']],
    'B5': [[KD + 'kiem_b5.py', '--phim']],
    'B6': [[KD + 'kiem_kich_ban.py', '--phim'], [KD + 'kiem_dien.py', '--buoc', 'b6', '--phim']],
    'B7': [[KD + 'kiem_dien.py', '--buoc', 'b7', '--phim']],
}


def bam(P, b):
    return {f: hashlib.sha1((P / f).read_bytes()).hexdigest()[:12] if (P / f).exists() else None for f in VAO[b]}


def muc(P, b):
    """<b>/kiem_<b>.json do script sinh: {"sinh_boi": file, "muc":[{"ten","do","nguong","dat"}]}"""
    f = P / b.lower() / f'kiem_{b.lower()}.json'
    if not f.exists():
        return [f'thiếu {f.relative_to(P)}']
    d = json.loads(f.read_text(encoding='utf-8'))
    L = [] if d.get('sinh_boi') and (P / d['sinh_boi']).exists() else ['sinh_boi không trỏ tới script có thật']
    if not d.get('muc'):
        L.append('không có mục nào')
    for m in d.get('muc', []):
        if m.get('dat') is not True or m.get('do') is None or m.get('nguong') is None:
            L.append(f'{m.get("ten")}: đo {m.get("do")}, ngưỡng {m.get("nguong")}')
    return L


def vao(P, S, b):
    L = []
    for t in TT[:TT.index(b)]:
        k = S.get(t)
        if not k or not k.get('xanh'):
            L.append(f'{t} chưa xanh')
        elif k['bam'] != bam(P, t):
            L.append(f'{t} đã đổi file sau khi xanh: chốt lại {t} rồi sinh lại các bước dưới')
    return L


def chot(P, S, b):
    L = vao(P, S, b)
    if L:
        return 1, L
    h = bam(P, b)
    L = [f'thiếu {f}' for f, v in h.items() if v is None]
    if not L:
        for c in MAY.get(b, []):
            r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(G / c[0]), *c[1:], str(P)],
                               capture_output=True, text=True, encoding='utf-8', cwd=G)
            if r.returncode:
                L.append(f'{c[0]}: ' + (r.stdout + r.stderr).strip()[-2500:])
        if b not in MAY or b in ('B6', 'B7'):
            L += muc(P, b)
    k = S.setdefault(b, {'vong_do': []})
    if not L:
        for t in TT[TT.index(b) + 1:]:
            if t in S and k.get('bam') != h:
                S[t]['xanh'] = False
        k.update(xanh=True, bam=h, luc=time.strftime('%Y-%m-%d %H:%M:%S'))
        return 0, []
    k['xanh'] = False
    kb = json.dumps([h, sorted(L)])
    if kb not in k['vong_do']:
        k['vong_do'].append(kb)
    n = len(k['vong_do'])
    return (3 if n >= 4 else 1), L + [f'vòng đỏ {n}/3' + (': DỪNG, báo người dùng' if n >= 4 else '')]


def main():
    P = pathlib.Path(sys.argv[1])
    P = P if P.is_absolute() else G / P
    f = P / 'logs/cong.json'
    S = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    if sys.argv[2] == 'xem':
        for b in TT:
            print(b, 'XANH' if S.get(b, {}).get('xanh') else 'chưa', len(S.get(b, {}).get('vong_do', [])), 'vòng đỏ')
        return 0
    b = sys.argv[3].upper()
    if sys.argv[2] == 'chot':
        m, L = chot(P, S, b)
    else:
        L = vao(P, S, b)
        m = 1 if L else 0
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
    print(b, 'XANH' if m == 0 else 'ĐỎ')
    for x in L:
        print(' -', x)
    return m


if __name__ == '__main__':
    sys.exit(main())
