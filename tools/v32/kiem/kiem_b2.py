"""Máy kiểm Bước 2 (khối xám) dùng chung V3.2 -> <tập>/b2/kiem_b2.json (khuôn cổng).
  python -I -X utf8 tools/v32/kiem/kiem_b2.py --phim <tập> [--ra <thư mục tạm>]
Đọc dữ liệu tập: b2/khoi_xam.json (khoi: [ten, nhom, loai nen|cung|xa|nguoi, x0,x1,y0,y1,z0,z1, ...]; moc; may; truc_pho_do),
  b1/the.json (moc, noi), b1/phan_canh.json (câu: vai moc_dau/moc_cuoi/di{tu,den}, nhịp).
Số đo Studio (do_chong.luau): b2/do/do_chong.json, b2/do/do_xuyen.json, b2/do/do_vung.json (tập cũ: b2/do_studio.json['vung']).
Ngưỡng: prompt V3.2 Bước 2 (trục phố lệch 30–60°, số bối cảnh THỬ 3–4 / ĐẦY ĐỦ 6–7), UPDATE_BETA1 B2.901 (người ≥ 3 stud trừ ôm/dìu,
  đường không cắt vật), B2.902 (xuyên vật lần đầu), LUẬT GHI THÊM 29/11 ý 1 (mảng chồng cuối B2: 0 cặp), luật dự án (không đụng quanh (0,0,0), x 300..1030).
"""
import itertools, math, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung, do_chong

DEM = 1.0      # đệm thân khi xét đường đi cắt vật (stud), như bản tập Rửa xe
CACH = 3.0     # B2.901
NGOAI_LE = re.compile(r'(?<!\w)(ôm|dìu)(?!\w)', re.I)


def khoi_list(kx):
    R = []
    for k in kx.get('khoi') or []:
        if isinstance(k, (list, tuple)) and len(k) >= 9:
            R.append(dict(ten=k[0], nhom=k[1], loai=k[2], hop=[float(x) for x in k[3:9]]))
        elif isinstance(k, dict) and 'hop' in k:
            R.append(dict(ten=k.get('ten'), nhom=k.get('nhom'), loai=k.get('loai'), hop=[float(x) for x in k['hop']]))
    return R


