"""Máy kiểm kịch bản 5 lượt (chạy TRƯỚC Studio, chỉ đọc JSON).
Dùng:  python -I -X utf8 tools/kiem_kich_ban/kiem_kich_ban.py [--den GIAY] [--phim bao_test_v32]
Ra: logs/kiem_kich_ban/<phim>_den<GIAY>.md + .json (hoặc --ra <thư mục>)   (LOI = phải sửa, CB = cảnh báo cần mắt người)
L1 Đủ ô · L2 Tham chiếu chéo · L3 Liên tục · L4 Hình học · L5 Hồi quy (luật rút từ lỗi 26-27/11)
Lượt 5b (agent đọc mù) làm riêng, không nằm trong file này.
"""
import json, re, sys, math, collections, unicodedata, pathlib, argparse, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tap_phim'))
from duong_dan import nguon as _nguon

ROOT = pathlib.Path(__file__).resolve().parents[2]


def bo_dau(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()


def jl(p):
    return json.load(open(p, encoding='utf-8'))


class KQ:
    def __init__(self):
        self.r = []

    def add(self, luot, muc, ma, ref, msg):
        self.r.append({'luot': luot, 'muc': muc, 'ma': ma, 'ref': str(ref), 'msg': msg})


# khoá bắt buộc của dòng đầu mỗi nguồn (định dạng V3.2 mà tool này viết cho); thiếu = tập kiểu khác
NL = chr(10)
KHOA_CAN = {
    'phan_canh': ('list', ['cau', 'H', 'S', 'P', 'C', 'A', 'vai']),
    'the': ('dict', ['ten', 'noi']),
    'layout': ('list', ['shot', 'canh', 'mark', 'cat_nguoi', 'phai_thay', 'may']),
    'dope_sheet': ('list', ['shot', 'start', 'end', 'dai', 'vai', 'preset']),
    'cat_shot': ('list', ['id', 'cau', 't0', 't1']),
    'khoi_xam': ('dict', ['khoi']),
}


def kiem_dinh_dang(nguon):
    """[(nguồn, thông báo)] cho mỗi nguồn sai kiểu/thiếu khoá bắt buộc."""
    sai = []
    for ten, (kieu, khoa) in KHOA_CAN.items():
        d = nguon[ten]
        if kieu == 'list':
            if not isinstance(d, list) or not d or not isinstance(d[0], dict):
                sai.append((ten, 'không phải danh sách dòng (list) hoặc rỗng')); continue
            mau = d[0]
        else:
            if not isinstance(d, dict):
                sai.append((ten, 'không phải đối tượng (dict)')); continue
            mau = d
        thieu = [k for k in khoa if k not in mau]
        if ten == 'dope_sheet' and 'vai' in mau and not isinstance(mau['vai'], dict):
            thieu.append("vai(phải là dict tên vai→dữ liệu, đang là " + type(mau['vai']).__name__ + ')')
        if thieu:
            sai.append((ten, 'thiếu khoá ' + ', '.join(thieu) + ' (định dạng tập này khác định dạng V3.2 mà kiem_kich_ban đọc)'))
    return sai


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--den', type=float, default=30.0)
    ap.add_argument('--phim', required=True)
    ap.add_argument('--ra', help='thư mục ghi kết quả (mặc định logs/kiem_kich_ban)')
    a = ap.parse_args()
    P = pathlib.Path(a.phim) if os.path.isabs(a.phim) else ROOT / a.phim
    if not P.is_dir():
        sys.exit(f'[kiem_kich_ban] không có thư mục tập: {a.phim}')
    a.phim = P.name
    ng = lambda khoa, cu, bb=True: _nguon(P, khoa, cu, bb)  # tên file qua hợp đồng duong_dan (tập cũ giữ tên cứng)
    dm = jl(pathlib.Path(__file__).with_name('danh_muc_bao.json'))
    nguon_raw = {'phan_canh': jl(ng('phan_canh', 'b1/phan_canh.json')), 'the': jl(ng('the_mat', 'b1/the.json')),
                 'layout': jl(ng('layout', 'b6/layout.json')), 'dope_sheet': jl(ng('dope_sheet', 'b6/dope_sheet.json')),
                 'cat_shot': jl(ng('cat_shot', 'b6/cat_shot.json')), 'khoi_xam': jl(ng('khoi_xam', 'b2/khoi_xam.json'))}
    sl = open(ng('shotlist_luau', 'b6/ShotList.luau'), encoding='utf-8').read()
    sai = kiem_dinh_dang(nguon_raw)
    if sai:  # tập kiểu khác: báo gọn, không để lỗi KeyError nổ giữa chừng
        od = pathlib.Path(a.ra) if a.ra else ROOT / 'logs' / 'kiem_kich_ban'
        od.mkdir(parents=True, exist_ok=True)
        stem = f'{a.phim}_den{int(a.den)}'
        r = [{'luot': 0, 'muc': 'LOI', 'ma': 'L0.dinh_dang', 'ref': k, 'msg': m} for k, m in sai]
        (od / f'{stem}.json').write_text(json.dumps({'phim': a.phim, 'ket_qua': r}, ensure_ascii=False, indent=1), encoding='utf-8')
        md = [f'# Kiểm kịch bản {a.phim}: DỪNG vì định dạng dữ liệu khác định dạng tool', ''] + [f'- **LOI** `L0.dinh_dang` {k}: {m}' for k, m in sai]
        (od / f'{stem}.md').write_text(NL.join(md), encoding='utf-8')
        print(NL.join(md))
        return 1
    pc, the, cat, kx = nguon_raw['phan_canh'], nguon_raw['the'], nguon_raw['cat_shot'], nguon_raw['khoi_xam']
    lay = {l.get('id', l['shot']): l for l in nguon_raw['layout']}
    dope = {d.get('id', d['shot']): d for d in nguon_raw['dope_sheet']}
    sl_ids = set(re.findall(r'\["id"\]="([^"]+)"', sl))
    f_tbc, f_dmdc = ng('the_boi_canh', 'b1/the_boi_canh.json', False), ng('danh_muc_dao_cu', 'b1/danh_muc_dao_cu.json', False)
    tbc = jl(f_tbc)['canh'] if f_tbc and f_tbc.exists() else {}
    dmdc = jl(f_dmdc)['vat'] if f_dmdc and f_dmdc.exists() else {}
    kq = KQ()
    shots = [c for c in cat if c['t0'] < a.den]
    cau_set = sorted({c['cau'] for c in shots})
    pcd = {c['cau']: c for c in pc}
    tong_shot = len(shots)

    # ---------- L1 đủ ô ----------
    prev = None
    for c in shots:
        i = c['id']
        for ten, nguon in (('layout', lay), ('dope_sheet', dope)):
            if i not in nguon:
                kq.add(1, 'LOI', 'L1.thieu_nguon', i, f'shot thiếu trong {ten}')
        if i not in sl_ids:
            kq.add(1, 'LOI', 'L1.thieu_nguon', i, 'shot thiếu trong ShotList.luau')
        if prev and abs(prev['t1'] - c['t0']) > 0.011:
            kq.add(1, 'LOI', 'L1.gio_ho', i, f'shot trước kết thúc {prev["t1"]} nhưng shot này bắt đầu {c["t0"]}')
        d = dope.get(i)
        if d:
            if abs(d['start'] - c['t0']) > 0.011 or abs(d['end'] - c['t1']) > 0.011:
                kq.add(1, 'LOI', 'L1.gio_lech', i, f'dope {d["start"]}-{d["end"]} lệch cat_shot {c["t0"]}-{c["t1"]}')
            for v, vv in d['vai'].items():
                if not vv.get('mat') or not vv.get('anim') or not vv.get('nhip'):
                    kq.add(1, 'LOI', 'L1.thieu_o', i, f'{v}: thiếu mặt/anim/nhịp')
                for an in vv.get('anim', []):
                    if an['den'] > d['dai'] + 0.02:
                        kq.add(1, 'LOI', 'L1.anim_dai', i, f'{v}: anim "{an["ten"][:30]}" kết thúc {an["den"]} s > dài shot {d["dai"]} s')
        prev = c
    for n in cau_set:
        p = pcd.get(n)
        if not p:
            kq.add(1, 'LOI', 'L1.thieu_cau', n, 'câu không có trong phan_canh.json')
            continue
        for k in ('H', 'S', 'P', 'C', 'A'):
            if not str(p.get(k, '')).strip():
                kq.add(1, 'LOI', 'L1.thieu_o', f'câu {n}', f'ô {k} trống')
        for v in p['vai']:
            for k in ('vt', 'hd', 'mat', 'nhin', 'mieng', 'ghi'):
                if not str(v.get(k, '')).strip():
                    kq.add(1, 'LOI', 'L1.thieu_o', f'câu {n}', f'vai {v["vai"]}: ô {k} trống')
            if '⚠' in v['hd']:
                kq.add(1, 'CB', 'L1.dong_tac_chua_co', f'câu {n}', f'{v["vai"]}: {v["hd"]} (kho chưa có, cần cách xử lý)')

    # ---------- L2 tham chiếu chéo ----------
    cam_mat = set(dm['mat_cam'])
    sys.path.insert(0, str(ROOT / 'tools/kho_kit'))
    import mat_cam as MC  # danh sách mã cấm chung (cùng file với kiem_b5/kiem_b1); dope sheet chưa biết nhóm tuổi -> nhóm mặc định
    cam_mat |= MC.ma_cam_cua(None)
    ten_mat = set(the['ten']) | set(MC.bo_chinh_thuc())  # 1B: mọi mã trong 105 đều chọn được
    for c in shots:
        i = c['id']
        d, l = dope.get(i), lay.get(i)
        if not d or not l:
            continue
        if l['canh'] not in the['noi']:
            kq.add(2, 'LOI', 'L2.canh_la', i, f'cảnh {l["canh"]} không có trong the.json')
        for v, vv in d['vai'].items():
            for m in vv['mat']:
                if m['khoa'] not in ten_mat:
                    if m['khoa'].startswith('Specs'):
                        kq.add(2, 'CB', 'L2.mat_chua_khoa', i, f'{v}: mặt ghi "{m["khoa"]}", chưa khoá mã mặt cụ thể')
                    else:
                        kq.add(2, 'LOI', 'L2.mat_ngoai_kho', i, f'{v}: mặt {m["khoa"]} không có trong kho')
                if MC.ma_chi_can(m['khoa']) and l.get('co') not in ('can', 'dac_ta', 'dt'):
                    kq.add(2, 'CB', 'L2.mat_chi_can', i, f'{v}: mặt {m["khoa"]} chỉ dùng cận cảnh (cỡ shot: {l.get("co")})')
                if m['khoa'] in cam_mat:
                    kq.add(2, 'LOI', 'L2.mat_cam', i, f'{v}: mặt {m["khoa"]} bị cấm')
            for an in vv['anim']:
                mm = re.match(r'theo Specs Bước 5 câu (\d+)', an['ten'])
                if mm and int(mm.group(1)) != c['cau']:
                    kq.add(2, 'LOI', 'L2.specs_sai_cau', i, f'{v}: anim trỏ Specs câu {mm.group(1)} nhưng shot thuộc câu {c["cau"]}')
        for ref in l['phai_thay']:
            kind, _, name = ref.partition(':')
            if kind in ('mat', 'the') and name not in d['vai']:
                kq.add(2, 'LOI', 'L2.phai_thay_vang', i, f'cần thấy {ref} nhưng {name} không có trong dope sheet shot này')
            if kind in ('mat', 'the') and name in l['cat_nguoi']:
                kq.add(2, 'LOI', 'L2.phai_thay_bi_cat', i, f'{ref} vừa phải thấy vừa nằm trong cat_nguoi')
        for v in d['vai']:
            if v not in l['mark'] and v not in l['cat_nguoi']:
                kq.add(2, 'CB', 'L2.khong_mark', i, f'{v} có trong dope sheet nhưng không có mốc đứng trong layout')

    # ---------- L3 liên tục ----------
    last_the = {}
    last_pos = {}
    for c in shots:
        i = c['id']
        d, l = dope.get(i), lay.get(i)
        if not d:
            continue
        for e in sorted(d.get('dao_cu', []), key=lambda x: x['t']):
            if e['lenh'] == 'DatSo' and e['vat'].startswith('the:'):
                k = e['vat']
                if k in last_the and last_the[k] != e['gia']:
                    ok = any(abs(s['t'] - e['t']) <= 0.35 for s in d.get('am_thanh', []))
                    if not ok:
                        kq.add(3, 'LOI', 'L3.so_nhay_khong_tieng', i, f'{k}: {last_the[k]}→{e["gia"]} lúc {e["t"]} s không có âm cue kèm')
                last_the[k] = e['gia']
        for v, vv in d['vai'].items():
            if v in last_pos and l:
                (x0, z0, i0, n0) = last_pos[v]
                x1, z1 = vv['dich'][0], vv['dich'][2]
                dist = math.hypot(x1 - x0, z1 - z0)
                if n0 == c['cau'] and dist > 4:
                    vt = dist / max(d['dai'], 0.2)
                    if vt > 20:
                        kq.add(3, 'CB', 'L3.dich_chuyen', i, f'{v}: từ {i0} tới đây {dist:.1f} stud trong {d["dai"]:.2f} s = {vt:.0f} stud/s (>20)')
            last_pos[v] = (vv['dich'][0], vv['dich'][2], i, c['cau'])

    pre_cau = {}
    gp = dm.get('gio_preset', {})
    for c in shots:
        d = dope.get(c['id'])
        if not d:
            continue
        pr = d['preset']
        if c['cau'] in pre_cau and pre_cau[c['cau']][0] != pr and 'cắt lặp' not in pr and 'cắt lặp' not in pre_cau[c['cau']][0]:
            kq.add(3, 'LOI', 'L3.anh_sang_doi_giua_shot', c['id'], f'preset đổi {pre_cau[c["cau"]][0]} (shot {pre_cau[c["cau"]][1]}) → {pr} trong cùng câu {c["cau"]}')
        pre_cau[c['cau']] = (pr, c['id'])
        gio = (pcd.get(c['cau']) or {}).get('gio', '').lower()
        ok_set = None
        for k, v in gp.items():
            if k in gio:
                ok_set = (ok_set or set()) | set(v)
        if ok_set is not None and pr not in ok_set and 'cắt lặp' not in pr:
            kq.add(3, 'CB', 'L3.anh_sang_lech_gio', c['id'], f'giờ câu "{gio}" nhưng preset "{pr}" (cho phép: {sorted(ok_set)})')

    # ---------- L4 hình học ----------
    box_cung = [b for b in kx['khoi'] if b[2] in ('cung',)]
    for c in shots:
        i = c['id']
        d, l = dope.get(i), lay.get(i)
        if not d or not l:
            continue
        vs = list(d['vai'].items())
        for a1 in range(len(vs)):
            for b1 in range(a1 + 1, len(vs)):
                pa, pb = vs[a1][1]['dich'], vs[b1][1]['dich']
                dd = math.hypot(pa[0] - pb[0], pa[2] - pb[2])
                if dd < 1.2:
                    kq.add(4, 'CB', 'L4.hai_nguoi_chong', i, f'{vs[a1][0]} và {vs[b1][0]} cách nhau {dd:.2f} stud (hộp chồng)')
        mp = l['may']
        for key in ('p', 'p2'):
            p = mp.get(key)
            if not p:
                continue
            for b in box_cung:
                if b[3] < p[0] < b[4] and b[5] < p[1] < b[6] and b[7] < p[2] < b[8]:
                    kq.add(4, 'LOI', 'L4.may_trong_khoi', i, f'máy ({key}) nằm trong khối cứng {b[0]} ({b[1]})')
        vz = (tbc.get(l['canh']) or {}).get('vung_xz', {})
        if vz:
            for v, vv in d['vai'].items():
                x, _, z = vv['dich']
                if not any(b[0] - 8 <= x <= b[1] + 8 and b[2] - 8 <= z <= b[3] + 8 for b in vz.values()):
                    kq.add(4, 'CB', 'L4.chu_the_ngoai_canh', i, f'{v} ở ({x:.0f},{z:.0f}) ngoài mọi vùng khối xám của cảnh {l["canh"]}')
        pmay = mp.get('p')
        if pmay and d['vai']:
            dmin = min(math.dist(pmay, vv['dich']) for vv in d['vai'].values())
            if dmin < 1.0:
                kq.add(4, 'LOI', 'L4.may_trong_nguoi', i, f'máy cách chủ thể gần nhất {dmin:.2f} stud (<1)')
            elif dmin > 90:
                kq.add(4, 'CB', 'L4.may_qua_xa', i, f'máy cách chủ thể gần nhất {dmin:.0f} stud (>90)')
        for ref in l['phai_thay']:
            if ref.startswith('vat:'):
                nm = ref[4:]
                for key in (f'DaoCu6/{nm}', f'DoVat/{nm}', f'VoDaoCu/{nm}'):
                    if key in dmdc:
                        h = dmdc[key]['cao_nhat_stud']
                        if h > 30 or h < 0.1:
                            kq.add(4, 'CB', 'L4.co_dao_cu_la', i, f'{nm}: cao nhất {h} stud (người ~6,1): kiểm cố ý')
                        break
        nhin = mp.get('nhin'); p = mp.get('p')
        if p and nhin and math.dist(p, nhin) < 1.0:
            kq.add(4, 'LOI', 'L4.may_nhin_sat', i, 'máy nhìn vào điểm cách <1 stud')
        for v, vv in d['vai'].items():
            x, y, z = vv['dich']
            for b in box_cung:
                if b[3] < x < b[4] and b[7] < z < b[8] and b[5] < y + 1.0 < b[6] - 0.5:
                    kq.add(4, 'CB', 'L4.nguoi_trong_khoi', i, f'{v} ở ({x:.0f},{y:.1f},{z:.0f}) nằm trong khối {b[0]}')
                    break

    # ---------- L5 hồi quy: lời → hình, luật rút từ lỗi 26–27/11 ----------
    phai_cau = collections.defaultdict(set)
    for c in cat:
        l = lay.get(c['id'])
        if l:
            for r in l['phai_thay']:
                phai_cau[c['cau']].add(r)
            for e in dope.get(c['id'], {}).get('dao_cu', []):
                phai_cau[c['cau']].add(e['vat'])
    for n in cau_set:
        p = pcd.get(n)
        if not p:
            continue
        phai = phai_cau[n]
        phai_txt = ' '.join(bo_dau(x.replace('_', ' ')) for x in phai)
        phai_txt = re.sub(r'([a-z])([A-Z])', r'\1 \2', phai_txt)
        for it in [x.strip() for x in re.split(r'[,;]', p['P']) if x.strip()]:
            t = bo_dau(it)
            ma = None
            if re.search(r'co', t):
                ok = bool(re.search(r'co|co ', phai_txt)); ma = 'L5.thieu_co'
            elif re.search(r'bien|bang|nhan', t):
                ok = any(x.startswith('bien:') for x in phai) or bool(re.search(r'\b(bien|bang)', phai_txt)); ma = 'L5.thieu_bien'
            elif re.search(r'\bca\b|ca (to|vang|tre|treo)|\bca$', t):
                ok = bool(re.search(r'\bca', phai_txt)); ma = 'L5.thieu_ca'
            elif re.search(r'\bcan\b|^can', t) or 'can ' in t:
                ok = bool(re.search(r'\bcan', phai_txt)); ma = 'L5.thieu_can'
            elif 'the' in t.split():
                ok = any(x.startswith('the:') for x in phai); ma = 'L5.thieu_the'
            else:
                tu = [w for w in re.findall(r'[a-z]{3,}', t) if w not in dm['dung_bo']]
                ok = (not tu) or any(w in phai_txt for w in tu); ma = 'L5.vat_khong_thay'
            if not ok:
                muc = 'CB' if ma == 'L5.vat_khong_thay' else 'LOI'
                kq.add(5, muc, ma, f'câu {n}', f'P ghi "{it}" nhưng không thấy hình tương ứng trong phai_thay/dao_cu của câu; có: {sorted(phai)[:8]}')

    # ---------- tổng hợp ----------
    dem = collections.Counter((r['luot'], r['muc']) for r in kq.r)
    out = {'phim': a.phim, 'den_giay': a.den, 'so_shot': tong_shot, 'cau': cau_set,
           'dem': {f'L{k[0]}.{k[1]}': v for k, v in sorted(dem.items())}, 'ket_qua': kq.r}
    od = pathlib.Path(a.ra) if a.ra else ROOT / 'logs' / 'kiem_kich_ban'
    od.mkdir(parents=True, exist_ok=True)
    stem = f'{a.phim}_den{int(a.den)}'
    (od / f'{stem}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    md = [f'# Kiểm kịch bản {a.phim} · shot bắt đầu < {a.den:g} s ({tong_shot} shot, câu {cau_set[0]}–{cau_set[-1]})', '',
          '| Lượt | LOI | CB |', '|---|---|---|']
    for L, ten in ((1, 'Đủ ô'), (2, 'Tham chiếu chéo'), (3, 'Liên tục'), (4, 'Hình học'), (5, 'Hồi quy lời→hình')):
        md.append(f'| L{L} {ten} | {dem.get((L, "LOI"), 0)} | {dem.get((L, "CB"), 0)} |')
    md.append('')
    for L in range(1, 6):
        rs = [r for r in kq.r if r['luot'] == L]
        if rs:
            md.append(f'## L{L}')
            for r in rs:
                md.append(f'- **{r["muc"]}** `{r["ma"]}` {r["ref"]}: {r["msg"]}')
            md.append('')
    (od / f'{stem}.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md[:9]))
    print('->', od / f'{stem}.md')
    return 0 if not any(r['muc'] == 'LOI' for r in kq.r) else 1


if __name__ == '__main__':
    sys.exit(main())
