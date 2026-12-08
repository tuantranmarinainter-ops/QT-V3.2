"""Khoá quay final (Beta 1, B1.14): thiếu mã, bằng chứng khống hoặc cổng đỏ thì máy quay không chạy.
  K="python -I -X utf8 tools/v32/khoa_quay.py"
  $K <phim> mo [thư mục bản cũ ...]   mở bản mới: ghi giờ bắt đầu, băm bản cũ (cấm chép lại)
  $K <phim> mau B5                    ghi b5/doi_chieu.md mẫu, đủ mã của bước, mọi dòng THIẾU
  $K <phim> boc B5                    máy bốc 10 mã ĐỦ cho người soát độc lập (đổi doi_chieu thì bốc lại)
  $K <phim> vao B6                    vào bước: mọi bước trước phải đủ mã, đã soát, cổng xanh (thử vai soát ngay khi rời B5)
  $K <phim> doc B6 [khoá ...]         ghi logs/doc/B6.md toàn văn luật phải đọc; kèm khoá: nộp khoá đọc
  $K <phim> giao                      sau B9: kiểm cả B9 rồi mới được giao phim
  $K <phim> xem | quay                bảng từng bước; quay: mã thoát 0 = được quay final
Máy quay gọi: khoa_quay.xin(phim, 'final') hoặc 'nhap' lúc khởi động; không đạt thì thoát.
Một dòng doi_chieu.md:  mã | trạng thái | bằng chứng | số đo | giờ
  ĐỦ: bằng chứng là file trong phim (nhiều file ngăn bằng dấu ;). Mục có n dòng con: số đo có ít nhất n ý ngăn bằng ;
  KHÔNG ÁP DỤNG: cột số đo ghi lý do, mở đầu MIỄN: / RÚT: / VÍ DỤ: / NGƯỜI DÙNG: (RÚT chỉ cho KM, MIỄN chỉ cho mục có nhãn MIỄN)
Luật chung (L, KT, TT, CS, NV, LT) đối chiếu ở bất kỳ bước nào từ B0 tới B8, mỗi mã đúng một chỗ.
B1, B5, B6, B3 soát mọi mã; mọi dòng KHÔNG ÁP DỤNG ở bước nào cũng phải soát.
Máy không biết được việc có làm TỐT hay không; phần đó do người soát (soat.json) và máy chấm của cổng.
"""
import hashlib, importlib.util, json, pathlib, random, re, sys, time

G = pathlib.Path(__file__).resolve().parents[2]
BETA = G / 'cap_nhat_v32/beta1/UPDATE_BETA1.md'
BUOC = ['B0', 'B1', 'B2', 'B5', 'B6', 'KM', 'B3', 'B7', 'B4', 'B8']  # B9 là sau khi quay
CHUNG = {'L', 'KT', 'TT', 'CS', 'NV', 'LT'}
LY_DO = ('MIỄN:', 'RÚT:', 'VÍ DỤ:', 'NGƯỜI DÙNG:')
TRUNG = 3        # cùng một câu số đo quá số này = ghi hàng loạt
SO_SOAT = 10
SOAT_HET = {'B1', 'B5', 'B6', 'B3'}  # soát mọi mã
VUA_MAX = 10
ANH = {'.png', '.jpg', '.jpeg', '.webp'}
LAN_NHANH_CONG = ('B6', 'B7', 'B8')  # B1.17: sau vòng sửa nhanh cuối phải chốt lại các cổng này


def sha(f):
    return hashlib.sha1(f.read_bytes()).hexdigest()


