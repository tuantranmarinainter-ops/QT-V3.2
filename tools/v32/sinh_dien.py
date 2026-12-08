# -*- coding: utf-8 -*-
"""SINH DIỄN B5 DÙNG CHUNG cho đoạn nối tiếp (V3.2, hội đồng 07/12 N4) — thay bản riêng `doan<n>/b5/sinh_dien.py`.

  python -I -X utf8 tools/v32/sinh_dien.py --phim <tập hoặc bản chép> --cfg tools/v32/tap/<tập>.json

Cách làm như bản riêng: chạy bộ sinh gốc của tập (`goc`, thường b5/sinh_dien.py đoạn 1) trên <thu_muc>/b1/phan_canh.json với
các chỗ vá chuỗi trong cfg (đổi hằng số), lấy phần diễn của đoạn, đệm tay vai phụ, chạy tệp vá nối cảnh (`va`), rồi ghi
<ra> (RX_DienData<n>.luau) + <specs> (thu_vai_specs<n>.json).

Số riêng lấy từ dữ liệu, không ghi cứng:
  T_VAO = 'het' câu cuối <doan_truoc>/b1/phan_canh.json (giờ vào đoạn) · KET = 'het' câu cuối <thu_muc>/b1/phan_canh.json
  câu đầu/cuối = 'cau' đầu/cuối phan_canh của đoạn.  Đè được bằng t_vao / ket trong cfg.
Mục `sinh_dien` trong cfg:
  thu_muc, doan_truoc, goc ("b5/sinh_dien.py"), tag ("d4"), vai [mã vai theo thứ tự ghi],
  sua  [[chuỗi cũ, chuỗi mới], …] vá bộ sinh gốc; trong chuỗi mới, "{T_VAO}" và "{KET}" được thay bằng số đo từ dữ liệu,
  dem_tay {vai: {"tay": {"P": [...], "T": [...]}, "mat": "…"}} đệm tay/mặt cho nhịp 'đệm' của vai phụ,
  va  tệp vá nối cảnh exec sau khi sinh (biến có sẵn: D4, P1, OUT, T_VAO, KET4, vai, n4, json, math, pathlib, sys),
  ra, specs, tieu_de (mẫu dòng đầu: {thu_muc} {cau0} {cau1} {t_vao} {ket} {n0}).
"""
import argparse, json, math, pathlib, re, sys, time
from pathlib import Path


