"""Quay FINAL B9 của một tập V3.2 qua khoá quay + bộ chụp có sẵn (tools/to_tinh/chup_nhanh.py + gop_quay.luau).
  python -I -X utf8 tools/v32/quay/quay_final.py --phim <tập> [--fps 15] [--key <cửa sổ Studio>] [--crop x0,y0,x1,y1] [--xoay 90]
  python -I -X utf8 tools/v32/quay/quay_final.py --phim <tập> --shot 7,12      # quay lại shot đã đổi + 1 khung mỗi mép, ghép đè final cũ
  thêm --khung <thư mục>: dùng khung đã chụp sẵn (v_%05d.jpg), không mở máy chụp (thử / chụp tay).
Dòng đầu luôn gọi khoa_quay.xin(P,'final'): tập chưa đủ cổng thì thoát, không ghi gì. Khoá ghi logs/da_quay_final.json;
quay lại lần hai (--shot) cần "mo_lai" trong tệp đó (luật khoá).
Quy trình chụp (L7): chạy chup_nhanh như tiến trình con, in lệnh Luau gop_quay cho từng dải khung; xong thì gọi /xong;
đọc chup.json + hong.json, khung chưa đứng yên / hỏng / thiếu thì in lệnh chụp lại đúng khung đó trong cùng phiên Studio (tối đa 3 vòng).
Ra: <tập>/b9/khung/ (khung), <tập>/b9/phim_hinh_b9.mp4 (hình, chưa giọng/phụ đề; ghép bằng ghep_b9.py), b9/quay_final.json.
"""
import argparse, json, pathlib, shutil, subprocess, sys, time

Q = pathlib.Path(__file__).resolve().parent
G = Q.parents[2]
sys.path.insert(0, str(G / 'tools/v32')); sys.path.insert(0, str(G / 'tools/v32/kiem'))
FF = ['ffmpeg', '-v', 'error', '-y']


def khung_cua_shot(S, ids, fps, het=None):
    """Dải khung [f0, f1] (gồm cả 2 đầu) của các shot ids, theo đúng phép chia khung của gop_quay (f/fps + 1e-4 thuộc shot có t0 <= t < t1).
    Trả list (id, f0, f1) đã gộp các shot liền nhau."""
    N = int((het or S[-1]['t1']) * fps)
    def shot_cua(f):
        t = f / fps + 1e-4
        for s in S:
            if t < s['t1']: return str(s['id'])
        return str(S[-1]['id'])
    ids = {str(x) for x in ids}
    D = []
    for f in range(N + 1):
        if shot_cua(f) in ids:
            if D and D[-1][2] == f - 1: D[-1][2] = f; D[-1][0] += ('' if shot_cua(f) in D[-1][0].split('+') else '+' + shot_cua(f))
            else: D.append([shot_cua(f), f, f])
    return [tuple(x) for x in D], N


def dung_video(thu_muc, fps, ra, crf=35, ten='v_%05d.jpg', f0=0):
    """Khung v_%05d.jpg -> mp4 h264 yuv420p, đúng 1 ảnh = 1 khung (không nhân/bớt khung)."""
    subprocess.run(FF + ['-framerate', str(fps), '-start_number', str(f0), '-i', str(pathlib.Path(thu_muc) / ten),
                         '-c:v', 'libx264', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                         '-fps_mode', 'passthrough', str(ra)], check=True)


def so_khung(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                        '-of', 'csv=p=0', str(video)], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


def thay_doan(cu, thu_muc_moi, dai, fps, ra, crf=35, ten='v_%05d.jpg'):
    """Ghép đè: video cũ giữ nguyên ngoài các dải [f0,f1]; trong dải lấy khung mới. Cắt theo SỐ KHUNG (trim start_frame/end_frame),
    không theo giây, nên mép cắt lệch 0 khung. dai = [(id, f0, f1)]."""
    n = so_khung(cu)
    dai = sorted(dai, key=lambda x: x[1])
    vao = ['-i', str(cu)]
    loc, nhan, k, cur = [], [], 1, 0
    for _, f0, f1 in dai:
        if f0 > cur:
            loc.append(f'[0:v]trim=start_frame={cur}:end_frame={f0},setpts=PTS-STARTPTS,format=yuv420p[c{k}]'); nhan.append(f'[c{k}]')
        vao += ['-framerate', str(fps), '-start_number', str(f0), '-i', str(pathlib.Path(thu_muc_moi) / ten)]
        loc.append(f'[{k}:v]trim=end_frame={f1 - f0 + 1},setpts=PTS-STARTPTS,format=yuv420p,scale=w=REFW:h=REFH[m{k}]'); nhan.append(f'[m{k}]')
        k += 1; cur = f1 + 1
    if cur < n:
        loc.append(f'[0:v]trim=start_frame={cur},setpts=PTS-STARTPTS,format=yuv420p[c{k}]'); nhan.append(f'[c{k}]')
    w, h = kich_thuoc(cu)
    fc = ';'.join(loc).replace('REFW', str(w)).replace('REFH', str(h)) + ';' + ''.join(nhan) + f'concat=n={len(nhan)}:v=1:a=0,fps={fps}[v]'
    subprocess.run(FF + vao + ['-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-crf', str(crf), '-pix_fmt', 'yuv420p', str(ra)], check=True)
    return n


