# -*- coding: utf-8 -*-
"""SINH B6+B7 DÙNG CHUNG (V3.2, hội đồng 07/12 N4) — thay bản riêng tập `doan<n>/b6/sinh_b6_d<n>.py`.

  python -I -X utf8 tools/v32/sinh_b6.py --phim <tập hoặc bản chép> --cfg tools/v32/tap/<tập>.json [--chi dope]

Đọc shot_data (đầu ra chon_may) + <đoạn>/b1/{phan_canh, dope_sheet_vfx, bang_duyet_thoai}.json và bản B6 của đoạn trước,
GHÉP đoạn này sau các đoạn trước (y nguyên) → <đoạn>/b6/RX_MayData.luau, ShotList.luau, dope_sheet.json, b7_B7_Shot.luau,
b7_B7_Dope.luau, b7_PhuDe.luau, anh_sang.luau, b7_Show.luau, b7_Camera.luau, RX_May.luau.
--chi dope: chỉ ghi dope_sheet.json + b7_B7_Dope.luau (chuỗi anim/dong_tac/mat của làn nhanh, B7.901: dope theo diễn mới).

Mọi số riêng tập lấy từ dữ liệu hoặc mục `sinh_b6` trong cfg (không ghi cứng):
  thu_muc        đoạn đang sinh, ví dụ "doan4" (số đoạn n lấy từ chữ số cuối)
  doan_truoc     đoạn trước, ví dụ "doan3" (đọc b6/RX_MayData, ShotList, b7_*, anh_sang, RX_May của nó)
  shot_data      mặc định <thu_muc>/b6/shot_data<n>.json
  ten_vai        {"Tôi": "Toi", …} tên vai → mã Roblox
  co             đổi cỡ shot, ví dụ {"can_toan": "trung"}
  may_tay        {id: {p0,p1,n0,n1,fov}} máy chỉnh tay ghi đè solver
  thay_shot      [ {id,cau,t0,t1,co,chinh,az,dist} ] thay/thêm shot (bỏ shot cùng id trong shot_data)
  anh_sang_neo   dòng trong anh_sang.luau của đoạn trước để chèn sau;  anh_sang_vai {vai: "k(…)"}
  ly_do_may      mẫu, mặc định "chon_may: {chinh} az{az} dist{dist}";  tieu_de_dope  dòng đầu b7_B7_Dope.luau
KET đoạn trước = 'het' câu cuối <doan_truoc>/b1/phan_canh.json; KET = 'het' câu cuối <thu_muc>/b1/phan_canh.json (đè được bằng ket_truoc/ket).
"""
import argparse, json, re, shutil, sys
from pathlib import Path

jl = lambda f: json.loads(Path(f).read_text(encoding='utf-8'))
r3 = lambda x: round(float(x), 3)


def lua(o):
    if isinstance(o, dict): return '{' + ','.join('["%s"]=%s' % (k, lua(v)) for k, v in o.items() if v is not None) + '}'
    if isinstance(o, (list, tuple)): return '{' + ','.join(lua(v) for v in o) + '}'
    if isinstance(o, bool): return 'true' if o else 'false'
    if isinstance(o, (int, float)): return repr(round(o, 3)) if isinstance(o, float) else repr(o)
    return json.dumps(o, ensure_ascii=False)


def so_doan(ten):
    m = re.search(r'(\d+)$', ten)
    if not m: sys.exit(f'thu_muc/doan_truoc phải kết thúc bằng số đoạn: {ten}')
    return int(m.group(1))