def da_khoa(P):
    """{tệp tương đối: sha256} của đầu vào đã khoá (N1 hội đồng 07/12): nhận làm bằng chứng dù cũ hơn lúc mở bản.
    Neo là lời: sha256 ghi trong khoa_loi.md phải khớp file lời hiện có trong phim, nếu không thì không nhận tệp nào.
      b1/khoa_dau_vao.json (do tools/v32/v42_sang_v32.py ghi): loi{tep, sha256, khoa_loi} + tep[{tep, sha256, nguon}]
      hoặc b1/khoa_loi.md kiểu V4.2 ("File lời: <tệp>", "sha256: <64 hex>") chỉ nhận chính file lời.
    Mục 'sinh' (khung máy sinh) KHÔNG được miễn."""
    s256 = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    def neo(kl, tep):
        try:
            t = (P / kl).read_text(encoding='utf-8'); h = re.search(r'sha256:\s*`?([0-9a-f]{64})', t)
            tep = tep or re.search(r'File lời:\s*`?([^\s`]+)', t)[1]
            return tep, h[1] if h and (P / tep).is_file() and s256(P / tep) == h[1] else None
        except Exception:
            return tep, None
    R = {}
    f = P / 'b1/khoa_dau_vao.json'
    if f.exists():
        try:
            d = json.loads(f.read_text(encoding='utf-8')); L = d['loi']
            tep, h = neo(L['khoa_loi'], L['tep'])
            if h and h == L.get('sha256'):
                R = {x['tep']: x['sha256'] for x in d.get('tep', []) if isinstance(x, dict) and x.get('tep') and x.get('sha256')}
                R[L['khoa_loi']] = s256(P / L['khoa_loi'])
        except Exception:
            R = {}
    elif (P / 'b1/khoa_loi.md').exists():
        tep, h = neo('b1/khoa_loi.md', None)
        if h: R = {tep: h}
    return R


def danh_sach():
    d = json.loads((G / 'cap_nhat_v32/beta1/BUOC_BAT_BUOC.json').read_text(encoding='utf-8'))
    L = (G / 'Roblox_Story_Director_Prompt_V3_2_Ro.md').read_text(encoding='utf-8').split('\n')
    L = L[:next(k for k, x in enumerate(L) if x.startswith('## UPDATE BETA 1'))]
    cu = hashlib.sha1('\n'.join(L).encode()).hexdigest()[:12] != d['bam']
    R = {m['ma']: m for m in d['muc']}
    R.update({k: dict(ma=k, chu=v, nhan='BETA', con='UPDATE BETA 1') for k, v in luat_beta().items()})
    return R, cu


def luat_beta():
    """Bảng mã của luật Beta ở B1.16 ý 7 (mã 9xx)."""
    t = BETA.read_text(encoding='utf-8')
    R = re.findall(r'^\| ((?:B\d|KM)\.9\d\d) \| (.+?) \|.*$', t, re.M)
    assert R and len(R) == len(dict(R)), 'bảng mã Beta trống hoặc trùng mã'
    return dict(R)


def van_ban(b):
    """Danh sách đoạn phải đọc của bước: Beta 1 cắt theo mục, rồi mọi mã của bước (B0 kèm luật chung)."""
    DS, _ = danh_sach()
    o = re.split(r'(?m)^(?=### )', BETA.read_text(encoding='utf-8'))
    ma = [f"**{k}** [{m['nhan']}] {m['chu']}" for k, m in DS.items() if k.split('.')[0] == b or (b == 'B0' and k.split('.')[0] in CHUNG)]
    return o + ['\n\n'.join(ma[i:i + 12]) for i in range(0, len(ma), 12)]