def kich_thuoc(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(video)],
                       capture_output=True, text=True)
    w, h = r.stdout.strip().split(',')[:2]
    return int(w), int(h)


def sang_khung(video, f):
    """Độ sáng trung bình (0-255) của khung số f trong video."""
    r = subprocess.run(FF + ['-i', str(video), '-vf', f'select=eq(n\\,{f}),scale=32:32,format=gray', '-frames:v', '1', '-f', 'rawvideo', '-'],
                       capture_output=True)
    b = r.stdout
    return sum(b) / len(b) if b else None


def sang_anh(f):
    from PIL import Image
    a = Image.open(f).convert('L').resize((32, 32))
    return sum(a.getdata()) / 1024


def so_mep(cu, thu_muc_moi, mep, ten='v_%05d.jpg', nguong=6):
    """Khung mép (ngay ngoài dải thay) chụp lại phải sáng như final cũ: lệch > nguong (0-255) là Studio đổi sáng/cảnh giữa hai lần quay."""
    o = []
    for f in mep:
        a = pathlib.Path(thu_muc_moi) / (ten % f)
        if not a.exists():
            o.append({'khung': f, 'loi': 'thiếu khung mép'}); continue
        x, y = sang_khung(cu, f), sang_anh(a)
        o.append({'khung': f, 'cu': round(x, 1), 'moi': round(y, 1), 'dat': x is not None and abs(x - y) <= nguong})
    return o


def lenh_luau(f0, f1, fps, cong):
    return f'_G.FPS={fps} _G.F0={f0} _G.F1={f1} _G.CONG_QUAY="http://127.0.0.1:{cong}" task.spawn(_G.NAP("gop_quay.luau"))'


