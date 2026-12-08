# -*- coding: utf-8 -*-
"""So ảnh / lưới ảnh. Dùng: python -I tools/to_tinh/so_anh.py so|luoi|la ..."""
import sys, os, json, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

EXT = (".jpg", ".jpeg", ".png")


def liet_ke(thu_muc):
    d = {}
    if not os.path.isdir(thu_muc):
        return d
    for f in sorted(os.listdir(thu_muc)):
        g, e = os.path.splitext(f)
        if e.lower() in EXT:
            d.setdefault(g, os.path.join(thu_muc, f))
    return d


def mo(p):
    return Image.open(p).convert("RGB")


def font(c):
    for f in ("arial.ttf", "C:/Windows/Fonts/arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, c)
        except Exception:
            pass
    return ImageFont.load_default()


def cmd_so(a):
    A, B = liet_ke(a.A), liet_ke(a.B)
    chung = [k for k in A if k in B]
    if a.ra:
        os.makedirs(a.ra, exist_ok=True)
    kq, hang = [], []
    for k in chung:
        ia, ib = mo(A[k]), mo(B[k])
        if ib.size != ia.size:
            ib = ib.resize(ia.size, Image.LANCZOS)
        na, nb = np.asarray(ia, np.int16), np.asarray(ib, np.int16)
        d = np.abs(na - nb).mean(axis=2)
        tb, pc = float(d.mean()), float((d > 20).mean() * 100)
        h, w = d.shape
        luoi = np.zeros((6, 4))
        for r in range(6):
            for c in range(4):
                luoi[r, c] = d[r * h // 6:(r + 1) * h // 6, c * w // 4:(c + 1) * w // 4].mean()
        r, c = np.unravel_index(luoi.argmax(), luoi.shape)
        m = {"ten": k, "lech_tb": round(tb, 2), "pct_lech": round(pc, 2),
             "o_lech_nhat": [int(r) + 1, int(c) + 1], "o_lech_gia_tri": round(float(luoi[r, c]), 2)}
        kq.append(m)
        if tb > a.nguong:
            hang.append(m)
            if a.ra:
                mask = (d > 20).astype(np.uint8)
                mask = cv2.dilate(mask, np.ones((5, 5), np.uint8)) > 0
                out = (na.clip(0, 255).astype(np.float32) * 0.45)
                out[mask] = out[mask] * 0.3 + np.array([255, 0, 0]) * 0.7
                Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(
                    os.path.join(a.ra, "lech_%s.jpg" % k), quality=88)
    if hang:
        print("%-14s %8s %8s  %s" % ("tên", "lệch TB", "% >20", "ô lệch nhất (hàng,cột / 6x4)"))
        for m in hang:
            print("%-14s %8.2f %8.2f  (%d,%d) = %.1f" % (m["ten"], m["lech_tb"], m["pct_lech"],
                  m["o_lech_nhat"][0], m["o_lech_nhat"][1], m["o_lech_gia_tri"]))
    thieu = sorted(set(A) ^ set(B))
    if a.ra:
        with open(os.path.join(a.ra, "so.json"), "w", encoding="utf-8") as f:
            json.dump({"nguong": a.nguong, "A": a.A, "B": a.B, "ket_qua": kq, "khong_cap": thieu},
                      f, ensure_ascii=False, indent=1)
    tbc = float(np.mean([m["lech_tb"] for m in kq])) if kq else 0.0
    print("Tổng %d ảnh, khớp %d, lệch %d, lệch TB chung %.2f%s" % (
        len(kq), len(kq) - len(hang), len(hang), tbc,
        (", không cặp: %d" % len(thieu)) if thieu else ""))


def o_anh(p, w, h, nhan, f):
    o = Image.new("RGB", (w, h), (70, 70, 70))
    dr = ImageDraw.Draw(o)
    if p:
        im = mo(p)
        s = min(w / im.width, h / im.height)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        o.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else:
        dr.text((w // 2, h // 2), "thiếu", fill=(230, 230, 230), font=f, anchor="mm")
    if nhan:
        dr.rectangle([0, 0, w, f.size + 4], fill=(0, 0, 0))
        dr.text((3, 2), nhan, fill=(255, 255, 0), font=f)
    return o


def ghep(o_list, cot, w, h, ra):
    hang = (len(o_list) + cot - 1) // cot
    cv = Image.new("RGB", (cot * w, hang * h), (20, 20, 20))
    for i, o in enumerate(o_list):
        cv.paste(o, ((i % cot) * w, (i // cot) * h))
    os.makedirs(os.path.dirname(os.path.abspath(ra)), exist_ok=True)
    cv.save(ra, quality=88)
    return cv.size


def tinh_rong(rong, cot_anh, hang, toi_da):
    h = int(rong * 16 / 9)
    dai = max(cot_anh * rong, hang * h)
    if dai > toi_da:
        rong = max(20, int(rong * toi_da / dai))
    return rong, int(rong * 16 / 9)


def cmd_luoi(a):
    ten = [t.strip() for t in a.ten.split(",") if t.strip()]
    T, S = liet_ke(a.truoc), liet_ke(a.sau)
    hang = (len(ten) + a.cot - 1) // a.cot
    w, h = tinh_rong(a.rong, a.cot * 2, hang, a.toi_da)
    f = font(max(10, w // 8))
    ol = []
    for t in ten:
        ol.append(o_anh(T.get(t), w, h, "S" + t, f))
        ol.append(o_anh(S.get(t), w, h, None, f))
    kt = ghep(ol, a.cot * 2, w, h, a.ra)
    print("Lưới %d ảnh (trước|sau) -> %s %dx%d" % (len(ten), a.ra, kt[0], kt[1]))


def cmd_la(a):
    D = liet_ke(a.thu_muc)
    ten = [t.strip() for t in a.ten.split(",") if t.strip()] if a.ten else list(D)
    cot = 8
    hang = (len(ten) + cot - 1) // cot
    w, h = tinh_rong(110, cot, hang, 1600)
    f = font(max(10, w // 8))
    ol = [o_anh(D.get(t), w, h, "S" + t, f) for t in ten]
    kt = ghep(ol, cot, w, h, a.ra)
    print("Lưới %d ảnh -> %s %dx%d" % (len(ten), a.ra, kt[0], kt[1]))


def cmd_hong(a):
    import hashlib
    D = liet_ke(a.thu_muc)
    if not D:
        print("Thư mục không có ảnh: %s" % a.thu_muc)
        sys.exit(1)
    loi, md5s, truoc = [], {}, None
    for k, p in D.items():
        try:
            im = mo(p)
            g = np.asarray(im.convert("L"), np.float32)
        except Exception as e:
            loi.append((k, "không mở được: %s" % e))
            truoc = None
            continue
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        if g.std() < 5:
            loi.append((k, "gần một màu (std %.1f)" % g.std()))
        r = im.width / im.height
        if abs(r - 0.5625) > 0.02:
            loi.append((k, "sai tỉ lệ 9:16 (%dx%d, %.3f)" % (im.width, im.height, r)))
        if h in md5s:
            loi.append((k, "trùng md5 với %s" % md5s[h]))
        if truoc and truoc[1] == h:
            loi.append((k, "trùng LIÊN TIẾP với %s" % truoc[0]))
        md5s.setdefault(h, k)
        truoc = (k, h)
    for k, ly in loi:
        print("HỎNG %-16s %s" % (k, ly))
    print("Kiểm %d ảnh, %d lỗi ở %d ảnh" % (len(D), len(loi), len({k for k, _ in loi})))
    sys.exit(1 if loi else 0)


def main():
    p = argparse.ArgumentParser(description="So ảnh / lưới ảnh")
    s = p.add_subparsers(dest="lenh", required=True)
    x = s.add_parser("so")
    x.add_argument("A"); x.add_argument("B")
    x.add_argument("--nguong", type=float, default=3.0)
    x.add_argument("--ra", default=None)
    x.set_defaults(f=cmd_so)
    x = s.add_parser("luoi")
    x.add_argument("ra"); x.add_argument("ten"); x.add_argument("truoc"); x.add_argument("sau")
    x.add_argument("--cot", type=int, default=4)
    x.add_argument("--rong", type=int, default=110)
    x.add_argument("--toi_da", type=int, default=1600)
    x.set_defaults(f=cmd_luoi)
    x = s.add_parser("la")
    x.add_argument("ra"); x.add_argument("thu_muc"); x.add_argument("ten", nargs="?", default=None)
    x.set_defaults(f=cmd_la)
    x = s.add_parser("hong", help="kiểm ảnh hỏng: trùng md5, một màu, sai tỉ lệ 9:16, không mở được")
    x.add_argument("thu_muc")
    x.set_defaults(f=cmd_hong)
    a = p.parse_args()
    a.f(a)



if __name__ == "__main__":
    main()
