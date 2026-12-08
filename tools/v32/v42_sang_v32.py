"""Chuyển tập V4.2 (lời đã khoá + giọng + hồ sơ) sang khung Bước 1 của V3.2 (hội đồng 07/12, N1).

Lệnh:  python -I -X utf8 tools/v32/v42_sang_v32.py --tu <tập V4.2> --ra <thư mục tập V3.2> [--ghi-de] [--chi-kich-ban]
--chi-kich-ban: V3.2 độc lập, chỉ lấy kịch bản (KICH_BAN: lời, khoá lời, kinh thánh, giọng, truyen.json, phiếu); KHÔNG đọc/chép
ho_so, cam_xuc, canh, phan_vai_day, kho động tác; ô chỗ đứng/nhìn/ý diễn/mặt, dáng, nhóm tuổi để trống + ghi `viet_tay`.
Nên chạy SAU `khoa_quay.py <ra> mo` để file sinh ra mới hơn lúc mở bản; đầu vào chép sang giữ nguyên giờ file
và được khoa_quay nhận theo sha256 trong b1/khoa_dau_vao.json (neo vào sha256 của khoa_loi.md).

Đọc (chỉ đọc, không ghi vào tập V4.2):
  nguon/loi.txt (dòng `câu|nhịp|cảm xúc|vai|lời`, *từ đỏ*), b1/khoa_loi.md (sha256 lời), b1/kinh_thanh.md,
  giong_ghep/giong.json (+ ca_bai.mp3), nguon/ho_so.json, tap/nguon/truyen.json, tap/nguon/canh.json,
  tap/nguon/phan_vai_day.json (khối câu 1D + chỗ đứng, nhìn, ý diễn), nguon/cam_xuc.txt (mặt theo câu), b0/phieu_dau_vao.json
Ghi vào <ra>:
  b0/dau_vao/*            bản chép y nguyên đầu vào đã khoá (copy2, giữ giờ file)
  b0/phieu_dau_vao.json   chép phiếu (kiem_b1 đọc nhánh)
  b1/khoa_dau_vao.json    tệp + sha256 + nguồn của mọi bản chép và file sinh
  b1/bang_duyet_thoai.json  lời Y NGUYÊN lời đã khoá, giờ câu từ giọng (dài câu + nghỉ), cụm sub ước theo âm tiết
  b1/phan_canh.json       1D theo câu (H S P C A T, R từ đỏ) + 1E theo vai; ô không suy ra được để TRỐNG và ghi
                          vào `viet_tay` của dòng đó (máy chấm sẽ đỏ đúng ô đó cho người viết tay)
  b1/the.json             nơi, giờ, mã mặt → tên (TFE 105 mã), dàn vai {dang, nhom_tuoi}, mốc
  b1/kiem_ke.json         mỗi khối/đạo cụ một dòng, trạng thái CHUA, phương án để trống (B2 dựng map mới)
  b1/kich_ban_phan_vai.md 1A kinh thánh + 1C lời + danh sách ô VIẾT TAY
  b0/kho_dong_tac.json    chép kho động tác của tập V4.2 nếu chưa có (ghi ở mục 'sinh', không miễn; 0b quét lại từ place)
Không sinh chot_truoc_dung.md (người dùng chốt).
"""
import argparse, hashlib, json, pathlib, re, shutil, subprocess, sys, time, unicodedata

G = pathlib.Path(__file__).resolve().parents[2]
VT = 'VIẾT TAY'
CO = {'rong': 'T', 'trung': 'TR', 'can': 'C', 'dac_ta': 'ĐT'}
CHEP = [  # (nguồn trong tập V4.2, đích trong tập V3.2)
    ('nguon/loi.txt', 'b0/dau_vao/loi.txt'),
    ('b1/khoa_loi.md', 'b0/dau_vao/khoa_loi.md'),
    ('b1/kinh_thanh.md', 'b0/dau_vao/kinh_thanh.md'),
    ('giong_ghep/giong.json', 'b0/dau_vao/giong.json'),
    ('giong_ghep/ca_bai.mp3', 'b0/dau_vao/ca_bai.mp3'),
    ('nguon/ho_so.json', 'b0/dau_vao/ho_so.json'),
    ('nguon/cam_xuc.txt', 'b0/dau_vao/cam_xuc.txt'),
    ('tap/nguon/truyen.json', 'b0/dau_vao/truyen.json'),
    ('tap/nguon/canh.json', 'b0/dau_vao/canh.json'),
    ('b0/phieu_dau_vao.json', 'b0/dau_vao/phieu_dau_vao.json'),
]

