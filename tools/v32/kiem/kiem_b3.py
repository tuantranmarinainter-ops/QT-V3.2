"""Máy kiểm Bước 3 (thế giới) dùng chung V3.2 -> <tập>/b3/kiem_b3.json (khuôn cổng).
  python -I -X utf8 tools/v32/kiem/kiem_b3.py --phim <tập> [--ra <thư mục tạm>]
Số đo Studio: b3/do/do_b3.json (tools/v32/kiem/do_b3.luau; tập cũ: b3/do_sau.json cùng khuôn khoá),
  b3/do/do_chong_truoc.json + b3/do/do_chong.json (tools/v32/kiem/do_chong.luau kieu="chong").
Dữ liệu tập: b2/khoi_xam.json (khối xám phải giữ chỗ), km/video_nhap.mp4 (B3 làm sau KM), độ dài phim (bản THỬ/ĐẦY ĐỦ).
Ngưỡng: bảng tự chấm Bước 3 của prompt V3.2 + UPDATE_BETA1 B3.901, B3.902. Dòng Phong cách, Ảnh trong khung: người soát (không có máy).
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung, do_chong
from kiem_b2 import khoi_list

LUAU = 'tools/v32/kiem/do_b3.luau'


def main():
    M = chung.May('b3', __doc__)
    P = M.P
    rel = 'b3/do/do_b3.json' if (P / 'b3/do/do_b3.json').exists() else 'b3/do_sau.json'
    D = M.J(rel)
    thu = chung.ban_thu(P)
    if not isinstance(D, dict):
        D = {}
        M.thieu('số đo thế giới B3', 'có', 'b3/do/do_b3.json', LUAU)
    b3 = D.get('b3') or {}

    # khối xám giữ chỗ so với B2
    kx = khoi_list(M.J('b2/khoi_xam.json', {}) or {})
    do_k = D.get('khoi')
    if kx and isinstance(do_k, dict) and do_k:
        lech, tai, thieu = 0, None, []
        for k in kx:
            if k['ten'] not in do_k:
                if str(k['loai']).lower() == 'cung':
                    thieu.append(k['ten'])
                continue
            d = max(abs(a - b) for a, b in zip(k['hop'], do_k[k['ten']]))
            if d > lech:
                lech, tai = d, k['ten']
        M.muc('khối xám giữ chỗ so với B2 (lệch hộp bao lớn nhất, stud; khối cứng thiếu)', {'max': round(lech, 3), 'tai': tai, 'thieu': thieu[:8]}, '<= 0.15 và thiếu []',
              lech <= .15 and not thieu)
    else:
        M.thieu('khối xám giữ chỗ so với B2', '<= 0.15', f'{rel} khoá "khoi" (+ b2/khoi_xam.json)', LUAU + ' (cfg.khoi_ten)')

    nl, nm = b3.get('loai'), b3.get('mon')
    ng = (20, 100) if thu else (30, 150)
    M.muc(f"số loại / số món trong bán kính 150 ({'THỬ' if thu else 'ĐẦY ĐỦ'})", None if nl is None else {'loai': nl, 'mon': nm}, f'>= {ng[0]} loại, >= {ng[1]} món',
          nl is not None and nm is not None and nl >= ng[0] and nm >= ng[1])
    tp, xp = D.get('tong_part'), D.get('xam_part')
    M.muc('part xám trơn / part nhìn thấy', None if not tp or xp is None else {'xam': xp, 'tong': tp, 'ty_le': round(xp / tp, 4)}, '<= 5%', tp and xp is not None and xp / tp <= .05)
    vl, tex = D.get('vat_lieu'), D.get('texture')
    M.muc('vật liệu: số loại Material; Decal + Texture + SurfaceAppearance', None if vl is None or tex is None else {'vat_lieu': len(vl), 'be_mat': tex},
          '>= 8 vật liệu, >= 150', vl is not None and tex is not None and len(vl) >= 8 and tex >= 150)
    if D.get('duong_phu') is None:
        M.thieu('Cobblestone hoặc Pavement phủ mặt đường', '>= 80%', f'{rel} khoá "duong_phu"', LUAU + ' (cfg.duong)')
    else:
        M.muc('Cobblestone hoặc Pavement phủ mặt đường', round(D['duong_phu'], 3), '>= 0.80', D['duong_phu'] >= .8)
    T = D.get('terrain')
    if isinstance(T, dict):
        doi = T.get('doi') or {}
        n30 = sum(1 for v in doi.values() if v >= 30)
        M.muc('terrain: số vật liệu; số hướng có đồi >= 30 stud', {'vat_lieu': len(T.get('vat_lieu') or {}), 'huong_doi_30': n30}, '>= 3 vật liệu, >= 3 hướng',
              len(T.get('vat_lieu') or {}) >= 3 and n30 >= 3)
    else:
        M.thieu('terrain', '>= 3 vật liệu, đồi >= 30 stud ở >= 3 hướng', f'{rel} khoá "terrain"', LUAU)
    ct = D.get('chan_troi')
    M.muc('chân trời: 5 máy x 36 hướng, tia 400 stud chạm', ct if isinstance(ct, dict) else None, '>= 80% chạm, đủ 180 tia',
          isinstance(ct, dict) and ct.get('tong', 0) >= 180 and ct['cham'] / ct['tong'] >= .8)
    nha = b3.get('nha')
    if isinstance(nha, dict) and nha:
        mai = D.get('nha_mai')
        it = [k for k, v in nha.items() if v < 40]
        phang = [k for k, v in (mai or {}).items() if not v]
        M.muc('nhà cốt truyện >= 40 part; mái không phải 1 part phẳng', {'nha': nha, 'it_part': it, 'mai_phang': phang if mai is not None else 'chưa đo (nha_mai)'},
              'mỗi nhà >= 40 part, 0 mái phẳng', not it and mai is not None and not phang)
    else:
        M.thieu('nhà cốt truyện >= 40 part', '>= 40', f'{rel} khoá "b3.nha"', LUAU + ' (cfg.nha)')
    ch = D.get('chu')
    M.muc('chữ: TextLabel có dấu mà font thiếu tiếng Việt', ch if isinstance(ch, dict) else None, '0 lỗi', isinstance(ch, dict) and not ch.get('loi'))
    o = D.get('o_trong')
    M.muc('ô trống: ô 20x20 bán kính 120 có < 3 món', o if isinstance(o, dict) else None, '<= 25% số ô', isinstance(o, dict) and o.get('ty_le', 1) <= .25,
          None if isinstance(o, dict) else f'thiếu {rel} khoá "o_trong" (xuất bằng {LUAU})')

    # B3.901 sau KM
    km, f3 = P / 'km/video_nhap.mp4', P / rel
    M.muc('B3.901 B3 làm sau KM (số đo B3 mới hơn km/video_nhap.mp4)', None if not km.exists() or not f3.exists() else round(f3.stat().st_mtime - km.stat().st_mtime),
          '> 0 s', km.exists() and f3.exists() and f3.stat().st_mtime > km.stat().st_mtime)
    # B3.902 chồng: đo trước khi lắp và đo lại cả map
    tr, _ = do_chong.chong(P, 'b3', 'do_chong_truoc.json')
    do, loi = do_chong.chong(P, 'b3')
    moi = do is not None and f3.exists() and (P / 'b3/do/do_chong.json').stat().st_mtime >= f3.stat().st_mtime - 1
    M.muc('B3.902 mảng chồng cả map sau khi lắp (NẶNG); có đo trước khi lắp; đo sau lần đo thế giới', None if do is None else dict(do, co_do_truoc=tr is not None, moi=moi),
          '0 cặp, 0 trùng, có đo trước, đo lại sau cùng', do is not None and not loi and tr is not None and moi,
          None if do else loi[0])
    return M.ghi(__file__)


if __name__ == '__main__':
    sys.exit(main())
