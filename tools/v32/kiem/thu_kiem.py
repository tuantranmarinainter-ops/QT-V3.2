"""Bộ gài lỗi cho máy kiểm chung (tools/v32/kiem): tập giả sạch phải XANH hết, mỗi lỗi gài phải làm ĐỎ đúng mục.
  python -I -X utf8 tools/v32/kiem/thu_kiem.py [--tam <thư mục tạm>]
Không đụng tập thật: dựng tập giả trong thư mục tạm. Thoát 0 khi mọi phép thử đúng.
"""
import argparse, json, os, pathlib, shutil, subprocess, sys, tempfile, time

K = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(K))
import kiem_b4

ap = argparse.ArgumentParser(); ap.add_argument('--tam'); A = ap.parse_args()
GOC = pathlib.Path(A.tam or tempfile.mkdtemp(prefix='thu_kiem_')).resolve()
SACH = GOC / 'sach'


def W(P, rel, d):
    f = P / rel; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False), encoding='utf-8')
    return f


def R(P, rel):
    return json.loads((P / rel).read_text(encoding='utf-8'))


def anh(f, muc):
    from PIL import Image
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.new('L', (90, 160), int(muc)).convert('RGB').save(f)


def dung_sach(P):
    if P.exists(): shutil.rmtree(P)
    P.mkdir(parents=True)
    W(P, 'tap.json', {'ban': 'THU'})
    S = [{'id': str(i + 1), 't0': round(i * 1.5, 2), 't1': round((i + 1) * 1.5, 2), 'chinh': 'Tôi'} for i in range(20)]
    W(P, 'b6/shotlist.json', S)
    W(P, 'b6/dope_sheet.json', [{'id': s['id'], 'start': s['t0'], 'end': s['t1'], 'dao_cu': [{'t': 0}] if i < 2 else []} for i, s in enumerate(S)])
    W(P, 'b1/bang_duyet_thoai.json', {'cau': [{'cau': 1, 't0': 0, 't1': 4.0, 'nhip': 'Hook'}, {'cau': 2, 't0': 4.0, 't1': 30, 'nhip': 'kết'}]})
    W(P, 'b1/the.json', {'noi': {'SAN': '', 'NGO': '', 'NHA': ''}, 'moc': {'A': {'xz': [0, 0]}, 'B': {'xz': [5, 0]}, 'C': {'xz': [0, 6]}, 'D': {'xz': [10, 6]}}})
    W(P, 'b1/phan_canh.json', [{'cau': 1, 't0': 0, 't1': 4, 'noi': 'SAN', 'vai': [{'vai': 'Tôi', 'moc_dau': 'A', 'moc_cuoi': 'A', 'nhip': [{'tay': 'chỉ', 'than': 'đứng'}]},
                                                                            {'vai': 'Nó', 'moc_dau': 'B', 'moc_cuoi': 'D', 'di': {'tu': 'B', 'den': 'D', 't0': 1, 't1': 3}, 'nhip': []}]},
                                  {'cau': 2, 't0': 4, 't1': 30, 'noi': 'NGO', 'vai': [{'vai': 'Tôi', 'moc_dau': 'A', 'moc_cuoi': 'C', 'di': {'tu': 'A', 'den': 'C'}, 'nhip': []},
                                                                            {'vai': 'Nó', 'moc_dau': 'D', 'moc_cuoi': 'D', 'nhip': []}]}])
    W(P, 'b2/khoi_xam.json', {'truc_pho_do': 45, 'khoi': [['SAN', 'DAT', 'nen', -50, 50, -1, 0, -50, 50, ''], ['NHA', 'NHA', 'cung', 20, 30, 0, 10, 20, 30, ''],
                                                          ['QUAY', 'VAT', 'cung', -20, -15, 0, 3, -20, -15, '']],
                              'may': [{'id': 1, 'p': [3, 5, -10], 't0': 0, 't1': 30}]})
    for b in ('b2', 'b8'):
        W(P, f'{b}/do/do_chong.json', {'kieu': 'chong', 'cap': [], 'trung': [], 'so_part': 100})
        W(P, f'{b}/do/do_xuyen.json', {'kieu': 'xuyen', 'xuyen': {}, 'so_moc': 300, 'cfg': {'sau': .25}})
    W(P, 'b2/do/do_vung.json', {'kieu': 'vung', 'vung': {'trong': {}, 'tong': 100}})
    # B0
    W(P, 'b0/do/do_b0.json', {'place': 'Phim Gia', 'ket_noi': {'tao': True, 'da_xoa': True}, 'r6': {'khoi': 6, 'doi_mat': True, 'dong_tac': True, 'da_xoa': True},
                              'dong_tac': 3, 'tfe': {'ma_clip': 105, 'theo_tuoi': {'tre-em': 101, 'nguoi-tre': 101, 'trung-nien': 101, 'cao-tuoi': 101}}, 'vat': {'workspace.XE': {'n': 10, 'pivot': [0, 0, 0], 'bam': 7}}})
    W(P, 'b0/do/vat_truoc.json', {'vat': {'workspace.XE': {'n': 10, 'pivot': [0, 0, 0], 'bam': 7}}})
    W(P, 'b0/kho_dong_tac.json', ['di', 'dung', 'chi'])
    W(P, 'b0/nang_luc_dien.md', 'Đã quét Phim Gia 07/12/2026 20:00\n## Diễn viên\n## Bộ mặt\n## Động tác\n## Đạo cụ\n## Giới hạn đã biết\n')
    W(P, 'b0/loi_chuan.json', {'han_cuoi_s': 30, 'cau': [{'t1': 4}, {'t1': 29.9}]})
    # KM nháp (video thật, hằng sáng) rồi B3 đo sau KM
    (P / 'km').mkdir(exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=36x64:r=30:d=30', '-c:v', 'libx264', str(P / 'km/video_nhap.mp4')], check=True)
    t = time.time()
    os.utime(P / 'km/video_nhap.mp4', (t - 3600, t - 3600))
    W(P, 'b3/do/do_chong_truoc.json', {'kieu': 'chong', 'cap': [], 'trung': []})
    W(P, 'b3/do/do_b3.json', {'b3': {'part': 2000, 'loai': 25, 'mon': 120, 'nha': {'NHA': 80}}, 'nha_mai': {'NHA': True}, 'tong_part': 2000, 'xam_part': 20,
                              'vat_lieu': {k: 1 for k in 'ABCDEFGHI'}, 'texture': 200, 'duong_phu': .9, 'terrain': {'vat_lieu': {'Grass': 1, 'Rock': 1, 'Ground': 1}, 'doi': {'E': 40, 'W': 35, 'S': 31, 'N': 5}},
                              'chan_troi': {'tong': 180, 'cham': 170}, 'chu': {'nhan': 3, 'loi': []}, 'o_trong': {'so_o': 100, 'o_thieu_mon': 10, 'ty_le': .1},
                              'khoi': {'NHA': [20, 30, 0, 10, 20, 30], 'QUAY': [-20, -15, 0, 3, -20, -15.1]}})
    os.utime(P / 'b3/do/do_b3.json', (t - 60, t - 60))
    W(P, 'b3/do/do_chong.json', {'kieu': 'chong', 'cap': [], 'trung': []})
    # B4
    pa = kiem_b4.preset_A()
    D = {'LightingStyle': 'Realistic', 'do_cao_mat_troi': 25, 'exposure_do': -.4}
    for k, v in pa.items():
        if '.' in k: D.setdefault(k.split('.')[0], {})[k.split('.')[1]] = v
        else: D[k] = v
    D['ExposureCompensation'] = -.4
    W(P, 'b4/do/do_anh_sang_A.json', D)
    for i in range(4): anh(P / f'b4/anh/goc_A_{i}.png', 110)
    for i in range(2): anh(P / f'b4/anh/goc_B_{i}.png', 100)
    # B8
    W(P, 'logs/cong.json', {b: {'xanh': True} for b in ('B0', 'B1', 'B2', 'B5', 'B6', 'KM', 'B3', 'B7', 'B4')})
    W(P, 'b8/console.txt', '\n'.join([f'SHOT {s["id"]}' for s in S] + ['CUE a', 'CUE b', 'DONE']) + '\n')
    mau = []
    for i in range(1, 600):
        tt = round(i * .05, 3)
        mau.append({'t': tt, 'shot': next(s['id'] for s in S if s['t0'] <= tt < s['t1']), 'nghieng': 0})
    W(P, 'b8/do/do_chay.json', {'mau': mau})
    W(P, 'b7/do/tua_lan1.json', TUA(0))
    W(P, 'b7/do/tua_lan2.json', TUA(0))
    W(P, 'b1/dope_sheet_vfx.json', [{'track': 'VFX_A'}])
    for k, v in (('script.txt', 'lời'), ('shots.json', '[]'), ('captions.txt', '0.00-0.50 a')):
        W(P, 'b8/' + k, v)
    W(P, 'b8/do/do_play.json', {'chim': {}, 'vfxmin': 0, 'thong': {}, 'mai': {}, 'track': {'VFX_A': 3},
                                'serverstorage': {k: (P / 'b8' / k).stat().st_size for k in ('script.txt', 'shots.json', 'captions.txt')}})
    for i in range(5): anh(P / f'b8/anh/play/p{i:04d}.jpg', 120)
    for f in ('b6/shotlist.json', 'b6/dope_sheet.json'):
        os.utime(P / f, (t - 7200, t - 7200))
    subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / 'tua_nguoc.py'), '--phim', str(P)], capture_output=True)


