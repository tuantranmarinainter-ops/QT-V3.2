"""Thử phần ffmpeg + khoá của tools/v32/quay bằng video giả (testsrc), không Studio, không đụng tập thật (chỉ đọc tap_rua_xe_kb_moi để thử khoá).
  python -I -X utf8 tools/v32/quay/thu_quay.py [--tam <thư mục tạm>]
1) khung_cua_shot đúng phép chia khung của gop_quay.  2) thay_doan: mỗi khung đóng mã số khung + cờ "mới" bằng khối đen/trắng,
giải mã video ra, kiểm số khung liền mạch 0..N, cờ mới đúng dải [f0,f1] -> lệch mép = 0.  3) so_mep.  4) ghep_b9 (sine + captions giả).
5) quay_final bị khoá từ chối trên tập giả chưa đủ cổng và trên tap_rua_xe_kb_moi, không ghi gì.
"""
import argparse, hashlib, json, os, pathlib, subprocess, sys, tempfile

Q = pathlib.Path(__file__).resolve().parent
G = Q.parents[2]
sys.path.insert(0, str(Q)); sys.path.insert(0, str(G / 'tools/v32/kiem'))
import quay_final as QF, ghep_b9 as GB
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument('--tam'); A = ap.parse_args()
T = pathlib.Path(A.tam or tempfile.mkdtemp(prefix='thu_quay_')).resolve(); T.mkdir(parents=True, exist_ok=True)
FPS, BIT, O = 15, 8, 24
KQ = []


def ok(ten, dat, chi=''):
    KQ.append(dat); print(('ĐÚNG ' if dat else 'SAI  ') + ten + (f': {chi}' if chi else ''))


def danh_dau(thu_muc, f0, f1, moi):
    """Đè khối mã lên khung testsrc: 8 bit số khung + 1 khối cờ mới."""
    for f in range(f0, f1 + 1):
        p = thu_muc / f'v_{f:05d}.jpg'
        a = Image.open(p).convert('RGB'); d = ImageDraw.Draw(a)
        for b in range(BIT + 1):
            v = (f >> b) & 1 if b < BIT else int(moi)
            d.rectangle([b * O, 0, b * O + O - 1, O - 1], fill=(255, 255, 255) if v else (0, 0, 0))
        a.save(p, quality=95)


def testsrc(thu_muc, f0, f1, nen='testsrc'):
    thu_muc.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'{nen}=s=240x426:r={FPS}', '-frames:v', str(f1 + 1), '-start_number', '0',
                    '-q:v', '2', str(thu_muc / 'v_%05d.jpg')], check=True)
    for f in range(0, f0): (thu_muc / f'v_{f:05d}.jpg').unlink()