KICH_BAN = {  # tập nguồn tương đối được phép khi bật --chi-kich-ban
    'nguon/loi.txt', 'b1/khoa_loi.md', 'b1/kinh_thanh.md', 'giong_ghep/giong.json',
    'giong_ghep/ca_bai.mp3', 'tap/nguon/truyen.json', 'b0/phieu_dau_vao.json',
}


def jl(f):
    return json.loads(pathlib.Path(f).read_text(encoding='utf-8'))


def s256(f):
    return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()


def bo_dau(s):
    s = unicodedata.normalize('NFD', str(s).lower()).replace('đ', 'd')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def doc_khoa(T):
    """(tệp lời, sha256) trong b1/khoa_loi.md; dừng nếu lời hiện tại lệch khoá."""
    t = (T / 'b1/khoa_loi.md').read_text(encoding='utf-8')
    tep = re.search(r'File lời:\s*`?([^\s`]+)', t); h = re.search(r'sha256:\s*`?([0-9a-f]{64})', t)
    if not (tep and h):
        sys.exit('b1/khoa_loi.md không có "File lời" và "sha256"')
    if s256(T / tep[1]) != h[1]:
        sys.exit(f'{tep[1]} đã đổi sau khi khoá (sha256 lệch khoa_loi.md): không chuyển')
    if not re.search(r'Duyệt 2:\s*đạt', t):
        sys.exit('khoa_loi.md chưa ghi "Duyệt 2: đạt"')
    return tep[1], h[1]


def doc_loi(f):
    """[(câu, nhịp, cảm xúc, vai, lời có *đỏ*)] từ khối BAI."""
    R = []
    for x in pathlib.Path(f).read_text(encoding='utf-8').splitlines():
        m = re.fullmatch(r'(\d+)\|(\d+)\|(-?\d+)\|([A-Z]+)\|(.+)', x.strip())
        if m:
            R.append((int(m[1]), int(m[2]), int(m[3]), m[4], m[5].strip()))
    if [r[0] for r in R] != list(range(1, len(R) + 1)):
        sys.exit('loi.txt: số câu không liền 1..n')
    return R


def doc_cam_xuc(f):
    """{(mã vai, câu): (ô mặt, ghi)}"""
    R, vai = {}, None
    for x in pathlib.Path(f).read_text(encoding='utf-8').splitlines() if pathlib.Path(f).exists() else []:
        x = x.strip()
        if x.startswith('@'):
            vai = x[1:].strip()
        elif vai and re.match(r'\d+\|', x):
            c = x.split('|')
            R[(vai, int(c[0]))] = (c[1].strip(), c[2].strip() if len(c) > 2 else '')
    return R


def cum_sub(loi, t0, dai):
    """Chia lời thành cụm 2–4 từ, không cắt giữa *từ đỏ*; giờ ước theo độ dài từ (giọng không có giờ từng chữ)."""
    tu = loi.split()
    w = [max(1.0, len(re.sub(r'\W', '', x)) / 3.5) for x in tu]
    tong = sum(w); gio, t = [], t0
    for x in w:
        gio.append(round(t, 3)); t += dai * x / tong
    C, cur, trong = [], [], False
    do_trong = lambda c: sum(tu[i].startswith('*') or tu[i].startswith('"*') for i in c)
    for i, x in enumerate(tu):
        if not trong and cur and '*' in x and do_trong(cur):  # H9: mỗi cụm ≤ 1 từ đỏ
            C.append(cur); cur = []
        cur.append(i)
        trong ^= x.count('*') % 2 == 1
        if not trong and (len(cur) >= 4 or (len(cur) >= 2 and re.search(r'[,.:!?"]$', x))):
            C.append(cur); cur = []
    if cur:
        if C and len(cur) == 1 and not trong and do_trong(C[-1] + cur) <= 1:
            C[-1] += cur
        else:
            C.append(cur)
    cum = [{'cum': ' '.join(tu[i] for i in c), 't0': gio[c[0]]} for c in C]
    do, do_t = [], []
    for m in re.finditer(r'\*([^*]+)\*', loi):
        d = m[1].strip(' ,.:!?"'); do.append(d)
        k = len(loi[:m.start()].split()); do_t.append({'tu': d, 't': gio[min(k, len(gio) - 1)]})
    return cum, do, do_t