def phay(x): return repr(float(x)).replace('.', ',')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Sinh diễn B5 dùng chung (đọc mục sinh_dien trong cfg)')
    ap.add_argument('--phim', required=True); ap.add_argument('--cfg', required=True)
    A = ap.parse_args()
    T0 = time.perf_counter()
    phim = Path(A.phim).resolve(); C = json.loads(Path(A.cfg).read_text(encoding='utf-8')); K = C.get('sinh_dien')
    if not K: sys.exit('cfg thiếu mục "sinh_dien" (xem tools/v32/tap/_mau.json)')
    D4 = phim / K['thu_muc']; P1 = phim; OUT = D4 / 'b5'; tag = K.get('tag', 'dn')
    pc = json.loads((D4 / 'b1/phan_canh.json').read_text(encoding='utf-8'))
    T_VAO = K.get('t_vao') or json.loads((phim / K['doan_truoc'] / 'b1/phan_canh.json').read_text(encoding='utf-8'))[-1]['het']
    KET4 = K.get('ket') or pc[-1]['het']
    SRC = (phim / K.get('goc', 'b5/sinh_dien.py')).read_text(encoding='utf-8')
    sua = [(a, b.replace('{T_VAO}', repr(T_VAO)).replace('{KET}', repr(KET4))) for a, b in K['sua']]
    s = SRC
    for a, b in sua:
        assert a in s, ('chỗ vá không có trong bộ sinh gốc', a)
        s = s.replace(a, b)
    s = s.replace("B5 = P / 'b5'", f"B5 = pathlib.Path(r'{OUT}'); B5_TAG = '{tag}_'")
    s = s.replace("(B5 / 'RX_DienData.luau')", "(B5 / (B5_TAG + 'RX_DienData.luau'))").replace("(B5 / 'thu_vai_specs.json')", "(B5 / (B5_TAG + 'thu_vai_specs.json'))").replace("(B5 / 'thu_vai_specs.lua')", "(B5 / (B5_TAG + 'thu_vai_specs.lua'))")
    n4 = {'__file__': str(D4 / 'b5/sinh_dien.py'), '__name__': 'sinh_dien_chay', 'pathlib': pathlib}
    sys.modules.pop('du_lieu', None)
    sys.argv = ['sinh_dien.py']
    exec(compile(s, f'sinh_dien[{tag}]', 'exec'), n4)
    Dd = n4['D']
    vai = {}
    for t in K['vai']:
        b = Dd[t]
        assert b['nhip'][0]['t0'] >= T_VAO - 1e-9, (t, b['nhip'][0]['t0'])
        vai[t] = {'nhip': b['nhip'], 'di': b['di'], 'cau': b['cau'], 'dau_xz': b['dau_xz']}
    for t, o in K.get('dem_tay', {}).items():
        for e in vai[t]['nhip']:
            if e['vai'] == 'đệm':
                e['tay'] = {'P': list(o['tay']['P']), 'T': list(o['tay']['T'])}
                e['da'] = n4['dau'](o['mat'], 1)
    for t in vai:
        vai[t]['nhip'][-1]['t1'] = KET4
    if K.get('va'):  # vá nối cảnh của tập (đọc đoạn trước), cùng biến như bản riêng
        ns = {'D4': D4, 'P1': P1, 'OUT': OUT, 'T_VAO': T_VAO, 'KET4': KET4, 'vai': vai, 'n4': n4, 'Dd': Dd,
              'json': json, 'math': math, 'pathlib': pathlib, 'sys': sys, '__name__': 'va_noi_canh'}
        exec(compile((phim / K['va']).read_text(encoding='utf-8'), str(phim / K['va']), 'exec'), ns)
    NOI4 = [x for x in n4['NOI'] if T_VAO - 1e-9 <= x[0] < KET4 + 1e-9]
    diem = {k: v for k, v in n4['diem'].items()}
    cau = [[c['cau'], T_VAO if i == 0 else pc[i - 1]['het'], c['het']] for i, c in enumerate(pc)]
    ca = {'VAI': vai, 'DIEM': diem, 'DICH': n4['DICH'], 'NOI': NOI4, 'KET': KET4, 'TEN': n4['TEN'], 'CAU': cau}
    n = int(re.search(r'(\d+)$', K['thu_muc']).group(1)); n0 = int(re.search(r'(\d+)$', K['doan_truoc']).group(1))
    tieu = K.get('tieu_de', '-- SINH TỰ ĐỘNG bởi tools/v32/sinh_dien.py từ {thu_muc}/b1/phan_canh.json (câu {cau0}–{cau1}, {t_vao} → {ket}). Ghép sau RX_DienData{n0} trong RX_DienData.luau. Không sửa tay.')
    tieu = tieu.format(thu_muc=K['thu_muc'], cau0=pc[0]['cau'], cau1=pc[-1]['cau'], t_vao=phay(T_VAO), ket=phay(KET4), n0=n0)
    ra = phim / K.get('ra', f"{K['thu_muc']}/b5/RX_DienData{n}.luau")
    ra.write_text(tieu + '\nreturn ' + n4['lua'](ca) + '\n', encoding='utf-8')
    specs = json.loads((OUT / f'{tag}_thu_vai_specs.json').read_text(encoding='utf-8'))
    (phim / K.get('specs', f"{K['thu_muc']}/b5/thu_vai_specs{n}.json")).write_text(json.dumps(specs, ensure_ascii=False, indent=1), encoding='utf-8')
    for f in (f'{tag}_thu_vai_specs.json', f'{tag}_thu_vai_specs.lua', f'{tag}_RX_DienData.luau'):
        (OUT / f).unlink(missing_ok=True)
    print(f'RX_DienData{n}:', {t: len(o['nhip']) for t, o in vai.items()}, 'di', {t: len(o['di']) for t, o in vai.items()}, 'NOI', len(NOI4),
          f'· {T_VAO} → {KET4} · {round(time.perf_counter() - T0, 2)} s')


if __name__ == '__main__':
    main()