def doc_luat(P, b, nop):
    f = P / 'logs/doc_luat.json'; D = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    L = van_ban(b); bam = hashlib.sha1('\x00'.join(L).encode()).hexdigest()[:12]; r = D.setdefault(b, {})
    if nop:
        if r.get('bam_cho') != bam: return 'luật đã đổi hoặc chưa chạy doc: chạy doc lại'
        if nop != r['khoa']: return f'khoá đọc sai hoặc thiếu: cần {len(r["khoa"])} khoá, đúng thứ tự'
        r['bam'] = bam; r['dau'] = min(r.get('dau', time.time()), time.time()); r['luc'] = time.strftime('%Y-%m-%d %H:%M:%S')
        kq = f'đã nhận đọc {b}'
    else:
        r['khoa'] = [f'{random.randrange(16 ** 4):04x}' for _ in L]; r['bam_cho'] = bam
        g = P / f'logs/doc/{b}.md'; g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text('\n\n'.join(f'{x.strip()}\n\n<<khoá đọc {i}: {k}>>' for i, (x, k) in enumerate(zip(L, r['khoa']), 1)) + '\n', encoding='utf-8')
        kq = f'{g}: {len(L)} đoạn, {sum(map(len, L))} chữ. Đọc hết rồi nộp {len(L)} khoá'
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf-8')
    return kq


def doc_bang(f):
    R, loi = {}, []
    if not f.exists():
        return R, [f'thiếu {f.parent.name}/{f.name}']
    for x in f.read_text(encoding='utf-8-sig').splitlines():
        c = [y.strip() for y in x.strip().strip('|').split('|')]
        if not re.fullmatch(r'[A-Z]+\d?\.\d{3}', c[0]):
            continue
        if len(c) != 5:
            loi.append(f'{c[0]}: cần 5 cột, có {len(c)}')
        elif c[0] in R:
            loi.append(f'{c[0]}: ghi hai lần')
        else:
            R[c[0]] = c[1:]
    return R, loi


def so_con(m):
    return len([x for x in m['chu'].split('\n')[1:] if re.match(r'^\s+([-*]|\d+\.|\|)', x)])


def boc(P, b, R):
    """Mã bốc phụ thuộc nội dung doi_chieu: sửa dòng là bốc lại, người làm không chọn được."""
    du = sorted(k for k, v in R.items() if v[0] == 'ĐỦ')
    hat = hashlib.sha1((b + json.dumps(R, sort_keys=True, ensure_ascii=False)).encode()).hexdigest()
    ms = du if b in SOAT_HET else random.Random(hat).sample(du, min(SO_SOAT, len(du)))
    return sorted({*ms, *(k for k, v in R.items() if v[0] == 'KHÔNG ÁP DỤNG' or k.split('.')[1] >= '900')}), hat[:12]


def rieng(P, toi=None):
    """toi=None: đo hết. Có toi: chỉ đo phần của các bước đứng trước toi."""
    qua = lambda b: toi is None or BUOC.index(b) < BUOC.index(toi)
    L = []
    if qua('B5'): L += thu_vai(P)
    if qua('B6'): L += dope(P)
    if qua('B7'): L += doc_dope(P)
    return L


def dope(P):
    """Phép đo các lỗi nặng đã từng lọt ở Gà vô sĩ bản 2."""
    L = []
    f = P / 'b6/dope_sheet.json'
    if not f.exists():
        return ['thiếu b6/dope_sheet.json']
    D = json.loads(f.read_text(encoding='utf-8'))
    D = D if isinstance(D, list) else D.get('shot') or D.get('shots') or list(D.values())
    D = [s for s in D if isinstance(s, dict) and 'start' in s]
    if not D:
        return ['b6/dope_sheet.json không có shot nào (start, end, vai, may)']
    fov, cao = [], []
    for s in D:
        m = (s.get('may') or {}).get('dau') or {}
        if 'fov' in m:
            fov.append(round(m['fov']))
        if m.get('pos') and m.get('nhin'):
            p, n = m['pos'], m['nhin']
            cao.append((p[1] - n[1]) / max(.1, ((p[0] - n[0]) ** 2 + (p[2] - n[2]) ** 2) ** .5))
    n = len(D)
    if len(fov) < n:
        L.append(f'ống kính: {n - len(fov)}/{n} shot không ghi fov')
    if fov:
        top = max(fov.count(x) for x in set(fov))
        gan = max(sum(abs(y - x) <= 2 for y in fov) for x in set(fov))
        if gan > n / 2:
            L.append(f'ống kính: {gan}/{n} shot dùng gần như một fov (lặp y hệt {top})')
    thap, hcao = sum(x < -.12 for x in cao), sum(x > .12 for x in cao)
    if not thap or not hcao:
        L.append(f'góc máy: góc thấp {thap}, góc cao {hcao}; phải có cả hai')
    xau = tong = 0
    for s in D:
        dai = s['end'] - s['start']
        for v, x in (s.get('vai') or {}).items():
            if dai < 1 or re.fullmatch(r'D\d+', v):
                continue
            tong += 1
            nh = [(k.get('anim') or k.get('tay'), k.get('mat')) for k in x.get('nhip') or []]
            xau += len(set(nh)) < (3 if dai >= 2 else 2)
    if xau:
        L.append(f'dope sheet: {xau}/{tong} vai-shot ≥ 1 s thiếu nhịp (cần 2 nhịp khác nhau, shot ≥ 2 s cần 3)')
    return L