def doi_T(s):
    """shot_goi_y V4.2 'trung CM từ đầu câu: mô tả; ...' -> 'TR: mô tả → ...' (cỡ V3.2)."""
    o = []
    for p in [x.strip() for x in s.split('; ') if x.strip()]:
        co = CO.get(p.split()[0]); mo = p.split(':', 1)[1].strip() if ':' in p else p
        if not co:
            return ''
        o.append(f'{co}: {mo}')
    return ' → '.join(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tu', required=True); ap.add_argument('--ra', required=True); ap.add_argument('--ghi-de', action='store_true')
    ap.add_argument('--chi-kich-ban', action='store_true')
    a = ap.parse_args()
    T = pathlib.Path(a.tu); T = T if T.is_absolute() else G / T
    R = pathlib.Path(a.ra); R = R if R.is_absolute() else G / R
    if R.resolve() == T.resolve() or T.resolve() in R.resolve().parents:
        sys.exit('--ra không được nằm trong tập V4.2 nguồn')
    if (R / 'tap.json').exists() and jl(R / 'tap.json').get('quy_trinh') != 'v32':
        sys.exit(f'{R / "tap.json"} thiếu "quy_trinh": "v32": không ghi vào tập này')
    if (R / 'b1/phan_canh.json').exists() and not a.ghi_de:
        sys.exit(f'đã có {R / "b1/phan_canh.json"} (có thể đã viết tay): thêm --ghi-de nếu thật muốn sinh lại')
    tep_loi, sha_loi = doc_khoa(T)
    LOI = doc_loi(T / tep_loi)
    GI = jl(T / 'giong_ghep/giong.json')
    CK = a.chi_kich_ban
    tr = jl(T / 'tap/nguon/truyen.json')
    if CK:  # không đọc hình: canh, phan_vai_day, cam_xuc
        canh = {'': {}}; pv = {'khoi': [], 'cau': {}}; cx = {}
    else:
        canh = jl(T / 'tap/nguon/canh.json')
        pv = jl(T / 'tap/nguon/phan_vai_day.json'); cx = doc_cam_xuc(T / 'nguon/cam_xuc.txt')
    tap = jl(T / 'tap.json') if (T / 'tap.json').exists() else {}
    ten = {v['ma']: v['ten'] for v in tr['vai']}
    if 'GA' not in ten and 'TOI' in ten:
        ten['GA'] = ten['TOI']  # lời dùng mã GA, truyen.json dùng TOI (NHẸ-1)
    NHIP = tr.get('nhip') or {}  # truyen.json bảng 2 không có khoá nhip (NẶNG-1)
    noi_ma = next(iter(canh)); noi = canh[noi_ma]
    m = None if CK else re.search(rf'^C1 {noi_ma} (\S+)', (T / 'tap/nguon/dien.txt').read_text(encoding='utf-8'), re.M) if (T / 'tap/nguon/dien.txt').exists() else None
    gio = m[1] if m else ''

    # giờ câu = giờ thật trong ca_bai.mp3 (dài câu + nghỉ đều), như tools/phim/gio_shot.lich
    nghi = float(tap.get('giong_nghi', 0.25)); t, GIO = 0.0, {}
    for n, *_ in LOI:
        g = GI[str(n)]
        if bo_dau(re.sub(r'\*', '', g['loi'])).strip() != bo_dau(re.sub(r'\*', '', LOI[n - 1][4])).strip():
            sys.exit(f'câu {n}: lời trong giong.json khác lời đã khoá')
        GIO[n] = (round(t, 3), round(t + g['dai'], 3)); t += g['dai'] + nghi
    tong = round(t, 3); canh_bao = []
    try:
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(T / 'giong_ghep/ca_bai.mp3')],
                                 capture_output=True, text=True).stdout.strip())
        if abs(d - tong) > .3:
            canh_bao.append(f'ca_bai.mp3 dài {d:.2f}s, giờ tính {tong:.2f}s: kiểm lại nghỉ giữa câu')
    except Exception:
        canh_bao.append('không đo được ca_bai.mp3 (thiếu ffprobe?)')

    # 0. chép đầu vào đã khoá
    chep = []
    for nguon, dich in CHEP:
        if CK and nguon not in KICH_BAN:
            continue
        if (T / nguon).exists():
            (R / dich).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(T / nguon, R / dich)
            chep.append({'tep': dich, 'sha256': s256(R / dich), 'nguon': f'{T.name}/{nguon}'})
    shutil.copy2(T / 'b0/phieu_dau_vao.json', R / 'b0/phieu_dau_vao.json')
    chep.append({'tep': 'b0/phieu_dau_vao.json', 'sha256': s256(R / 'b0/phieu_dau_vao.json'), 'nguon': f'{T.name}/b0/phieu_dau_vao.json'})
    kho = []  # kho động tác của tập V4.2 (kiem_dien b1 cần): chép sang nhưng KHÔNG tính là đã khoá; 0b quét lại từ place thì ghi đè
    if not CK and (T / 'b0/kho_dong_tac.json').exists() and not (R / 'b0/kho_dong_tac.json').exists():
        shutil.copy2(T / 'b0/kho_dong_tac.json', R / 'b0/kho_dong_tac.json')
        kho.append({'tep': 'b0/kho_dong_tac.json', 'sha256': s256(R / 'b0/kho_dong_tac.json'), 'nguon': f'{T.name}/b0/kho_dong_tac.json'})

    # 1C+. bảng duyệt thoại
    bang = []
    for n, nh, cxs, vai, loi in LOI:
        t0, t1 = GIO[n]; cum, do, do_t = cum_sub(loi, t0, t1 - t0)
        tho = ' / '.join(re.findall(r'"([^"]+)"', loi)).replace('*', '')
        bang.append({'cau': n, 'nhip': f'{nh}. {NHIP.get(str(nh), "")}', 'vai': 'Kể' if vai == 'TOI' or vai == 'GA' else ten.get(vai, vai),
                     'loi': loi.replace('*', ''), 'loi_thoai': tho, 'so_tu': len(loi.split()), 't0': t0, 't1': t1, 'cum': cum, 'do': do, 'do_t': do_t,
                     'nghe_lai': 'giờ câu từ giong.json; giờ cụm ước theo độ dài từ', 'cam_xuc': cxs, 'noi_vai': vai})
    kd = (T / 'b1/khoa_loi.md').read_text(encoding='utf-8')
    BD = {'kq': 'Duyệt 2: đạt' + (' · Duyệt 3: đạt' if re.search(r'Duyệt 3:\s*đạt', kd) else '') + f' (b1/khoa_loi.md, sha256 {sha_loi[:12]})',
          'nhip': f'{len(NHIP) or len({l[1] for l in LOI})} nhịp; kiểu mở {tr.get("kieu_mo", "")}', 'cau': bang}

    # 1D + 1E. phân cảnh
    khoi = {}
    for k in pv['khoi']:
        khoi.setdefault(k['cau'], []).append(k)
    mark = noi.get('mark', {}); PC, VTAY = [], []
    for b in bang:
        n = b['cau']; c = pv['cau'].get(str(n)) or {}; vt = []
        p = {'cau': n, 'noi': noi_ma, 't0': b['t0'], 't1': b['t1'], 'het': b['t1'], 'gio': gio, 'khoanh_khac': c.get('boi_canh', ''),
             'H': c.get('hinh_chung_minh', ''), 'S': c.get('trang_thai', ''), 'P': c.get('dao_cu', ''), 'C': c.get('chuyen_vao', ''),
             'A': c.get('am_thanh', ''), 'T': doi_T(c.get('shot_goi_y', '')), 'R': []}
        if c.get('tu_do_dinh'):
            p['R'].append(c['tu_do_dinh'])
        hinh = bo_dau(p['H'] + ' ' + ' '.join(p['R']))
        for d in b['do']:
            if bo_dau(d) not in hinh:
                vt.append(f'R: từ đỏ "{d}" chưa có đỉnh hình (ghi "{d}=…")')
        for o in 'HSPCAT':
            if not str(p[o]).strip():
                vt.append(f'ô {o}')
        if CK:  # nơi, giờ để trống ở chế độ chỉ kịch bản: ghi viết tay
            vt += ['ô nơi (the.json noi + phan_canh noi)', 'ô giờ (preset giờ)']
        p['vai'] = []
        ks = khoi.get(n, [])
        if CK:  # không có khối 1D: mỗi câu một hàng vai theo cột vai của loi.txt, mọi ô hình để viết tay
            ks = [{'vai': b['noi_vai']}]
        for k in ks:
            nh0 = (k.get('nhip') or [{}])[0]; ma = k['vai']; mat, ghi_cx = cx.get((ma, n), ('', ''))
            toa = mark.get(k.get('moc'), [])
            nhin = re.sub(r'^đầu câu nhìn\s*', '', k.get('nhin', '')).strip()
            noi_ma_vai = b['noi_vai'] == ma and b['loi_thoai']
            v = {'vai': ten.get(ma, ma), 'ma': ma,
                 'vt': f'{k.get("moc", "")} ({toa[0]}; {toa[1]})' + (f', hướng @{ten.get(nh0["nhin"].lstrip("@"), nh0["nhin"].lstrip("@"))}' if nh0.get('nhin') else '') if toa else '',
                 'hd': '', 'mat': mat, 'nhin': nhin, 'mieng': 'nói' if noi_ma_vai else 'ngậm', 'ghi': k.get('y') or ghi_cx,
                 'nhip': [], 'moc_dau': k.get('moc', ''), 'moc_cuoi': k.get('moc', '')}
            if noi_ma_vai:
                v['loi_thoai'] = b['loi_thoai']
            thieu = ['hd (động tác trong b0/kho_dong_tac.json)', 'nhip (≥2 nhịp gắn chữ: anim, tay, than, dau, mat)']
            thieu += [o for o in ('vt', 'mat', 'nhin', 'ghi') if not str(v[o]).strip()]
            if any(x.get('chan') for x in k.get('nhip') or []):
                thieu.append('di {tu, den, toc_do} (V4.2 có lớp chân đi)')
            v['viet_tay'] = thieu; vt += [f'{v["vai"]}: {x}' for x in thieu]
            p['vai'].append(v)
        if not p['vai'] and not p['T'].startswith('ĐT'):
            vt.append('câu không vai mà T không mở bằng ĐT: thêm vai trong khung hoặc đổi shot đầu thành ĐT')
        p['viet_tay'] = vt; VTAY += [(n, x) for x in vt]
        PC.append(p)

    # 1B. thẻ
    tfe = jl(G / 'tools/mat_dong/tfe_chung/ten_mat.json')['ma']
    dm = jl(G / 'tools/kiem_kich_ban/danh_muc_bao.json')
    if CK:  # dàn vai: tên vai theo cột vai của loi.txt; dáng/nhóm tuổi trống, người viết tay điền
        dv = {v['ten']: {'dang': '', 'nhom_tuoi': ''} for v in tr['vai']}  # đủ cả vai không nói
    else:
        dv = {v['ten']: {'dang': v['dang'], 'nhom_tuoi': v['nhom_tuoi']} for v in tr['vai']}
    THE = {'phim': R.name, 'nguon_v42': T.name, 'goc': noi.get('truc', ''), 'noi': {} if CK else {noi_ma: noi.get('ten', '')}, 'gio': gio,
           'ten': {k: v['ten'] for k, v in tfe.items()}, 'mat_cam': dm['mat_cam'],
           'dien_vien': dv,
           'ma_vai': ten, 'moc': {k: {'xz': v[:2]} for k, v in mark.items()}, 'het': tong,
           **({'viet_tay': ['dien_vien.*.dang', 'dien_vien.*.nhom_tuoi', 'noi', 'moc'], 'chi_kich_ban': True} if CK else {}),
           'ghi': 'Mốc theo mặt bằng V4.2; người dùng chốt 07/12 DỰNG MAP MỚI ở B2 (lệch trục 30–60°) nên toạ độ mốc đo lại sau B2.'}

    # 1I. kiểm kê
    dc = {bo_dau(x['ten']): x for x in tr.get('dao_cu', [])}
    KK = []
    for k in noi.get('khoi', []):
        id_, loai = k[0], k[1]; cau = [b['cau'] for b in bang if re.search(rf'\b{id_}\b', (pv['cau'].get(str(b['cau'])) or {}).get('dao_cu', '') + ' ' + (pv['cau'].get(str(b['cau'])) or {}).get('shot_goi_y', ''))]
        KK.append({'id': id_, 'loai': {'nen': 'nen', 'cung': 'nen'}.get(loai, 'truyen'), 'cau': cau, 'shot': [], 'mo_ta': f'khối {loai} {k[2:8]}',
                   'khoi_xam': f'KX_{id_}', 'phuong_an': '', 'trang_thai': 'CHUA', 'bang_chung': '', 'nguoi_lam': 'B2 (khối xám, map mới), B5 (đồ thật)', 'viet_tay': ['phuong_an']})
    for x in tr.get('dao_cu', []):
        KK.append({'id': 'DC_' + re.sub(r'\W+', '_', bo_dau(x['ten'])).strip('_').upper(), 'loai': 'truyen', 'cau': [], 'shot': [], 'mo_ta': x['ten'] + f' ({x.get("khoi", "?")} khối)',
                   'khoi_xam': '', 'phuong_an': '', 'trang_thai': 'CHUA', 'bang_chung': '', 'nguoi_lam': 'B2, B5', 'viet_tay': ['cau', 'khoi_xam', 'phuong_an']})
    KKJ = {'phim': R.name, 'ghi': f'Sinh từ {T.name} (canh.json + truyen.json dao_cu); phương án để trống: B2 dựng map mới', 'vat': KK}

    # ghi
    (R / 'b1').mkdir(parents=True, exist_ok=True)
    ra = {'b1/bang_duyet_thoai.json': BD, 'b1/phan_canh.json': PC, 'b1/the.json': THE, 'b1/kiem_ke.json': KKJ}
    for f, d in ra.items():
        (R / f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    kt = (T / 'b1/kinh_thanh.md').read_text(encoding='utf-8') if (T / 'b1/kinh_thanh.md').exists() else ''
    md = [f'# Kịch bản phân vai · {R.name} (chuyển từ {T.name})', '',
          f'Lời khoá: `b0/dau_vao/loi.txt` sha256 `{sha_loi}` · {len(bang)} câu · {tong:.2f} s · nghỉ {nghi} s', '',
          '## 1A. Kinh thánh (chép từ V4.2)', '', kt.strip(), '', '## 1C. Lời (y nguyên, *từ đỏ*)', '']
    md += [f'{n}. [{bang[n - 1]["t0"]:.2f}–{bang[n - 1]["t1"]:.2f}] {l}' for n, _, _, _, l in LOI]
    md += ['', f'## Ô {VT} ({len(VTAY)})', '']
    md += [f'- câu {n}: {x}' for n, x in VTAY]
    (R / 'b1/kich_ban_phan_vai.md').write_text('\n'.join(md) + '\n', encoding='utf-8', newline='\n')
    sinh = kho + [{'tep': f, 'sha256': s256(R / f), 'nguon': 'tools/v32/v42_sang_v32.py'} for f in [*ra, 'b1/kich_ban_phan_vai.md']]
    KH = {'nguon_tap': T.name, 'luc': time.strftime('%Y-%m-%d %H:%M:%S'),
          'loi': {'tep': 'b0/dau_vao/loi.txt', 'sha256': sha_loi, 'khoa_loi': 'b0/dau_vao/khoa_loi.md'},
          'tep': chep, 'sinh': sinh,
          'ghi': 'tep = đầu vào đã khoá, chép y nguyên (khoa_quay nhận dù cũ hơn lúc mở bản, chỉ khi sha256 khớp và lời khớp khoa_loi.md); sinh = khung do máy sinh, KHÔNG được miễn.'}
    (R / 'b1/khoa_dau_vao.json').write_text(json.dumps(KH, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    dem = {}
    for _, x in VTAY:
        k = re.sub(r'^[^:]+: ', '', x).split(' (')[0] if ': ' in x else x.split(' (')[0]
        dem[k] = dem.get(k, 0) + 1
    print(f'đã ghi {R}: {len(bang)} câu, {sum(len(p["vai"]) for p in PC)} hàng vai, {len(KK)} dòng kiểm kê, {len(chep)} tệp chép')
    print(f'ô {VT}: {len(VTAY)}  ' + ', '.join(f'{k} ×{v}' for k, v in sorted(dem.items(), key=lambda x: -x[1])))
    for x in canh_bao:
        print('CẢNH BÁO', x)


if __name__ == '__main__':
    main()