def main():
    M = chung.May('b2', __doc__)
    P = M.P
    kx = M.J('b2/khoi_xam.json', {}) or {}
    the = M.J('b1/the.json', {}) or {}
    PC = M.J('b1/phan_canh.json', []) or []
    K = khoi_list(kx)
    moc = {}
    for k, v in (the.get('moc') or {}).items():
        xz = v.get('xz') if isinstance(v, dict) else v
        if isinstance(xz, (list, tuple)) and len(xz) >= 2:
            moc[k] = (float(xz[0]), float(xz[-1]))
    for k, v in (kx.get('moc') or {}).items():
        if isinstance(v, (list, tuple)) and len(v) >= 2:
            moc[k] = (float(v[0]), float(v[-1]))

    if not K:
        M.thieu('khối xám có dữ liệu (b2/khoi_xam.json, khoi)', '> 0 khối', 'b2/khoi_xam.json', 'agent B2 (đo lại bằng Luau dựng/đo khối của tập)')
    else:
        M.muc('số khối xám', len(K), '> 0', True)

    # mốc của phân cảnh
    dung = set()
    for c in PC:
        for v in c.get('vai', []):
            d = v.get('di') if isinstance(v.get('di'), dict) else {}
            dung |= {m for m in (v.get('moc_dau'), v.get('moc_cuoi'), d.get('tu'), d.get('den')) if m}
    dung = sorted(dung)
    thieu_moc = [m for m in dung if m not in moc]
    M.muc('mốc phân cảnh có toạ độ (moc_dau, moc_cuoi, đường đi mọi vai mọi câu)', thieu_moc if PC else None, '[]', PC and not thieu_moc)

    # B2.901 người cách ≥ 3 stud
    gan, xau = None, []
    for c in PC:
        chu = ' '.join(str(b.get(k, '')) for v in c.get('vai', []) for b in v.get('nhip', []) for k in ('tay', 'than', 'chu')) + ' ' + str(c.get('loi', ''))
        mien = bool(NGOAI_LE.search(chu))
        for khoa in ('moc_dau', 'moc_cuoi'):
            o = [(v['vai'], moc[v[khoa]]) for v in c.get('vai', []) if v.get(khoa) in moc]
            for (a, pa), (b, pb) in itertools.combinations(o, 2):
                if a == b:
                    continue
                d = math.dist(pa, pb)
                if not mien:
                    gan = d if gan is None else min(gan, d)
                    if d < CACH:
                        xau.append(f"câu {c.get('cau')} {khoa}: {a}–{b} {d:.2f}")
    M.muc('B2.901 người cách người nhỏ nhất (đầu/cuối câu, trừ câu ôm/dìu), stud', None if gan is None else {'min': round(gan, 2), 'duoi_3': xau[:10]},
          f'>= {CACH}', gan is not None and not xau)

    # B2.901 đường đi không cắt vật cứng
    cung = [k for k in K if str(k['loai']).lower() == 'cung']
    def cat(p, q, h):
        x0, x1, _, _, z0, z1 = h
        x0, x1, z0, z1 = x0 - DEM, x1 + DEM, z0 - DEM, z1 + DEM
        for i in range(41):
            t = i / 40
            x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            if x0 < x < x1 and z0 < z < z1:
                return True
        return False
    luot, cat_ds = 0, []
    for c in PC:
        for v in c.get('vai', []):
            d = v.get('di')
            if isinstance(d, dict) and d.get('tu') in moc and d.get('den') in moc:
                luot += 1
                for k in cung:
                    if cat(moc[d['tu']], moc[d['den']], k['hop']):
                        cat_ds.append(f"câu {c.get('cau')} {v['vai']} {d['tu']}→{d['den']} × {k['ten']}")
    M.muc(f'B2.901 lượt đi cắt khối cứng (đệm thân {DEM} stud)', {'so_luot': luot, 'cat': cat_ds[:10]} if K else None, '0 cắt', K and not cat_ds)

    # khối cứng chồng thể tích
    ch = []
    for a, b in itertools.combinations(cung, 2):
        ov = [min(a['hop'][i + 1], b['hop'][i + 1]) - max(a['hop'][i], b['hop'][i]) for i in (0, 2, 4)]
        if all(o > .01 for o in ov):
            ch.append(f"{a['ten']}×{b['ten']} {ov[0] * ov[1] * ov[2]:.2f}")
    M.muc('khối cứng chồng thể tích (hộp trục)', ch[:10] if K else None, '[]', K and not ch)

    # máy đánh dấu
    may = [m for m in kx.get('may') or [] if isinstance(m, dict) and m.get('p')]
    trong, sat = [], []
    for m in may:
        p = m['p']
        for k in cung:
            h = k['hop']
            if h[0] < p[0] < h[1] and h[2] < p[1] < h[3] and h[4] < p[2] < h[5]:
                trong.append(f"máy {m.get('id')} trong {k['ten']}")
        # mốc có người trong lúc máy dùng (câu chồng khung giờ máy); máy/câu không ghi giờ thì xét mọi mốc đang dùng
        co_gio = 't0' in m and 't1' in m
        mm = {x for c in PC if not co_gio or 't0' not in c or (c['t0'] < m['t1'] and c['t1'] > m['t0'])
              for v in c.get('vai', []) for x in (v.get('moc_dau'), v.get('moc_cuoi'))} if PC else set(moc)
        for n in sorted(mm & set(moc)):
            if math.dist((p[0], p[2]), moc[n]) < 1:
                sat.append(f"máy {m.get('id')} sát mốc {n}")
    M.muc('điểm máy đánh dấu: số máy; máy trong khối cứng; máy sát mốc người < 1 stud', {'so_may': len(may), 'trong': trong[:5], 'sat': sat[:5]} if kx else None,
          '>= 1 máy, 0 trong khối, 0 sát', may and not trong and not sat)

    # hướng trục phố
    tp = kx.get('truc_pho_do', the.get('truc_pho_do'))
    if tp is None:
        M.thieu('hướng trục phố chính lệch trục X (độ)', '30–60', 'khoá "truc_pho_do" trong b2/khoi_xam.json', 'agent B2 ghi góc khi dựng (đo hướng dãy nhà trong Studio)')
    else:
        a = abs(float(tp)) % 180
        a = min(a, 180 - a)
        M.muc('hướng trục phố chính lệch trục X (độ)', round(a, 1), '30–60', 30 <= a <= 60)

    # số bối cảnh
    noi = the.get('noi') if isinstance(the.get('noi'), dict) else None
    so = len(noi) if noi else len({c.get('noi') for c in PC if c.get('noi')}) or None
    thu = chung.ban_thu(P)
    M.muc(f"số bối cảnh ({'THỬ' if thu else 'ĐẦY ĐỦ'})", so, '3–4' if thu else '6–7', so is not None and ((3 <= so <= 4) if thu else (6 <= so <= 7)))

    # đo Studio
    do, loi = do_chong.chong(P, 'b2')
    M.muc('LUẬT 29/11 ý 1: mảng chồng cuối B2 (cặp mặt cùng phẳng chồng ≥ 0,25 stud², trùng tên trùng chỗ)', do, '0 cặp, 0 trùng', do and not loi,
          None if do else loi[0])
    do, loi = do_chong.xuyen(P, 'b2')
    M.muc('B2.902 xuyên vật lần đầu (bộ phận diễn viên sâu > 0,25 stud vào vật)', do, '0 cặp', do and not loi, None if do else loi[0])
    do, loi = do_chong.vung(P, 'b2')
    if do is None:
        cu = (M.J('b2/do_studio.json', {}) or {}).get('vung')
        if isinstance(cu, dict):
            do = {'trong': {'quanh_0_0_0': len(cu.get('vat_quanh_goc') or []), 'x_300_1030': len(cu.get('vat_x300_1030') or [])}, 'tong': cu.get('tong'), 'nguon': 'b2/do_studio.json (tập cũ)'}
            loi = [] if not any(do['trong'].values()) else ['có vật trong vùng cấm']
    M.muc('luật dự án: không có part quanh (0,0,0) |x|,|z| <= 300 và x 300..1030', do, '0 part', do and not loi, None if do else loi[0])
    return M.ghi(__file__)


if __name__ == '__main__':
    sys.exit(main())
