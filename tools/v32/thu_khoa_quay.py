"""Thử đối chứng khoá quay: dựng phim giả sạch (phải cho quay), rồi gài từng lỗi (phải chặn đúng lỗi đó).
  python -I -X utf8 tools/v32/thu_khoa_quay.py"""
import importlib.util, json, os, pathlib, shutil, sys, tempfile, time
G = pathlib.Path(__file__).resolve().parents[2]
s = importlib.util.spec_from_file_location('khoa_quay', G / 'tools/v32/khoa_quay.py')
K = importlib.util.module_from_spec(s); s.loader.exec_module(K)
C = K.cong(); DS, _ = K.danh_sach()
T = pathlib.Path(tempfile.mkdtemp())


def ghi(f, x):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), encoding='utf-8')


def dong(k, b):
    m = DS[k]; n = K.so_con(m)
    if m['nhan'].startswith('MIỄN'): return f'{k} | KHÔNG ÁP DỤNG | | MIỄN: theo nhãn trong danh sách | 1'
    return f'{k} | ĐỦ | {b.lower()}/bc.txt | ' + '; '.join(f'đo {k} ý {i} được {i}' for i in range(max(1, n))) + ' | 1'


def soat(P, b):
    R, _ = K.doc_bang(P / b.lower() / 'doi_chieu.md'); ms, hat = K.boc(P, b, R)
    ghi(P / b.lower() / 'soat.json', dict(hat=hat, nguoi='X', nguoi_lam='Y', ma={k: dict(dung=True, thay='đã mở file và thấy đúng') for k in ms}))


def sach():
    P = T / 'phim'; shutil.rmtree(P, ignore_errors=True)
    for b in [*K.BUOC, 'B9']:
        K.doc_luat(P, b, []); K.doc_luat(P, b, json.loads((P / 'logs/doc_luat.json').read_text(encoding='utf-8'))[b]['khoa'])
    d = json.loads((P / 'logs/doc_luat.json').read_text(encoding='utf-8'))
    for r in d.values(): r['dau'] = time.time() - 4
    ghi(P / 'logs/doc_luat.json', d)
    for b in [*K.BUOC, 'B9']: ghi(P / b.lower() / 'ke_hoach.md', 'kế hoạch')
    ghi(P / 'logs/ban_moi.json', dict(luc=time.time() - 5, cu={}))
    for b in K.BUOC:
        for f in C.VAO[b]: ghi(P / f, 'x ' + f)
        ghi(P / b.lower() / 'bc.txt', 'bằng chứng ' + b)
        o = [dong(k, b) for k in DS if k.split('.')[0] == b]
        if b == 'B0': o += [dong(k, b) for k in DS if k.split('.')[0] in K.CHUNG]
        ghi(P / b.lower() / 'doi_chieu.md', '\n'.join(o)); soat(P, b)
    nh = [dict(anim=a, mat=a) for a in 'abc']
    ghi(P / 'b6/dope_sheet.json', [dict(start=i * 2, end=i * 2 + 2, vai={'Ga': dict(nhip=nh)},
        may=dict(dau=dict(fov=20 + i * 9, pos=[0, [1, 5, 9][i % 3], 10], nhin=[0, 5, 0]))) for i in range(6)])
    ghi(P / 'b1/phan_canh.json', [dict(cau=1, hang=[dict(vai='Ga')]), dict(cau=2, hang=[dict(vai='Ga')])])
    ghi(P / 'b5/thu_vai.md', '| 1 | Ga |\n| 2 | Ga |')
    ghi(P / 'b5/anh/thu_vai_1.jpg', 'anh1'); ghi(P / 'b5/anh/thu_vai_2.jpg', 'anh2'); ghi(P / 'b6/soat.jpg', 'anhb6')
    for x in (P / 'b5/anh').glob('*'): os.utime(x, (time.time() - 2,) * 2)
    for k, v in dict(truoc='a', doi='b', tra='a').items(): ghi(P / f'b7/{k}.json', v)
    ghi(P / 'b7/thu_doi_khoa.json', dict(bam_dope=K.sha(P / 'b6/dope_sheet.json')[:12], truoc='b7/truoc.json', doi='b7/doi.json', tra='b7/tra.json'))
    ghi(P / 'loi_nang.md', '| 1 | hở | HẾT |')
    ghi(P / 'logs/cong.json', {b: dict(xanh=True, bam=C.bam(P, b)) for b in K.BUOC})
    ghi(P / 'b9/doi_chieu.md', '\n'.join(dong(k, 'B9') for k in DS if k.startswith('B9.'))); ghi(P / 'b9/bc.txt', 'bc9'); ghi(P / 'b9/phim_final_b9.mp4', 'x'); soat(P, 'B9')
    d = json.loads((P / 'logs/cong.json').read_text(encoding='utf-8')); d['B9'] = dict(xanh=True, bam=C.bam(P, 'B9')); ghi(P / 'logs/cong.json', d)
    return P