def cap_1e(P):
    """Cặp (câu, vai) có trong b1/phan_canh.json: mọi dict có 'cau' và 'vai'/'nv' lồng trong. Không đọc được thì None."""
    f = P / 'b1/phan_canh.json'
    try: d = json.loads(f.read_text(encoding='utf-8'))
    except Exception: return None
    R = set()
    def di(x, cau=None):
        if isinstance(x, list):
            for y in x: di(y, cau)
        elif isinstance(x, dict):
            c = x.get('cau', x.get('so', cau))
            c = int(re.search(r'\d+', str(c))[0]) if c is not None and re.search(r'\d+', str(c)[:6]) else cau
            v = x.get('vai')
            if c and isinstance(v, str): R.add((c, v.lower()))
            elif c and isinstance(v, dict): R.update((c, k.lower()) for k in v)
            for y in x.values(): di(y, c)
    di(d)
    return R or None


def thu_vai(P):
    L = []
    tv = [x for x in (P / 'b5').rglob('*') if x.suffix.lower() in ANH and 'thu_vai' in x.as_posix()] if (P / 'b5').exists() else []
    h5 = [sha(x) for x in tv]
    hang = 0
    if (P / 'b5/thu_vai.md').exists():
        hang = sum(1 for x in (P / 'b5/thu_vai.md').read_text(encoding='utf-8').splitlines() if re.match(r'^\|\s*\D{0,3}\d', x))
    cap = cap_1e(P)
    if cap is None:
        L.append('thử vai: không đọc được cặp câu và vai nào từ b1/phan_canh.json')
    else:
        co = set()
        for x in (P / 'b5/thu_vai.md').read_text(encoding='utf-8').splitlines() if (P / 'b5/thu_vai.md').exists() else []:
            c = [y.strip() for y in x.strip().strip('|').split('|')]
            if len(c) > 1 and re.search(r'\d+', c[0]): co.add((int(re.search(r'\d+', c[0])[0]), c[1].lower()))
        thieu = sorted(cap - co)
        if thieu: L.append(f'thử vai: thiếu {len(thieu)}/{len(cap)} cặp câu và vai của 1E, ví dụ {thieu[:3]}')
    sl = P / 'b6/layout.json'
    if tv and sl.exists() and max(x.stat().st_mtime for x in tv) > sl.stat().st_mtime:
        L.append('thử vai: có ảnh chụp sau khi đặt máy B6 (thử vai phải xong ở B5; B5 làm lại thì B6 cũng phải làm lại)')
    if not hang or len(set(h5)) < hang:
        L.append(f'thử vai: {hang} cặp câu và vai, chỉ {len(set(h5))} ảnh riêng khác nhau ở b5/**/thu_vai*')
    h6 = {sha(x) for x in (P / 'b6').rglob('*') if x.suffix.lower() in ANH}
    if set(h5) & h6:
        L.append(f'thử vai: {len(set(h5) & h6)} ảnh là bản chép của b6')
    return L


