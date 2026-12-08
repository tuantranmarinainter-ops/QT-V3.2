"""Ghép B9: hình final + giọng + phụ đề chèn lúc ghép (không in nhãn shot lên hình).
  python -I -X utf8 tools/v32/quay/ghep_b9.py --tap <tập> [--hinh f.mp4] [--giong f.mp3] [--crf 35] [--ra f.mp4]
Hình: <tập>/b9/phim_hinh_b9.mp4 (quay_final.py ra), hoặc --hinh. Giọng: tim_giong của tập (b9/giong*, b0/dau_vao/giong*, giong_ghep/*), hoặc --giong.
Phụ đề: <tập>/b8/captions.txt dạng "t0-t1 cụm [DO]" (DO = từ đỏ); không có thì cụm trong b1/bang_duyet_thoai.json (*từ đỏ*).
Khuôn: 484x860 (9:16), 15 fps, chữ ở ~68% chiều cao (vùng 64–72% của prompt), từ đỏ &H2020FF; crf 35 (prompt: phim 3 phút <= 10 MB).
Ra: <tập>/b9/phim_final_b9.mp4 (hoặc --ra) + b9/phu_de_b9.ass + b9/ghep_b9.json (độ dài hình/giọng, số dòng phụ đề, MB).
"""
import argparse, json, pathlib, re, subprocess, sys

G = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(G / 'tools/v32/kiem'))
import chung

W, H = 484, 860


def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def doc_captions(f):
    o = []
    for d in pathlib.Path(f).read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'\s*([\d.]+)\s*-\s*([\d.]+)\s+(.*?)\s*(\[DO\])?\s*$', d)
        if m and m.group(3):
            o.append({'t0': float(m.group(1)), 't1': float(m.group(2)), 'chu': m.group(3), 'do': bool(m.group(4))})
    return o


def doc_bang(P):
    d = chung.J(P / 'b1/bang_duyet_thoai.json')
    C = d.get('cau', d) if isinstance(d, dict) else d or []
    o = []
    for c in C:
        for k in c.get('cum') or []:
            if isinstance(k, dict) and k.get('chu') is not None:
                o.append({'t0': float(k['t0']), 't1': float(k['t1']), 'chu': k['chu'], 'do': '*' in k['chu']})
    return o


def phu_de(P):
    f = P / 'b8/captions.txt'
    if f.exists(): return doc_captions(f), 'b8/captions.txt'
    o = doc_bang(P)
    return o, ('b1/bang_duyet_thoai.json (cum)' if o else None)


def ass(dong, ra):
    """Viết ASS: một Style L, căn giữa dưới, MarginV đặt đáy chữ ở 68% chiều cao. Không có dòng nhãn shot."""
    mv = int(H * (1 - .68))
    o = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
         'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
         f'Style: L,Arial,30,&H00FFFFFF,&H00000000,&H80000000,1,1,2.5,0,2,12,12,{mv},1', '', '[Events]', 'Format: Layer, Start, End, Style, Text']
    for c in dong:
        chu = c['chu'].replace('{', '(').replace('}', ')')
        if '*' in chu:
            chu = ''.join(('{\\c&H2020FF&}' if i % 2 else '{\\c&HFFFFFF&}') + p for i, p in enumerate(chu.split('*')))
        elif c.get('do'):
            chu = '{\\c&H2020FF&}' + chu
        o.append(f"Dialogue: 0,{ts(c['t0'])},{ts(c['t1'])},L,{chu}")
    pathlib.Path(ra).write_text('\n'.join(o) + '\n', encoding='utf-8')


def ghep(hinh, giong, f_ass, ra, fps=15, crf=35):
    """Hình + giọng + ASS. ffmpeg chạy với cwd = thư mục ASS (lọc ass không chịu ổ đĩa có dấu ':' trên Windows)."""
    f_ass = pathlib.Path(f_ass).resolve()
    vao = ['-i', str(pathlib.Path(hinh).resolve())] + (['-i', str(pathlib.Path(giong).resolve())] if giong else [])
    lenh = ['ffmpeg', '-v', 'error', '-y'] + vao + ['-vf', f'scale={W}:{H}:flags=lanczos,ass={f_ass.name},format=yuv420p', '-r', str(fps),
                                                   '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow']
    lenh += (['-map', '0:v:0', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '64k', '-shortest'] if giong else ['-an'])
    subprocess.run(lenh + [str(pathlib.Path(ra).resolve())], check=True, cwd=str(f_ass.parent))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tap', required=True); ap.add_argument('--hinh'); ap.add_argument('--giong'); ap.add_argument('--ra')
    ap.add_argument('--crf', type=int, default=35); ap.add_argument('--fps', type=int, default=15)
    A = ap.parse_args()
    P = chung.tap(A.tap)
    hinh = pathlib.Path(A.hinh) if A.hinh else P / 'b9/phim_hinh_b9.mp4'
    if not hinh.exists(): sys.exit(f'thiếu hình {hinh} (quay_final.py --phim trước)')
    giong = pathlib.Path(A.giong) if A.giong else chung.tim_giong(P)
    if not giong: sys.exit('không tìm được đúng 1 tệp giọng của tập (b9/giong*, b0/dau_vao/giong*, giong_ghep/*): chỉ rõ bằng --giong')
    dong, nguon = phu_de(P)
    if not dong: sys.exit('thiếu phụ đề: b8/captions.txt hoặc cụm (cum) trong b1/bang_duyet_thoai.json')
    ra = pathlib.Path(A.ra) if A.ra else P / 'b9/phim_final_b9.mp4'
    ra.parent.mkdir(parents=True, exist_ok=True)
    f_ass = ra.parent / 'phu_de_b9.ass'
    ass(dong, f_ass)
    ghep(hinh, giong, f_ass, ra, A.fps, A.crf)
    kq = {'hinh': str(hinh), 'giong': str(giong), 'phu_de': nguon, 'so_dong': len(dong), 'tu_do': sum(c['do'] for c in dong),
          'dai_hinh': chung.do_dai_giay(hinh), 'dai_giong': chung.do_dai_giay(giong), 'dai_ra': chung.do_dai_giay(ra),
          'MB': round(ra.stat().st_size / 1e6, 2), 'crf': A.crf, 'nhan_shot': False}
    (ra.parent / 'ghep_b9.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"xong {ra}: {kq['so_dong']} dòng phụ đề ({nguon}), {kq['dai_ra']} s, {kq['MB']} MB")
    if kq['dai_giong'] and kq['dai_hinh'] and abs(kq['dai_giong'] - kq['dai_hinh']) > 0.5:
        print(f"CẢNH BÁO: hình {kq['dai_hinh']} s ≠ giọng {kq['dai_giong']} s (lệch > 0,5 s)")


if __name__ == '__main__':
    main()