def doi(P, f, a, b):
    t = (P / f).read_text(encoding='utf-8'); assert a in t, (f, a); ghi(P / f, t.replace(a, b, 1))


def sua_dong(P, b, ham):
    f = P / b.lower() / 'doi_chieu.md'; ghi(f, '\n'.join(ham(x) for x in f.read_text(encoding='utf-8').splitlines())); soat(P, b)


def dope(P, ham):
    f = P / 'b6/dope_sheet.json'; D = json.loads(f.read_text(encoding='utf-8')); [ham(x) for x in D]; ghi(f, D)
    ghi(P / 'b7/thu_doi_khoa.json', dict(bam_dope=K.sha(f)[:12], truoc='b7/truoc.json', doi='b7/doi.json', tra='b7/tra.json'))
    d = json.loads((P / 'logs/cong.json').read_text(encoding='utf-8')); d['B6']['bam'] = C.bam(P, 'B6'); ghi(P / 'logs/cong.json', d)


def cu(P):
    d = json.loads((P / 'logs/ban_moi.json').read_text(encoding='utf-8')); d['cu'] = {K.sha(P / 'b5/bc.txt'): 'ban2/x'}; ghi(P / 'logs/ban_moi.json', d)


def it_con(x):
    k = x.split(' ')[0]
    return f'{k} | ĐỦ | b5/bc.txt | chỉ một ý cho {k} | 1' if k == con5 else x


def khoa_vao(P, lech=False, sua_loi=False):
    """N1 (07/12): B1.001 lấy đầu vào đã khoá chép từ tập V4.2 (giữ giờ file, cũ hơn lúc mở bản) làm bằng chứng."""
    import hashlib
    h = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest()
    ghi(P / 'b0/dau_vao/loi.txt', 'BAI\n1|1|0|GA|Lời đã khoá.\n'); ghi(P / 'b0/dau_vao/giong.json', {'1': {'dai': 1.2}})
    ghi(P / 'b0/dau_vao/khoa_loi.md', f'- File lời: nguon/loi.txt\n- sha256: `{h("b0/dau_vao/loi.txt")}`\n\nDuyệt 2: đạt\n')
    ghi(P / 'b1/khoa_dau_vao.json', dict(loi=dict(tep='b0/dau_vao/loi.txt', sha256=h('b0/dau_vao/loi.txt'), khoa_loi='b0/dau_vao/khoa_loi.md'),
        tep=[dict(tep='b0/dau_vao/giong.json', sha256='0' * 64 if lech else h('b0/dau_vao/giong.json'), nguon='tap_v42/giong_ghep/giong.json')]))
    if sua_loi: ghi(P / 'b0/dau_vao/loi.txt', 'BAI\n1|1|0|GA|Lời sửa lén sau khoá.\n')
    t = time.time() - 3600
    for x in ('loi.txt', 'giong.json', 'khoa_loi.md'): os.utime(P / 'b0/dau_vao' / x, (t, t))
    sua_dong(P, 'B1', lambda x: x.replace('b1/bc.txt', 'b0/dau_vao/giong.json') if x.startswith('B1.001') else x)