def phay(x): return repr(float(x)).replace('.', ',')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Sinh B6+B7 dùng chung (đọc mục sinh_b6 trong cfg)')
    ap.add_argument('--phim', required=True); ap.add_argument('--cfg', required=True)
    ap.add_argument('--chi', choices=['dope'], default=None, help='dope: chỉ ghi dope_sheet.json + b7_B7_Dope.luau')
    A = ap.parse_args()
    phim = Path(A.phim).resolve(); C = jl(A.cfg); K = C.get('sinh_b6')
    if not K: sys.exit('cfg thiếu mục "sinh_b6" (xem tools/v32/tap/_mau.json)')
    P3 = phim / K['thu_muc']; P2 = phim / K['doan_truoc']; B = P3 / 'b6'
    n = so_doan(K['thu_muc']); n0 = so_doan(K['doan_truoc'])
    SHOT = jl(phim / K.get('shot_data', f"{K['thu_muc']}/b6/shot_data{n}.json"))
    PC = {int(c['cau']): c for c in jl(P3 / 'b1/phan_canh.json')}
    VFX = jl(P3 / 'b1/dope_sheet_vfx.json')
    BD = {c['cau']: c for c in jl(P3 / 'b1/bang_duyet_thoai.json')['cau']}
    NB = K['ten_vai']; CO = K.get('co', {})
    ket_truoc = K.get('ket_truoc') or jl(P2 / 'b1/phan_canh.json')[-1]['het']
    ket = K.get('ket') or jl(P3 / 'b1/phan_canh.json')[-1]['het']
    for s in SHOT: s['co'] = CO.get(s['co'], s['co'])
    thay = K.get('thay_shot', [])
    ids_thay = {x['id'] for x in thay}
    SHOT = [s for s in SHOT if s['id'] not in ids_thay] + [dict(x) for x in thay]
    SHOT.sort(key=lambda s: s['t0'])
    TAY = K.get('may_tay', {})
    for s in SHOT: s.update(TAY.get(s['id'], {}))

    def keys(s):
        return [{'t': s['t0'], 'p': s['p0'], 'n': s['n0'], 'fov': s['fov'], 'e': 'muot'}, {'t': s['t1'], 'p': s['p1'], 'n': s['n1'], 'fov': s['fov'], 'e': 'muot'}]

    ghi = []
    def w(ten, noi_dung):
        (B / ten).write_text(noi_dung, encoding='utf-8'); ghi.append(ten)

    # dope sheet (phần dùng cho cả --chi dope)
    ly = K.get('ly_do_may', 'chon_may: {chinh} az{az} dist{dist}')
    dope = []
    for s in SHOT:
        c = PC[s['cau']]
        dc = [{'t': r3(sk['t'] - s['t0']), 'vat': sk['vat'], 'lenh': 'DoiTrangThai', 'gia': sk['den']} for sk in c['su_kien'] if s['t0'] <= sk['t'] < s['t1']]
        dc += [{'t': r3(max(0, x['khoa_t'] - s['t0'])), 'vat': x['track'], 'lenh': 'VFX', 'gia': x.get('luong')} for x in VFX if s['t0'] <= x['khoa_t'] < s['t1']]
        td = [{'t': r3(d['t'] - s['t0']), 'chu': d['tu']} for cc in BD.values() for d in cc['do_t'] if s['t0'] <= d['t'] < s['t1']]
        dope.append({'shot': s['id'], 'id': s['id'], 'cau': s['cau'], 'start': s['t0'], 'end': s['t1'], 'dai': r3(s['t1'] - s['t0']), 'preset': 'SÁNG', 'vai': {},
                     'dao_cu': sorted(dc, key=lambda x: x['t']), 'am_thanh': [], 'cat': 'cứng', 'tu_do': td,
                     'ly_do_may': ly.format(chinh=s['chinh'], az=s.get('az'), dist=s.get('dist'))})
    w('dope_sheet.json', json.dumps(dope, ensure_ascii=False, indent=1))
    dj = (P2 / 'b6/b7_B7_Dope.luau').read_text(encoding='utf-8')
    j = json.loads(dj[dj.index('[====[') + 6:dj.rindex(']====]')])
    tieu = K.get('tieu_de_dope', f'-- SINH bởi tools/v32/sinh_b6.py: dope đoạn 1..{n0} y nguyên + đoạn {n}. Không sửa tay.')
    w('b7_B7_Dope.luau', tieu + '\nreturn [====[' + json.dumps(j + dope, ensure_ascii=False, separators=(',', ':')) + ']====]\n')
    if A.chi == 'dope':
        print(f'--chi dope: {len(j) + len(dope)} dope ({len(dope)} shot đoạn {n}) → {", ".join(ghi)}'); return

    d2 = (P2 / 'b6/RX_MayData.luau').read_text(encoding='utf-8'); assert d2.rstrip().endswith('}}')
    moi = lua([{'id': s['id'], 'cau': s['cau'], 't0': s['t0'], 't1': s['t1'], 'co': s['co'], 'chinh': NB[s['chinh']], 'k': keys(s)} for s in SHOT])
    w('RX_MayData.luau', d2.rstrip()[:-1] + ',' + moi[1:] + '\n')
    sl = (P2 / 'b6/ShotList.luau').read_text(encoding='utf-8').rstrip(); assert sl.endswith('}')
    w('ShotList.luau', sl[:-1] + ''.join('\t{["id"]="%s",["cau"]=%d,["t0"]=%s,["t1"]=%s,["co"]="%s"},\n' % (s['id'], s['cau'], s['t0'], s['t1'], s['co']) for s in SHOT) + '}\n')
    s1 = (P2 / 'b6/b7_B7_Shot.luau').read_text(encoding='utf-8').rstrip()
    m0 = len(re.findall(r'\{n=', s1))
    w('b7_B7_Shot.luau', s1[:-1] + ''.join('\t{n=%d, id="%s", cau=%d, t0=%s, t1=%s, start=%s, ["end"]=%s, co="%s", chinh="%s", preset="SANG"},\n' % (
        m0 + i + 1, s['id'], s['cau'], s['t0'], s['t1'], s['t0'], s['t1'], s['co'], NB[s['chinh']]) for i, s in enumerate(SHOT)) + '}\n')
    pd = (P2 / 'b6/b7_PhuDe.luau').read_text(encoding='utf-8').rstrip(); rows = []
    for cau in sorted(BD):
        cum = BD[cau]['cum']
        for i, c in enumerate(cum):
            t1 = cum[i + 1]['t0'] if i + 1 < len(cum) else BD[cau]['t1']
            rows.append('\t{%s, %s, %s, %s},\n' % (c['t0'], t1, json.dumps(c['cum'].replace('*', ''), ensure_ascii=False), 'true' if '*' in c['cum'] else 'false'))
    w('b7_PhuDe.luau', pd[:-1] + ''.join(rows) + '}\n')
    AS = (P2 / 'b6/anh_sang.luau').read_text(encoding='utf-8')
    a = K['anh_sang_neo']; assert a in AS, ('anh_sang_neo không có trong anh_sang.luau đoạn trước', a)
    DK = K['anh_sang_vai']
    w('anh_sang.luau', AS.replace(a, a + ''.join('\t["%s"] = %s,\n' % (s['id'], DK[s['chinh']]) for s in SHOT)))
    for f in ('Show', 'Camera'): shutil.copy(P2 / 'b6' / ('b7_' + f + '.luau'), B / ('b7_' + f + '.luau'))
    ds_truoc = '+'.join(str(i) for i in range(1, n))
    sh = (B / 'b7_Show.luau').read_text(encoding='utf-8')
    sh = sh.replace(f'"PHIM_D{n0}" }}', f'"PHIM_D{n0}", "PHIM_D{n}" }}').replace(f'< {ket_truoc!r}', f'< {ket!r}') \
           .replace(f'đoạn {"+".join(str(i) for i in range(1, n0 + 1))} (KET {phay(ket_truoc)})', f'đoạn {"+".join(str(i) for i in range(1, n + 1))} (KET {phay(ket)})')
    assert f'PHIM_D{n}' in sh and repr(ket) in sh, 'b7_Show.luau đoạn trước không có neo PHIM_D/KET để nối'
    w('b7_Show.luau', sh)
    NL = chr(10)
    ca = (B / 'b7_Camera.luau').read_text(encoding='utf-8').replace(f'workspace:WaitForChild("PHIM_D{n0}")' + NL, f'workspace:WaitForChild("PHIM_D{n0}")' + NL + f'workspace:WaitForChild("PHIM_D{n}")' + NL)
    assert f'PHIM_D{n}' in ca; w('b7_Camera.luau', ca)
    shutil.copy(P2 / 'b6/RX_May.luau', B / 'RX_May.luau'); ghi.append('RX_May.luau')
    print(len(SHOT), f'shot đoạn {n};', len(j) + len(dope), 'dope;', len(rows), f'cụm phụ đề mới · đoạn trước {ds_truoc} KET {ket_truoc} → {ket}')


if __name__ == '__main__':
    main()
