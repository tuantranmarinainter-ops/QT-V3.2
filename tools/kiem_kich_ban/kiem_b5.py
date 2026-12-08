"""Cổng cứng 5F (cuối Bước 5, TRƯỚC Bước 6) — V3.2 dòng 911, 915–935.

Lý do (28/11, test LAMBO): phiên B5 chỉ đo 8 dòng chung, đẩy ⚠ sang B7, không specs, không ảnh
động tác mà vẫn tự chấm "Thử vai ĐẠT"; B6 chạy trên phần thiếu đó. Máy này chặn việc tự chấm suông.

Kiểm (không mở Studio):
  K1 0b thật: b0/nang_luc_dien.md không chép từ tập khác (không nhắc place/tập khác), có dòng "Đã quét" hoặc "chưa kiểm".
  K2 Đủ hàng: mọi cặp (câu, vai) của 1E (b1/phan_canh.json) có 1 hàng trong bảng b5/thu_vai.md
     dạng `| câu | vai | động tác | mặt | ĐẠT/LỖI (lý do) |`.
  K3 Hàng LỖI = LOI; ô động tác còn ⚠ = LOI (luật: không mang ⚠ sang Bước 6).
  K4 Mọi ⚠ của 1F có lời xử lý trong thu_vai.md (tên ⚠ xuất hiện kèm "→" hoặc "thay" hoặc "anim mới").
  K5 Có b5/thu_vai_specs*.lua (nguồn cho dope sheet 6B).
  K6 Ảnh: b5/anh có lưới động tác (`*dong_tac*.jpg`, mỗi ô ghi tên) và lưới thử vai từng câu (`*thu_vai*.jpg`),
     và b5/cham_anh_5f.md (agent phụ chấm: động tác đọc được, mặt đọc được cảm xúc 1B).
  K7 Thử trên khối xám THẬT: thu_vai.md không ghi "khối xám TẠM"/"tạm" ở dòng nền (B2 phải xong trước 5F).
  K8 Mã mặt CẤM + RenderOK (có tools/mat_dong/kiem_hien/render_ok.json hoặc --render-ok: chỉ nhận ok=true đúng nhóm tuổi; tools/kho_kit/mat_cam.json: mọi tuổi 25 28 29 64 69 74): ô "mặt" của thu_vai.md và các khoá mat* của
     thu_vai_specs.json không được chứa mã cấm, kể cả dạng chuỗi/tiền tố ("64", "TFE_64", "64·2", "64-nguoi-tre").
Tập V4.2 (có tap/nguon/phan_vai_day.json, không có b1/phan_canh.json; người dùng chốt 05/12/2026, md 04 mục 12): K2/K3/K5/K6/K8
  đọc đầu ra V4.2 (xem kiem_v42), cùng ngưỡng. Trước thu_vai: chạy không cờ (K6 chỉ CB); sau thu_vai: --sau-thu-vai.
  --khong-studio: Studio đang cấm thì K10 thiếu b5/kiem_loi_place.json chỉ CB (mọi tập).
Lệnh: python -I -X utf8 tools/kiem_kich_ban/kiem_b5.py --phim <thư mục chạy> [--ra <thư mục ghi kết quả>] [--sau-thu-vai] [--khong-studio]
Ra <ra>/<phim>_b5.md (mặc định logs/kiem_kich_ban); mã thoát 1 nếu có LOI.
"""
import argparse, json, os, pathlib, re, sys, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tap_phim'))
from duong_dan import nguon as _nguon

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/kho_kit'))
import loi_kit as LK
import mat_cam as MC  # bảng mã cấm chung (mat_cam.json), theo nhóm tuổi


def mat_la(x, khoa=''):
    """Duyệt json, lấy giá trị lá dưới khoá có chữ 'mat' (mat, mat_goc, lop2_mat...) và khoá con ma/khoa/code của chúng: [(khoá, giá trị)]."""
    ra = []
    if isinstance(x, dict):
        for k, v in x.items():
            kl = k.lower()
            ra += mat_la(v, k if 'mat' in kl else (khoa if khoa and kl in ('ma', 'khoa', 'code', 'ma_mat') else ''))
    elif isinstance(x, list):
        for v in x:
            ra += mat_la(v, khoa)
    elif khoa:
        ra.append((khoa, x))
    return ra