con5 = next(k for k in DS if k.startswith('B5.') and K.so_con(DS[k]) > 1)
GAI = [
    ('xoá một mã B5', lambda P: sua_dong(P, 'B5', lambda x: '' if x.startswith('B5.003') else x), 'B5.003'),
    ('một dòng THIẾU', lambda P: sua_dong(P, 'B1', lambda x: 'B1.004 | THIẾU | | | ' if x.startswith('B1.004') else x), 'B1.004'),
    ('một luật chung mồ côi', lambda P: sua_dong(P, 'B0', lambda x: '' if x.startswith('LT.002') else x), 'LT.002'),
    ('bằng chứng không có thật', lambda P: sua_dong(P, 'B3', lambda x: x.replace('b3/bc.txt', 'b3/khong.txt') if x.startswith('B3.001') else x), 'không có file'),
    ('lấy sổ làm bằng chứng', lambda P: sua_dong(P, 'B3', lambda x: x.replace('b3/bc.txt', 'b3/doi_chieu.md') if x.startswith('B3.001') else x), 'chính sổ'),
    ('ĐẠT hàng loạt', lambda P: sua_dong(P, 'B4', lambda x: ' | '.join(x.split(' | ')[:3] + ['; '.join(['đã đạt yêu cầu'] * 30), '1'])), 'hàng loạt'),
    ('bỏ dòng con', lambda P: sua_dong(P, 'B5', it_con), 'dòng con'),
    ('tự miễn mục làm ra', lambda P: sua_dong(P, 'B5', lambda x: 'B5.002 | KHÔNG ÁP DỤNG | | MIỄN: thấy không cần thiết lắm | 1' if x.startswith('B5.002') else x), 'nhãn MIỄN'),
    ('rút ngoài KM', lambda P: sua_dong(P, 'B2', lambda x: 'B2.002 | KHÔNG ÁP DỤNG | | RÚT: để làm cho nhanh hơn | 1' if x.startswith('B2.002') else x), 'RÚT'),
    ('file chép từ bản cũ', cu, 'bản chép của ban2'),
    ('bằng chứng cũ hơn bản', lambda P: ghi(P / 'logs/ban_moi.json', dict(luc=time.time() + 99, cu={})), 'cũ hơn'),
    ('sửa sau khi soát', lambda P: doi(P, 'b2/doi_chieu.md', 'được 0', 'được 9'), 'sửa sau khi soát'),
    ('không có người soát', lambda P: (P / 'b7/soat.json').unlink(), 'chưa có soat'),
    ('người soát báo khống', lambda P: doi(P, 'b8/soat.json', 'true', 'false'), 'báo khống'),
    ('tự soát mình', lambda P: doi(P, 'b8/soat.json', '"X"', '"Y"'), 'khác người làm'),
    ('cổng B3 đỏ', lambda P: doi(P, 'logs/cong.json', '"B3": {"xanh": true', '"B3": {"xanh": false'), 'B3 chưa xanh'),
    ('sửa file sau khi chốt cổng', lambda P: ghi(P / 'b4/ket_qua_b4.md', 'khác'), 'B4 đã đổi'),
    ('một ống kính cả phim', lambda P: dope(P, lambda s: s['may']['dau'].update(fov=20)), 'gần như một fov'),
    ('toàn ngang mắt', lambda P: dope(P, lambda s: s['may']['dau'].update(pos=[0, 5, 10])), 'góc thấp'),
    ('dope sheet chỉ 2 nhịp', lambda P: dope(P, lambda s: s['vai']['Ga'].update(nhip=s['vai']['Ga']['nhip'][:2])), 'thiếu nhịp'),
    ('thử vai thiếu ảnh', lambda P: ghi(P / 'b5/anh/thu_vai_2.jpg', 'anh1'), 'ảnh riêng'),
    ('thử vai chép b6', lambda P: ghi(P / 'b5/anh/thu_vai_2.jpg', 'anhb6'), 'bản chép của b6'),
    ('phim không đọc dope', lambda P: ghi(P / 'b7/doi.json', 'a'), 'không chạy từ dope'),
    ('còn lỗi nặng', lambda P: doi(P, 'loi_nang.md', 'HẾT', 'MỞ'), 'lỗi nặng MỞ'),
    ('11 lỗi vừa', lambda P: ghi(P / 'ton_dong.md', '| a | VỪA |\n' * 11), 'lỗi vừa'),
    ('đầu vào "đã khoá" nhưng sha256 lệch', lambda P: khoa_vao(P, lech=True), 'cũ hơn lúc mở bản'),
    ('đầu vào đã khoá nhưng lời sửa sau khoá', lambda P: khoa_vao(P, sua_loi=True), 'cũ hơn lúc mở bản'),
    ('quay final khi làn nhanh chưa chạy cổng chính thức', lambda P: ghi(P / 'logs/lan_nhanh.json', dict(vong=[dict(vong='may_1', luc_s=time.time(), loai='may', shot=['58'])])), 'làn nhanh'),
]


