"""1J ở cuối Bước 1 (chưa có shot/layout): kiểm theo CÂU, không mở Studio.

kiem_kich_ban.py cần b6/* và b2/* (shot, layout, khối xám) nên chỉ chạy được từ Bước 6.
File này chạy 5 lượt ở phạm vi B1:
  L1 đủ ô (mọi câu duyệt có dòng 1D, ô H S P C A T + ô vai) · ⚠ động tác ngoài kho = CB
  L2 tham chiếu chéo (nơi có trong the.json, mã mặt có trong kho TFE, không mặt cấm)
  L3 liên tục (giờ câu khớp được preset; nơi đổi phải có ghi chuyển cảnh ở ô C)
  L4 hình học: CHƯA (cần layout B6) → ghi 1 dòng CB
  L5 hồi quy lời→hình (mỗi từ đỏ có mặt trong ô H hoặc R của câu; ≤1 từ đỏ mỗi cụm, H9)
Lệnh: python -I -X utf8 tools/kiem_kich_ban/kiem_b1.py --phim <thư mục chạy>
Ra logs/kiem_kich_ban/<phim>_b1.md + .json; mã thoát 1 nếu có LOI.
"""
import argparse, collections, json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/kho_kit'))
import mat_cam as MC  # bảng mã cấm chung theo nhóm tuổi + RenderOK


def jl(p):
    return json.load(open(p, encoding='utf-8'))