def doc_dope(P):
    L = []
    f = P / 'b6/dope_sheet.json'
    d = P / 'b7/thu_doi_khoa.json'
    try:
        x = json.loads(d.read_text(encoding='utf-8'))
        a, b, c = (sha(P / x[k]) for k in ('truoc', 'doi', 'tra'))
        g = x['bam_dope'] == sha(f)[:12]
        if a == b or a != c or not g:
            L.append('phim không chạy từ dope sheet: đổi khoá mà trạng thái xương không đổi, hoặc trả lại không về như cũ, hoặc dope đã sửa sau khi thử')
    except Exception as e:
        L.append(f'thiếu hoặc hỏng b7/thu_doi_khoa.json (bam_dope, 3 file xuất xương: truoc, doi, tra): {type(e).__name__}')
    return L


def cong():
    s = importlib.util.spec_from_file_location('cong', G / 'tools/kiem_kich_ban/cong.py')
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def kiem(P, toi=None):
    """Trả (bảng từng bước, lỗi chung). Không ghi gì. toi='KM': kiểm các bước trước KM (cho nháp)."""
    P = pathlib.Path(P)
    DS, cu = danh_sach()
    giao = toi == 'GIAO'
    toi = None if giao else toi
    buoc = BUOC[:BUOC.index(toi)] if toi else BUOC + ['B9'] if giao else BUOC
    chung = []
    if cu:
        chung.append('V3.2 đã đổi: chạy lại sinh_buoc_bat_buoc.py rồi đối chiếu lại')
    fb = P / 'logs/ban_moi.json'
    BM = json.loads(fb.read_text(encoding='utf-8')) if fb.exists() else None
    if not BM:
        chung.append('chưa mở bản mới (khoa_quay.py <phim> mo)')
    bang, da, anh_o, cau = [], {}, {}, {}
    KH = da_khoa(P)  # đầu vào đã khoá: không bắt "cũ hơn lúc mở bản" / "làm trước khi đọc luật" khi sha256 khớp
    fd = P / 'logs/doc_luat.json'
    doc_moi = json.loads(fd.read_text(encoding='utf-8')) if fd.exists() else {}
    for b in buoc:
        R, loi = doc_bang(P / b.lower() / 'doi_chieu.md')
        dl = doc_moi.get(b, {})
        if not dl.get('bam'): loi.append('chưa đọc luật của bước (doc, rồi nộp khoá đọc)')
        elif dl['bam'] != hashlib.sha1('\x00'.join(van_ban(b)).encode()).hexdigest()[:12]: loi.append('luật đã đổi sau khi đọc: đọc lại')
        if not (P / b.lower() / 'ke_hoach.md').exists(): loi.append(f'thiếu {b.lower()}/ke_hoach.md')
        can = [k for k in DS if k.split('.')[0] == b]
        thieu = [k for k in can if k not in R or R[k][0] not in ('ĐỦ', 'KHÔNG ÁP DỤNG')]
        for k, (tt, bc, do, gio) in R.items():
            nhom = k.split('.')[0]
            if k not in DS:
                loi.append(f'{k}: mã không có'); continue
            if nhom != b and nhom not in CHUNG:
                loi.append(f'{k}: mã của bước khác')
            if k in da:
                loi.append(f'{k}: đã đối chiếu ở {da[k]}')
            da[k] = b
            if tt == 'THIẾU':
                if nhom in CHUNG: thieu.append(k)
                continue
            if tt == 'KHÔNG ÁP DỤNG':
                if not do.startswith(LY_DO) or len(do) < 20: loi.append(f'{k}: lý do không hợp lệ')
                elif nhom not in CHUNG and k.split('.')[1] >= '900' and not do.startswith('NGƯỜI DÙNG:'): loi.append(f'{k}: mã Beta chỉ người dùng được miễn')
                elif do.startswith('RÚT:') and nhom != 'KM': loi.append(f'{k}: RÚT chỉ cho KM')
                elif do.startswith('MIỄN:') and not DS[k]['nhan'].startswith('MIỄN'): loi.append(f'{k}: mục không có nhãn MIỄN')
                continue
            if tt != 'ĐỦ':
                loi.append(f'{k}: trạng thái "{tt}" lạ'); continue
            fs = [x.strip() for x in bc.split(';') if x.strip()]
            if not fs: loi.append(f'{k}: không có bằng chứng')
            for x in fs:
                f = (P / x).resolve()
                if not f.is_relative_to(P.resolve()) or not f.is_file() or not f.stat().st_size:
                    loi.append(f'{k}: không có file {x}'); continue
                if f.name in ('doi_chieu.md', 'so_buoc.md'): loi.append(f'{k}: lấy chính sổ làm bằng chứng')
                khoa = KH.get(f.relative_to(P.resolve()).as_posix()) == hashlib.sha256(f.read_bytes()).hexdigest() if KH else False
                if BM and f.stat().st_mtime < BM['luc'] and not khoa: loi.append(f'{k}: {x} cũ hơn lúc mở bản')
                if dl.get('dau') and x.startswith(b.lower() + '/') and f.stat().st_mtime < dl['dau'] and not khoa: loi.append(f'{k}: {x} làm trước khi đọc luật')
                h = sha(f)
                if BM and h in BM['cu']: loi.append(f'{k}: {x} là bản chép của {BM["cu"][h]}')
                if f.suffix.lower() in ANH and anh_o.setdefault(h, b) != b: loi.append(f'{k}: ảnh {x} đã là bằng chứng của {anh_o[h]}')
            n = so_con(DS[k])
            if len(do) < 12: loi.append(f'{k}: số đo trống hoặc quá ngắn')
            elif n and len([x for x in do.split(';') if x.strip()]) < n: loi.append(f'{k}: có {n} dòng con, số đo phải trả lời đủ {n} ý')
            cau.setdefault(re.sub(r'\W+', ' ', do.lower()).strip(), []).append(k)
        # người soát
        try:
            S = json.loads((P / b.lower() / 'soat.json').read_text(encoding='utf-8'))
            ms, hat = boc(P, b, R)
            if S.get('hat') != hat: loi.append('soat.json không khớp doi_chieu hiện tại (sửa sau khi soát): bốc và soát lại')
            elif not S.get('nguoi') or S.get('nguoi') == S.get('nguoi_lam'): loi.append('người soát phải khác người làm')
            else:
                for k in ms:
                    r = S.get('ma', {}).get(k) or {}
                    if r.get('dung') is not True: loi.append(f'{k}: người soát chưa xác nhận hoặc báo khống')
                    elif len(r.get('thay', '')) < 12: loi.append(f'{k}: người soát chưa ghi đã thấy gì')
        except Exception:
            loi.append('chưa có soat.json của người soát độc lập')
        bang.append(dict(buoc=b, tong=len(can), du=sum(v[0] == 'ĐỦ' for v in R.values()), bo=sum(v[0] == 'KHÔNG ÁP DỤNG' for v in R.values()),
                         thieu=sorted(set(thieu)), loi=loi))
    for c, ks in cau.items():
        if len(ks) > TRUNG: chung.append(f'ghi hàng loạt: {len(ks)} mã cùng một câu số đo ({", ".join(ks[:4])}…)')
    if not toi:
        mo_coi = [k for k in DS if k.split('.')[0] in CHUNG and k not in da]
        if mo_coi: chung.append(f'{len(mo_coi)} mã luật chung chưa đối chiếu ở bước nào ({", ".join(mo_coi[:4])}…)')
    chung += rieng(P, toi)
    fc = P / 'logs/cong.json'
    C = cong()
    chung += ['cổng: ' + x for x in C.vao(P, json.loads(fc.read_text(encoding='utf-8')) if fc.exists() else {}, toi or 'B9')]
    if giao and not json.loads(fc.read_text(encoding='utf-8')).get('B9', {}).get('xanh') if fc.exists() else giao:
        chung.append('cổng: B9 chưa xanh')
    if not toi:
        chung += lan_nhanh(P, json.loads(fc.read_text(encoding='utf-8')) if fc.exists() else {}, giao)
        f = P / 'loi_nang.md'
        if not f.exists(): chung.append('thiếu loi_nang.md (người soát ghi; mỗi lỗi một dòng bảng, ô trạng thái MỞ hoặc HẾT)')
        else:
            mo = sum(1 for x in f.read_text(encoding='utf-8').splitlines() if re.search(r'\|\s*MỞ\s*\|', x))
            if mo: chung.append(f'còn {mo} lỗi nặng MỞ')
        f = P / 'ton_dong.md'
        v = sum(1 for x in f.read_text(encoding='utf-8').splitlines() if re.search(r'\|\s*VỪA\s*\|', x)) if f.exists() else 0
        if v > VUA_MAX: chung.append(f'{v} lỗi vừa, quá {VUA_MAX}')
    return bang, chung


