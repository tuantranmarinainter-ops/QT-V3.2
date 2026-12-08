"""Máy kiểm Bước 0 (kết nối, kho năng lực diễn 0b) dùng chung V3.2 -> <tập>/b0/kiem_b0.json (khuôn cổng).
  python -I -X utf8 tools/v32/kiem/kiem_b0.py --phim <tập> [--ra <thư mục tạm>]
Số đo Studio: b0/do/do_b0.json (+ b0/do/vat_truoc.json nếu chuyển vật từ bản cũ), xuất bằng tools/v32/kiem/do_b0.luau.
  Tập cũ (29.11): đọc b0/kit_chuyen/do_cuoi_studio.json, b0/xe_so_sanh.json, b0/ma_mat.json.
Dữ liệu tập: b0/nang_luc_dien.md, b0/kho_dong_tac.json, b0/loi_chuan.json, b0/mau_vibe.json, giọng (ffprobe), tên place *.rbxl.
Ngưỡng: prompt V3.2 Bước 0 + 0b (khối đỏ, dòng đầu "Đã quét <place>", không chép từ tập khác, bộ mặt TFE 105 mã × 4 tuổi,
  mã cấm tools/kho_kit/mat_cam.json), UPDATE_BETA1 B0.903 (dựng lại nhân vật: vật chuyển phải nguyên vẹn, không đổi toạ độ).
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung

LUAU = 'tools/v32/kiem/do_b0.luau'
MUC_0B = {'diễn viên': r'diễn viên', 'bộ mặt': r'mặt', 'động tác': r'động tác', 'đạo cụ': r'đạo cụ', 'giới hạn': r'giới hạn'}


def main():
    M = chung.May('b0', __doc__)
    P = M.P
    D = M.J('b0/do/do_b0.json')
    cu = M.J('b0/kit_chuyen/do_cuoi_studio.json') if not isinstance(D, dict) else None
    S = D if isinstance(D, dict) else (cu or {})
    mc = chung.J(chung.G / 'tools/kho_kit/mat_cam.json', {}) or {}

    kn = S.get('ket_noi')
    if isinstance(kn, dict):
        M.muc('khối đỏ 4x4x4 tại (0,5,0): tạo được rồi xoá', kn, 'tạo true, xoá true', kn.get('tao') and kn.get('da_xoa'))
    else:
        M.thieu('khối đỏ 4x4x4 tại (0,5,0): tạo được rồi xoá', 'tạo true, xoá true', 'b0/do/do_b0.json khoá "ket_noi"', LUAU)

    # vật chuyển từ bản cũ (B0.903): so trước / sau
    tr = M.J('b0/do/vat_truoc.json')
    if isinstance(tr, dict) and isinstance(D, dict):
        a, b = tr.get('vat') or {}, D.get('vat') or {}
        lech = []
        for k, v in a.items():
            w = b.get(k) or {}
            if w.get('n') != v.get('n') or w.get('bam') != v.get('bam'):
                lech.append(f"{k}: n {v.get('n')}→{w.get('n')}")
            elif v.get('pivot') and w.get('pivot') and max(abs(x - y) for x, y in zip(v['pivot'], w['pivot'])) > .001:
                lech.append(f'{k}: pivot dời')
        M.muc('vật chuyển từ bản cũ còn nguyên (số vật, băm tên/mesh, pivot <= 0,001)', {'so_vat': len(a), 'lech': lech}, 'lệch []', a and not lech)
    elif isinstance(M.J('b0/xe_so_sanh.json'), dict):
        ss = M.J('b0/xe_so_sanh.json')
        sai = [f'{k}.{f}' for k, v in ss.items() if isinstance(v, dict) for f, x in v.items() if x is False] + [k for k, v in ss.items() if v is False]
        M.muc('vật chuyển từ bản cũ còn nguyên (b0/xe_so_sanh.json, tập cũ)', {'truong_sai': sai}, '[]', not sai)
    else:
        M.muc('vật chuyển từ bản cũ', 'không chuyển vật (không có b0/do/vat_truoc.json)', 'chỉ đo khi có chuyển', True)

    r6 = S.get('r6')
    if isinstance(r6, dict):
        M.muc('R6 dựng thử: 6 khối, đổi mặt, chạy động tác, xoá', {k: r6.get(k) for k in ('khoi', 'doi_mat', 'dong_tac', 'da_xoa')}, 'khoi 6, còn lại true',
              r6.get('khoi') == 6 and all(r6.get(k) for k in ('doi_mat', 'dong_tac', 'da_xoa')))
    else:
        M.thieu('R6 dựng thử', 'khoi 6, đổi mặt, động tác, xoá', 'b0/do/do_b0.json khoá "r6"', LUAU + ' (cfg.r6)')

    kho = M.J('b0/kho_dong_tac.json')
    n = len(kho) if isinstance(kho, (list, dict)) else None
    nm = S.get('dong_tac')
    M.muc('kho động tác: số khoá file = số khoá module trong place', None if n is None else {'file': n, 'module': nm}, '> 0 và bằng nhau', n and n == nm)

    # bộ mặt TFE
    tt = None
    if isinstance(S.get('tfe'), dict):
        tt = {k: v for k, v in (S['tfe'].get('theo_tuoi') or {}).items()}
        clip = S['tfe'].get('ma_clip')
    elif isinstance(M.J('b0/ma_mat.json'), dict):
        mm = M.J('b0/ma_mat.json')
        tt = {k: v.get('so_ma') for k, v in (mm.get('theo_tuoi') or {}).items()}
        clip = S.get('ma_clip', mm.get('so_ma_clip_trong_kit'))
    if tt is None:
        M.thieu('bộ mặt TFE: 105 mã × 4 nhóm tuổi', '4 nhóm, mỗi nhóm >= 105 - mã cấm', 'b0/do/do_b0.json khoá "tfe"', LUAU + ' (cfg.dem_ma)')
    else:
        cam = set(mc.get('moi_tuoi') or [])
        can = {k: 105 - len(cam | set((mc.get('theo_nhom') or {}).get(k) or [])) for k in tt}
        M.muc('bộ mặt TFE: số mã clip; số mã dùng được mỗi nhóm tuổi', {'ma_clip': clip, 'theo_tuoi': tt}, f'clip 105, 4 nhóm, mỗi nhóm >= {min(can.values()) if can else 99}',
              clip == 105 and len(tt) == 4 and all(isinstance(v, int) and v >= can[k] for k, v in tt.items()))

    # nang_luc_dien.md
    f = P / 'b0/nang_luc_dien.md'
    if f.exists():
        md = f.read_text(encoding='utf-8')
        place = sorted({x.stem for x in P.glob('*.rbxl')} | ({S['place'].removesuffix('.rbxl')} if S.get('place') else set()))
        dau = md.splitlines()[0] if md.strip() else ''
        ok = dau.startswith('chưa kiểm') or (dau.startswith('Đã quét') and any(p in dau for p in place))
        M.muc('nang_luc_dien.md dòng đầu "Đã quét <place của tập> <giờ>" hoặc "chưa kiểm"', dau[:80], f'place: {place}', ok)
        thieu = [k for k, r in MUC_0B.items() if not re.search(r, md, re.I)]
        M.muc('nang_luc_dien.md đủ 5 mục 0b (diễn viên, bộ mặt, động tác, đạo cụ, giới hạn)', thieu, '[]', not thieu)
        khac = set()
        for d in chung.G.iterdir():
            if d.is_dir() and d.resolve() != P and ((d / 'b0').is_dir() or (d / 'b1').is_dir()):
                khac |= {d.name} | {x.stem for x in d.glob('*.rbxl')}
        khac -= set(place)
        nhac = sorted(k for k in khac if len(k) >= 6 and k in md)
        M.muc('nang_luc_dien.md không nhắc tập/place khác (không chép từ tập khác)', nhac, '[]', not nhac)
    else:
        M.thieu('nang_luc_dien.md', 'có', 'b0/nang_luc_dien.md', 'agent quét place (0b)')

    # lời chuẩn so với giọng
    lc = M.J('b0/loi_chuan.json')
    if isinstance(lc, dict) and lc.get('cau'):
        g = chung.tim_giong(P)
        han = lc.get('han_cuoi_s') or (chung.do_dai_giay(g) if g else None)
        cuoi = max(float(c.get('t1', 0)) for c in lc['cau'])
        M.muc('lời chuẩn: số câu; câu cuối không quá hạn (han_cuoi_s hoặc độ dài giọng)', {'so_cau': len(lc['cau']), 'cuoi': cuoi, 'han': han}, '> 0 câu, cuối <= hạn + 0,05',
              han is not None and cuoi <= float(han) + .05)
    mv = M.J('b0/mau_vibe.json')
    if isinstance(mv, dict):
        M.muc('video mẫu đã cắt shot (scene detect)', mv.get('so_shot'), '> 0', (mv.get('so_shot') or 0) > 0)
    return M.ghi(__file__)


if __name__ == '__main__':
    sys.exit(main())
