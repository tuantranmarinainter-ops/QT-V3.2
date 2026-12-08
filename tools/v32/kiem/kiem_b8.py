"""Máy kiểm Bước 8 (kiểm chứng, Play) dùng chung V3.2 -> <tập>/b8/kiem_b8.json (khuôn cổng).
  python -I -X utf8 tools/v32/kiem/kiem_b8.py --phim <tập> [--ra <thư mục tạm>]
Số đo (đường mới trước, đường tập cũ sau):
  console Play: b8/console.txt | b7/console.txt (dòng SHOT <id>, CUE, DONE)       mẫu client: b8/do/do_chay.json | b7/do_chay.json
  tất định L6: b7/tat_dinh.json (tools/v32/kiem/tua_nguoc.py, 20 mốc)              quét Play: b8/do/do_play.json | b8/do_play.json
  mảng chồng + xuyên vật cả phim (B8.901): b8/do/do_chong.json, b8/do/do_xuyen.json (tools/v32/kiem/do_chong.luau)
  khung Play thử bằng máy quay thật (B8.902): b8/anh/play/*.jpg|png
  góc nghiêng máy: b6/do_km*.json ('nghieng') hoặc mẫu do_chay ('nghieng')
Dữ liệu tập: b6/shotlist.json (shot, giờ), b6/dope_sheet.json (dao_cu), b1/dope_sheet_vfx.json (track VFX), câu (bang_duyet_thoai / phan_canh),
  logs/cong.json (cổng các bước trước), b8/script.txt, shots.json, captions.txt.
Ngưỡng: prompt V3.2 Bước 8 (SHOT đủ, 0 lỗi, bảng Rô: shot/phút 27,6–47,1, shot tb 1,27–2,18 s, luật nói xong trước giây 5, twist 62–72%,
  số shot 60–133, không shot nghiêng), UPDATE_BETA1 B1.905 (độ dài đầy đủ 120–170 s), B8.901, B8.902, L6. Âm thanh tạm bỏ (LUẬT 29/11 ý 2): không chấm cue tiếng, sfx.json.
"""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung, do_chong


def dau(M, *ds):
    for f in ds:
        if (M.P / f).exists():
            return f
    return None


