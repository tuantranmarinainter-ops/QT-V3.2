# -*- coding: utf-8 -*-
"""CHỌN MÁY B6 DÙNG CHUNG (V3.2, hội đồng 07/12 N4) — thay bản riêng tập `doan<n>/b6/chon_may_d<n>.py`.

  python -I -X utf8 tools/v32/chon_may.py --phim <tập hoặc bản chép> --cfg tools/v32/tap/<tập>.json [--shot 87,88]

Chọn máy OFFLINE bằng hình học mô phỏng diễn của tập (doc_luau.py + mo_phong.py của tập, cùng RX_Dien), luật như bản riêng:
máy phía TRƯỚC mặt người nói (lệch ≤ 90°, ưu tiên nhỏ), FOV dọc 28–44, không người/khối che, không vào xe/quầy/người,
mặt người nói thấy rõ, điểm cần thấy nằm trong khung, cỡ trung/toàn đủ từ sàn tới đỉnh đầu.
--shot: CHỈ tính lại các shot này (mỗi shot độc lập), ghép vào shot_data/kiem đã có (giữ shot khác y nguyên) → làn nhanh < 60 s.

Mục `chon_may` trong cfg (mọi số riêng tập ở đây, không ghi cứng):
  mo_phong   thư mục có doc_luau.py + mo_phong.py của tập (ví dụ "doan4/b5")
  du_lieu    thư mục có du_lieu.py (SHOT = [(id, t0, t1, cỡ, câu, …, [vai chính], …)])
  ra, kiem   tệp ra shot_data và bảng kiểm; bu (lớp bù người theo shot, tuỳ chọn); parts (khối người theo shot, tuỳ chọn)
  ten_vai    {"Tôi": "Toi", …}
  xe, cua_mo, quay   hộp cấm [x0,x1,z0,z1,y0,y1]; cua_t: từ giây này dùng hộp cua_mo thay xe
  hop_cam    {"x":[a,b],"z":[a,b],"y":[a,b]} vùng được đặt máy
  shot       {id: {mains, mat, diem:[["vai_trai"|"hong_phai"|"pt_tay", vai, (bên P/T)]], ideal, nox, dt}}
             shot thiếu trong cfg: mains = vai chính trong du_lieu.SHOT, mat = vai đầu, ideal 34 (cận) / 42.
"""
import argparse, importlib, json, math, sys, time
from pathlib import Path

import numpy as np