def nhanh_roi(P, cu_b9=False):
    """Vòng làn nhanh 60 s trước, rồi chốt lại B6, B7, B8; B9 + file final: cũ (1 giờ trước) hoặc mới."""
    ghi(P / 'logs/lan_nhanh.json', dict(vong=[dict(vong='may_1', luc_s=time.time() - 60, loai='may', shot=['58'])]))
    d = json.loads((P / 'logs/cong.json').read_text(encoding='utf-8'))
    for b in K.LAN_NHANH_CONG: d[b]['luc'] = time.strftime('%Y-%m-%d %H:%M:%S')
    t = time.time() - (3600 if cu_b9 else 0)
    d['B9']['luc'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t)); ghi(P / 'logs/cong.json', d)
    os.utime(P / 'b9/phim_final_b9.mp4', (t, t))


def loi(P, toi=None):
    bang, chung = K.kiem(P, toi)
    return [x for b in bang for x in b['thieu'] + b['loi']] + chung


dat = 0
L = loi(sach()); print('phim sạch:', 'cho quay' if not L else ('CHẶN NHẦM', L[:6])); hong = bool(L)
# B1.17: làn nhanh đã chạy nhưng sau đó chốt lại cổng B6, B7, B8 chính thức → không được chặn nhầm
P = sach(); ghi(P / 'logs/lan_nhanh.json', dict(vong=[dict(vong='may_1', luc_s=time.time() - 60, loai='may', shot=['58'])]))
d = json.loads((P / 'logs/cong.json').read_text(encoding='utf-8'))
for b in K.LAN_NHANH_CONG: d[b]['luc'] = time.strftime('%Y-%m-%d %H:%M:%S')
ghi(P / 'logs/cong.json', d); L = loi(P); hong |= bool(L)
print('làn nhanh rồi chốt lại cổng:', 'cho quay' if not L else ('CHẶN NHẦM', L[:6]))
P = sach(); nhanh_roi(P); L = loi(P, 'GIAO'); hong |= bool(L)
print('làn nhanh, quay final lại, chốt B9:', 'cho giao' if not L else ('CHẶN NHẦM', L[:6]))
P = sach(); khoa_vao(P); L = loi(P); dat += not L; hong |= bool(L)
print('đầu vào đã khoá, sha256 khớp (cũ hơn lúc mở bản):', 'cho quay' if not L else ('CHẶN NHẦM', L[:6]))
for ten, ham, mong in GAI:
    P = sach(); ham(P); L = loi(P); ok = any(mong in x for x in L); dat += ok
    if not ok: hong = True
    print('chặn ' if ok else 'LỌT  ', ten, '' if ok else L[:3])