def lan_nhanh(P, cg, giao=False):
    """B1.17 (mã B8.903): vòng làn sửa nhanh ghi ở logs/lan_nhanh.json ({"vong": [{"vong", "luc_s", "loai", "shot"}]},
    do tools/v32/vong_nhanh_v32.py --ghi_tap). Vòng cuối phải TRƯỚC lần chốt cổng chính thức B6, B7, B8 (cong.json 'luc'); khi giao: TRƯỚC cả file final b9 và lần chốt B9."""
    f = P / 'logs/lan_nhanh.json'
    if not f.exists(): return []
    V = json.loads(f.read_text(encoding='utf-8')).get('vong', [])
    if not V: return []
    cuoi = max(v.get('luc_s', 0) for v in V)
    o = []
    for b in LAN_NHANH_CONG:
        lc = cg.get(b, {}).get('luc')
        t = time.mktime(time.strptime(lc, '%Y-%m-%d %H:%M:%S')) if lc else 0
        if t <= cuoi:
            o.append(f'làn nhanh (B1.17, B8.903): vòng sửa nhanh lúc {time.strftime("%d/%m %H:%M", time.localtime(cuoi))} chưa qua cổng chính thức {b}'
                     f' ({lc or "chưa chốt"}): áp sửa vào tập, chạy lại đối chiếu, cổng chốt và B8 cả phim')
    if giao:  # hội đồng 07/12 (N6): giao phải là bản final quay SAU vòng nhanh cuối, cổng B9 chốt lại sau đó
        lc = cg.get('B9', {}).get('luc')
        t = time.mktime(time.strptime(lc, '%Y-%m-%d %H:%M:%S')) if lc else 0
        ff = P / 'b9/phim_final_b9.mp4'
        tf = ff.stat().st_mtime if ff.exists() else 0
        if t <= cuoi or tf <= cuoi:
            o.append(f'làn nhanh (B1.17, B8.903): bản final hoặc cổng B9 cũ hơn vòng sửa nhanh lúc {time.strftime("%d/%m %H:%M", time.localtime(cuoi))}'
                     f' (B9 chốt {lc or "chưa chốt"}): quay final lại qua khoá (mo_lai), rồi chốt lại B9')
    return o


