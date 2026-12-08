"""Cổng diễn xuất: đi tại chỗ, mặt đơ, đứng hình (chốt 29/11, rút từ "Ma bắt hồn").
  --buoc b1 : b1/phan_canh.json (theo câu)
  --buoc b6 : b6/dope_sheet.json (theo shot)
  --buoc b7 : b7/do_chay.json (số đo lúc phim CHẠY THẬT) so với b6/dope_sheet.json
Lệnh: python -I -X utf8 tools/kiem_kich_ban/kiem_dien.py --phim <thư mục> --buoc b1
Ra <phim>/logs/kiem_dien_<buoc>.json; mã thoát 1 nếu có LOI. Không có mức "nợ".
"""
import argparse, json, math, os, pathlib, re, sys

DI = re.compile(r'\b(walk|chay|chay_hoang|bo_len|step_backward|nhay_lui|di_bo|run)\b')
RONG = {'', '-', '—', 'yên', 'yen'}


def jl(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def co(x):
    return str(x or '').strip().lower() not in RONG


def ma(m):
    return str(m).split('+')[0].split('·')[0].split('_')[0].strip()


def kiem_di(add, ref, di, so):
    di = di or {}
    thieu = [k for k in ('tu', 'den', 'toc_do') if not di.get(k)]
    if thieu:
        add('di_thieu_duong', ref, 'động tác đi mà thiếu ' + ', '.join(thieu))
        return
    if di['tu'] == di['den']:
        add('di_tai_cho', ref, 'điểm đầu trùng điểm cuối')
    if not isinstance(di['toc_do'], (int, float)) or di['toc_do'] <= 0:
        add('di_toc_do', ref, 'toc_do phải là số > 0 (stud/s)')
    if so:
        for k in ('tu', 'den'):
            if not (isinstance(di[k], list) and len(di[k]) >= 2 and all(isinstance(x, (int, float)) for x in di[k])):
                add('di_chua_so', ref, k + ' phải là toạ độ số')


def kiem_nhip(add, ref, nh, dai, kho):
    """Trả (số nhịp, số nhịp dung_yen_co_y)"""
    if not nh:
        add('khong_nhip', ref, 'vai không có nhịp diễn')
        return 0, 0
    if dai >= 1 and len(nh) < 2:
        add('it_nhip', ref, f'{dai:.2f}s chỉ 1 nhịp (cần ≥ 2)')
    for i, x in enumerate(nh):
        r = f'{ref} nhịp {i + 1}'
        if not co(x.get('mat')):
            add('nhip_thieu_mat', r, 'thiếu mã mặt')
        if kho and x.get('anim') not in kho:
            add('anim_ngoai_kho', r, f'anim {x.get("anim")} không có trong b0/kho_dong_tac.json')
        if x.get('dung_yen_co_y'):
            if not co(x.get('ly_do')):
                add('dung_yen_khong_ly_do', r, 'dung_yen_co_y phải ghi ly_do')
            continue
        if not (co(x.get('tay')) or co(x.get('than'))):
            add('tuong_than', r, 'tay và thân đều yên')
        if not co(x.get('dau')):
            add('tuong_dau', r, 'đầu yên')
    khoa = [(x.get('anim'), x.get('tay'), x.get('than'), x.get('dau'), x.get('mat')) for x in nh]
    if len(set(khoa)) < len(khoa):
        add('nhip_trung', ref, 'có 2 nhịp giống hệt nhau')
    return len(nh), sum(1 for x in nh if x.get('dung_yen_co_y'))


def b1(P, add, kho):
    tong = yen = 0
    thoai = {c['cau']: c for c in jl(P / 'b1/bang_duyet_thoai.json')['cau']}
    for p in jl(P / 'b1/phan_canh.json'):
        b = thoai[p['cau']]
        dai = b['t1'] - b['t0']
        loi = b['loi'].lower()
        for v in p['vai']:
            ref = f'câu {p["cau"]} {v["vai"]}'
            nh = v.get('nhip') or []
            n, y = kiem_nhip(add, ref, nh, dai, kho)
            tong += n
            yen += y
            for i, x in enumerate(nh):
                c = str(x.get('chu', '')).strip().lower()
                if not c or c not in loi:
                    add('nhip_khong_chu', f'{ref} nhịp {i + 1}', f'chữ mốc "{c}" không có trong lời')
            if len({ma(x.get('mat')) for x in nh}) < 2 and dai >= 1 and not co(v.get('giu_mat_ly_do')):
                add('mat_do', ref, 'cả câu 1 mặt, không ghi giu_mat_ly_do')
            if DI.search(' '.join([v['hd']] + [str(x.get('anim')) for x in nh])):
                kiem_di(add, ref, v.get('di'), False)
            if len(str(v.get('ghi', '')).split()) < 6:
                add('ghi_so_sai', ref, 'ghi chú diễn dưới 6 từ')
            if 'nói' in v['mieng'] and not co(v.get('loi_thoai')):
                add('noi_khong_thoai', ref, 'miệng nói mà không ghi loi_thoai')
            if co(v.get('loi_thoai')) and 'nói' not in v['mieng']:
                add('thoai_ngam', ref, 'có loi_thoai mà miệng không nói')
    return tong, yen


def b6(P, add, kho):
    D = jl(P / 'b6/dope_sheet.json')
    tong = yen = 0
    rieng = {}
    for s in D:
        dai = s['end'] - s['start']
        for ten, v in s['vai'].items():
            ref = f'shot {s["shot"]} {ten}'
            nh = v.get('nhip') or []
            n, y = kiem_nhip(add, ref, nh, dai, kho)
            tong += n
            yen += y
            if nh and [x['t'] for x in nh] != sorted({x['t'] for x in nh}):
                add('nhip_lech_thu_tu', ref, 't của nhịp phải tăng dần')
            if nh and nh[0]['t'] != 0:
                add('nhip_dau', ref, 'nhịp đầu phải ở t = 0')
            if any(x['t'] >= dai for x in nh):
                add('nhip_ngoai_shot', ref, 'có nhịp nằm ngoài shot')
            if len({ma(x.get('mat')) for x in nh}) > 2:
                add('hon_2_mat', ref, '> 2 mã mặt trong shot')
            if any(DI.search(str(x.get('anim'))) for x in nh):
                kiem_di(add, ref, v.get('di'), True)
            if (v.get('mieng') == 'noi') != co(v.get('loi')):
                add('mieng_lech_loi', ref, 'mieng noi và ô loi phải đi cùng nhau')
            if nh:
                k = json.dumps([[x.get(q) for q in ('t', 'anim', 'tay', 'dau', 'mat')] for x in nh])
                rieng.setdefault((s['shot'], k), []).append(ten)
    for (sh, _), ds in rieng.items():
        if len(ds) > 1:
            add('dien_giong_het', f'shot {sh}', ', '.join(ds) + ' dùng chung một timeline')
    mat = {ma(x.get('mat')) for s in D for v in s['vai'].values() for x in v.get('nhip') or []}
    ncau = len({c for s in D for c in (s['cau'] if isinstance(s.get('cau'), list) else [s.get('cau')])})
    can = min(20, max(1, int(1.5 * ncau))) if ncau else 20   # phim ngắn: cần ít mã mặt hơn (cùng công thức VD-207); cái loa 57 câu vẫn ≥ 20
    if len(mat) < can:
        add('it_ma_mat', 'cả phim', f'{len(mat)} mã mặt (cần ≥ {can})')
    return tong, yen


def b7(P, add, kho):
    D = jl(P / 'b6/dope_sheet.json')
    K = jl(P / 'b7/do_chay.json')
    if K.get('nguon') != 'play_client':
        add('khong_phai_play', 'do_chay', 'nguon phải là play_client (đo lúc Play, không đo ở Edit)')
    mau = {}
    for m in K['mau']:
        for ten, v in m['vai'].items():
            mau.setdefault((str(m['shot']), ten), []).append((m['t'], v))
    tong = yen = 0
    for s in D:
        dai = s['end'] - s['start']
        for ten, v in s['vai'].items():
            ref = f'shot {s["shot"]} {ten}'
            M = sorted((x for x in mau.get((str(s['shot']), ten), []) if x[1].get('hien')), key=lambda x: x[0])
            if len(M) < min(5, max(2, int(dai / .2))):
                add('thieu_mau', ref, f'chỉ {len(M)} mẫu đo có vai hiện')
                continue
            nh = v['nhip']
            tong += len(nh)
            yen += sum(1 for x in nh if x.get('dung_yen_co_y'))
            if not all(x.get('dung_yen_co_y') for x in nh):
                for k in ('dau', 'tay'):
                    bien = max(max(q[1][k][i] for q in M) - min(q[1][k][i] for q in M) for i in range(len(M[0][1][k])))
                    if bien < 3:
                        add(k + '_dung', ref, f'biên góc {k} cả shot {bien:.1f}° < 3°')
            for t0, o in M:
                t = t0 - s['start']
                it = max((i for i, x in enumerate(nh) if x['t'] <= t), default=0)
                if t - nh[it]['t'] < .15 or (it + 1 < len(nh) and nh[it + 1]['t'] - t < .05):
                    continue
                if ma(o['mat']) != ma(nh[it]['mat']):
                    add('mat_lech', ref, f't={t0:.2f}: màn hình {o["mat"]}, dope {nh[it]["mat"]}')
                    break
            if any(DI.search(str(x.get('anim'))) for x in nh):
                for i, x in enumerate(nh):
                    if not DI.search(str(x.get('anim'))):
                        continue
                    a = s['start'] + x['t']
                    b = s['start'] + (nh[i + 1]['t'] if i + 1 < len(nh) else dai)
                    Q = [m for m in M if a - .02 <= m[0] <= b + .02]
                    if len(Q) < 2 or Q[-1][0] - Q[0][0] < .1:
                        add('thieu_mau_di', ref, f'nhịp {i + 1} đi nhưng < 2 mẫu đo')
                        continue
                    p, q = Q[0][1]['pos'], Q[-1][1]['pos']
                    vd = math.hypot(q[0] - p[0], q[2] - p[2]) / (Q[-1][0] - Q[0][0])
                    can = (v.get('di') or {}).get('toc_do', 1)
                    if abs(vd - can) > .35 * can:
                        add('di_tai_cho' if vd < can else 'truot_chan', ref, f'nhịp {i + 1}: {vd:.2f} stud/s, dope {can}')
            else:
                p = [m[1]['pos'] for m in M]
                d = max(math.hypot(a[0] - p[0][0], a[2] - p[0][2]) for a in p)
                if d > 1 and not v.get('tren_xe'):
                    add('truot', ref, f'thân dời {d:.1f} stud mà không có động tác đi')
    return tong, yen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True)
    ap.add_argument('--buoc', choices=['b1', 'b6', 'b7'], default={'K9': 'b6', 'K10': 'b6', 'K16': 'b7'}.get(os.environ.get('V4_KHAU')))
    a = ap.parse_args()
    if not a.buoc: ap.error('cần --buoc')
    P = pathlib.Path(a.phim)
    P = P if P.is_absolute() else pathlib.Path(__file__).resolve().parents[2] / P
    L = []

    def add(m, r, s):
        L.append({'ma': m, 'ref': r, 'msg': s})
    f = P / 'b0/kho_dong_tac.json'
    kho = set(jl(f)) if f.exists() else set()
    if not kho:
        add('thieu_kho', 'b0/kho_dong_tac.json', 'chưa có danh sách động tác quét từ place')
    try:
        tong, yen = globals()[a.buoc](P, add, kho)
    except OSError as e:
        tong, yen = 0, 0; add('thieu_file', a.buoc, 'thiếu ' + str(getattr(e, 'filename', e)))
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        tong, yen = 0, 0; add('sai_khuon', a.buoc, f'dữ liệu sai khuôn: {type(e).__name__} {e}')
    if tong == 0:
        add('rong', a.buoc, 'không có nhịp nào để kiểm')
    elif yen > .1 * tong:
        add('dung_yen_qua_10', a.buoc, f'{yen}/{tong} nhịp đứng yên')
    (P / 'logs').mkdir(exist_ok=True)
    (P / f'logs/kiem_dien_{a.buoc}.json').write_text(json.dumps({'nhip': tong, 'dung_yen': yen, 'loi': L}, ensure_ascii=False, indent=1), encoding='utf-8')
    dem = {}
    for x in L:
        dem.setdefault(x['ma'], []).append(x)
    print(f'kiem_dien {a.buoc}: {tong} nhịp, {yen} đứng yên có ý, {len(L)} LOI')
    for k, v in dem.items():
        print(f'  {k}: {len(v)}')
        for x in v[:8]:
            print('    ', x['ref'], '·', x['msg'])
    return 1 if L else 0


if __name__ == '__main__':
    sys.exit(main())