def TUA(lech, nguoc_lech=0):
    moc = [round(.5 + i * 29 / 19, 3) for i in range(20)]
    x = {str(t): {'Part.A': [t, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0], '#Lighting': [16.3, 3.5, -.4]} for t in moc}
    n = {str(t): {'Part.A': [t + nguoc_lech, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0], '#Lighting': [16.3, 3.5, -.4]} for t in moc}
    if lech:
        x[str(moc[5])]['Part.A'][1] = lech; n[str(moc[5])]['Part.A'][1] = lech
    return {'moc': moc, 'het': 30, 'xuoi': x, 'nguoc': n}


def chay(P, b):
    ra = GOC / 'ra' / P.name
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / f'kiem_{b}.py'), '--phim', str(P), '--ra', str(ra)], capture_output=True, text=True, encoding='utf-8')
    f = ra / f'kiem_{b}.json'
    return r.returncode, (json.loads(f.read_text(encoding='utf-8'))['muc'] if f.exists() else []), r.stdout + r.stderr


def sua(rel, fn):
    def g(P):
        d = R(P, rel); fn(d); W(P, rel, d)
    return g


def km_moi(P):
    t = time.time(); os.utime(P / 'km/video_nhap.mp4', (t + 10, t + 10))


GAI = {  # bước: [(tên lỗi, hàm gài, chuỗi trong tên mục phải đỏ)]
    'b0': [('khối đỏ không xoá', sua('b0/do/do_b0.json', lambda d: d['ket_noi'].update(da_xoa=False)), 'khối đỏ'),
           ('dòng đầu sai place', lambda P: W(P, 'b0/nang_luc_dien.md', 'Đã quét Tap Khac\n## Diễn viên\n## mặt\n## Động tác\n## Đạo cụ\n## Giới hạn\n'), 'dòng đầu'),
           ('thiếu mục giới hạn', lambda P: W(P, 'b0/nang_luc_dien.md', 'Đã quét Phim Gia\n## Diễn viên\n## mặt\n## Động tác\n## Đạo cụ\n'), 'đủ 5 mục'),
           ('nhóm tuổi thiếu mã', sua('b0/do/do_b0.json', lambda d: d['tfe']['theo_tuoi'].update({'cao-tuoi': 50})), 'bộ mặt TFE'),
           ('kho động tác lệch module', lambda P: W(P, 'b0/kho_dong_tac.json', ['a']), 'kho động tác'),
           ('vật chuyển bị dời', sua('b0/do/do_b0.json', lambda d: d['vat']['workspace.XE'].update(pivot=[1, 0, 0])), 'vật chuyển'),
           ('lời quá hạn', sua('b0/loi_chuan.json', lambda d: d['cau'].append({'t1': 31})), 'lời chuẩn')],
    'b2': [('hai người chồng chỗ', sua('b1/phan_canh.json', lambda d: d[0]['vai'][1].update(moc_dau='A')), 'B2.901 người cách'),
           ('đường đi cắt quầy', sua('b2/khoi_xam.json', lambda d: d['khoi'].append(['TUONG', 'VAT', 'cung', 6, 8, 0, 3, -2, 8, ''])), 'lượt đi cắt'),
           ('trục phố theo X', sua('b2/khoi_xam.json', lambda d: d.update(truc_pho_do=10)), 'trục phố'),
           ('khối cứng chồng', sua('b2/khoi_xam.json', lambda d: d['khoi'].append(['NHA2', 'NHA', 'cung', 25, 35, 0, 10, 25, 35, ''])), 'chồng thể tích'),
           ('máy trong khối', sua('b2/khoi_xam.json', lambda d: d['may'].append({'id': 2, 'p': [25, 5, 25]})), 'điểm máy'),
           ('mảng chồng', sua('b2/do/do_chong.json', lambda d: d['cap'].append({'a': 'x', 'b': 'y', 's': 1, 'd': 0})), 'mảng chồng'),
           ('xuyên vật', sua('b2/do/do_xuyen.json', lambda d: d['xuyen'].update({'Toi/Arm x Quay': {'n': 1, 't0': 0, 't1': 0, 'sau': .4}})), 'xuyên vật'),
           ('vật trong vùng cấm', sua('b2/do/do_vung.json', lambda d: d['vung']['trong'].update({'quanh_0_0_0': ['workspace.X']})), 'quanh (0,0,0)'),
           ('thiếu số đo chồng', lambda P: (P / 'b2/do/do_chong.json').unlink(), 'mảng chồng')],
    'b3': [('xám nhiều', sua('b3/do/do_b3.json', lambda d: d.update(xam_part=300)), 'part xám'),
           ('ít món', sua('b3/do/do_b3.json', lambda d: d['b3'].update(mon=50)), 'số loại'),
           ('chân trời hở', sua('b3/do/do_b3.json', lambda d: d.update(chan_troi={'tong': 180, 'cham': 100})), 'chân trời'),
           ('khối xám dời', sua('b3/do/do_b3.json', lambda d: d['khoi'].update(NHA=[21, 31, 0, 10, 20, 30])), 'khối xám giữ chỗ'),
           ('mái phẳng', sua('b3/do/do_b3.json', lambda d: d['nha_mai'].update(NHA=False)), 'nhà cốt truyện'),
           ('ô trống', sua('b3/do/do_b3.json', lambda d: d['o_trong'].update(ty_le=.4)), 'ô trống'),
           ('B3 trước KM', km_moi, 'B3.901'),
           ('mảng chồng', sua('b3/do/do_chong.json', lambda d: d['cap'].append({'a': 'x', 'b': 'y', 's': 1, 'd': 0})), 'B3.902'),
           ('không đo trước khi lắp', lambda P: (P / 'b3/do/do_chong_truoc.json').unlink(), 'B3.902')],
    'b4': [('Brightness sai', sua('b4/do/do_anh_sang_A.json', lambda d: d.update(Brightness=2.0)), 'thuộc tính'),
           ('Bloom sai', sua('b4/do/do_anh_sang_A.json', lambda d: d['Bloom'].update(Size=10)), 'thuộc tính'),
           ('Exposure lệch mức dò', sua('b4/do/do_anh_sang_A.json', lambda d: d.update(ExposureCompensation=.2)), 'thuộc tính'),
           ('LightingStyle Soft', sua('b4/do/do_anh_sang_A.json', lambda d: d.update(LightingStyle='Soft')), 'LightingStyle'),
           ('mặt trời cao', sua('b4/do/do_anh_sang_A.json', lambda d: d.update(do_cao_mat_troi=40)), 'mặt trời'),
           ('4 góc quá sáng', lambda P: [anh(P / f'b4/anh/goc_A_{i}.png', 150) for i in range(4)], 'độ sáng 4 góc'),
           ('B tối quá', lambda P: [anh(P / f'b4/anh/goc_B_{i}.png', 70) for i in range(2)], 'preset B'),
           ('thiếu 1 góc', lambda P: (P / 'b4/anh/goc_A_3.png').unlink(), 'độ sáng 4 góc'),
           ('nhiều shot chỉnh riêng', lambda P: W(P, 'b4/dieu_chinh.json', {str(i): [i] for i in range(1, 21)}), 'L9')],
    'b8': [('thiếu SHOT', lambda P: W(P, 'b8/console.txt', '\n'.join(f'SHOT {i}' for i in range(1, 20)) + '\nCUE a\nCUE b\nDONE\n'), 'SHOT in đủ'),
           ('có lỗi console', lambda P: W(P, 'b8/console.txt', '\n'.join(f'SHOT {i}' for i in range(1, 21)) + '\nCUE a\nCUE b\nScript error x\nDONE\n'), 'DONE'),
           ('thiếu CUE', lambda P: W(P, 'b8/console.txt', '\n'.join(f'SHOT {i}' for i in range(1, 21)) + '\nCUE a\nDONE\n'), 'CUE'),
           ('mẫu hở 0,5 s', sua('b8/do/do_chay.json', lambda d: d.update(mau=[m for m in d['mau'] if not 10 < m['t'] < 10.5])), 'Play phủ'),
           ('tua ngược lệch', lambda P: (W(P, 'b7/do/tua_lan1.json', TUA(0, .2)), subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / 'tua_nguoc.py'), '--phim', str(P)], capture_output=True)), 'L6'),
           ('thiếu Play lần hai', lambda P: ((P / 'b7/do/tua_lan2.json').unlink(), subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / 'tua_nguoc.py'), '--phim', str(P)], capture_output=True)), 'L6'),
           ('mảng chồng cả phim', sua('b8/do/do_chong.json', lambda d: d['cap'].append({'a': 'x', 'b': 'y', 's': 1, 'd': 0})), 'B8.901 mảng'),
           ('xuyên vật cả phim', sua('b8/do/do_xuyen.json', lambda d: d['xuyen'].update({'a x b': {'n': 1, 't0': 1, 't1': 1, 'sau': .5}})), 'B8.901 xuyên'),
           ('máy nghiêng', sua('b8/do/do_chay.json', lambda d: d['mau'][3].update(nghieng=5)), 'nghiêng'),
           ('VFX thiếu track', sua('b8/do/do_play.json', lambda d: d.update(track={})), 'VFX'),
           ('cổng trước đỏ', sua('logs/cong.json', lambda d: d['B4'].update(xanh=False)), 'cổng kiểm sớm'),
           ('khung cũ hơn dữ liệu', lambda P: os.utime(P / 'b6/dope_sheet.json', None), 'B8.902'),
           ('luật nói quá giây 5', sua('b1/bang_duyet_thoai.json', lambda d: d['cau'][0].update(t1=6)), 'giây 5'),
           ('thiếu captions', lambda P: (P / 'b8/captions.txt').unlink(), 'script.txt')],
}