def xin(P, loai):
    """Gọi ở dòng đầu máy quay. final: chỉ cấp một lần cho cả bản."""
    assert loai in ('final', 'nhap')
    P = pathlib.Path(P)
    bang, chung = kiem(P, 'KM' if loai == 'nhap' else None)
    loi = sum(len(b['thieu']) + len(b['loi']) for b in bang) + len(chung)
    f = P / 'logs/da_quay_final.json'
    if loai == 'final' and not loi and f.exists():
        d = json.loads(f.read_text(encoding='utf-8'))
        if not d.get('mo_lai'):
            chung.append('bản này đã quay final; chụp lại khung hỏng theo L8 thì ghi "mo_lai": "<nguyên câu người dùng>" vào logs/da_quay_final.json'); loi += 1
    if loi:
        in_bang(bang, chung)
        sys.exit(f'KHOÁ QUAY: cấm quay {loai}, còn {loi} chỗ thiếu')
    if loai == 'final':
        f.write_text(json.dumps(dict(luc=time.strftime('%Y-%m-%d %H:%M:%S')), ensure_ascii=False), encoding='utf-8')


def in_bang(bang, chung):
    for b in bang:
        print(f"Bước {b['buoc']}: ĐỦ {b['du']}, KHÔNG ÁP DỤNG {b['bo']}, THIẾU {len(b['thieu'])}/{b['tong']}, lỗi bằng chứng {len(b['loi'])}")
        for x in b['loi'][:4]: print('   -', x)
    for x in chung: print(' *', x)