GAI2 = [
    ('vào B6 khi thử vai thiếu một cặp câu và vai', 'B6', lambda P: ghi(P / 'b5/thu_vai.md', '| 1 | Ga |'), 'cặp câu và vai'),
    ('vào B6 khi thử vai chép ảnh trùng', 'B6', lambda P: ghi(P / 'b5/anh/thu_vai_2.jpg', 'anh1'), 'ảnh riêng'),
    ('thử vai chụp sau khi đặt máy', 'KM', lambda P: (time.sleep(.05), ghi(P / 'b5/anh/thu_vai_2.jpg', 'anh2x')), 'sau khi đặt máy'),
    ('1E không đọc được cặp câu và vai', 'B6', lambda P: ghi(P / 'b1/phan_canh.json', 'x'), 'không đọc được cặp'),
    ('vào KM khi dope thiếu nhịp', 'KM', lambda P: dope(P, lambda s: s['vai']['Ga'].update(nhip=s['vai']['Ga']['nhip'][:1])), 'thiếu nhịp'),
    ('vào B3 khi B2 thiếu mã', 'B3', lambda P: sua_dong(P, 'B2', lambda x: '' if x.startswith('B2.003') else x), 'B2.003'),
    ('vào B4 khi phim không đọc dope', 'B4', lambda P: ghi(P / 'b7/doi.json', 'a'), 'không chạy từ dope'),
    ('B5 soát sót một mã', 'B6', lambda P: bo_soat(P, 'B5', 'B5.010'), 'B5.010'),
    ('KHÔNG ÁP DỤNG chưa ai soát', 'B5', lambda P: (sua_dong(P, 'B2', lambda x: 'B2.002 | KHÔNG ÁP DỤNG | | VÍ DỤ: câu này tả phim khác | 1' if x.startswith('B2.002') else x), bo_soat(P, 'B2', 'B2.002')), 'B2.002'),
    ('không đọc luật B5', 'B6', lambda P: sua_doc(P, 'B5', lambda r: r.clear()), 'chưa đọc luật'),
    ('luật đổi sau khi đọc', 'B6', lambda P: sua_doc(P, 'B5', lambda r: r.update(bam='x')), 'luật đã đổi'),
    ('làm trước khi đọc luật', 'B6', lambda P: sua_doc(P, 'B5', lambda r: r.update(dau=time.time() + 9)), 'trước khi đọc luật'),
    ('chỉ đọc file mà nộp khoá sai', 'B6', lambda P: (sua_doc(P, 'B5', lambda r: r.pop('bam')), K.doc_luat(P, 'B5', ['0000'])), 'chưa đọc luật'),
    ('thiếu kế hoạch bước', 'B6', lambda P: (P / 'b5/ke_hoach.md').unlink(), 'ke_hoach.md'),
    ('bỏ mã luật Beta', 'B6', lambda P: sua_dong(P, 'B5', lambda x: '' if x.startswith('B5.901') else x), 'B5.901'),
    ('tự miễn mã luật Beta', 'B5', lambda P: sua_dong(P, 'B2', lambda x: 'B2.901 | KHÔNG ÁP DỤNG | | VÍ DỤ: câu này tả phim khác | 1' if x.startswith('B2.901') else x), 'chỉ người dùng'),
    ('mã Beta không ai soát', 'B5', lambda P: bo_soat(P, 'B2', 'B2.901'), 'B2.901'),
    ('giao phim khi B9 thiếu mã', 'GIAO', lambda P: sua_dong(P, 'B9', lambda x: '' if x.startswith('B9.002') else x), 'B9.002'),
    ('giao bản final cũ sau làn nhanh', 'GIAO', lambda P: nhanh_roi(P, cu_b9=True), 'bản final hoặc cổng B9 cũ'),
    ('giao phim khi cổng B9 đỏ', 'GIAO', lambda P: doi(P, 'logs/cong.json', '"B9": {"xanh": true', '"B9": {"xanh": false'), 'B9 chưa xanh'),
]


def sua_doc(P, b, h):
    f = P / 'logs/doc_luat.json'; d = json.loads(f.read_text(encoding='utf-8')); h(d[b]); ghi(f, d)


def bo_soat(P, b, k):
    f = P / b.lower() / 'soat.json'; d = json.loads(f.read_text(encoding='utf-8')); d['ma'].pop(k); ghi(f, d)


for b in [*K.BUOC[1:], 'GIAO']:
    L = loi(sach(), b)
    if L: print('CHẶN NHẦM ở', b, L[:4]); hong = True
for ten, toi, ham, mong in GAI2:
    P = sach(); ham(P); L = loi(P, toi); ok = any(mong in x for x in L); dat += ok
    if not ok: hong = True
    print('chặn ' if ok else 'LỌT  ', ten, '' if ok else L[:3])
P = sach(); K.xin(P, 'final')
try: K.xin(P, 'final'); print('LỌT   quay final lần hai'); hong = True
except SystemExit: print('chặn  quay final lần hai'); dat += 1
print(f'{dat}/{len(GAI) + len(GAI2) + 2} lỗi gài bị chặn (kể cả 1 ca đã khoá phải cho qua)')
shutil.rmtree(T, ignore_errors=True)
sys.exit(1 if hong else 0)
