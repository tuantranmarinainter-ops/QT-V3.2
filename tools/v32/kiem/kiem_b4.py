"""Máy kiểm Bước 4 (ánh sáng) dùng chung V3.2 -> <tập>/b4/kiem_b4.json (khuôn cổng).
  python -I -X utf8 tools/v32/kiem/kiem_b4.py --phim <tập> [--ra <thư mục tạm>]
Số đo Studio: b4/do/do_anh_sang_A.json (tools/v32/kiem/do_anh_sang.luau sau Ap("A")); tập cũ: b4/anh/tho/thuoc_tinh.json.
Ảnh (chụp theo CN, cho = 5): b4/anh/goc_A_*.png|jpg (4 góc rộng ngoài trời preset A), b4/anh/goc_B_*.png|jpg (preset B).
  Ảnh theo shot (nếu có): b4/anh/tho/s<id>A|B.jpg + hop.json (hộp đầu/ngực mỗi vai từ Studio, khoá tên không dấu, 'vp' = viewport).
Dữ liệu tập: b6/shotlist.json (người nói 'chinh'), b4/dieu_chinh.json (chỉnh riêng theo shot), km/video_nhap.mp4 (nháy ở chỗ cắt).
Ngưỡng: prompt V3.2 Bước 4: preset A (đọc thẳng từ dòng "Preset A" của prompt), LightingStyle = Realistic, độ sáng 4 góc A 95–125,
  B thấp hơn A 5–15, mặt trời cao 22–28°. UPDATE_BETA1 B4.902/L9: <= 20% shot chỉnh riêng, nháy ở chỗ cắt đo trên nháp.
  Da mặt [0,40; 0,85], cháy < 2%, đen < 5%, liền kề <= 0,15, nháy 20/255: ngưỡng của bản tập Rửa xe (prompt chưa ghi số).
"""
import collections, json, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chung
import numpy as np
from PIL import Image

LUAU = 'tools/v32/kiem/do_anh_sang.luau'
NHOM = ('ColorCorrection', 'Bloom', 'SunRays', 'Atmosphere')


def preset_A():
    """Đọc preset A từ prompt V3.2 (dòng '- **Preset A'): {khoá: số | [r,g,b] | True}, khoá nhóm dạng 'Bloom.Intensity'."""
    t = (chung.G / 'Roblox_Story_Director_Prompt_V3_2_Ro.md').read_text(encoding='utf-8')
    dong = next(x for x in t.splitlines() if x.startswith('- **Preset A'))
    R, nhom = {}, ''
    for m in re.finditer(r'\b(ColorCorrection|Bloom|SunRays|Atmosphere|Lighting)\b|\b([A-Z][A-Za-z_]+) (\(\d+, ?\d+, ?\d+\)|-?\d+(?:\.\d+)?|bật)', dong):
        if m[1]:
            nhom = '' if m[1] == 'Lighting' else m[1]
            continue
        k, v = m[2], m[3]
        v = True if v == 'bật' else [int(x) for x in re.findall(r'\d+', v)] if v.startswith('(') else float(v)
        R[(nhom + '.' if nhom else '') + k] = v
    return R


def L_anh(f):
    return float(np.asarray(Image.open(f).convert('L'), dtype=np.float64).mean())