def main():
    M = chung.May('b8', __doc__)
    P = M.P
    S, nguon_s = chung.shot_list(P)
    ids = [s['id'] for s in S]
    dur = S[-1]['t1'] if S else None
    thu = chung.ban_thu(P)
    if not S:
        M.thieu('shot list', 'có', 'b6/shotlist.json', 'B6')

    # cổng các bước trước
    import importlib.util
    sp = importlib.util.spec_from_file_location('cong', chung.G / 'tools/kiem_kich_ban/cong.py'); cg = importlib.util.module_from_spec(sp); sp.loader.exec_module(cg)
    truoc = cg.TT[:cg.TT.index('B8')]
    G = M.J('logs/cong.json', {}) or {}
    chua = [t for t in truoc if not G.get(t, {}).get('xanh')]
    M.muc(f"cổng kiểm sớm: {' '.join(truoc)} xanh", chua, '[]', not chua)

    fc = dau(M, 'b8/console.txt', 'b7/console.txt')
    C = (P / fc).read_text(encoding='utf-8', errors='replace') if fc else None
    if C is None:
        M.thieu('Play thật: SHOT in đủ, đúng thứ tự', f'{len(ids)}/{len(ids)}', 'b8/console.txt', 'Play + đọc console (get_console_output)')
    else:
        sh = re.findall(r'^SHOT (\S+)', C, re.M)
        M.muc(f'Play thật ({fc}): SHOT in đủ, đúng thứ tự', f'{len(sh)}/{len(ids)}', f'đủ {len(ids)}/{len(ids)}, đúng thứ tự', S and sh == ids)
        D = M.J('b6/dope_sheet.json', []) or []
        can = sum(len(s.get('dao_cu') or []) for s in D if isinstance(s, dict))
        cue = len(re.findall(r'^CUE ', C, re.M))
        M.muc('Play thật: CUE đạo cụ in console = cue trong dope sheet', f'{cue}/{can}', 'đủ', cue == can)
        loi = re.findall(r'(?im)^.*(error|exception|lỗi).*$', C)
        M.muc('Play thật: DONE và 0 dòng lỗi', f"{'DONE' in C}; {len(loi)}", 'có; 0', 'DONE' in C and not loi)

    fk = dau(M, 'b8/do/do_chay.json', 'b7/do_chay.json')
    K = (M.J(fk) or {}).get('mau') if fk else None
    if K and S:
        t = [x['t'] for x in K]
        gap = max((b - a for a, b in zip(t, t[1:])), default=9)
        M.muc(f'Play phủ 0→{dur:g} s (mẫu client, {fk})', f'{len(t)} mẫu; {t[0]}..{t[-1]}; khoảng lớn nhất {gap:.3f}', f'>= {int(dur * 10)} mẫu, khoảng <= 0,1 s, phủ 0,1..{dur - .1:g}',
              len(t) >= int(dur * 10) and t[0] <= .1 and t[-1] >= dur - .1 and gap <= .1)
        tre, thu_tu = [], []
        for s in S:
            f = [x['t'] for x in K if str(x.get('shot')) == s['id']]
            tre.append(f[0] - s['t0'] if f else 9)
        for x in K:
            if not thu_tu or thu_tu[-1] != str(x.get('shot')):
                thu_tu.append(str(x.get('shot')))
        M.muc(f'chuyển shot trong Play: {len(S)} mốc, lệch lớn nhất (s), thứ tự', f'{max(tre):.3f}; thứ tự đúng={thu_tu == ids}', '<= 0,1 s và đúng thứ tự',
              max(tre) <= .1 and min(tre) > -.001 and thu_tu == ids)
    else:
        M.thieu('Play phủ cả phim + chuyển shot', 'mẫu <= 0,1 s', 'b8/do/do_chay.json', 'script đo client trong Play (mẫu {t, shot, ...})')

    TD = M.J('b7/tat_dinh.json')
    if isinstance(TD, dict):
        n = TD.get('so_moc', len(TD.get('moc') or []))
        M.muc('L6 tất định: tua xuôi = tua ngược, Play lần hai khớp, 20 mốc', {'so_moc': n, 'giong': TD.get('giong'), 'max_lech': TD.get('max_lech'), 'lan2': TD.get('lan2')},
              '>= 20 mốc, giống, lệch 0', n >= 20 and TD.get('giong') is True and (TD.get('max_lech') or 0) <= .0015)
    else:
        M.thieu('L6 tất định 20 mốc', 'giống', 'b7/tat_dinh.json', 'tools/v32/kiem/tua_nguoc.luau (Play x2) + tua_nguoc.py')

    # B8.901 chồng + xuyên cả phim
    do, loi = do_chong.chong(P, 'b8')
    M.muc('B8.901 mảng chồng cả phim (NẶNG)', do, '0 cặp, 0 trùng', do and not loi, None if do else loi[0])
    R = M.J(dau(M, 'b8/do/do_play.json', 'b8/do_play.json') or 'b8/do/do_play.json') or {}
    do, loi = do_chong.xuyen(P, 'b8')
    if do is None and isinstance(R.get('xuyen_sau'), dict):
        do, loi = {'cap': len(R['xuyen_sau']), 'nguon': 'b8/do_play.json xuyen_sau (tập cũ)'}, [f'xuyên {k}' for k in R['xuyen_sau']]
        do['ds'] = list(R['xuyen_sau'])[:5]
    M.muc('B8.901 xuyên vật cả phim: bộ phận diễn viên sâu > 0,25 stud (NẶNG)', do, '0 cặp', do and not loi, None if do else loi[0])

    if R:
        if 'chim' in R:
            M.muc('không rơi/chìm sàn: bộ phận diễn viên và hạt VFX tâm Y < -0,05', {'bo_phan': len(R['chim']), 'vfx_min': R.get('vfxmin')}, '0; vfx >= -0,05',
                  not R['chim'] and (R.get('vfxmin') is None or R['vfxmin'] >= -.05))
        if 'thong' in R:
            M.muc('thông thủy trên đỉnh đầu mọi vai (stud)', {k: v[0] if isinstance(v, list) else v for k, v in R['thong'].items()} or 'không có vật phía trên', '>= 0,6',
                  all((v[0] if isinstance(v, list) else v) >= .6 for v in R['thong'].values()))
        if 'mai' in R:
            M.muc('đầu/tay/thân không xuyên mái', R['mai'], '{} (0 lần)', not R['mai'])
        som = {k: v for k, v in R.items() if k.endswith('_som')}
        som.update(R.get('lo_som') or {})
        if som:
            M.muc('lộ sớm vật bất ngờ (part hiện trước mốc)', som, 'mọi vật 0', all(not v for v in som.values()))
        vfx = M.J('b1/dope_sheet_vfx.json')
        if isinstance(vfx, list) and 'track' in R:
            can = sorted({x.get('track') for x in vfx if isinstance(x, dict) and x.get('track')})
            co = R['track'] or {}
            thieu = [t for t in can if not co.get(t)]
            M.muc('VFX: mọi track của dope_sheet_vfx có hạt hiện lúc Play', {'can': len(can), 'co': len([t for t in can if co.get(t)]), 'thieu': thieu}, 'thiếu []', not thieu)
        if isinstance(R.get('o_trong'), dict):
            M.muc('ô trống trong vùng quay (ô 20x20 < 3 món)', {k: R['o_trong'][k] for k in ('so_o', 'o_thieu_mon', 'ty_le') if k in R['o_trong']}, '<= 25% số ô', R['o_trong'].get('ty_le', 1) <= .25)
        if isinstance(R.get('long_duong'), dict):
            M.muc('lòng đường sạch: món không phải xe/người trong lòng đường', R['long_duong'].get('mon'), '0', R['long_duong'].get('mon') == 0)
    else:
        M.thieu('quét Play (chìm, thông thủy, lộ sớm, VFX)', 'có', 'b8/do/do_play.json', 'script quét Play của tập (đặt theo t, 0,05 s)')

    # B8.902 khung thử bằng máy quay thật, mới hơn dữ liệu
    fr = [x for x in (P / 'b8/anh/play').glob('*') if x.suffix.lower() in ('.jpg', '.png')] if (P / 'b8/anh/play').is_dir() else []
    dl = [P / f for f in ('b6/dope_sheet.json', 'b6/layout.json', 'b6/shotlist.json') if (P / f).exists()]
    dl += [x for b in ('b5', 'b6', 'b7') if (P / b).is_dir() for x in (P / b).glob('*Data*.luau')]
    moi = max((x.stat().st_mtime for x in dl), default=0)
    moi_hon = [x for x in fr if x.stat().st_mtime > moi]
    M.muc('B8.902 khung chụp từ Play bằng máy quay thật, mới hơn dữ liệu dope/layout/*Data.luau', None if not fr else {'khung': len(fr), 'moi_hon_du_lieu': len(moi_hon)},
          '>= 5 khung mới hơn', len(moi_hon) >= 5)

    ng = []
    for f in sorted(P.glob('b6/do_km*.json')):
        d = chung.J(f)
        if isinstance(d, list):
            ng += [abs(x['nghieng']) for x in d if isinstance(x, dict) and isinstance(x.get('nghieng'), (int, float))]
    if K:
        ng += [abs(x['nghieng']) for x in K if isinstance(x.get('nghieng'), (int, float))]
    M.muc('không có shot nghiêng: góc nghiêng máy lớn nhất (độ)', round(max(ng), 3) if ng else None, '<= 1°', ng and max(ng) <= 1,
          None if ng else 'thiếu góc nghiêng (b6/do_km*.json hoặc mẫu do_chay "nghieng")')

    # bảng Rô
    if S:
        n = len(S)
        if thu:
            M.muc('bảng Rô: tổng thời lượng (bản THỬ ~30 s)', dur, '27–33', 27 <= dur <= 33)
        else:
            M.muc('bảng Rô + B1.905: tổng thời lượng (s)', dur, '120–170 (trên 2:00, tối đa 2:50)', 120 <= dur <= 170)
            M.muc('bảng Rô: số shot', n, '60–133', 60 <= n <= 133)
        M.muc('bảng Rô: shot/phút', round(n / dur * 60, 1), '27,6–47,1', 27.6 <= n / dur * 60 <= 47.1)
        M.muc('bảng Rô: shot trung bình (s)', round(dur / n, 2), '1,27–2,18', 1.27 <= dur / n <= 2.18)
        CL = chung.cau_list(P)
        if CL:
            t1 = float(sorted(CL, key=lambda c: float(c.get('t0', 0)))[0]['t1'])
            M.muc('bảng Rô: luật nói xong trước giây 5 (câu 1 hết, s)', t1, '<= 5', t1 <= 5)
            if not thu:
                tw = [c for c in CL if re.search(r'twist', str(c.get('nhip', '')) + str(c.get('loai', '')), re.I)]
                v = round(float(tw[0].get('t0', 0)) / dur, 3) if tw else None
                M.muc('bảng Rô: twist ở 62–72% thời lượng (câu có nhịp "twist")', v, '0,62–0,72', v is not None and .62 <= v <= .72,
                      None if tw else 'không có câu ghi nhịp twist ở b1/bang_duyet_thoai.json')
        else:
            M.thieu('bảng Rô: luật nói xong trước giây 5', '<= 5', 'b1/bang_duyet_thoai.json hoặc b1/phan_canh.json (t0, t1)', 'B1')

    # 3 tệp giao hậu kỳ (sfx.json bỏ trong lúc tạm bỏ âm thanh)
    tep = {k: (P / 'b8' / k).stat().st_size for k in ('script.txt', 'shots.json', 'captions.txt') if (P / 'b8' / k).exists() and (P / 'b8' / k).stat().st_size}
    ss = R.get('serverstorage') if isinstance(R.get('serverstorage'), dict) else None
    khop = ss is not None and all(ss.get(k) == v for k, v in tep.items()) or bool(R.get('serverstorage_ok'))
    M.muc('script.txt, shots.json, captions.txt: có trên đĩa (b8/) và khớp StringValue ServerStorage', {'dia': tep, 'serverstorage': ss}, '3 tệp, cỡ khớp',
          len(tep) == 3 and khop)
    return M.ghi(__file__)


if __name__ == '__main__':
    sys.exit(main())