def main():
    P = pathlib.Path(sys.argv[1]); P = P if P.is_absolute() else G / P
    c = sys.argv[2]
    if c == 'mo':
        f = P / 'logs/ban_moi.json'
        if (P / 'tap.json').exists() and json.loads((P / 'tap.json').read_text(encoding='utf-8')).get('quy_trinh') != 'v32':
            sys.exit('tap.json thiếu "quy_trinh": "v32": không mở bản V3.2 trong tập này')
        if f.exists(): sys.exit('bản này đã mở; bản khác thì dùng thư mục khác')
        cu = {}
        for t in sys.argv[3:]:
            t = pathlib.Path(t); t = t if t.is_absolute() else G / t
            assert t.is_dir(), t
            for x in t.rglob('*'):
                if x.is_file() and x.stat().st_size > 200 and x.stat().st_size < 2e8: cu[sha(x)] = x.relative_to(t.parent).as_posix()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(dict(luc=time.time(), cu=cu), ensure_ascii=False), encoding='utf-8')
        print('đã mở bản mới, băm', len(cu), 'file bản cũ')
    elif c == 'mau':
        b = sys.argv[3].upper(); DS, _ = danh_sach(); f = P / b.lower() / 'doi_chieu.md'
        if f.exists(): sys.exit('đã có ' + str(f))
        f.parent.mkdir(parents=True, exist_ok=True)
        o = ['mã | trạng thái | bằng chứng | số đo | giờ', '---|---|---|---|---']
        for k, m in DS.items():
            if k.split('.')[0] == b: o.append(f'{k} | THIẾU | | | ')
        f.write_text('\n'.join(o) + '\n', encoding='utf-8'); print(f, len(o) - 2, 'mã')
    elif c == 'doc':
        print(doc_luat(P, sys.argv[3].upper(), sys.argv[4:]))
    elif c == 'boc':
        b = sys.argv[3].upper(); R, _ = doc_bang(P / b.lower() / 'doi_chieu.md'); ms, hat = boc(P, b, R)
        print(json.dumps(dict(hat=hat, nguoi='', nguoi_lam='', ma={k: dict(dung=None, thay='', bang_chung=R[k][1], do=R[k][2]) for k in ms}), ensure_ascii=False, indent=1))
    elif c in ('vao', 'giao'):
        bang, chung = kiem(P, sys.argv[3].upper() if c == 'vao' else 'GIAO'); in_bang(bang, chung)
        loi = sum(len(b['thieu']) + len(b['loi']) for b in bang) + len(chung)
        print('ĐƯỢC' if not loi else f'CẤM: còn {loi} chỗ thiếu'); sys.exit(1 if loi else 0)
    else:
        bang, chung = kiem(P); in_bang(bang, chung)
        loi = sum(len(b['thieu']) + len(b['loi']) for b in bang) + len(chung)
        print('ĐƯỢC QUAY' if not loi else f'KHOÁ: còn {loi} chỗ thiếu')
        if c == 'quay': sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
