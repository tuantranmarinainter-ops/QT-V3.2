# -*- coding: utf-8 -*-
"""Lưới ảnh + so ảnh cho làn sửa nhanh V3.2 (đóng gói từ sua7/luoi.py).

  python -I -X utf8 tools/v32/luoi_v32.py luoi <thư mục ảnh>            dựng luoi_1.jpg… (10 ảnh/lưới, 5 cột)
  python -I -X utf8 tools/v32/luoi_v32.py so <thư mục A> <thư mục B> [--nguong 40] [--ten n1762,n1805]
        so từng ảnh cùng tên: % điểm ảnh lệch > ngưỡng (0–255, kênh lệch nhất) + lệch trung bình.
        Khác cỡ thì đưa A về bề ngang của B và cắt giữa theo chiều cao chung (cửa sổ Studio khác cỡ).
        Thoát 1 nếu có ảnh lệch > --toi_da (% , mặc định 0,5).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

W, H, N = 300, 533, 10


def dung(d):
    d = Path(d); F = sorted(f for f in d.glob("*.jpg") if not f.name.startswith("luoi_"))
    ra = []
    for k in range(0, len(F), N):
        g = F[k:k + N]; im = Image.new("RGB", (W * 5, (H + 18) * ((len(g) + 4) // 5)))
        for i, f in enumerate(g):
            x, y = i % 5 * W, i // 5 * (H + 18)
            im.paste(Image.open(f).resize((W, H)), (x, y + 18)); ImageDraw.Draw(im).text((x + 4, y + 3), f.stem, fill="white")
        p = d / f"luoi_{k // N + 1}.jpg"; im.save(p, quality=85); ra.append(p)
    return ra


def so_anh(a, b, nguong=40):
    A = Image.open(a).convert("RGB"); B = Image.open(b).convert("RGB")
    if A.size != B.size:
        A = A.resize((B.width, round(A.height * B.width / A.width)), Image.BILINEAR)
        h = min(A.height, B.height)
        A = A.crop((0, (A.height - h) // 2, B.width, (A.height - h) // 2 + h))
        B = B.crop((0, (B.height - h) // 2, B.width, (B.height - h) // 2 + h))
    d = np.abs(np.asarray(A, np.int16) - np.asarray(B, np.int16)).max(2)
    return round(float((d > nguong).mean() * 100), 3), round(float(d.mean()), 2)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("lenh", choices=["luoi", "so"]); ap.add_argument("a"); ap.add_argument("b", nargs="?")
    ap.add_argument("--nguong", type=int, default=40); ap.add_argument("--ten", default=""); ap.add_argument("--toi_da", type=float, default=0.5)
    A = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if A.lenh == "luoi":
        for p in dung(A.a): print(p)
        return
    ten = A.ten.split(",") if A.ten else sorted(f.stem for f in Path(A.a).glob("*.jpg") if not f.stem.startswith("luoi_") and (Path(A.b) / f.name).exists())
    kq = {t: so_anh(Path(A.a) / f"{t}.jpg", Path(A.b) / f"{t}.jpg", A.nguong) for t in ten}
    for t, (p, m) in kq.items(): print(f"{t}: lệch {p}% px (> {A.nguong}), tb {m}")
    xau = [t for t, (p, _) in kq.items() if p > A.toi_da]
    print("ĐẠT" if not xau else f"LỆCH > {A.toi_da}%: {xau}")
    sys.exit(1 if xau else 0)


if __name__ == "__main__":
    main()