def doc_ma(video):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', 'crop=216:24:0:0,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True)
    b, n, o = r.stdout, 216 * 24, []
    for k in range(len(b) // n):
        fr = b[k * n:(k + 1) * n]
        bit = [sum(fr[y * 216 + x] for y in range(8, 16) for x in range(i * O + 8, i * O + 16)) / 64 > 128 for i in range(BIT + 1)]
        o.append((sum(1 << i for i in range(BIT) if bit[i]), bit[BIT]))
    return o


# 1) khung_cua_shot
S = [{'id': str(i + 1), 't0': i * 1.0, 't1': (i + 1) * 1.0} for i in range(6)]
d, N = QF.khung_cua_shot(S, ['3'], FPS)
ok('khung_cua_shot shot 3 (2–3 s, 15 fps)', d == [('3', 30, 44)] and N == 90, f'{d}, N={N}')
d2, _ = QF.khung_cua_shot(S, ['3', '4', '6'], FPS)
ok('khung_cua_shot gộp shot liền 3+4, tách 6', [(a, b) for _, a, b in d2] == [(30, 59), (75, 90)], str(d2))

# 2) thay_doan trên video testsrc
cu_dir, moi_dir = T / 'khung_cu', T / 'khung_moi'
testsrc(cu_dir, 0, N); danh_dau(cu_dir, 0, N, False)
cu = T / 'cu.mp4'; QF.dung_video(cu_dir, FPS, cu, crf=16)
ma_cu = doc_ma(cu)
ok('dung_video: 1 ảnh = 1 khung', len(ma_cu) == N + 1 and all(m == (i, False) for i, m in enumerate(ma_cu)), f'{len(ma_cu)} khung')
for dai in ([('3', 30, 44)], d2, [('1', 0, 14)], [('6', 75, 90)]):
    testsrc(moi_dir, 0, N, 'testsrc2'); danh_dau(moi_dir, 0, N, True)
    ra = T / 'moi.mp4'
    n = QF.thay_doan(cu, moi_dir, dai, FPS, ra, crf=16)
    ma = doc_ma(ra)
    trong = {f for _, a, b in dai for f in range(a, b + 1)}
    sai = [i for i, (f, m) in enumerate(ma) if f != i or m != (i in trong)]
    mep = [(a - 1, b + 1) for _, a, b in dai]
    ok(f'thay_doan {[(a, b) for _, a, b in dai]}', len(ma) == n == N + 1 and not sai,
       f'{len(ma)}/{n} khung, khung lệch số/cờ: {len(sai)}, lệch mép = {0 if not sai else sai[:5]}, mép {mep}')

# 3) so_mep: khung mép chụp lại giống final cũ -> đạt; đổi sáng -> không đạt
import shutil
mep_dir = T / 'khung_mep'; mep_dir.mkdir(exist_ok=True)
for f in (29, 45): shutil.copy2(cu_dir / f'v_{f:05d}.jpg', mep_dir / f'v_{f:05d}.jpg')
m1 = QF.so_mep(cu, mep_dir, [29, 45])
Image.new('RGB', (240, 426), (250, 250, 250)).save(mep_dir / 'v_00045.jpg')
m2 = QF.so_mep(cu, mep_dir, [29, 45])
ok('so_mep: mép giống đạt, mép đổi sáng đỏ', all(x['dat'] for x in m1) and m2[0]['dat'] and not m2[1]['dat'], f'{m1} | {m2[1]}')

# 4) ghep_b9 trên tập giả
P = T / 'tap_gia'; (P / 'b9').mkdir(parents=True, exist_ok=True); (P / 'b8').mkdir(exist_ok=True)
shutil.copy2(cu, P / 'b9/phim_hinh_b9.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=440:d=6', str(P / 'b9/giong_gia.mp3')], check=True)
(P / 'b8/captions.txt').write_text('0.00-0.80 Tôi đang rửa\n0.80-1.60 con siêu xe [DO]\n1.60-3.00 thì *một thằng* tới\n', encoding='utf-8')
r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(Q / 'ghep_b9.py'), '--tap', str(P)], capture_output=True, text=True, encoding='utf-8')
f = P / 'b9/phim_final_b9.mp4'
info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height', '-of', 'json', str(f)], capture_output=True, text=True).stdout if f.exists() else '{}'
st = json.loads(info).get('streams', [])
a = (P / 'b9/phu_de_b9.ass').read_text(encoding='utf-8') if (P / 'b9/phu_de_b9.ass').exists() else ''
dai = QF.so_khung(f) if f.exists() else 0
ok('ghep_b9: có hình 484x860 + tiếng, 3 dòng phụ đề, 2 chỗ đỏ, không nhãn shot', r.returncode == 0 and any(s['codec_type'] == 'audio' for s in st)
   and any(s.get('width') == 484 and s.get('height') == 860 for s in st) and a.count('Dialogue:') == 3 and a.count('&H2020FF&') == 2
   and 'Style: S,' not in a and ',275,1' in a, f'mã {r.returncode}, {dai} khung, {r.stdout.strip()[:90]} {r.stderr.strip()[:200]}')
dong = GB.doc_captions(P / 'b8/captions.txt')
ok('doc_captions đọc [DO]', [c['do'] for c in dong] == [False, True, False], str(dong[1]))

# 5) khoá: quay_final trên tập chưa đủ cổng phải bị từ chối, không ghi gì
def chup_cay(p):
    h = hashlib.sha1()
    for x in sorted(p.rglob('*')):
        if x.is_file(): h.update(str(x.relative_to(p)).encode()); h.update(str(x.stat().st_mtime_ns).encode())
    return h.hexdigest()


for ten, p in (('tập giả', P), ('tap_rua_xe_kb_moi', G / 'tap_rua_xe_kb_moi')):
    if not p.exists(): ok(f'khoá {ten}', False, 'không có thư mục'); continue
    truoc = chup_cay(p)
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(Q / 'quay_final.py'), '--phim', str(p), '--khung', str(cu_dir)],
                       capture_output=True, text=True, encoding='utf-8', timeout=300)
    sau = chup_cay(p)
    ok(f'khoá từ chối quay_final trên {ten}', r.returncode != 0 and 'KHOÁ QUAY' in r.stderr and truoc == sau and not (p / 'logs/da_quay_final.json').exists(),
       f'mã {r.returncode}, {(r.stderr.strip().splitlines() or [""])[-1][:80]}, cây thư mục {"không đổi" if truoc == sau else "ĐỔI"}')

print(f'\nthu_quay: {sum(KQ)}/{len(KQ)} phép thử đúng · thư mục {T}')
sys.exit(0 if all(KQ) else 1)