def chup(ra, dai, fps, A):
    """Chụp các dải khung qua chup_nhanh (tiến trình con) + gop_quay.luau. Trả (danh sách khung còn hỏng, chup.json)."""
    can = sum(f1 - f0 + 1 for _, f0, f1 in dai)
    lenh = [sys.executable, '-I', '-X', 'utf8', str(G / 'tools/to_tinh/chup_nhanh.py'), str(ra), '--key', A.key, '--can', str(can), '--cong', str(A.cong)]
    if A.crop: lenh += ['--crop', A.crop]
    if A.xoay: lenh += ['--xoay', str(A.xoay)]
    p = subprocess.Popen(lenh)
    print('\n=== Chạy trong Studio Edit (đã nạp _G.NAP, _G.MAY_DIEN của tập), từng dòng, chờ _G.QUAY = "XONG ..." rồi dòng sau:')
    for _, f0, f1 in dai:
        print('  ' + lenh_luau(f0, f1, fps, A.cong))
    print(f'  xong hết: HttpService:GetAsync("http://127.0.0.1:{A.cong}/xong")  (máy chụp ghi chup.json, hong.json rồi dừng)')
    p.wait()
    kq = json.loads((ra / 'chup.json').read_text(encoding='utf-8')) if (ra / 'chup.json').exists() else {}
    hong = json.loads((ra / 'hong.json').read_text(encoding='utf-8')) if (ra / 'hong.json').exists() else {}
    can_co = {f for _, f0, f1 in dai for f in range(f0, f1 + 1)}
    xau = sorted(f for f in can_co if (f'v_{f:05d}' not in kq) or (not kq[f'v_{f:05d}'].get('yen')) or (f'v_{f:05d}' in hong))
    return xau, kq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phim', required=True); ap.add_argument('--shot'); ap.add_argument('--fps', type=int, default=15)
    ap.add_argument('--key', default='Roblox Studio'); ap.add_argument('--crop'); ap.add_argument('--xoay', type=int, default=0)
    ap.add_argument('--cong', type=int, default=8795); ap.add_argument('--crf', type=int, default=35)
    ap.add_argument('--khung', help='thư mục khung có sẵn v_%%05d.jpg (bỏ bước chụp)')
    A = ap.parse_args()
    import khoa_quay, chung
    P = chung.tap(A.phim)
    khoa_quay.xin(P, 'final')  # dòng đầu: chưa đủ cổng thì sys.exit, không ghi gì

    S, nguon = chung.shot_list(P)
    if not S: sys.exit(f'không đọc được shot list của {P}')
    b9 = P / 'b9'; b9.mkdir(exist_ok=True)
    nhat = {'luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'fps': A.fps, 'shot_list': nguon}
    if A.shot:
        cu = b9 / 'phim_hinh_b9.mp4'
        if not cu.exists(): sys.exit('chưa có b9/phim_hinh_b9.mp4 để ghép đè; quay cả phim trước')
        dai, N = khung_cua_shot(S, A.shot.split(','), A.fps)
        if not dai: sys.exit(f'không có shot {A.shot} trong {nguon}')
        mep = sorted({f for _, f0, f1 in dai for f in (f0 - 1, f1 + 1) if 0 <= f <= N} - {f for _, a, b in dai for f in range(a, b + 1)})
        chup_dai = dai + [('mep', f, f) for f in mep]
        ra = pathlib.Path(A.khung) if A.khung else b9 / ('khung_thay_' + time.strftime('%m%d_%H%M'))
    else:
        dai, N = [('ca', 0, int(S[-1]['t1'] * A.fps))], None
        chup_dai, mep = dai, []
        ra = pathlib.Path(A.khung) if A.khung else b9 / 'khung'
    ra.mkdir(parents=True, exist_ok=True)

    xau = []
    if not A.khung:
        xau, _ = chup(ra, chup_dai, A.fps, A)
        for vong in range(2):  # L7: khung trễ chụp lại ngay trong cùng phiên Studio
            if not xau: break
            print(f'L7: {len(xau)} khung trễ/hỏng {xau[:12]}… chụp lại đúng khung (vòng {vong + 2}/3)')
            tam = ra / f'lai_{vong + 1}'; tam.mkdir(exist_ok=True)
            xau2, _ = chup(tam, [('lai', f, f) for f in xau], A.fps, A)
            for f in xau:
                if f not in xau2 and (tam / f'v_{f:05d}.jpg').exists():
                    shutil.copy2(tam / f'v_{f:05d}.jpg', ra / f'v_{f:05d}.jpg')
            xau = xau2
    thieu = [f for _, f0, f1 in chup_dai for f in range(f0, f1 + 1) if not (ra / f'v_{f:05d}.jpg').exists()]
    nhat.update(khung=str(ra.relative_to(P) if ra.is_relative_to(P) else ra), khung_tre=xau, thieu=thieu[:50], so_thieu=len(thieu))
    if xau or thieu:
        (b9 / 'quay_final.json').write_text(json.dumps(nhat, ensure_ascii=False, indent=1), encoding='utf-8')
        sys.exit(f'L7: còn {len(xau)} khung trễ, {len(thieu)} khung thiếu sau 3 vòng; không dựng video (b9/quay_final.json)')

    if A.shot:
        nhat['mep'] = so_mep(cu, ra, mep)
        if not all(m.get('dat') for m in nhat['mep']):
            (b9 / 'quay_final.json').write_text(json.dumps(nhat, ensure_ascii=False, indent=1), encoding='utf-8')
            sys.exit(f"mép cắt lệch sáng so với final cũ: {nhat['mep']} — cảnh Studio đã đổi ngoài shot sửa, quay lại cả phim")
        tam = b9 / 'phim_hinh_b9.moi.mp4'
        n = thay_doan(cu, ra, dai, A.fps, tam, A.crf)
        if so_khung(tam) != n: sys.exit(f'ghép đè sai số khung: {so_khung(tam)} ≠ {n}')
        shutil.copy2(cu, b9 / ('phim_hinh_b9.truoc_' + time.strftime('%m%d_%H%M') + '.mp4')); tam.replace(cu)
        nhat.update(thay=[list(x) for x in dai], so_khung=n)
    else:
        dung_video(ra, A.fps, b9 / 'phim_hinh_b9.mp4', A.crf)
        nhat['so_khung'] = so_khung(b9 / 'phim_hinh_b9.mp4')
    (b9 / 'quay_final.json').write_text(json.dumps(nhat, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"xong: b9/phim_hinh_b9.mp4 · {nhat['so_khung']} khung · " + (f'thay {dai}' if A.shot else 'cả phim') + ' · tiếp: ghep_b9.py --tap')


if __name__ == '__main__':
    main()