def nhay_cat(video, cats, fps_doc=30):
    """Độ nhảy sáng 1–2 khung quanh mỗi chỗ cắt (đỉnh lệch cả hai bên cùng chiều), thang 0–255."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'fps={fps_doc},scale=36:64,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True, timeout=600)
    a = np.frombuffer(r.stdout, np.uint8)
    if not a.size:
        return None
    m = a.reshape(-1, 36 * 64).mean(axis=1)
    out = {}
    for t in cats:
        c = int(round(t * fps_doc))
        best = 0.0
        for i in range(max(1, c - 2), min(len(m) - 2, c + 3)):
            for w in (1, 2):
                if i + w < len(m):
                    lo, hi = m[i - 1], m[i + w]
                    seg = m[i:i + w]
                    d = min(abs(seg.mean() - lo), abs(seg.mean() - hi)) if (seg.mean() - lo) * (seg.mean() - hi) > 0 else 0
                    best = max(best, d)
        out[round(t, 2)] = round(float(best), 1)
    return out


def main():
    M = chung.May('b4', __doc__)
    P = M.P
    S, _ = chung.shot_list(P)
    D = M.J('b4/do/do_anh_sang_A.json')
    if isinstance(D, str):
        D = json.loads(D)
    cu = M.J('b4/anh/tho/thuoc_tinh.json') if not isinstance(D, dict) else None
    A = preset_A()

    # thuộc tính so preset A
    if isinstance(D, dict):
        sai = []
        for k, v in A.items():
            if k in ('ClockTime',):  # điểm xuất phát; giữ độ cao mặt trời 22–28° là luật (dòng riêng)
                continue
            g, kk = (D.get(k.split('.')[0]) or {}, k.split('.')[1]) if '.' in k else (D, k)
            x = g.get(kk) if isinstance(g, dict) else None
            if k == 'ExposureCompensation':
                v = D.get('exposure_do')
                if v is None:
                    sai.append('ExposureCompensation: chưa ghi mức đã dò (exposure_do)'); continue
            if x is None:
                sai.append(f'{k}: thiếu')
            elif isinstance(v, list):
                if max(abs(a - b) for a, b in zip(v, x)) > 1: sai.append(f'{k}: {x} ≠ {v}')
            elif isinstance(v, bool):
                if x is not v: sai.append(f'{k}: {x} ≠ {v}')
            elif abs(float(x) - v) > .011:
                sai.append(f'{k}: {x} ≠ {v}')
        M.muc('thuộc tính Lighting + hậu kỳ so preset A của prompt (Exposure so mức đã dò)', {'so_khoa': len(A), 'sai': sai}, 'sai = []', not sai)
        cao = D.get('do_cao_mat_troi')
        M.muc('độ cao mặt trời preset A (độ)', None if cao is None else round(cao, 1), '22–28', cao is not None and 22 <= cao <= 28)
        st = D.get('LightingStyle') or (('Future (bản cũ)' if D.get('Technology') == 'Future' else None))
        M.muc('LightingStyle', st, 'Realistic (bản cũ: Technology = Future)', st in ('Realistic', 'Future (bản cũ)'))
    elif isinstance(cu, dict) and isinstance(cu.get('kiem'), dict):
        sai = [k for k, v in cu['kiem'].items() if v is not True]
        M.muc('thuộc tính Lighting + hậu kỳ (b4/anh/tho/thuoc_tinh.json, tập cũ: cờ đúng/sai, không có số để so preset A)', {'sai': sai}, 'sai = []', not sai)
        M.thieu('độ cao mặt trời preset A (độ)', '22–28', 'b4/do/do_anh_sang_A.json', LUAU)
        ls = cu['kiem'].get('LightingStyle')
        M.muc('LightingStyle (cờ tập cũ)', 'đúng' if ls is True else ls, 'Realistic', ls is True)
    else:
        for t, n in (('thuộc tính Lighting + hậu kỳ so preset A', 'sai = []'), ('độ cao mặt trời preset A (độ)', '22–28'), ('LightingStyle', 'Realistic')):
            M.thieu(t, n, 'b4/do/do_anh_sang_A.json', LUAU)

    # độ sáng 4 góc
    ga = sorted(x for x in (P / 'b4/anh').glob('goc_A_*') if x.suffix.lower() in ('.png', '.jpg', '.jpeg'))
    gb = sorted(x for x in (P / 'b4/anh').glob('goc_B_*') if x.suffix.lower() in ('.png', '.jpg', '.jpeg'))
    la = [L_anh(x) for x in ga]
    if len(la) >= 4:
        tb = sum(la) / len(la)
        M.muc('độ sáng 4 góc preset A (PIL kênh L, trung bình)', {'tb': round(tb, 1), 'tung_goc': [round(x, 1) for x in la]}, '95–125 (4 góc)', len(la) == 4 and 95 <= tb <= 125)
        if gb:
            lb = sum(L_anh(x) for x in gb) / len(gb)
            M.muc('preset B thấp hơn A', round(tb - lb, 1), '5–15', 5 <= tb - lb <= 15)
        else:
            M.thieu('preset B thấp hơn A', '5–15', 'b4/anh/goc_B_*.png', 'chụp CN (noi_chung.luau, cho = 5) sau Ap("B")')
    else:
        M.thieu('độ sáng 4 góc preset A', '95–125', f'b4/anh/goc_A_*.png (có {len(la)}/4)', 'chụp CN (noi_chung.luau, cho = 5) sau Ap("A")')
        M.thieu('preset B thấp hơn A', '5–15', 'b4/anh/goc_B_*.png', 'chụp CN sau Ap("B")')

    # ảnh theo shot (B4.902 đo da, biên người)
    hop = M.J('b4/anh/tho/hop.json')
    if S and isinstance(hop, dict):
        V, lien, ngoai = {}, {}, []
        for s in S:
            for ab in 'AB':
                f = P / f"b4/anh/tho/s{s['id']}{ab}.jpg"
                h = hop.get(f"s{s['id']}{ab}")
                if not f.exists() or not h:
                    continue
                a = np.asarray(Image.open(f).convert('RGB'), dtype=np.float64)
                L = .299 * a[..., 0] + .587 * a[..., 1] + .114 * a[..., 2]
                r = {'sang': L.mean() / 255, 'chay': float((a.max(axis=2) >= 250).mean()), 'den': float((L < 8).mean()), 'da': None}
                ox = (h.get('vp', [a.shape[1]])[0] - a.shape[1]) / 2
                ten = chung.ascii_ten(s.get('chinh') or '')
                d = (h.get(ten) or {}).get('dau')
                if d:
                    cx, cy, w, hh = (d[0] + d[2]) / 2 - ox, (d[1] + d[3]) / 2, (d[2] - d[0]) * .5, (d[3] - d[1]) * .5
                    X0, X1, Y0, Y1 = int(max(0, cx - w / 2)), int(min(a.shape[1], cx + w / 2)), int(max(0, cy - hh / 2)), int(min(a.shape[0], cy + hh / 2))
                    if X1 - X0 >= 5 and Y1 > Y0 and (X1 - X0) * (Y1 - Y0) >= .5 * max(1, int(w) * int(hh)):
                        r['da'] = float(L[Y0:Y1, X0:X1].mean() / 255)
                V[f"s{s['id']}{ab}"] = r
        ids = [s['id'] for s in S]
        for a_, b_ in zip(ids, ids[1:]):
            if f's{a_}B' in V and f's{b_}A' in V:
                lien[f'{a_}>{b_}'] = abs(V[f's{a_}B']['sang'] - V[f's{b_}A']['sang'])
        dm = {k: v['da'] for k, v in V.items() if v['da'] is not None}
        if V:
            M.muc(f'da mặt người nói ({len(V)} ảnh, đo được {len(dm)})', {'min': round(min(dm.values()), 3) if dm else None, 'max': round(max(dm.values()), 3) if dm else None,
                  'ngoai': [k for k, v in dm.items() if not .40 <= v <= .85]}, '[0.40, 0.85]', dm and all(.40 <= v <= .85 for v in dm.values()))
            M.muc('cháy (kênh >= 250) tỉ lệ khung', round(max(v['chay'] for v in V.values()), 4), '< 0.02', all(v['chay'] < .02 for v in V.values()))
            M.muc('đen (L < 8) tỉ lệ khung', round(max(v['den'] for v in V.values()), 4), '< 0.05', all(v['den'] < .05 for v in V.values()))
            if lien:
                M.muc('độ sáng cặp shot liền kề (cuối shot trước ↔ đầu shot sau)', round(max(lien.values()), 3), '<= 0.15', max(lien.values()) <= .15)

    # <= 20% shot chỉnh riêng (L9)
    dc = M.J('b4/dieu_chinh.json')
    if isinstance(dc, dict) and S:
        def khoa(v):
            v = v if isinstance(v, list) else [v]
            return json.dumps([x for x in v if not isinstance(x, str)], sort_keys=True)
        dem = collections.Counter(khoa(v) for v in dc.values())
        mau = dem.most_common(1)[0][0] if dem else None
        rieng = sorted(k for k, v in dc.items() if khoa(v) != mau)
        M.muc('L9: shot chỉnh sáng riêng (khác bộ mẫu chung) / số shot', {'rieng': len(rieng), 'shot': len(S), 'ty_le': round(len(rieng) / len(S), 3)}, '<= 20%', len(rieng) / len(S) <= .2)
    elif S:
        M.muc('L9: shot chỉnh sáng riêng', 'không có b4/dieu_chinh.json (0 shot chỉnh riêng)', '<= 20%', True)

    # nháy ở chỗ cắt trên nháp
    km = P / 'km/video_nhap.mp4'
    if km.exists() and S:
        nh = nhay_cat(km, [s['t0'] for s in S[1:]])
        M.muc('B4.902 nháy sáng ở chỗ cắt trên video nháp (đỉnh 1–2 khung, 0–255)', None if nh is None else {'max': max(nh.values(), default=0),
              'tren_20': {k: v for k, v in nh.items() if v > 20}}, '<= 20 (ngưỡng tạm)', nh is not None and max(nh.values(), default=0) <= 20)
    else:
        M.thieu('B4.902 nháy sáng ở chỗ cắt trên video nháp', '<= 20', 'km/video_nhap.mp4', 'quay nháp KM')
    return M.ghi(__file__)


if __name__ == '__main__':
    sys.exit(main())