def nap(phim, K):
    for d in (K['du_lieu'], K['mo_phong']): sys.path.insert(0, str(phim / d))
    for m in ('doc_luau', 'mo_phong', 'du_lieu'): sys.modules.pop(m, None)
    return importlib.import_module('doc_luau'), importlib.import_module('mo_phong'), importlib.import_module('du_lieu')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Chọn máy B6 dùng chung (đọc mục chon_may trong cfg)')
    ap.add_argument('--phim', required=True); ap.add_argument('--cfg', required=True)
    ap.add_argument('--shot', default='', help='chỉ tính các shot này (phẩy), ghép vào tệp ra đã có')
    ap.add_argument('--im', action='store_true', help='không in từng dòng kiểm')
    A = ap.parse_args()
    T0 = time.perf_counter()
    phim = Path(A.phim).resolve(); C = json.loads(Path(A.cfg).read_text(encoding='utf-8')); K = C.get('chon_may')
    if not K: sys.exit('cfg thiếu mục "chon_may" (xem tools/v32/tap/_mau.json)')
    L, M, DL = nap(phim, K)
    D = L.tai(True); mo = M.Mo(D)
    BU = {}
    if K.get('bu') and (phim / K['bu']).exists(): BU = json.loads((phim / K['bu']).read_text(encoding='utf-8'))
    VAI_ID = K['ten_vai']; ID_VAI = {v: k for k, v in VAI_ID.items()}
    XE, CUA_MO, QUAY = tuple(K['xe']), tuple(K['cua_mo']), tuple(K['quay'])
    HOP_CAM = {k: tuple(v) for k, v in K['hop_cam'].items()}; CUA_T = K['cua_t']

    def pos(v, t, shot=None):
        v = VAI_ID.get(v, v)
        s = mo.tuThe(v, t, tay=False)
        x, z = s['x'], s['z']
        b = BU.get(shot, {}).get(v)
        if b: x += b[0]; z += b[1]
        h = s['head'][:3, 3].copy(); h[0] += x - s['x']; h[2] += z - s['z']
        than = s['than'][:3, 3].copy(); than[0] += x - s['x']; than[2] += z - s['z']
        return dict(x=x, z=z, y0=s['y0'], head=h, than=than, yaw=s['mat_yaw'], s=s)

    def pt_tay(v, t, ben='P', shot=None):
        v = VAI_ID.get(v, v)
        s = mo.tuThe(v, t, tay=True)
        p = pos(v, t, shot)
        J = M.Mo.vaiJ(ben)
        q = s['tay'][ben][0]
        w = M.pt(s['than'], q if q is not None else J + np.array([0, -1.5, 0]))
        return w + np.array([p['x'] - s['x'], 0, p['z'] - s['z']])

    def vai_trai(v, t, shot=None):
        v = VAI_ID.get(v, v)
        p = pos(v, t, shot); yw = p['s']['yaw']
        return M.pt(M.T(p['x'], M.san(p['z']), p['z']) @ M.Ry(yw), (-1.35, 4.12, 0))

    def hong_phai(v, t, shot=None):
        v = VAI_ID.get(v, v)
        p = pos(v, t, shot); yw = p['s']['yaw']
        return M.pt(M.T(p['x'], M.san(p['z']), p['z']) @ M.Ry(yw), (1.4, 2.4, -.3))

    HAM = {'vai_trai': lambda v, t, sh, *_: vai_trai(v, t, sh), 'hong_phai': lambda v, t, sh, *_: hong_phai(v, t, sh),
           'pt_tay': lambda v, t, sh, ben='P', *_: pt_tay(v, t, ben, sh)}

    def seg_cyl(a, b, cx, cz, r, y0, y1):
        d = b - a
        ax, az = a[0] - cx, a[2] - cz
        A_ = d[0] ** 2 + d[2] ** 2
        if A_ < 1e-9: return False
        B_ = 2 * (ax * d[0] + az * d[2]); C_ = ax * ax + az * az - r * r
        disc = B_ * B_ - 4 * A_ * C_
        if disc < 0: return False
        for u in ((-B_ - math.sqrt(disc)) / (2 * A_), (-B_ + math.sqrt(disc)) / (2 * A_)):
            if 0.02 < u < 0.985:
                y = a[1] + d[1] * u
                if y0 <= y <= y1: return True
        return False

    def seg_box(a, b, bx):
        lo = np.array([bx[0], bx[4], bx[2]]); hi = np.array([bx[1], bx[5], bx[3]])
        d = b - a; t0, t1 = 0.0, 1.0
        for i in range(3):
            if abs(d[i]) < 1e-9:
                if a[i] < lo[i] or a[i] > hi[i]: return False
            else:
                u0, u1 = (lo[i] - a[i]) / d[i], (hi[i] - a[i]) / d[i]
                if u0 > u1: u0, u1 = u1, u0
                t0, t1 = max(t0, u0), min(t1, u1)
                if t0 > t1: return False
        return t0 < 0.985

    def trong_box(p, bx, m=0.0):
        return bx[0] - m <= p[0] <= bx[1] + m and bx[2] - m <= p[2] <= bx[3] + m and bx[4] - m <= p[1] <= bx[5] + m

    def khung(cam, nhin, fov, pts):
        look = nhin - cam; look /= np.linalg.norm(look)
        right = np.cross(look, [0, 1, 0]); right /= np.linalg.norm(right)
        up = np.cross(right, look)
        th = math.tan(math.radians(fov) / 2)
        out = []
        for p in pts:
            v = p - cam
            zf = v @ look
            if zf < .3: out.append((9, 9)); continue
            out.append(((v @ right) / (zf * th * 9 / 16), (v @ up) / (zf * th)))
        return out

    PARTS = json.loads((phim / K['parts']).read_text(encoding='utf-8')) if K.get('parts') and (phim / K['parts']).exists() else {}

    def _hop(sid, k):
        out = []
        for v, ps in PARTS[str(sid)][k][1].items():
            for n, (c, sz) in ps.items():
                R = np.array([[c[3], c[4], c[5]], [c[6], c[7], c[8]], [c[9], c[10], c[11]]])
                out.append((v, n, np.array(c[:3]), R, np.array(sz) / 2))
        return out

    def seg_obb(a, b, h, pad):
        v, n, c, R, e = h
        la, lb = R.T @ (a - c), R.T @ (b - c)
        d = lb - la; t0, t1 = 0.0, 1.0; e = e + pad
        for i in range(3):
            if abs(d[i]) < 1e-9:
                if abs(la[i]) > e[i]: return False
            else:
                u0, u1 = (-e[i] - la[i]) / d[i], (e[i] - la[i]) / d[i]
                if u0 > u1: u0, u1 = u1, u0
                t0, t1 = max(t0, u0), min(t1, u1)
                if t0 > t1: return False
        return t0 < 0.985

    def pt_in_obb(p, h, pad):
        v, n, c, R, e = h
        return bool(np.all(np.abs(R.T @ (p - c)) <= e + pad))

    def corners(h):
        v, n, c, R, e = h
        return [c + R @ (e * np.array([sx, sy, sz])) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)] + [c]

    SHOTS = [(s[0], s[1], s[2], s[3], s[4]) for s in DL.SHOT]
    VAI_SHOT = {str(s[0]): list(s[7]) for s in DL.SHOT if len(s) > 7}
    CS = K.get('shot', {})

    def cfg_shot(sid, co):
        c = dict(CS.get(str(sid)) or {})
        if 'mains' not in c:
            if str(sid) not in VAI_SHOT: sys.exit(f'shot {sid}: thiếu mains trong cfg chon_may.shot và du_lieu.SHOT')
            c['mains'] = VAI_SHOT[str(sid)]
        c.setdefault('mat', c['mains'][:1]); c.setdefault('ideal', 34 if co == 'C' else 42)
        ds = c.get('diem', [])
        c['diem'] = lambda t, sh, ds=ds: [HAM[x[0]](x[1], t, sh, *x[2:]) for x in ds]
        return c

    def noi_ai(t0, t1):
        r = {}
        for v in mo.VAI:
            for n in D['VAI'][v]['nhip']:
                if n['noi'] and n['t1'] > t0 and n['t0'] < t1: r[ID_VAI[v]] = r.get(ID_VAI[v], 0) + min(t1, n['t1']) - max(t0, n['t0'])
        return {k for k, w in r.items() if w > .25}

    LY = {}
    RELAX = [False]
    PEN = [0]

    def giai(sid, t0, t1, co, cau, c):
        LY.clear()
        sh = str(sid)
        tm = (t0 + t1) / 2
        noi = noi_ai(t0, t1)
        mains = c['mains']
        mats = [m for m in c['mat']]
        ts = [t0 + .05, tm, t1 - .05]
        P = {tt: {ID_VAI[k]: pos(k, tt, sh) for k in mo.VAI} for tt in ts}

        def can_pts(tt):
            pts = []
            for m in mains:
                p = P[tt][m]
                if c.get('dt'):
                    pts += []
                elif co in ('TR', 'T', 'CT'):
                    pts += [np.array([p['x'], p['y0'] + .05, p['z']]), p['head'] + np.array([0, .95, 0]), np.array([p['x'] - .7, p['y0'] + 2.5, p['z']]), np.array([p['x'] + .7, p['y0'] + 2.5, p['z']])]
                else:
                    pts += [p['head'] + np.array([0, .8, 0]), p['head'] + np.array([0, -1.7, 0]), p['head'] + np.array([-.9, -.9, 0]), p['head'] + np.array([.9, -.9, 0])]
            pts += list(c['diem'](tt, sh))
            return pts
        tgt = {tt: np.mean([P[tt][m]['head'] if not c.get('dt') else np.zeros(3) for m in mains], axis=0) for tt in ts}
        if c.get('dt'):
            for tt in ts: tgt[tt] = np.mean(c['diem'](tt, sh), axis=0)
        elif co in ('TR', 'T', 'CT') or len(mains) > 1 or c['diem'](tm, sh):
            for tt in ts:
                pp = can_pts(tt)
                lo, hi = np.min(pp, axis=0), np.max(pp, axis=0)
                tgt[tt] = (lo + hi) / 2
        m0 = mats[0] if mats else mains[0]
        f0 = P[tm][m0]['yaw']
        kq = []
        for az in (0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75, 90, -90):
            a = f0 + math.radians(az)
            dirv = np.array([-math.sin(a), 0, -math.cos(a)])
            for dist in (3.5, 4.5, 5.5, 6.5, 7.5, 9, 10.5, 12, 14):
                for dy in (-0.8, 0.0, 1.2, 2.4):
                    cam = tgt[tm] + dirv * dist
                    cam[1] = min(max(tgt[tm][1] + dy, HOP_CAM['y'][0]), HOP_CAM['y'][1])
                    if not (HOP_CAM['x'][0] <= cam[0] <= HOP_CAM['x'][1] and HOP_CAM['z'][0] <= cam[2] <= HOP_CAM['z'][1]): continue
                    xe = CUA_MO if t1 > CUA_T else XE
                    if trong_box(cam, XE, .6) or trong_box(cam, xe, .6) or trong_box(cam, QUAY, .6): continue
                    ok = True; why = ''
                    fovs = []
                    for tt in ts:
                        pts = can_pts(tt)
                        nh = tgt[tt]
                        lo, hi = 20.0, 80.0
                        for _ in range(18):
                            mid = (lo + hi) / 2
                            k = khung(cam, nh, mid, pts)
                            if all(abs(x) <= .86 and abs(y) <= .9 for x, y in k): hi = mid
                            else: lo = mid
                        fovs.append(hi)
                    fov = max(fovs)
                    if fov > 44.01: continue
                    fov = max(fov, 28.0)
                    for tt in ts:
                        pp = P[tt]
                        chk = []
                        for m in mains:
                            chk.append((m, pp[m]['head']))
                            if len(mains) == 1 and mats:
                                fd_ = np.array([-math.sin(pp[m]['yaw']), 0, -math.cos(pp[m]['yaw'])]); chk.append((m, pp[m]['head'] + fd_ * .5 + np.array([0, -.3, 0])))
                        for q in c['diem'](tt, sh): chk.append((None, q))
                        for owner, q in chk:
                            for nm, o in pp.items():
                                if nm == owner or (owner is None and nm in mains): continue
                                if not PARTS and seg_cyl(cam, q, o['x'], o['z'], .78, o['y0'], o['y0'] + 5.4): ok = False; why = 'người che %s→%s' % (nm, owner); break
                            if not ok: break
                            if owner is not None and not c.get('nox') and seg_box(cam, q, XE): ok = False; why = 'xe che'; break
                            if seg_box(cam, q, QUAY) and not trong_box(q, QUAY, .4): ok = False; why = 'quầy che'; break
                        if not ok: break
                        for m in mats:
                            p = pp[m]
                            v = cam - p['head']; v[1] = 0; v /= np.linalg.norm(v)
                            fd = np.array([-math.sin(p['yaw']), 0, -math.cos(p['yaw'])])
                            lim = ((.5 if m in noi else .26) if len(mains) == 1 else 0.0) - (.6 if RELAX[0] and len(mains) > 1 else 0)
                            if v @ fd < lim: ok = False; why = 'mặt %s quay đi' % m; break
                        if not ok: break
                    PEN[0] = 0
                    if PARTS and any(np.linalg.norm(cam - h[2]) < 1.6 for k_ in range(3) for h in _hop(sid, k_) if h[1] == 'Head'): continue
                    if ok and PARTS:
                        for k, tt in enumerate(ts):
                            hs = _hop(sid, k)
                            pp = P[tt]
                            qs = [(m, pp[m]['head']) for m in mains] + [(None, q) for q in c['diem'](tt, sh)]
                            for h in hs:
                                if np.linalg.norm(cam - h[2]) < .9 + max(h[4]) * .5 and pt_in_obb(cam, h, .7): ok = False; why = 'máy sát khối'; break
                                for owner, q in qs:
                                    if h[0] == ID_VAI.get(owner, owner) and h[1] == 'Head' and owner is not None: continue
                                    if pt_in_obb(q, h, .3): continue
                                    if seg_obb(cam, q, h, -.12 if RELAX[0] else .08): ok = False; why = 'khối che %s' % h[0]; break
                                if not ok: break
                            if not ok: break
                            if RELAX[0]:
                                look = tgt[tt] - cam; dl = np.linalg.norm(look)
                                for h in hs:
                                    if ID_VAI.get(h[0], h[0]) in mains: continue
                                    cs = corners(h); kk = khung(cam, tgt[tt], fov, cs)
                                    zs = [(p_ - cam) @ (look / dl) for p_ in cs]
                                    PEN[0] += sum(1 for (x, y), z in zip(kk, zs) if .3 < z < dl - .6 and abs(x) < 1 and abs(y) < 1)
                                continue
                            look = tgt[tt] - cam; dl = np.linalg.norm(look)
                            for h in hs:
                                if ID_VAI.get(h[0], h[0]) in mains: continue
                                cs = corners(h)
                                kk = khung(cam, tgt[tt], fov, cs)
                                zs = [(p_ - cam) @ (look / dl) for p_ in cs]
                                if any(.3 < z < dl - 1.2 and abs(x) < .9 and abs(y) < .9 for (x, y), z in zip(kk, zs)): ok = False; why = 'che_khung %s' % h[0]; break
                            if not ok: break
                    if not ok:
                        LY[why.split(' ')[0]] = LY.get(why.split(' ')[0], 0) + 1
                        continue
                    cost = abs(az) / 60 * (1.0 if len(mains) == 1 else .3) + abs(fov - c['ideal']) / 12 * .6 + abs(dy) * .06 + (abs(dist - 6.5) / 14 * 1.2 if c.get('dt') else abs(dist - 7) / 14 * .3) + PEN[0] * .06 + (max(0, cam[1] - tgt[tm][1]) * .15 if len(mains) == 1 and not c.get('dt') else 0)
                    kq.append((cost, az, dist, dy, fov, cam.copy()))
        kq.sort(key=lambda x: x[0])
        return kq, tgt, ts, noi

    chon = set(x.strip() for x in A.shot.split(',') if x.strip())
    if chon - {str(s[0]) for s in SHOTS}: sys.exit(f'--shot không có trong du_lieu.SHOT: {sorted(chon - {str(s[0]) for s in SHOTS})}')
    out, bao = {}, {}
    for sid, t0, t1, co, cau in SHOTS:
        if chon and str(sid) not in chon: continue
        c = cfg_shot(sid, co)
        RELAX[0] = False
        kq, tgt, ts, noi = giai(sid, t0, t1, co, cau, c)
        if not kq:
            RELAX[0] = True
            kq, tgt, ts, noi = giai(sid, t0, t1, co, cau, c)
            if kq: print('NOI LONG shot', sid)
        if not kq:
            bao[str(sid)] = {'shot': sid, 'loi': 'không có máy hợp lệ', 'ly_do': dict(LY)}; continue
        cost, az, dist, dy, fov, cam = kq[0]
        n0, n1 = tgt[ts[0]], tgt[ts[2]]
        push = (np.mean([n0, n1], axis=0) - cam) * (.05 if co == 'C' or c.get('dt') else .03)
        out[str(sid)] = dict(id=str(sid), cau=cau, t0=t0, t1=t1, co={'TR': 'trung', 'C': 'can', 'ĐT': 'dac_ta', 'CT': 'can_toan', 'T': 'toan'}.get(co, co),
                             chinh=c['mains'][0], noi=sorted(noi), fov=round(fov, 1),
                             p0=[round(x, 2) for x in cam], p1=[round(x, 2) for x in cam + push], n0=[round(x, 2) for x in n0], n1=[round(x, 2) for x in n1], az=az, dist=dist)
        bao[str(sid)] = {'shot': sid, 'co': co, 'cam': [round(x, 1) for x in cam], 'fov': round(fov, 1), 'az': az, 'dist': dist, 'noi': sorted(noi), 'ung_vien': len(kq)}
    f_ra, f_kiem = phim / K['ra'], phim / K['kiem']
    if chon:  # ghép vào tệp đã có, giữ thứ tự du_lieu.SHOT
        cu = {x['id']: x for x in json.loads(f_ra.read_text(encoding='utf-8'))} if f_ra.exists() else {}
        ck = {str(x['shot']): x for x in json.loads(f_kiem.read_text(encoding='utf-8'))} if f_kiem.exists() else {}
        for k in chon:
            cu.pop(k, None); ck.pop(k, None)
        cu.update(out); ck.update(bao)
        thu = [str(s[0]) for s in SHOTS]
        out = {k: cu[k] for k in sorted(cu, key=lambda k: thu.index(k) if k in thu else 1e9)}
        bao = {k: ck[k] for k in sorted(ck, key=lambda k: thu.index(k) if k in thu else 1e9)}
    f_ra.write_text(json.dumps(list(out.values()), ensure_ascii=False, indent=1), encoding='utf-8')
    f_kiem.write_text(json.dumps(list(bao.values()), ensure_ascii=False, indent=1), encoding='utf-8')
    if not A.im:
        for b in bao.values():
            if not chon or str(b['shot']) in chon: print(b)
    print(f'chon_may: {len(chon) if chon else len(SHOTS)} shot tính · {round(time.perf_counter() - T0, 2)} s → {K["ra"]}')


if __name__ == '__main__':
    main()