def main():
    dung_sach(SACH)
    tong = sai = 0
    for b, ds in GAI.items():
        m, M, out = chay(SACH, b)
        tong += 1
        do = [x['ten'] for x in M if not x['dat']]
        if m != 0 or do or not M:
            sai += 1; print(f'SAI  {b} sạch phải xanh: đỏ {do}\n{out[-1500:]}')
        else:
            print(f'ĐÚNG {b} sạch: xanh {len(M)}/{len(M)} mục')
        for ten, gai, muc in ds:
            P = GOC / f'{b}_{len(ten)}_{abs(hash(ten)) % 10000}'
            if P.exists(): shutil.rmtree(P)
            shutil.copytree(SACH, P, copy_function=shutil.copy2)
            gai(P)
            m, M, out = chay(P, b)
            tong += 1
            do = [x['ten'] for x in M if not x['dat']]
            if m == 1 and any(muc in x for x in do):
                print(f'ĐÚNG {b} gài "{ten}": đỏ {[x for x in do if muc in x][0][:60]}' + (f' (+{len(do) - 1} mục khác)' if len(do) > 1 else ''))
            else:
                sai += 1; print(f'SAI  {b} gài "{ten}": mã {m}, đỏ {do}, cần mục chứa "{muc}"')
    # do_chong.py, tua_nguoc.py dòng lệnh
    for b, mong in (('b2', 0), ('b8', 0)):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / 'do_chong.py'), '--phim', str(SACH), '--buoc', b], capture_output=True)
        tong += 1; ok = r.returncode == mong; sai += not ok
        print(('ĐÚNG' if ok else 'SAI '), f'do_chong.py {b} sạch: mã {r.returncode}')
    P = GOC / 'chong_do'
    if P.exists(): shutil.rmtree(P)
    shutil.copytree(SACH, P)
    sua('b8/do/do_chong.json', lambda d: d['cap'].append({'a': 'x', 'b': 'y', 's': 1, 'd': 0}))(P)
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(K / 'do_chong.py'), '--phim', str(P), '--buoc', 'b8'], capture_output=True, text=True, encoding='utf-8')
    tong += 1; ok = r.returncode == 1 and 'NẶNG B8.901' in r.stdout; sai += not ok
    print(('ĐÚNG' if ok else 'SAI '), 'do_chong.py b8 gài chồng: mã', r.returncode, r.stdout.splitlines()[0][:70] if r.stdout else '')
    print(f'\nthu_kiem: {tong - sai}/{tong} phép thử đúng · thư mục {GOC}')
    return 1 if sai else 0


if __name__ == '__main__':
    sys.exit(main())