def bo_dau(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')


def ma_mat(o):
    """'11·2→nghi_ngo·2 ở "x"' -> ['11', 'nghi_ngo']"""
    o = re.sub(r'\s+ở\s+"[^"]*"', '', o)
    return [p.split('·')[0].strip() for p in o.split('→') if p.strip()]


def loi_da_khoa(P):
    """N1 (07/12): tập chuyển từ V4.2 (b1/khoa_dau_vao.json do tools/v32/v42_sang_v32.py ghi) có lời người dùng đã khoá:
    chỉ tính khi sha256 file lời khớp cả khoa_dau_vao.json lẫn khoa_loi.md. Tập không có file này: False (như cũ)."""
    import hashlib
    try:
        L = jl(P / 'b1' / 'khoa_dau_vao.json')['loi']
        h = hashlib.sha256((P / L['tep']).read_bytes()).hexdigest()
        return h == L['sha256'] and h in (P / L['khoa_loi']).read_text(encoding='utf-8')
    except (OSError, KeyError, TypeError, ValueError):
        return False


def loi_cua_nguoi_dung(P):
    """Tập có phiếu và lời do người dùng đưa. Tập cũ không có phiếu: False (chạy y như trước)."""
    if loi_da_khoa(P):
        return True
    f = P / 'b0' / 'phieu_dau_vao.json'
    if not f.exists():
        return False
    ph = jl(f)
    return ph.get('nhanh') == 'B' or bool(ph.get('kich_ban_chu') or (ph.get('a') or {}).get('kich_ban_chu'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True)
    ap.add_argument('--render-ok', dest='render_ok', help='bảng RenderOK (mặc định tools/mat_dong/kiem_hien/render_ok.json nếu có)')
    a = ap.parse_args()
    P = ROOT / a.phim
    dm = jl(pathlib.Path(__file__).with_name('danh_muc_bao.json'))
    pc = {c['cau']: c for c in jl(P / 'b1/phan_canh.json')}
    the = jl(P / 'b1/the.json')
    bang = jl(P / 'b1/bang_duyet_thoai.json')['cau']
    if not isinstance(the, dict) or not isinstance(the.get('ten'), (dict, list)):
        print('LOI L2.the_thieu_ten b1/the.json thiếu bảng "ten" (mã mặt → tên): sinh lại the.json ở 1B'); return 1
    kho = set(the['ten']) | set(the.get('ten_cu', {})) | set(MC.bo_chinh_thuc())  # 1B: chọn trong đủ 105 mã
    dan = MC.DanVai(the)
    cam = set(the.get('mat_cam', dm['mat_cam']))
    r = []
    try:
        rok = MC.doc_render_ok(a.render_ok)
    except ValueError as e:
        rok = None
        r.append({'luot': 2, 'muc': 'LOI', 'ma': 'L2.render_ok_hong', 'ref': 'render_ok', 'msg': str(e)})
    loi_nguoi_dung = loi_cua_nguoi_dung(P)  # nhánh B, hoặc A có kịch bản chữ sẵn: luật lời thành CB, không đòi sửa chữ
    add = lambda L, m, ma, ref, msg: r.append({'luot': L, 'muc': m, 'ma': ma, 'ref': str(ref), 'msg': msg})

    # L1
    for b in bang:
        n = b['cau']
        p = pc.get(n)
        if not p:
            add(1, 'LOI', 'L1.thieu_cau', f'câu {n}', 'câu duyệt không có dòng trong phan_canh.json'); continue
        for k in ('H', 'S', 'P', 'C', 'A', 'T'):
            if not str(p.get(k, '')).strip():
                add(1, 'LOI', 'L1.thieu_o', f'câu {n}', f'ô {k} trống')
        if not p['vai']:
            if str(p.get('T', '')).startswith('ĐT'):
                add(1, 'CB', 'L1.cau_chen_vat', f'câu {n}', 'câu chèn đặc tả vật, không vai (lời đọc trên hình)')
            else:
                add(1, 'LOI', 'L1.thieu_o', f'câu {n}', 'không có vai nào')
        for v in p['vai']:
            for k in ('vt', 'hd', 'mat', 'nhin', 'mieng', 'ghi'):
                if not str(v.get(k, '')).strip():
                    add(1, 'LOI', 'L1.thieu_o', f'câu {n}', f'{v["vai"]}: ô {k} trống')
            if '⚠' in v['hd']:
                add(1, 'CB', 'L1.dong_tac_chua_co', f'câu {n}', f'{v["vai"]}: {v["hd"]} (xử lý ở 1F)')
    for n in pc:
        if n not in {b['cau'] for b in bang}:
            add(1, 'LOI', 'L1.cau_thua', f'câu {n}', 'có trong phan_canh nhưng không có trong bảng duyệt')

    # L2
    for n, p in pc.items():
        for noi in p['noi'].split('→'):
            if noi.strip() not in the['noi']:
                add(2, 'LOI', 'L2.canh_la', f'câu {n}', f'nơi {noi} không có trong the.json')
        for v in p['vai']:
            if v['mat'].strip() in ('—', '-'):
                add(2, 'CB', 'L2.mat_trong', f'câu {n}', f'{v["vai"]}: mặt "—" (phải là vai không lộ mặt)'); continue
            for m in ma_mat(v['mat']):
                if m not in kho:
                    add(2, 'LOI', 'L2.mat_ngoai_kho', f'câu {n}', f'{v["vai"]}: mặt "{m}" không có trong kho TFE')
                elif m in cam:
                    add(2, 'LOI', 'L2.mat_cam', f'câu {n}', f'{v["vai"]}: mặt {m} bị cấm')
                else:
                    for ma_loi, tb in MC.kiem_o(m, dan.cua(v['vai'], v)[0], rok):
                        add(2, 'LOI', 'L2.mat_cam' if ma_loi == 'cam' else 'L2.mat_chua_kiem_hien', f'câu {n}', f'{v["vai"]}: {tb}')

    # H16: ô mặt 1E phải có mức; một vai không lặp một mã quá nửa số câu
    dung = collections.defaultdict(collections.Counter)
    for n, p in pc.items():
        for v in p['vai']:
            for o in re.sub(r'\s+ở\s+"[^"]*"', '', v['mat']).split('→'):
                o = o.strip()
                if o in ('', '—', '-'): continue
                dung[v['vai']][o.split('·')[0].strip()] += 1
                if not re.search(r'·\s*[123]$', o):
                    add(2, 'CB', 'L2.mat_thieu_muc', f'câu {n}', f'{v["vai"]}: mặt "{o}" thiếu mức (ghi mã·mức, ví dụ 22·2)')
    for vai, d in dung.items():
        m, so_lan = d.most_common(1)[0]; tong = sum(d.values())
        if so_lan >= 5 and so_lan * 2 > tong:
            add(2, 'CB', 'L2.mat_lap', vai, f'mã {m} lặp {so_lan}/{tong} ô: đổi mã gần nghĩa hoặc đổi mức')

    # N7: dáng ↔ tuổi mặt · N1: mã chỉ dùng cận cảnh
    for e in dan.loi:
        add(2, 'LOI', 'L2.dang_tuoi', 'the.json', e)
    if not dan.khai:
        add(2, 'CB', 'L2.dang_tuoi_chua_khai', 'the.json', 'chưa khai dien_vien {vai: {dang, nhom_tuoi}} (tập mới phải khai, xem 1B)')
    bao = set()
    for n, p in pc.items():
        for v in p['vai']:
            e = dan.cua(v['vai'], v)[1]
            if e and e not in bao:
                bao.add(e)
                add(2, 'LOI', 'L2.dang_tuoi', f'câu {n}', e)
            can = MC.ma_chi_can(v['mat'])
            if can and not re.search(r'\b(ĐT|TC|C)\b', str(p.get('T', ''))):
                add(2, 'CB', 'L2.mat_chi_can', f'câu {n}', f'{v["vai"]}: mặt {", ".join(can)} chỉ dùng cận cảnh (ô T "{p.get("T", "")}")')

    # L3
    truoc = None
    for n in sorted(pc):
        p = pc[n]
        gio = p.get('gio', '')
        if not any(k in gio for k in dm['gio_preset']):
            add(3, 'LOI', 'L3.gio_khong_preset', f'câu {n}', f'giờ "{gio}" không khớp preset nào')
        if truoc and truoc['noi'].split('→')[-1] != p['noi'].split('→')[0] and not re.search(r'cắt|whip|chuyển|qua', p['C']):
            add(3, 'CB', 'L3.doi_noi_khong_ghi', f'câu {n}', f'{truoc["noi"]}→{p["noi"]} nhưng ô C "{p["C"]}" không ghi cách chuyển')
        truoc = p

    # L4
    add(4, 'CB', 'L4.chua_co_layout', 'B1', 'hình học (máy, mốc đứng, khối xám) chỉ đo được từ B6: chạy kiem_kich_ban.py sau B6')

    # L5
    for b in bang:
        n = b['cau']
        p = pc.get(n)
        if not p:
            continue
        hinh = bo_dau(p['H'] + ' ' + ' '.join(p.get('R', [])))
        for d in b.get('do', []):
            if bo_dau(d) not in hinh:
                add(5, 'LOI', 'L5.do_khong_hinh', f'câu {n}', f'từ đỏ "{d}" không có đỉnh hình trong ô H/R')
        for c in b['cum']:
            if c['cum'].count('*') > 2:
                add(5, 'CB' if loi_nguoi_dung else 'LOI', 'L5.hai_do_mot_cum', f'câu {n}', f'cụm "{c["cum"]}" có >1 từ đỏ (H9)')

    dem = collections.Counter((x['luot'], x['muc']) for x in r)
    od = ROOT / 'logs' / 'kiem_kich_ban'
    od.mkdir(parents=True, exist_ok=True)
    stem = f'{pathlib.Path(a.phim).name}_b1'
    (od / f'{stem}.json').write_text(json.dumps({'phim': a.phim, 'pham_vi': 'B1 theo câu', 'so_cau': len(pc),
        'dem': {f'L{k[0]}.{k[1]}': v for k, v in sorted(dem.items())}, 'ket_qua': r}, ensure_ascii=False, indent=1), encoding='utf-8')
    md = [f'# Kiểm kịch bản B1 {a.phim} · {len(pc)} câu (theo câu, chưa có shot)', '', '| Lượt | LOI | CB |', '|---|---|---|']
    for L, ten in ((1, 'Đủ ô'), (2, 'Tham chiếu chéo'), (3, 'Liên tục'), (4, 'Hình học (chờ B6)'), (5, 'Hồi quy lời→hình')):
        md.append(f'| L{L} {ten} | {dem.get((L, "LOI"), 0)} | {dem.get((L, "CB"), 0)} |')
    md.append('')
    for L in range(1, 6):
        rs = [x for x in r if x['luot'] == L]
        if rs:
            md.append(f'## L{L}')
            md += [f'- **{x["muc"]}** `{x["ma"]}` {x["ref"]}: {x["msg"]}' for x in rs]
            md.append('')
    (od / f'{stem}.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md[:9]))
    for x in r:
        if x['muc'] == 'LOI':
            print('LOI', x['ma'], x['ref'], x['msg'])
    print('->', od / f'{stem}.md')
    return 1 if any(x['muc'] == 'LOI' for x in r) else 0


if __name__ == '__main__':
    sys.exit(main())