def bo_dau(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')


def chuan_vai(s):
    s = bo_dau(re.sub(r'\(.*?\)', lambda m: '' if 'nen' in bo_dau(m.group()) else m.group(), s))
    return re.sub(r'[^a-z0-9]+', '', s)


def ten_canh_bao(hd):
    return re.findall(r'⚠\s*([a-z_]+)', hd)


def la_v42(P, ng):
    """Tập V4.2: có tap/nguon/phan_vai_day.json (khâu 3.1) và không có b1/phan_canh.json (1E của V3.2)."""
    return (P / 'tap/nguon/phan_vai_day.json').exists() and not ng('phan_canh', 'b1/phan_canh.json')


def kiem_v42(P, a, loi, cb):
    """K2/K3/K5/K6/K8 cho tập V4.2 (md 04 mục 12, người dùng chốt 05/12/2026). Cùng ngưỡng V3.2, chỉ đổi file:
    K2 mọi vai có mặt (ô xuat_hien hồ sơ) có khối trong phan_vai_day.json; K3 không còn ⚠ ở động tác;
    K5 nguon/_dong_tac_ghep.luau (nguồn động tác cho dope 4.5); K6 đầu ra thu_vai, chỉ kiểm khi --sau-thu-vai;
    K8 mã mặt cấm ở ô mat của mọi nhịp (nhóm tuổi theo dáng hồ sơ)."""
    f_pv = P / 'tap/nguon/phan_vai_day.json'
    try:
        pv = json.loads(f_pv.read_text(encoding='utf-8'))
        khoi = pv['khoi']
    except Exception as e:
        loi.append(f'K2 tap/nguon/phan_vai_day.json hỏng: {e}')
        return
    f_hs = P / 'nguon/ho_so.json'
    hs = json.loads(f_hs.read_text(encoding='utf-8')) if f_hs.exists() else []
    if not hs:
        loi.append('K2 thiếu nguon/ho_so.json (cần ô xuat_hien để đối chiếu vai có mặt)')
    co = {(str(k['cau']), k['vai']) for k in khoi}
    can = {(str(c), v['ma']) for v in hs for c in ((v.get('o') or {}).get('xuat_hien') or {}).get('cau', [])}
    try:   # bản cắt (vd 20 s đầu): chỉ đòi câu có trong tap/nguon/truyen.json
        cau_co = {str(c[0]) for c in json.loads((P / 'tap/nguon/truyen.json').read_text(encoding='utf-8'))['cau']}
        if cau_co: can = {x for x in can if x[0] in cau_co}
    except Exception: pass
    thieu = sorted(can - co, key=lambda x: (int(x[0]) if x[0].isdigit() else 0, x[1]))
    if thieu:
        loi.append(f'K2 thiếu {len(thieu)}/{len(can)} khối vai có mặt trong phan_vai_day.json, ví dụ: '
                   + ', '.join(f'c{c} {v}' for c, v in thieu[:8]))
    canh = [(k['cau'], k['vai'], n.get('anim', '')) for k in khoi for n in k.get('nhip', []) if '⚠' in str(n.get('anim', ''))]
    for c, v, an in canh[:8]:
        loi.append(f'K3 c{c} {v}: động tác còn ⚠ ({an}) → thay động tác có trong kho hoặc làm anim mới trước 4.2')
    if len(canh) > 8:
        loi.append(f'K3 còn {len(canh) - 8} nhịp ⚠ khác')
    g = P / 'nguon/_dong_tac_ghep.luau'
    if not g.exists() or len(g.read_text(encoding='utf-8', errors='replace').strip()) < 2:
        loi.append('K5 thiếu hoặc rỗng nguon/_dong_tac_ghep.luau (chạy tools/phim/dong_tac.py, khâu 2.1)')
    if a.sau:
        for f in (P / 'thu_vai_anh/ket_qua.json', P / 'the/thu-vai.html'):
            if not f.exists() or f.stat().st_size < 2:
                loi.append(f'K6 thiếu hoặc rỗng {f.relative_to(P).as_posix()} (chạy tools/phim/thu_vai.py)')
            elif f.stat().st_mtime < f_pv.stat().st_mtime:
                loi.append(f'K6 {f.relative_to(P).as_posix()} cũ hơn phan_vai_day.json (phân vai đã đổi sau khi thử vai) → chạy lại thu_vai')
    else:
        cb.append('K6 đầu ra thử vai kiểm SAU thu_vai: chạy lại với --sau-thu-vai')
    nhom = {v['ma']: MC.kiem_dang((v.get('dang') or [''])[0], None)[0] for v in hs}
    try:
        rok = MC.doc_render_ok(a.render_ok)
    except ValueError as e:
        loi.append(f'K8 {e}'); rok = None
    for k in khoi:
        for kh, v in mat_la(k.get('nhip', [])):
            for ma_loi, tb in MC.kiem_o(v, nhom.get(k['vai']) or MC.doc()['nhom_mac_dinh'], rok):
                loi.append(f'K8 c{k["cau"]} {k["vai"]} {kh}={v!r}: {tb}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True)
    ap.add_argument('--ra', help='thư mục ghi kết quả (mặc định logs/kiem_kich_ban)')
    ap.add_argument('--render-ok', dest='render_ok', help='bảng RenderOK (mặc định tools/mat_dong/kiem_hien/render_ok.json nếu có)')
    ap.add_argument('--sau-thu-vai', dest='sau', action='store_true', help='V4.2: kiểm thêm K6 đầu ra thu_vai (chạy SAU tools/phim/thu_vai.py)')
    ap.add_argument('--khong-studio', dest='khong_studio', action='store_true', help='Studio đang cấm: K10 thiếu kiem_loi_place.json chỉ báo CB, không LOI')
    a = ap.parse_args()
    P = pathlib.Path(a.phim) if os.path.isabs(a.phim) else ROOT / a.phim
    if not P.is_dir():
        sys.exit(f'[kiem_b5] không có thư mục tập: {a.phim}')
    ten = P.name
    try:   # D7 (29 bước): 5F chạy sau dải 3; phân vai thô (khâu 2.1) thì không kiểm
        _f = P / 'tap/nguon/phan_vai_day.json'
        if _f.exists() and json.loads(_f.read_text(encoding='utf-8')).get('che_do') == 'tho':
            print('CHƯA ĐỦ: phân vai còn thô, chạy 3.5 (phan_vai.py đủ) trước 5F'); sys.exit(2)
    except ValueError: pass
    loi, cb = [], []
    ng = lambda khoa, cu: _nguon(P, khoa, cu, False)  # None = thiếu hoặc nhiều ứng viên (K tương ứng báo LOI)

    # K1
    nl = ng('nang_luc_dien', 'b0/nang_luc_dien.md')
    if not nl or not nl.exists():
        loi.append('K1 thiếu b0/nang_luc_dien.md')
    else:
        t = nl.read_text(encoding='utf-8')
        dau = '\n'.join(t.splitlines()[:6])
        pl = ng('place', None)   # H21: tên place của chính tập có chữ V4 không phải là chép tập khác
        if re.search(r'V4|tap_moi|tập mới', dau) and ten not in dau and not (pl and pl.stem in dau):
            loi.append('K1 nang_luc_dien.md chép từ tập/place khác (đầu file không nói về lần chạy này) → quét lại place của lần chạy này')
        if not re.search(r'Đã quét|chưa kiểm|CHƯA KIỂM', t):
            cb.append('K1 nang_luc_dien.md không ghi "Đã quét <place>" hay "chưa kiểm"')

    v42 = la_v42(P, ng)
    if v42:   # V4.2 (người dùng chốt 05/12/2026): K2/K3/K5/K6/K8 đọc đầu ra V4.2, không đòi file V3.2
        pc, can, co, canh_bao, text_tv, f_pc, tv = [], {}, {}, set(), '', None, None
        kiem_v42(P, a, loi, cb)
    else:
        # K2–K4
        f_pc = ng('phan_canh', 'b1/phan_canh.json')
        if not f_pc:
            loi.append('K2 thiếu hoặc nhiều ứng viên b1/phan_canh.json (xem tools/tap_phim/duong_dan.py --phim)')
            pc = []
        else:
            pc = json.load(open(f_pc, encoding='utf-8'))
        can = {}
        canh_bao = set()
        for c in pc:
            for v in c['vai']:
                can[(c['cau'], chuan_vai(v['vai']))] = v
                canh_bao.update(ten_canh_bao(v['hd']))
        tv = ng('thu_vai', 'b5/thu_vai.md')
        co = {}
        text_tv = tv.read_text(encoding='utf-8') if tv and tv.exists() else ''
        for dong in text_tv.splitlines():
            o = [x.strip() for x in dong.strip().strip('|').split('|')]
            if len(o) >= 5 and re.fullmatch(r'c?\d{1,3}', o[0]):
                co[(int(o[0].lstrip('c')), chuan_vai(o[1]))] = o
        thieu = [k for k in can if k not in co]
        if thieu:
            loi.append(f'K2 thiếu {len(thieu)}/{len(can)} hàng 1E trong thu_vai.md, ví dụ: '
                       + ', '.join(f'c{k[0]} {can[k]["vai"]}' for k in thieu[:8]))
        for k, o in sorted(co.items()):
            if not re.match(r'ĐẠT(?![\w])', unicodedata.normalize('NFC', o[-1]).strip('* ')):
                loi.append(f'K3 c{k[0]} {o[1]}: {o[-1]}')
            if '⚠' in o[2]:
                loi.append(f'K3 c{k[0]} {o[1]}: động tác còn ⚠ ({o[2]})')
            v = can.get(k)
            if v:
                # hàng thử phải thử ĐÚNG động tác và mã mặt của 1E (đổi thì sửa 1E, không sửa riêng bảng); ⚠ được thay thì K4 đòi ghi lời xử lý
                dong = [w for w in re.findall(r'[A-Za-z]\w*_?\w*', re.sub(r'\(.*?\)', '', v['hd'])) if '⚠' + w not in v['hd'].replace('⚠ ', '⚠')] if v['hd'] not in ('', '—', '-') else []
                m1, m2 = (set(re.findall(r'(?<![\d·])\d{2,3}(?!\d)', x)) for x in (str(v.get('mat', '')), o[3]))
                if [w for w in dong if w not in o[2]]:
                    loi.append(f'K3 c{k[0]} {o[1]}: thử "{o[2]}" khác 1E "{v["hd"]}"')
                if m1 - m2:
                    loi.append(f'K3 c{k[0]} {o[1]}: thử mặt "{o[3]}" thiếu mã {sorted(m1 - m2)} của 1E')
        chua_xl = [w for w in sorted(canh_bao)
                   if not re.search(re.escape(w) + r'[^\n]*(→|thay|anim mới|đã làm)', text_tv)]
        if chua_xl:
            loi.append(f'K4 {len(chua_xl)}/{len(canh_bao)} ⚠ chưa ghi cách xử lý: ' + ', '.join(chua_xl))

        # K5
        if not list((P / 'b5').glob('thu_vai_specs*.lua')):
            loi.append('K5 thiếu b5/thu_vai_specs*.lua (specs từng câu cho 6B)')

        # K6
        anh = P / 'b5/anh'
        if not (list(anh.glob('*dong_tac*.jpg')) + list((P / 'b5').glob('*dong_tac*.jpg'))):
            loi.append('K6 thiếu lưới ảnh động tác (*dong_tac*.jpg, mỗi động tác 1 ô có tên)')
        if not (list(anh.glob('*thu_vai*.jpg')) + list((P / 'b5').glob('*thu_vai*.jpg'))):
            loi.append('K6 thiếu lưới ảnh thử vai từng câu (*thu_vai*.jpg)')
        f_cham = ng('cham_anh_5f', 'b5/cham_anh_5f.md')
        if not (f_cham and f_cham.exists()):
            loi.append('K6 thiếu b5/cham_anh_5f.md (agent phụ chấm động tác + mặt đọc được)')

        # K6b file thật: không rỗng, ảnh mở được, mới hơn 1E
        sp_lua = list((P / 'b5').glob('thu_vai_specs*.lua'))
        ds = [x for x in [tv, f_cham] if x and x.exists()] + sp_lua
        ds_anh = [f for m in ('*dong_tac*.jpg', '*thu_vai*.jpg') for d in (anh, P / 'b5') for f in d.glob(m)]
        for f in ds + ([nl] if nl and nl.exists() else []):
            if len(f.read_text(encoding='utf-8', errors='replace').strip()) < 2:
                loi.append(f'K6 {f.name} rỗng')
        from PIL import Image
        for f in ds_anh:
            try:
                with Image.open(f) as im:
                    im.load()
                    nho = min(im.size) < 64
            except Exception:
                nho = True
            if nho:
                loi.append(f'K6 ảnh {f.name} không mở được hoặc nhỏ hơn 64 px')
        if f_pc and f_pc.exists():
            cu = [f.name for f in ds + ds_anh if f.stat().st_mtime < f_pc.stat().st_mtime]
            if cu:
                loi.append('K6 cũ hơn phan_canh.json (1E đã đổi sau khi thử vai): ' + ', '.join(cu[:6]))

    # K7
    if re.search(r'khối xám\s*\**\s*TẠM|khoi_xam.*tam', text_tv, re.I):
        loi.append('K7 thử vai trên khối xám TẠM → chạy lại trên khối xám thật của Bước 2')

    the = P / 'b1/the.json'
    try:
        dan = MC.DanVai(json.load(open(the, encoding='utf-8')) if the.exists() else {})
    except ValueError as e:
        loi.append(f'K9 b1/the.json hỏng: {e}')
        dan = MC.DanVai({})
    # K8 mã mặt cấm (+ nếu có bảng render_ok: chỉ nhận mã ok=true đúng nhóm tuổi)
    try:
        rok = MC.doc_render_ok(a.render_ok)
    except ValueError as e:
        loi.append(f'K8 {e}')
        rok = None
    for dong in text_tv.splitlines():
        o = [x.strip() for x in dong.strip().strip('|').split('|')]
        if len(o) >= 5 and re.fullmatch(r'c?\d{1,3}', o[0]):
            vv = can.get((int(o[0].lstrip('c')), chuan_vai(o[1])))
            nhom = dan.cua(vv['vai'] if vv else o[1], vv)[0] or MC.doc()['nhom_mac_dinh']
            for ma_loi, tb in MC.kiem_o(o[3], nhom, rok):
                loi.append(f'K8 c{o[0].lstrip("c")} {o[1]}: ô mặt "{o[3]}": {tb}')
    loi_sp = set()
    f_sp = ng('thu_vai_specs', 'b5/thu_vai_specs.json')
    if f_sp and f_sp.exists():
        sp = json.load(open(f_sp, encoding='utf-8'))
        for i, e in enumerate(sp if isinstance(sp, list) else [sp]):
            e = e if isinstance(e, dict) else {}
            nhom, e_dang = dan.cua(e.get('vai', ''), e) if e.get('vai') else (MC.nhom_cua(e), None)
            if e_dang:
                loi_sp.add(e_dang)
            nhom = nhom or MC.doc()['nhom_mac_dinh']
            for k, v in mat_la(e):
                for ma_loi, tb in MC.kiem_o(v, nhom, rok):
                    loi.append(f'K8 thu_vai_specs.json[{i}] c{e.get("cau", "?")} {k}={v!r}: {tb}')

    # K9 dáng ↔ tuổi mặt (N7): chỉ khi b1/the.json khai dien_vien; tập cũ không khai thì không bắt (không hồi tố)
    for e in sorted(set(dan.loi) | {e for v in can.values() for e in [dan.cua(v['vai'], v)[1]] if e} | loi_sp):
        loi.append(f'K9 {e}')

    # K10 lõi kit đủ 4 thân + 105 mã × 4 tuổi (N8); tập tạo trước khi có lõi -> None, không hồi tố
    for e in LK.kiem_tap(P) or []:
        if a.khong_studio and 'kiem_loi_place' in e:   # Studio đang cấm: không chạy được kiem_loi.luau, chỉ báo (05/12/2026)
            cb.append(f'K10 lõi kit (Studio đang cấm, chạy khi mở lại Studio): {e}')
        else:
            loi.append(f'K10 lõi kit: {e}')

    out = (pathlib.Path(a.ra) if a.ra else ROOT / 'logs/kiem_kich_ban') / f'{ten}_b5.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    body = [f'# Cổng 5F · {ten}' + (' · V4.2' if v42 else ''), (f'V4.2: phan_vai_day.json, _dong_tac_ghep.luau' + (' + đầu ra thu_vai' if a.sau else '')) if v42 else f'1E cần {len(can)} hàng · thu_vai.md có {len(co)} hàng · ⚠ {len(canh_bao)}',
            f'LOI {len(loi)} · CB {len(cb)}', ''] + [f'- LOI {x}' for x in loi] + [f'- CB {x}' for x in cb]
    out.write_text('\n'.join(body) + '\n', encoding='utf-8')
    print('\n'.join(body))
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
